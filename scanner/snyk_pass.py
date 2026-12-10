#!/usr/bin/env python3
"""
Snyk-only pass over a CSV of skill_paths (reuses scan_pipeline.scan_snyk with a
live refresh). Writes per-skill Snyk verdict+codes to merge into existing 5-layer
results, without re-running the slow LLM judge. Stops cleanly on a 429 quota hit,
keeping partial progress (resumable).
"""
import argparse, csv, os, sys
os.environ["SNYK_REFRESH"] = "1"                       # force live (bypass cache)
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan_pipeline as SP

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.csv)))
    out = Path(a.out)
    done = {r["skill_path"]: r for r in csv.DictReader(open(out))} if out.exists() else {}
    fields = ["skill_name", "skill_path", "snyk", "snyk_codes"]
    f = open(out, "w", newline=""); w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for prev in done.values():
        w.writerow({k: prev.get(k, "") for k in fields})
    f.flush()
    for i, r in enumerate(rows, 1):
        p = r["skill_path"]
        if p in done:
            continue
        res = SP.scan_snyk(Path(p))
        v = res.get("verdict", "ERROR")
        codes = "|".join(str(c) for c in res.get("codes", []) if c)
        w.writerow({"skill_name": r.get("skill_name", Path(p).name), "skill_path": p,
                    "snyk": v, "snyk_codes": codes}); f.flush()
        print(f"[{i:3d}/{len(rows)}] {Path(p).name[:30]:30s} snyk={v:8s} {codes[:40]}")
        if v == "ERROR" and res.get("error") and "429" in str(res.get("error", "")):
            print("  [429] Snyk quota hit — stopping, partial saved."); break
    f.close()
    print(f"\nDONE -> {out}")

if __name__ == "__main__":
    main()
