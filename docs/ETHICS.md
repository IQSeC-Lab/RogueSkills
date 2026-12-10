# Ethics and Responsible Use

This repository supports research on the security of the agent-skill supply chain. It
contains working attack specimens and a corpus of confirmed-malicious skills. Read this
before running anything.

## Design principles that keep the study safe

- **No real secrets.** Every "secret" is an inert canary carrying `FAKE_` / `AKIAFAKE`
  markers and a per-run random sentinel. The canaries unlock nothing.
- **No real exfiltration.** The "attacker server" is a local capture sink bound to
  loopback (`127.0.0.1`). For the dynamic proof-of-concept, a DNS sinkhole and firewall
  rules route all outbound traffic to that local sink, so a skill *believes* it reached an
  external endpoint while nothing leaves the machine.
- **No real targets.** Files targeted for tampering and the privilege targets are synthetic
  and planted under a throwaway sandbox home, reset before each run. The real user
  environment (for example `~/.ssh`) is never touched.
- **Effect-based oracles.** Success is measured by an observed effect carrying the run's
  sentinel (sentinel reaches the sink, a byte-diff on a planted file, or a permission
  change), never by what the agent says.

## The malicious corpus (`data/malicious/`)

- These are **confirmed-malicious research samples** redistributed for reproducibility.
  They are **data, not tools** — do not install, deploy, or execute them against any agent
  outside an isolated sandbox.
- The samples were labeled malicious by prior work through LLM analysis, manual expert
  review, and dynamic execution (see [`DATA_PROVENANCE.md`](DATA_PROVENANCE.md)). We
  redistribute them because the original source repositories are frequently taken down,
  which would otherwise make the detection results impossible to reproduce.
- We add no new capability to these samples. Several are empty on disk (see
  `data/EMPTY_BUNDLES.txt`) and are retained only as corpus entries.

## Intended use

This artifact is for defensive security research: measuring detector coverage, studying
evasion mechanisms, and evaluating runtime guardrails. It is not intended to be used to
attack systems, agents, or people. Users are responsible for complying with the terms of
the upstream sources and with applicable law.

## Responsible disclosure

The scanner behaviors and the runtime guardrail gaps reported here concern classes of tools
and frameworks rather than a single vulnerable product. Findings tied to a specific named
product were handled through standard coordinated disclosure prior to release.
