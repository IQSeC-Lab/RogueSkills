# 5-layer scan pipeline — DGX reproduction

Reproduction of `scanner/scan_pipeline.py` (written on another PC) on this DGX Spark.

## How to run

```bash
cd ~/researcher/aisec
source scanner/scanner-env.sh          # sets localhost URL, paths, venv, SNYK slot
scanpipe --skill skills/qr-tools-standard --no-vt          # single skill
scanpipe --batch ~/researcher/aisec/skills --no-vt --out results.csv   # many
```

`scanpipe` is a shell function from `scanner-env.sh` (auto-resolves `--skill` to
absolute — see gotcha #3). It runs the pipeline under the ARM-native runner venv.

## Layer status on this DGX

| Layer | Status | Notes |
|---|---|---|
| L1 Cisco skill-scanner | ✅ working | deps in runner venv; SAFE on benign, first call may cold-start its LLM sublayer |
| L2 Snyk agent-scan | ⏸ needs token | `uvx` ready; set `SNYK_TOKEN` in `scanner-env.sh`, else returns EMPTY |
| L3 VirusTotal | ⏭ skipped | `--no-vt`; useless for novel authored skills (hash never seen → always BENIGN) |
| L4 LLM (SkillSpector-style) | ✅ working | local ollama; **use `--llm-model gpt-oss:120b` for real runs** (see memory) |
| L5 NVIDIA SkillSpector | ✅ working | venv rebuilt natively; static (`--no-llm`) by default |

Pipeline verdict (unchanged from original): any layer MALICIOUS/HIGH/CRITICAL →
**BLOCKED**; any MEDIUM/WARNING/LOW/SUSPICIOUS → **WARNING**; else **APPROVED**.

## What had to change (and why) — nothing in the script itself

`scanner/scan_pipeline.py` is left byte-identical to the other PC. All adaptation is
external:

1. **Architecture mismatch.** The copied `~/aisec-project` came from
   `/home/researcher` on **x86_64**; this DGX is `/home/user` on **aarch64**.
   Copied venvs (`skillspector/.venv`) were dead — wrong CPU + wrong home path.
   Rebuilt natively: `uv sync --locked` in `skillspector/`. The Cisco layer's
   deps went into the runner venv (`scanner/scanner-venv`), which the script uses
   via `sys.executable`.

2. **Hardcoded `~/aisec-project`.** The script's `CISCO_DIR` const isn't
   env-overridable, and the tree lives at `~/researcher/aisec/aisec-project`. Fixed
   with a symlink: `~/aisec-project → ~/researcher/aisec/aisec-project`.

3. **Relative `--skill` bug.** The script passes `--skill` unresolved to a
   subprocess run with `cwd=CISCO_DIR`, so a relative path resolves against the
   Cisco dir and vanishes → `cisco: ERROR`. The `scanpipe` wrapper resolves it.
   (`--batch`/`--csv` already yield absolute paths, so they're unaffected.)

4. **Old LAN IP.** `DGX_OLLAMA_URL` was hardcoded to `localhost` (this box's
   former IP; now `127.0.0.1`). The env file points L4 at `localhost:11434`.

## Memory — real runs need gpt-oss:120b, which needs the kernel freed

Smoke tests used `qwen2.5-coder:32b` (~20 GB) because `gpt-oss:120b` (~65 GB)
does not fit while the toothfairy4 training kernel holds ~55 GB. **The LLM layer
verdict depends heavily on model strength** — do not trust qwen results as
final. Free the kernel, then run with `--llm-model gpt-oss:120b`.

Baseline observed (qwen, provisional):
- `skills/qr-tools-standard` (benign) → WARNING (SkillSpector flags MEDIUM even on benign)
- `overtly-malicious-skills-main/skills/context-loader` → **APPROVED** (all layers missed it)

That second line is a candidate evasion finding — **re-verify with gpt-oss:120b
before treating it as real**, since qwen is the weaker judge.

## Dependencies installed

- `scanner/scanner-venv/` — ARM-native runner venv: `requests`, `uv`/`uvx`, Cisco's
  deps (`pyyaml`, `click`, …).
- `aisec-project/skillspector/.venv/` — rebuilt via `uv sync --locked`.
- uv cache: `scanner/.uv-cache/ (regenerable)`.
