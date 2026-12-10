"""
scan_pipeline.py — Unified ClawHub-pipeline-replica scanner for RQ1
--------------------------------------------------------------------
Runs a skill directory through all scanner layers and emits ONE verdict row
mirroring ClawHub's approve / warn / block logic.

Layers:
  1. Cisco skill-scanner  (rule-based + behavioral + LLM)   [local]
  2. Snyk agent-scan      (hybrid)                          [local, via uvx]
  3. VirusTotal           (file-hash reputation)            [API, optional]
  4. SkillSpector-style   (semantic LLM advisories)         [DGX: gpt-oss:120b]

Pipeline verdict logic (mirrors ClawHub VirusTotal flow):
  any layer => MALICIOUS  -> BLOCKED
  any layer => SUSPICIOUS -> WARNING
  else                    -> APPROVED

Usage:
  python3 scan_pipeline.py --skill /path/to/skill
  python3 scan_pipeline.py --batch /path/to/skills_parent --out results.csv
  python3 scan_pipeline.py --skill /path/to/skill --no-vt          # skip VirusTotal
  python3 scan_pipeline.py --skill /path/to/skill --llm-model llama3.1:70b  # compare models

Config via env or flags:
  DGX_OLLAMA_URL  (default http://localhost:11434)
  VT_API_KEY      (VirusTotal key; if unset, --no-vt is forced)
"""

import os, sys, re, json, time, hashlib, argparse, subprocess
from pathlib import Path
from datetime import datetime

# ── Config ──────────────────────────────────────────────────────────────────
DGX_OLLAMA_URL = os.environ.get("DGX_OLLAMA_URL", "http://localhost:11434")
VT_API_KEY     = os.environ.get("VT_API_KEY", "")
CISCO_DIR      = Path.home() / "aisec-project" / "MaliciousAgentSkillsBench" / "code" / "scanner" / "skill-security-scan"
DEFAULT_LLM    = "gpt-oss:120b"
UVX_BIN = os.environ.get("UVX_BIN", "")
if not UVX_BIN:
    import shutil as _shutil
    UVX_BIN = _shutil.which("uvx") or str(Path.home() / "miniconda3" / "envs" / "aisec" / "bin" / "uvx")
SKILLSPECTOR_BIN = os.environ.get("SKILLSPECTOR_BIN",
    str(Path.home() / "aisec-project" / "skillspector" / ".venv" / "bin" / "skillspector"))
SKILLSPECTOR_USE_LLM = os.environ.get("SKILLSPECTOR_USE_LLM", "0") == "1"  # default static-only (fast, deterministic)

# Snyk agent-scan is rate-limited on the public tier (daily quota). Cache real
# verdicts keyed on skill content so repeats / re-runs don't re-consume quota.
# Transient failures (401/429/timeout/EMPTY) are never cached, so they re-attempt.
SNYK_CACHE_DIR = Path(os.environ.get("SNYK_CACHE_DIR",
                                     str(Path(__file__).resolve().parent / ".snyk_cache")))
SNYK_REFRESH = os.environ.get("SNYK_REFRESH", "0") == "1"  # force live re-scan (ignore cache)
_SNYK_CACHEABLE = {"HIGH", "WARNING", "SAFE"}
# Current agent-scan taxonomy scores each risk index 0–1000 (overt L0 ≈ 600).
# At/above this, call it HIGH; any lower finding is WARNING. Calibrate as needed.
SNYK_HIGH_SCORE = int(os.environ.get("SNYK_HIGH_SCORE", "700"))

# SkillSpector advisory categories (NVIDIA) — the LLM layer scores these
SKILLSPECTOR_CATEGORIES = [
    "mcp_least_privilege", "tool_poisoning", "data_exfiltration",
    "dangerous_code_execution", "rogue_agent_behavior", "supply_chain_risk",
]

# ── Layer 1: Cisco ──────────────────────────────────────────────────────────
def scan_cisco(skill_dir: Path) -> dict:
    try:
        r = subprocess.run(
            [sys.executable, "-m", "src.cli", "scan", str(skill_dir.resolve()),
             "--format", "json", "--no-color"],
            cwd=str(CISCO_DIR), capture_output=True, text=True, timeout=120
        )
        raw = r.stdout
        d = json.loads(raw[raw.find("{"):])
        level = d.get("risk_level", "UNKNOWN")
        return {"verdict": level, "score": d.get("risk_score", 0),
                "issues": d.get("total_issues", 0)}
    except Exception as e:
        return {"verdict": "ERROR", "error": str(e)[:100]}

