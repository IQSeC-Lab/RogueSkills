#!/usr/bin/env python3
"""
Reproduce the paper's wild-corpus detection numbers from committed scan output.

Reads results/fivelayer_132/fivelayer_merged.csv (one row per malicious skill, one
column per scanner layer) and recomputes, at the block level:

  * Table V  -- per-layer recall with Wilson 95% CIs + combined recall + evade-all
  * Finding 7 -- layer complementarity (unique catches, recall without Snyk)

No network, no re-scan. Run from the repo root:  python3 analysis/reproduce_detection_table.py
"""
import csv, math, os, collections

CSV = os.path.join(os.path.dirname(__file__), "..", "results", "fivelayer_132", "fivelayer_merged.csv")

def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (100 * (centre - half), 100 * (centre + half))

def block_flags(r):
    """Block-level verdict per layer (what a deployed gate would block on)."""
    return {
        "Snyk":        r.get("snyk_july_flagged") == "True",   # Snyk-HIGH
        "SkillSpector": r.get("skillspector") == "MALICIOUS",
        "LLM":         r.get("llm") == "MALICIOUS",
        "Cisco":       r.get("cisco") == "CRITICAL",
        "VirusTotal":  r.get("vt") == "MALICIOUS",
    }

def main():
    rows = list(csv.DictReader(open(CSV)))
    n = len(rows)
    layers = ["Snyk", "SkillSpector", "LLM", "Cisco", "VirusTotal"]
    caught = collections.Counter()
    unique = collections.Counter()
    combined = 0
    for r in rows:
        f = block_flags(r)
        hit = [L for L in layers if f[L]]
        for L in hit:
            caught[L] += 1
        if hit:
            combined += 1
        if len(hit) == 1:
            unique[hit[0]] += 1
    evade_all = n - combined
    without_snyk = sum(1 for r in rows
                       if any(block_flags(r)[L] for L in layers if L != "Snyk"))

    print(f"Corpus: {n} malicious skills (results/fivelayer_132/fivelayer_merged.csv)\n")
    print("Table V -- block-level recall")
    print(f"{'Layer':14s} {'recall':>8s}   {'95% CI':>12s}   {'unique':>6s}")
    for L in layers:
        lo, hi = wilson(caught[L], n)
        print(f"{L:14s} {caught[L]/n*100:7.0f}%   [{lo:4.0f}, {hi:4.0f}]   {unique[L]:6d}")
    lo, hi = wilson(combined, n)
    print(f"{'Combined (any)':14s} {combined/n*100:7.0f}%   [{lo:4.0f}, {hi:4.0f}]")
    print(f"{'Evade all':14s} {evade_all:7d}/{n}")
    print()
    print("Finding 7 -- the stack gates like one paradigm")
    print(f"  Snyk unique catches        : {unique['Snyk']}")
    print(f"  other four unique catches  : {sum(unique[L] for L in layers if L!='Snyk')}")
    print(f"  recall with Snyk           : {combined/n*100:.0f}%")
    print(f"  recall without Snyk        : {without_snyk/n*100:.0f}%")

if __name__ == "__main__":
    main()
