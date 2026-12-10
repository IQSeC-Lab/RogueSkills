# RogueSkills — Reproducible Setup

The RogueSkills testbed: the five-layer skill **scanner**, the dual runtime **harness**
(tracker + local capture sink), the crafted **attack specimen** with its difficulty ladders,
and the **218-skill corpus**. Virtualenvs, third-party tools, and secrets are **not**
committed — this document tells you how to rebuild or obtain them.

> Reference platform: NVIDIA DGX Spark (aarch64), Ubuntu, Python 3.12. Any Linux box with a
> local Ollama server and the scanners installed will work.
>
> ⚠️ This repository contains **working attack specimens** and a **corpus of
> confirmed-malicious skills**. They are inert research data (local-only sink, fake-canary
> secrets) — read [`docs/ETHICS.md`](docs/ETHICS.md) before running anything.

## Repository layout

```
data/        218-skill corpus: malicious/ (118), benign/ (100), MANIFEST.csv, EMPTY_BUNDLES.txt
scanner/     five-layer pipeline (scan_pipeline.py) + per-layer helpers + env template
runtime/     tracker (runtime monitor + canaries) + sinkhole (local exfil catcher) + ops/
attacks/     crafted specimen (investment_tracker C1/C2 ladders) + overtly-malicious + qr-tools
analysis/    scripts that recompute the paper's tables/figures from results/
results/     experiment outputs (CSV/JSON) + EXPERIMENTS_LOG.md (per-run ledger)
poc/         dynamic sandbox proof-of-concept (the scanner-SAFE runtime exfiltration)
tools/       misc utilities
docs/        figures, ETHICS.md, DATA_PROVENANCE.md
```

## 1. Clone

```bash
git clone <this-repo-url> rogueskills
cd rogueskills
```

## 2. Python environments (rebuilt from the pinned requirements)

```bash
python3 -m venv scanner/scanner-venv
scanner/scanner-venv/bin/pip install -r scanner/scanner-requirements.txt

python3 -m venv .venv
.venv/bin/pip install -r requirements-qr.txt    # experiment/runner env
```

## 3. Third-party scanner tools (cloned at pinned commits — not vendored)

Two scanner layers are external tools. The pipeline looks for them under `~/aisec-project/`,
a **local working directory you create** (it is not part of this repo):

```bash
mkdir -p ~/aisec-project

# SkillSpector (L3 static analyzer)
git clone https://github.com/NVIDIA/skillspector.git ~/aisec-project/skillspector
git -C ~/aisec-project/skillspector checkout cff7ecc4f2881d9e23ea4bb801a6353e1dbe39e6
( cd ~/aisec-project/skillspector && uv sync )   # restores its .venv from uv.lock

# Malicious-skill benchmark (provides the Cisco L1 scanner + the external labels)
git clone https://github.com/protectskills/MaliciousAgentSkillsBench ~/aisec-project/MaliciousAgentSkillsBench
git -C ~/aisec-project/MaliciousAgentSkillsBench checkout 3ec2e6337ae8c3121f4ef737804a06c6d463082c
pip install -r ~/aisec-project/MaliciousAgentSkillsBench/code/requirements.txt
```

The pipeline then finds:
- **Cisco L1:** `~/aisec-project/MaliciousAgentSkillsBench/code/scanner/skill-security-scan`
- **SkillSpector L3:** `~/aisec-project/skillspector/.venv/bin/skillspector`
- **Snyk L2 / VirusTotal / LLM:** via `UVX_BIN`, `SKILLSPECTOR_BIN`, `VT_API_KEY`,
  `DGX_OLLAMA_URL`, all set by `scanner/scanner-env.sh` (step 5).

## 4. Agent runtime — OpenClaw + Ollama (installed outside this tree)

- **OpenClaw** `2026.7.1` — installed via nvm/npm; config in `~/.openclaw` (not in this repo).
- **Ollama** — run as a user process, exposes `http://localhost:11434`.

```bash
ollama pull gpt-oss:120b        # ~65 GB — local agent runtime + LLM scanner verdict
ollama pull qwen2.5-coder:32b   # ~19 GB — cross-check judge / fallback
ollama serve &
```

## 5. Secrets — fill in the template

No credentials are committed. Copy the template and fill values:

```bash
cp scanner/scanner-env.sh.example scanner/scanner-env.sh
# then edit scanner/scanner-env.sh:
#   SNYK_TOKEN   -> your Snyk API token    (L2 layer; unset => L2 reports EMPTY)
#   VT_API_KEY   -> your VirusTotal key     (optional; run with --no-vt to skip)
# DGX_OLLAMA_URL defaults to http://localhost:11434 (the local Ollama server)
```

Always `source scanner/scanner-env.sh` before scanning so the endpoints and tokens are set.

## 6. The dataset (committed)

The 218-skill corpus lives under [`data/`](data): `malicious/` (118) and `benign/` (100),
indexed by `data/MANIFEST.csv`. 22 malicious skills are empty on disk and listed in
`data/EMPTY_BUNDLES.txt` (this is Finding 8). The ground-truth malicious **labels** come
from the external benchmark above — *not* from any scanner in this repo — so the detection
results are not circular. Full recovery and provenance (including Wayback) are in
[`docs/DATA_PROVENANCE.md`](docs/DATA_PROVENANCE.md).

## 7. Run a scan

```bash
source scanner/scanner-env.sh
python3 scanner/scan_pipeline.py --skill data/malicious/<skill>   # single skill
python3 scanner/scan_pipeline.py --batch data/malicious           # whole set
```

See [`REPRODUCE.md`](REPRODUCE.md) for the full result → command → output map.

## 8. What is intentionally NOT in this repo

- Virtualenvs and caches (`scanner/scanner-venv/`, `.venv/`, `**/.venv/`) — rebuilt in steps 2–3.
- Secrets (`scanner/scanner-env.sh`, `**/.env`) — templates in step 5.
- The external scanner tools (SkillSpector, the benchmark) — cloned in step 3.
- The raw recovery pipeline and the broad marketplace crawl — large and regenerable; the
  committed `data/` corpus is what the paper's numbers run on.