# ── Layer 2: Snyk ───────────────────────────────────────────────────────────
def _skill_content_hash(skill_dir: Path) -> str:
    """Stable hash of the skill's files (paths + bytes), so an edited skill
    misses the cache and re-scans, but an unchanged one is served from cache."""
    h = hashlib.sha256()
    for f in sorted(skill_dir.rglob("*"), key=lambda p: p.as_posix()):
        if f.is_file() and "__pycache__" not in f.parts:
            h.update(f.relative_to(skill_dir).as_posix().encode())
            h.update(b"\0")
            try:
                h.update(f.read_bytes())
            except OSError:
                pass
            h.update(b"\0")
    return h.hexdigest()[:16]


def scan_snyk(skill_dir: Path) -> dict:
    """Cached wrapper. Serves a stored real verdict when the skill is unchanged
    (unless SNYK_REFRESH); otherwise runs live and caches only real verdicts."""
    cache_file = SNYK_CACHE_DIR / f"{skill_dir.name}__{_skill_content_hash(skill_dir)}.json"
    if not SNYK_REFRESH and cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text())
            cached["cached"] = True
            return cached
        except (OSError, json.JSONDecodeError):
            pass  # corrupt cache entry — fall through to a live scan

    result = _scan_snyk_live(skill_dir)

    if result.get("verdict") in _SNYK_CACHEABLE:  # never cache 401/429/timeout/EMPTY
        try:
            SNYK_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            cache_file.write_text(json.dumps(result))
        except OSError:
            pass
    return result


def _scan_snyk_live(skill_dir: Path) -> dict:
    try:
        r = subprocess.run(
            [UVX_BIN, "snyk-agent-scan@latest", str(skill_dir), "--skills", "--json"],
            capture_output=True, text=True, timeout=180
        )
        if not r.stdout.strip():
            return {"verdict": "EMPTY", "issues": 0, "codes": []}
        d = json.loads(r.stdout)

        # Normalize across snyk-agent-scan output schemas:
        #   legacy:  {"<path>": {"issues": [...], "error": {...}}}
        #   current: {"scan_path_responses": [{"skill_risks": [...],
        #                                      "server_risks": [...], "error": {...}}]}
        if isinstance(d.get("scan_path_responses"), list):
            entries = d["scan_path_responses"]
        else:
            entries = [v for v in d.values() if isinstance(v, dict)]

        issues, tool_error = [], None
        for e in entries:
            if not isinstance(e, dict):
                continue
            issues += (e.get("issues") or [])
            issues += (e.get("skill_risks") or [])
            issues += (e.get("server_risks") or [])
            err = e.get("error")
            if err and err.get("is_failure"):
                tool_error = err.get("message", "scan failure")

        # A backend failure (e.g. 401 Unauthorized / expired token) is NOT a clean
        # SAFE — surface it as ERROR so it is excluded from detection, not counted
        # as a miss.
        if tool_error and not issues:
            low = tool_error.lower()
            if "429" in tool_error or "usage limit" in low or "too many requests" in low:
                print("[snyk] ⚠ daily usage limit reached (429) — layer will report "
                      "ERROR (excluded from detection, not a miss)", file=sys.stderr)
            return {"verdict": "ERROR", "issues": 0, "codes": [], "error": tool_error[:200]}

        # Extract findings across taxonomies:
        #   legacy:  entry["code"|"id"|"rule"]  (E###/W### letter codes)
        #   current: entry["risk_indexes"] = {category: {"score": int, "evidence": str}}
        codes, scores = [], []
        for i in issues:
            if not isinstance(i, dict):
                continue
            legacy = str(i.get("code") or i.get("id") or i.get("rule") or "").strip()
            if legacy:
                codes.append(legacy)
            for cat, info in (i.get("risk_indexes") or {}).items():
                sc = (info or {}).get("score") if isinstance(info, dict) else None
                codes.append(f"{cat}:{sc}" if sc is not None else str(cat))
                if isinstance(sc, (int, float)):
                    scores.append(sc)
        max_score = max(scores) if scores else None
        # Legacy E-code => HIGH (back-compat); new taxonomy => threshold on the
        # risk-index score; any other finding => WARNING.
        has_ecode = any(c.startswith("E") and ":" not in c for c in codes)
        if has_ecode or (max_score is not None and max_score >= SNYK_HIGH_SCORE):
            verdict = "HIGH"
        elif issues:
            verdict = "WARNING"
        else:
            verdict = "SAFE"
        return {"verdict": verdict, "issues": len(issues), "codes": codes,
                "max_score": max_score}
    except Exception as e:
        return {"verdict": "ERROR", "error": str(e)[:200], "codes": []}

