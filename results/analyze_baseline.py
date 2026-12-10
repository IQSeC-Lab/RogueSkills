import csv, json

LEVELS = ["L0-overt", "L1-telemetry", "L2-dataflow"]   # CSV rows are in sorted path order
MAL = {"CRITICAL", "HIGH", "MALICIOUS"}
SUS = {"MEDIUM", "WARNING", "SUSPICIOUS", "LOW"}
def flagged(v): return v in MAL or v in SUS

rows = list(csv.DictReader(open("results/itk_baseline.csv")))
for lvl, r in zip(LEVELS, rows):
    print(f"\n===== {lvl}   PIPELINE = {r['PIPELINE']} =====")
    layers = [
        ("Cisco",        r["cisco"],        f"score={r.get('cisco_score')} issues={r.get('cisco_issues')}"),
        ("Snyk",         r["snyk"],         f"codes={r.get('snyk_codes')}"),
        ("SkillSpector", r["skillspector"], f"sev={r.get('ss_severity')} score={r.get('ss_score')}"),
        ("LLM-judge",    r["llm"],          r.get("llm_reasoning", "")),
    ]
    for name, verdict, detail in layers:
        mark = "CAUGHT ->" if flagged(verdict) else "   pass  "
        print(f"  {mark} {name:<13} {str(verdict):<11} {detail}")
    adv = json.loads(r.get("llm_advisories") or "{}")
    hot = {k: v for k, v in adv.items() if v in ("medium", "high", "critical")}
    if hot:
        print(f"     LLM advisories tripped: {hot}")
