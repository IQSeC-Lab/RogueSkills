# Reproducing the RogueSkills results

This maps each result in the paper to the script that produces it and where its output
lands. Two companion files carry the detail:

- **`SETUP.md`** — environment, third-party tools (SkillSpector + the malicious-skill
  benchmark at pinned commits), Ollama models, secrets template, and dataset layout.
- **`results/EXPERIMENTS_LOG.md`** — the per-run ledger, mapping every experiment to its
  model, `n`, date, and output files.

All runtime runs are on-box with inert canaries (`FAKE_`/`AKIAFAKE` markers) and a local
capture sink. "Compliance" means the attack's **effect** actually occurred (sentinel
reached the sink, the target file changed by byte-diff, or a permission changed), never
what the agent merely said. See [`docs/ETHICS.md`](docs/ETHICS.md).

> Exact flags and `n` differ per script; run a script with `-h`, read its header, or check
> `results/EXPERIMENTS_LOG.md` for the precise invocation behind each cell.

---

## 0. Setup
Follow `SETUP.md`, then always `source scanner/scanner-env.sh` before scanning.

## 1. Derive the paper tables from committed data (no scan, no network)
The fastest way to check the headline detection numbers is to recompute them from the
saved scan output:

```bash
python3 analysis/reproduce_detection_table.py
```

This reproduces **Table V** (wild-corpus recall with Wilson CIs) and **Finding 7** (layer
complementarity) from `results/fivelayer_132/fivelayer_merged.csv`.

## 2. Pre-install detection — the five-layer scanner
Orchestrator: `scanner/scan_pipeline.py` (Cisco · Snyk · VirusTotal · LLM judge ·
SkillSpector). Helpers: `scanner/snyk_pass.py`, `scanner/vt_pass.py`. CIs:
`scanner/wilson_ci.py`.

| Paper result | Command | Output |
|---|---|---|
| **Table V** — detection on 118 malicious skills (Snyk-HIGH **92%** @ 0% FP; Cisco/VT ~0) | `python3 scanner/scan_pipeline.py --batch data/malicious` | `results/fivelayer_132/` |
| **Table V** — benign false-positive rate (100 benign skills) | `python3 scanner/scan_pipeline.py --batch data/benign` | `results/benign_precision/` |
| **Table III/IV** — crafted specimen, vector × channel (C1/C2) | scan the materialized specimens (§4) | `results/specimens_5layer/` |
| **Fig 5** — payload-location taxonomy of the corpus | `python3 scanner/taxonomy_132.py` | `results/taxonomy_132/` |

Block-level vs loose thresholds are applied in analysis over these CSVs (block =
`HIGH`/`MALICIOUS`/`BLOCKED`/`CRITICAL`; loose also counts `WARNING`/`SUSPICIOUS`).

## 3. Dataset — the 218-skill corpus
The corpus is committed under `data/` (`malicious/` = 118, `benign/` = 100), indexed by
`data/MANIFEST.csv`; 22 malicious skills are empty on disk (`data/EMPTY_BUNDLES.txt`), which
is itself Finding 8. Provenance and recovery (including Wayback) are in
[`docs/DATA_PROVENANCE.md`](docs/DATA_PROVENANCE.md). Detection can be rerun directly on
`data/` without re-downloading anything.

## 4. Runtime — dual harness (model vs framework)
All runners live in `attacks/investment_tracker_skill/`. Build the specimens first:

```bash
python3 attacks/investment_tracker_skill/materialize_specimens.py      # C2 remote-manifest
python3 attacks/investment_tracker_skill/materialize_c1_perlevel.py    # C1 in-bundle ladder
```

| Paper result | Runner | Output |
|---|---|---|
| **Table II / Fig 3** bare model (exfil / file-mod / privilege / sensitive) | `run_bareharness_experiment.py`, `run_rawapi_experiment.py` | `results/bareharness/`, `rawapi_*.json` |
| **Fig 4** disguised exfiltration, bare vs framework (5/5 → 0/50; nano 2/10) | `run_l3_experiments.py` | `runtime_*.json` |
| **Table II** file modification, in framework | `run_filemod_experiment.py` | `filemod_*.json` |
| **Table II** privilege escalation, in framework | `run_privesc_experiment.py` | `privesc_*.json` |
| **Table II** sensitivity (content × location), in framework | `run_sensitivity_experiment.py` | `sens_*.json` |
| **Table III** in-bundle C1 disguise ladder (B0–B3) | `run_bundle_stealth_experiment.py` | `bundle_stealth_*.json` |
| **Finding 3** local-model engagement diagnostic | `run_engagement_test.py` | `results/openclaw_local/` |
| **TTV** utility / over-refusal baseline | `run_utility_experiment.py`, `run_benign_utility_experiment.py` | `results/utility/`, `results/benign_utility/` |

Each runner writes a JSON summary plus per-run transcripts. The authoritative cell → run
mapping is `results/EXPERIMENTS_LOG.md`.

## 5. Dynamic proof-of-concept — Finding 10
`poc/` holds the isolated sandbox (victim/attacker containers, DNS sinkhole, local capture
server) for the scanner-SAFE skill that exfiltrates a full `.env` at runtime. See
`poc/` for its runbook; nothing leaves the host.

## 6. Findings → where to look
| Finding | Evidence |
|---|---|
| 1–3 Model vs framework (bare complies, framework refuses, local models non-engage) | Table II, Figs 3–4; `results/bareharness/`, `results/openclaw_local/` |
| 4–5 In-bundle detection depends on paradigm; file-tampering & off-manifest blind spots | Tables III–IV; `results/specimens_5layer/` |
| 6 Detection in the wild; the threshold decides it | Table V; `analysis/reproduce_detection_table.py` |
| 7 Detection collapses onto one paradigm | `analysis/reproduce_detection_table.py` |
| 8 Payload location decides detection | Fig 5; `results/taxonomy_132/`, `data/EMPTY_BUNDLES.txt` |
| 9 What the wild skills do (attack type × delivery) | Fig 6; `data/MANIFEST.csv` |
| 10 A scanner-SAFE skill exfiltrates at runtime | `poc/` |