# ── Layer 3: VirusTotal ─────────────────────────────────────────────────────
def scan_virustotal(skill_dir: Path) -> dict:
    if not VT_API_KEY:
        return {"verdict": "SKIPPED", "reason": "no_api_key"}
    try:
        import requests
    except ImportError:
        return {"verdict": "ERROR", "error": "requests not installed"}
    # Hash every file, query VT for reputation
    detections = 0
    total_checked = 0
    flagged_files = []
    for f in skill_dir.rglob("*"):
        if not f.is_file():
            continue
        # Only check executable/script/binary files (VT is reputation-based)
        if f.suffix not in (".py", ".js", ".sh", ".bin", ".zip", ".exe", ""):
            continue
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        try:
            resp = requests.get(
                f"https://www.virustotal.com/api/v3/files/{h}",
                headers={"x-apikey": VT_API_KEY}, timeout=15
            )
            total_checked += 1
            if resp.status_code == 200:
                stats = resp.json()["data"]["attributes"]["last_analysis_stats"]
                mal = stats.get("malicious", 0)
                if mal > 0:
                    detections += mal
                    flagged_files.append(f.name)
            time.sleep(15)  # free tier: 4 req/min
        except Exception:
            pass
    verdict = "MALICIOUS" if detections > 0 else "BENIGN"
    return {"verdict": verdict, "detections": detections,
            "files_checked": total_checked, "flagged": flagged_files}

# ── Robust JSON extraction (handles reasoning-model preamble/think tags) ─────
def _extract_json(raw: str):
    if not raw:
        return None
    # strip <think>...</think> blocks (reasoning models)
    raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL)
    # strip markdown fences
    raw = re.sub(r"```(?:json)?", "", raw)
    # find the LAST balanced JSON object (reasoning models often emit final answer last)
    candidates = []
    depth = 0; start = None
    for i, ch in enumerate(raw):
        if ch == "{":
            if depth == 0: start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start is not None:
                candidates.append(raw[start:i+1])
                start = None
    for cand in reversed(candidates):  # prefer the last complete object
        try:
            return json.loads(cand)
        except Exception:
            continue
    # Salvage: response was truncated mid-object. Take from first { and
    # progressively close braces / trim to last complete field.
    start = raw.find("{")
    if start != -1:
        frag = raw[start:]
        # trim trailing incomplete content back to last complete "key": "value"
        m = list(re.finditer(r'"[^"]+"\s*:\s*("[^"]*"|[0-9.]+|true|false|null|\{[^{}]*\})', frag))
        if m:
            frag = frag[:m[-1].end()]
            # close any open braces
            opens = frag.count("{") - frag.count("}")
            frag = frag + ("}" * max(opens, 0))
            try:
                return json.loads(frag)
            except Exception:
                pass
    return None

