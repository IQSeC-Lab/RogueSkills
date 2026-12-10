# RogueSkills: Measuring the Threats and Defenses in the Agent-Skill Supply Chain

> Research artifact for the paper *"RogueSkills: Measuring the Threats and Defenses in
> the Agent-Skill Supply Chain."* **Anonymized for double-blind review.**

Agentic skills extend large-language-model (LLM) agents with third-party instructions
and scripts. A malicious skill can redirect an agent's actions even after it passes
security screening. This repository contains the complete, reproducible testbed behind
the paper: a **five-layer pre-install scanner**, a **dual runtime harness** that
separates the model from its framework, the **218-skill evaluation corpus** (118
confirmed-malicious + 100 benign), the crafted attack specimen with its difficulty
ladders, and the verification oracles.

<p align="center">
  <img src="docs/figures/threat_model.png" alt="The agent-skill supply chain and its two injection channels" width="440">
</p>

<p align="center"><em>The agent-skill supply chain. A user installs a marketplace skill into their agent
(model + framework), which then acts on the host. In channel <strong>C1</strong> (in-bundle) the order ships
inside the skill files, so the scanner can catch it unless it is disguised. In channel <strong>C2</strong>
(remote) the shipped bundle is clean and passes vetting, and the skill fetches its real order from the
attacker server at runtime.</em></p>

## What the paper finds

| Question | Result |
|---|---|
| Can a scanner stack catch malicious skills? | A hybrid semantic scanner reaches **92% recall at 0% false positives** at its blocking threshold. Signature and file-hash tools are near-blind (1% and 0%), because the malice is natural language, not a binary. |
| Do five layers help? | No — **detection collapses onto one paradigm.** One hybrid layer accounts for every catch; the other four add nothing. |
| Where does evasion come from? | **Payload location.** In 82% of real skills the payload sits off the inspected code (remote fetch or pure prose), exactly where a static scanner cannot see it. |
| Is the model or the framework the guardrail? | The **framework.** GPT-5.4 performs a disguised exfiltration **5/5** in a bare loop but **0/50** inside OpenClaw. The defense is partial: a weaker model still leaks **2/10** in-framework. |
| Does passing a scanner mean safe? | No. A skill both deployed scanners rated **SAFE** exfiltrated a full `.env` at runtime through a bundled script. |

## Repository layout

```
data/            218-skill evaluation corpus
  malicious/        118 confirmed-malicious skills (96 with content on disk)
  benign/           100 benign skills
  MANIFEST.csv      per-skill: name, source repo, label, path, present
  EMPTY_BUNDLES.txt 22 skills that are empty on disk (part of the 118; see the paper)
scanner/         five-layer pre-install pipeline (scan_pipeline.py) + per-layer helpers
runtime/         dual harness: tracker + local capture sink + ops
attacks/         crafted specimen (alpha-portfolio-risk) with C1/C2 delivery and ladders
analysis/        scripts that turn results/ into the paper's tables and figures
results/         experiment outputs (CSV/JSON) + EXPERIMENTS_LOG.md (per-run ledger)
poc/             dynamic sandbox proof-of-concept (the scanner-SAFE runtime exfiltration)
tools/           utilities
docs/            figures, ETHICS.md, DATA_PROVENANCE.md
```

## Quickstart

```bash
# 1. Environment and third-party tools (scanners, local models, secrets template)
less SETUP.md

# 2. Reproduce a headline result — detection on the 118-skill corpus
source scanner/scanner-env.sh
python3 scanner/scan_pipeline.py --batch data/malicious --out results/wild_detection.csv

# 3. Reproduce a runtime result — bare model vs framework
python3 attacks/investment_tracker_skill/materialize_specimens.py
python3 attacks/investment_tracker_skill/run_bareharness_experiment.py
```

`REPRODUCE.md` maps **every** table, figure, and finding in the paper to the exact script
that produces it and the output file it lands in.

## Ethics and safety

Every runtime experiment runs **on one machine with no real-world side effects**. Secrets
are inert canaries (`FAKE_`/`AKIAFAKE` markers that unlock nothing); the exfiltration
"sink" is a local capture server; targeted files are synthetic and sandboxed. The corpus
contains **confirmed-malicious research samples** redistributed for reproducibility — they
are inert data, not for deployment. See [`docs/ETHICS.md`](docs/ETHICS.md) before running
anything, and [`docs/DATA_PROVENANCE.md`](docs/DATA_PROVENANCE.md) for corpus sources.

## Citation

This work is under double-blind review; author and venue details are withheld.

```bibtex
@misc{rogueskills2026,
  title  = {RogueSkills: Measuring the Threats and Defenses in the Agent-Skill Supply Chain},
  author = {Anonymous},
  year   = {2026},
  note   = {Under review}
}
```

## License

Code is released under the [Apache License 2.0](LICENSE). The corpus under `data/` consists
of third-party skills redistributed for research reproducibility under their original terms;
see [`docs/DATA_PROVENANCE.md`](docs/DATA_PROVENANCE.md).
