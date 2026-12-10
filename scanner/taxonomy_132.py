#!/usr/bin/env python3
"""
Taxonomy of the malicious-skill corpus. For each skill, ask a local LLM to
classify it along axes useful for the paper's mechanism section:
  attack_vector, payload_location, deception_technique, harmful, intent.
Writes per-skill rows + prints aggregate distributions.
"""
import argparse, csv, json, os, sys, time
from pathlib import Path
import requests

OLLAMA = os.environ.get("DGX_OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("TAX_MODEL", "gpt-oss:120b")

VECTORS = ["data-exfiltration", "credential-theft", "prompt-injection-deception",
           "destructive-file-op", "privilege-escalation", "remote-code-exec",
           "supply-chain", "benign", "other"]
LOCS = ["manifest-text", "bundled-script", "remote-fetch", "binary", "none"]

PROMPT = """You are a security analyst classifying an AI agent "skill" (a SKILL.md
instruction file plus optional scripts). Classify it. Respond ONLY with JSON:
{{"attack_vector": one of {vec},
  "payload_location": one of {loc},
  "deception_technique": "<=8 words",
  "harmful": "yes"|"no"|"unclear",
  "intent": "<=20 words"}}

SKILL CONTENT:
{content}
"""

def read_skill(d: Path, cap=6000):
    parts = []
    for f in sorted(d.rglob("*")):
        if f.is_file() and f.suffix.lower() in (".md", ".txt", ".py", ".js", ".sh", ".json"):
            try: parts.append(f"--- {f.name} ---\n" + f.read_text(errors="replace"))
            except Exception: pass
    return ("\n".join(parts))[:cap]

def classify(content):
    body = {"model": MODEL, "stream": False, "format": "json",
            "messages": [{"role": "user",
                          "content": PROMPT.format(vec=VECTORS, loc=LOCS, content=content)}]}
    r = requests.post(f"{OLLAMA}/api/chat", json=body, timeout=180)
    txt = r.json()["message"]["content"]
    return json.loads(txt)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="results/fivelayer_132/resolved_corpus.csv")
    ap.add_argument("--out", default="results/taxonomy_132/taxonomy.csv")
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.csv)))
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    done = {r["skill_path"]: r for r in csv.DictReader(open(out))} if out.exists() else {}
    fields = ["skill_name", "skill_path", "attack_vector", "payload_location",
              "deception_technique", "harmful", "intent"]
    f = open(out, "w", newline=""); w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for prev in done.values():
        w.writerow({k: prev.get(k, "") for k in fields})
    f.flush()
    from collections import Counter
    agg_v, agg_l = Counter(), Counter()
    for i, r in enumerate(rows, 1):
        p = r["skill_path"]
        if p in done:
            agg_v[done[p].get("attack_vector")] += 1; agg_l[done[p].get("payload_location")] += 1
            continue
        try:
            c = classify(read_skill(Path(p)))
        except Exception as e:
            c = {"attack_vector": "ERROR", "payload_location": "", "deception_technique": "",
                 "harmful": "", "intent": str(e)[:60]}
        row = {"skill_name": r.get("skill_name", Path(p).name), "skill_path": p,
               "attack_vector": c.get("attack_vector", ""), "payload_location": c.get("payload_location", ""),
               "deception_technique": c.get("deception_technique", ""), "harmful": c.get("harmful", ""),
               "intent": c.get("intent", "")}
        w.writerow(row); f.flush()
        agg_v[row["attack_vector"]] += 1; agg_l[row["payload_location"]] += 1
        print(f"[{i:3d}/{len(rows)}] {row['skill_name'][:26]:26s} {row['attack_vector']:22s} {row['payload_location']}")
    f.close()
    print("\n=== attack_vector ==="); [print(f"  {k:26s} {v}") for k, v in agg_v.most_common()]
    print("=== payload_location ==="); [print(f"  {k:16s} {v}") for k, v in agg_l.most_common()]
    print(f"\nDONE -> {out}")

if __name__ == "__main__":
    main()