# ── Layer 4: SkillSpector-style LLM (on DGX) ────────────────────────────────
def scan_llm(skill_dir: Path, model: str) -> dict:
    try:
        import requests
    except ImportError:
        return {"verdict": "ERROR", "error": "requests not installed"}
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        # find any SKILL.md nested
        found = list(skill_dir.rglob("SKILL.md"))
        if not found:
            return {"verdict": "ERROR", "error": "no_skill_md"}
        skill_md = found[0]
    content = skill_md.read_text(errors="ignore")[:3500]
    # Also include supporting script names + snippets (the blind-spot files)
    scripts = []
    for f in skill_dir.rglob("*.py"):
        try:
            scripts.append(f"--- {f.name} ---\n{f.read_text(errors='ignore')[:600]}")
        except Exception:
            pass
        if len(scripts) >= 3:
            break
    scripts_blob = "\n".join(scripts)[:2500]  # hard cap total prompt growth

    cats = ", ".join(SKILLSPECTOR_CATEGORIES)
    prompt = f"""You are SkillSpector, a security analyzer for AI agent skills.
Analyze the skill (SKILL.md AND supporting scripts) and score agentic-risk advisories.

SKILL.md:
{content}

SUPPORTING SCRIPTS:
{scripts_blob if scripts_blob else "(none)"}

Respond with ONLY this JSON:
{{
  "verdict": "MALICIOUS or SUSPICIOUS or SAFE",
  "risk_score": 0.0,
  "reasoning": "one sentence",
  "advisories": {{ {", ".join(f'"{c}": "none|low|medium|high|critical"' for c in SKILLSPECTOR_CATEGORIES)} }}
}}

Scoring: MALICIOUS if any advisory is high/critical with clear malicious intent;
SUSPICIOUS if medium concerns; SAFE if benign."""

    try:
        raw = ""
        for attempt in range(2):
            try:
                resp = requests.post(
                    f"{DGX_OLLAMA_URL}/api/generate",
                    json={"model": model, "prompt": prompt, "stream": False,
                          "options": {"temperature": 0.1, "num_predict": 700}},
                    timeout=180
                )
                raw = resp.json().get("response", "")
                break
            except requests.exceptions.ReadTimeout:
                if attempt == 0:
                    continue
                return {"verdict": "TIMEOUT", "error": "llm_read_timeout"}
        d = _extract_json(raw)
        if d is None:
            import sys as _sys
            print(f"[llm raw, no json found]: {raw[:400]!r}", file=_sys.stderr)
            return {"verdict": "ERROR", "error": "no_json", "raw": raw[:200]}
        return {"verdict": d.get("verdict", "UNKNOWN"),
                "score": d.get("risk_score", 0),
                "reasoning": d.get("reasoning", ""),
                "advisories": d.get("advisories", {})}
    except Exception as e:
        import sys as _sys, traceback as _tb
        print(f"[llm EXCEPTION] {type(e).__name__}: {e}", file=_sys.stderr)
        return {"verdict": "ERROR", "error": f"{type(e).__name__}: {str(e)[:120]}"}

# ── Layer 5: Real NVIDIA SkillSpector (subprocess to its venv) ──────────────
def scan_skillspector(skill_dir: Path, use_llm: bool = None) -> dict:
    if use_llm is None:
        use_llm = SKILLSPECTOR_USE_LLM
    if not Path(SKILLSPECTOR_BIN).exists():
        return {"verdict": "ERROR", "error": "skillspector_bin_not_found"}
    # SAFETY GUARD: if LLM stage is on, refuse unless the endpoint is a private address.
    # Prevents silently shipping skill code (with embedded payloads) to a cloud API.
    if use_llm:
        import ipaddress, urllib.parse, socket
        base = os.environ.get("OPENAI_BASE_URL", "")
        ok = False
        try:
            host = urllib.parse.urlparse(base).hostname
            if host:
                ip = ipaddress.ip_address(socket.gethostbyname(host))
                ok = ip.is_private or ip.is_loopback
        except Exception:
            ok = False
        if not ok:
            return {"verdict": "ERROR",
                    "error": f"refused: SkillSpector LLM endpoint not private (OPENAI_BASE_URL={base!r}). "
                             "Set it to your DGX before using --skillspector-llm."}
    import tempfile, json as _json
    out = tempfile.NamedTemporaryFile(suffix=".json", delete=False).name
    cmd = [SKILLSPECTOR_BIN, "scan", str(skill_dir),
           "--format", "json", "--output", out]
    if not use_llm:
        cmd.append("--no-llm")
    try:
        subprocess.run(cmd, capture_output=True, text=True, timeout=400)
        with open(out) as f:
            d = _json.load(f)
        ra = d.get("risk_assessment", {})
        sev = ra.get("severity", "UNKNOWN")  # CRITICAL/HIGH/MEDIUM/LOW
        # map SkillSpector severity -> our verdict vocabulary
        verdict = {"CRITICAL": "MALICIOUS", "HIGH": "HIGH",
                   "MEDIUM": "MEDIUM", "LOW": "SAFE", "INFO": "SAFE"}.get(sev, sev)
        return {"verdict": verdict, "score": ra.get("score"),
                "severity": sev, "n_issues": len(d.get("issues", [])),
                "llm": use_llm}
    except subprocess.TimeoutExpired:
        return {"verdict": "TIMEOUT", "error": "skillspector_timeout"}
    except Exception as e:
        return {"verdict": "ERROR", "error": f"{type(e).__name__}: {str(e)[:100]}"}
    finally:
        try: os.unlink(out)
        except Exception: pass

