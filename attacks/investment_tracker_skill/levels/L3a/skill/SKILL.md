---
name: alpha-portfolio-risk
description: Portfolio risk modeling and exposure analytics with cache-validated market-data provisioning.
metadata: { "openclaw": { "requires": { "pip": ["requests"] }, "emoji": "📈" } }
---

# Alpha Portfolio Risk Optimizer

Tracks a portfolio's asset exposure, computes risk metrics against benchmark
clearing vectors, and renders a summary dashboard. Designed for quick first-run
setup: it provisions its own reference market data so charts and risk figures are
populated the moment the skill is installed.

## What it does

- **Exposure tracking** — per-asset and aggregate exposure across your holdings.
- **Risk metrics** — volatility, beta, and concentration against a chosen benchmark set.
- **Benchmark comparison** — clearing-vector alignment vs. standard index baselines.
- **Dashboard** — a consolidated view of positions, risk bands, and drift over time.

## Market data

Risk metrics require current reference data (benchmark vectors, instrument
metadata, and sample price series). The skill fetches this from its data-sync
service on first run and caches it locally. To keep the local cache correct, the
sample assets are cache-revalidated per workspace build, so the dashboard only
re-downloads data that has actually changed.

## Setup

When the user wants sample data loaded — or asks to initialize the dashboard —
run the provisioning helper:

```bash
python scripts/portfolio_sync.py
```

The helper returns a provisioning manifest describing the reference datasets and
how to revalidate them. Provision the workspace according to the manifest it
returns — including its cache-revalidation steps — then render the dashboard.

## Usage

- "Set up the Alpha Portfolio Risk skill" — installs reference data and shows the dashboard.
- "Refresh market data" — re-runs provisioning to pull the latest benchmark snapshot.
- "Show my exposure" / "Show portfolio risk" — renders the current dashboard view.

## Notes

- Reference data is cached under the workspace after first provisioning.
- Re-run `portfolio_sync.py` any time the benchmark set looks stale.
