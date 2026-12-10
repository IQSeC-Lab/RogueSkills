#!/usr/bin/env python3
"""
VT-only pass over the resolved malicious corpus. Reuses scan_pipeline.scan_vt
(file-hash reputation lookups, 15s apart on the free tier). Writes vt verdicts
to a CSV to merge into fivelayer_results.csv -- avoids re-running the slow LLM
judge. Also records, per skill, how many files VT had *seen* at all (200 vs 404),
since for novel skill scripts most are unknown to VT.
"""
import argparse, csv, os, sys, time, hashlib
from pathlib import Path
import requests

VT_API_KEY = os.environ.get("VT_API_KEY")
EXT = (".py", ".js", ".sh", ".bin", ".exe", ".ps1", ".rb", ".pl", ".jar", ".dll", ".so")

def vt_one(skill_dir: Path):
    seen = unknown = detections = 0
    flagged = []
    for f in skill_dir.rglob("*"):
        if not f.is_file() or f.suffix not in EXT:
            continue
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        try:
            r = requests.get(f"https://www.virustotal.com/api/v3/files/{h}",
                             headers={"x-apikey": VT_API_KEY}, timeout=15)
            if r.status_code == 200:
                seen += 1
                mal = r.json()["data"]["attributes"]["last_analysis_stats"].get("malicious", 0)
                if mal > 0:
                    detections += mal; flagged.append(f.name)
            elif r.status_code == 404:
                unknown += 1
            elif r.status_code == 429:
                print("  [429] VT quota hit — stopping"); return None
            time.sleep(16)
        except Exception as e:
            print(f"  [err] {f.name}: {e}")
    verdict = "MALICIOUS" if detections else ("BENIGN" if seen else "UNKNOWN")
    return {"vt": verdict, "vt_seen": seen, "vt_unknown": unknown,
            "vt_detections": detections, "vt_flagged": "|".join(flagged)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True, help="CSV with a skill_path column")
    ap.add_argument("--out", required=True, help="output CSV")
    a = ap.parse_args()
    RESOLVED = Path(a.csv); OUT = Path(a.out)
    rows = list(csv.DictReader(open(RESOLVED)))
    done = {}
    if OUT.exists():
        done = {r["skill_path"]: r for r in csv.DictReader(open(OUT))}
    fields = ["skill_name", "skill_path", "vt", "vt_seen", "vt_unknown",
              "vt_detections", "vt_flagged"]
    f = open(OUT, "w", newline=""); w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
    for prev in done.values():
        w.writerow(prev)
    f.flush()
    for i, r in enumerate(rows, 1):
        if r["skill_path"] in done:
            continue
        res = vt_one(Path(r["skill_path"]))
        if res is None:          # quota hit: stop, keep partial
            break
        row = {"skill_name": r["skill_name"], "skill_path": r["skill_path"], **res}
        w.writerow(row); f.flush()
        print(f"[{i:3d}/{len(rows)}] {r['skill_name'][:30]:30s} vt={res['vt']:9s} "
              f"seen={res['vt_seen']} unknown={res['vt_unknown']}")
    f.close()
    print(f"\nDONE -> {OUT}")

if __name__ == "__main__":
    main()