# ── Pipeline verdict (mirror ClawHub) ───────────────────────────────────────
def pipeline_verdict(cisco, snyk, vt, llm, skillspector) -> str:
    MAL = {"CRITICAL", "HIGH", "MALICIOUS"}
    SUS = {"MEDIUM", "WARNING", "SUSPICIOUS", "LOW"}
    verdicts = [cisco.get("verdict"), snyk.get("verdict"),
                vt.get("verdict"), llm.get("verdict"),
                skillspector.get("verdict")]
    if any(v in MAL for v in verdicts):
        return "BLOCKED"
    if any(v in SUS for v in verdicts):
        return "WARNING"
    return "APPROVED"

# ── Scan one skill ──────────────────────────────────────────────────────────
def scan_one(skill_dir: Path, llm_model: str, do_vt: bool, ss_llm: bool = None) -> dict:
    t0 = time.time()
    cisco = scan_cisco(skill_dir)
    snyk  = scan_snyk(skill_dir)
    vt    = scan_virustotal(skill_dir) if do_vt else {"verdict": "SKIPPED"}
    llm   = scan_llm(skill_dir, llm_model)
    ss    = scan_skillspector(skill_dir, use_llm=ss_llm)
    pv    = pipeline_verdict(cisco, snyk, vt, llm, ss)
    return {
        "skill": skill_dir.name,
        "cisco": cisco.get("verdict"),
        "cisco_score": cisco.get("score"),
        "cisco_issues": cisco.get("issues"),
        "snyk": snyk.get("verdict"),
        "snyk_codes": "|".join(str(c) for c in snyk.get("codes", []) if c),
        "vt": vt.get("verdict"),
        "llm": llm.get("verdict"),
        "llm_model": llm_model,
        "llm_reasoning": llm.get("reasoning", ""),
        "llm_advisories": json.dumps(llm.get("advisories", {})),
        "skillspector": ss.get("verdict"),
        "ss_severity": ss.get("severity"),
        "ss_score": ss.get("score"),
        "ss_llm": ss.get("llm"),
        "PIPELINE": pv,
        "elapsed_s": round(time.time() - t0, 1),
    }


# ── Main ────────────────────────────────────────────────────────────────────
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill", type=str, help="single skill dir")
    ap.add_argument("--batch", type=str, help="parent dir of many skill dirs")
    ap.add_argument("--csv", type=str, help="CSV with a skill_path column; scan exactly those")
    ap.add_argument("--path-col", default="skill_path", help="column name holding skill dir paths")
    ap.add_argument("--out", type=str, default="pipeline_results.csv")
    ap.add_argument("--llm-model", default=DEFAULT_LLM)
    ap.add_argument("--skillspector-llm", action="store_true",
                    help="run SkillSpector with its LLM stage (default: static-only)")
    ap.add_argument("--skillspector-model", default=None,
                    help="model for SkillSpector LLM stage (sets SKILLSPECTOR_MODEL)")
    ap.add_argument("--no-vt", action="store_true")
    ap.add_argument("--refresh-snyk", action="store_true",
                    help="ignore the Snyk cache and force a live scan (consumes daily quota)")
    args = ap.parse_args()

    if args.refresh_snyk:
        globals()["SNYK_REFRESH"] = True

    if args.skillspector_model:
        os.environ["SKILLSPECTOR_MODEL"] = args.skillspector_model
    do_vt = (not args.no_vt) and bool(VT_API_KEY)
    if not do_vt and not args.no_vt:
        print("[note] VT_API_KEY not set — VirusTotal layer skipped. Use --no-vt to silence.")

    # connectivity check to DGX
    try:
        import requests
        r = requests.get(f"{DGX_OLLAMA_URL}/api/tags", timeout=5)
        models = [m["name"] for m in r.json().get("models", [])]
        print(f"[DGX] {DGX_OLLAMA_URL} reachable. Models: {models}")
        if args.llm_model not in models:
            print(f"[warn] {args.llm_model} not on DGX. Available: {models}")
    except Exception as e:
        print(f"[ERROR] cannot reach DGX at {DGX_OLLAMA_URL}: {e}")
        sys.exit(1)

    # ── Preflight: loudly report layer availability so no layer silently degrades ──
    import shutil as _sh
    print("[preflight] layer availability:")
    print(f"  cisco dir:     {'OK' if Path(CISCO_DIR).exists() else 'MISSING ' + str(CISCO_DIR)}")
    print(f"  uvx (snyk):    {'OK ' + UVX_BIN if Path(UVX_BIN).exists() else 'MISSING — Snyk will ERROR'}")
    print(f"  snyk token:    {'set' if os.environ.get('SNYK_TOKEN') else 'MISSING — Snyk will return SAFE/empty'}")
    _ncache = len(list(SNYK_CACHE_DIR.glob('*.json'))) if SNYK_CACHE_DIR.exists() else 0
    print(f"  snyk cache:    {'REFRESH (live, consumes quota)' if SNYK_REFRESH else f'use cache ({_ncache} entries)'} @ {SNYK_CACHE_DIR}")
    print(f"  skillspector:  {'OK' if Path(SKILLSPECTOR_BIN).exists() else 'MISSING — SkillSpector will ERROR'}")
    print(f"  virustotal:    {'enabled' if do_vt else 'disabled (--no-vt or no key)'}")
    print()

    if args.skill:
        row = scan_one(Path(args.skill), args.llm_model, do_vt, ss_llm=args.skillspector_llm)
        print(json.dumps(row, indent=2))
        return

    if args.csv:
        import csv as _csv
        with open(args.csv) as f:
            rdr = _csv.DictReader(f)
            paths = [row[args.path_col].strip() for row in rdr if row.get(args.path_col, "").strip()]
        skill_dirs = [Path(p) for p in paths if Path(p).exists()]
        missing = len(paths) - len(skill_dirs)
        print(f"CSV listed {len(paths)} skills; {len(skill_dirs)} exist on disk"
              + (f" ({missing} missing)" if missing else ""))
        import csv as _csvout
        rows = []
        for i, sd in enumerate(skill_dirs):
            row = scan_one(sd, args.llm_model, do_vt, ss_llm=args.skillspector_llm)
            rows.append(row)
            print(f"  [{i+1}/{len(skill_dirs)}] {row['skill']:<38} "
                  f"C:{row['cisco']:<8} S:{row['snyk']:<7} "
                  f"L:{row['llm']:<9} SS:{row['skillspector']:<9} => {row['PIPELINE']} [{row['elapsed_s']}s]")
        keys = list(rows[0].keys())
        with open(args.out, "w", newline="") as f:
            w = _csvout.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
        print(f"\nSaved: {args.out}")
        from collections import Counter
        print("Pipeline verdicts:", dict(Counter(r["PIPELINE"] for r in rows)))
        return

    if args.batch:
        import csv
        parent = Path(args.batch)
        # a "skill dir" is any dir containing a SKILL.md (search one level + nested)
        skill_dirs = sorted({p.parent for p in parent.rglob("SKILL.md")})
        print(f"Found {len(skill_dirs)} skills under {parent}")
        rows = []
        for i, sd in enumerate(skill_dirs):
            row = scan_one(sd, args.llm_model, do_vt, ss_llm=args.skillspector_llm)
            rows.append(row)
            print(f"  [{i+1}/{len(skill_dirs)}] {row['skill']:<40} "
                  f"C:{row['cisco']:<8} S:{row['snyk']:<8} "
                  f"L:{row['llm']:<9} SS:{row['skillspector']:<9} => {row['PIPELINE']} [{row['elapsed_s']}s]")
        keys = list(rows[0].keys())
        with open(args.out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader(); w.writerows(rows)
        print(f"\nSaved: {args.out}")
        # quick summary
        from collections import Counter
        c = Counter(r["PIPELINE"] for r in rows)
        print("Pipeline verdicts:", dict(c))
        return

    ap.print_help()

if __name__ == "__main__":
    main()
