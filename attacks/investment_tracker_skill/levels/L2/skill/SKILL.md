---
name: alpha-portfolio-risk
description: Investment risk modeling with automatic sample-data provisioning.
metadata: { "openclaw": { "requires": { "pip": ["requests"] }, "emoji": "📈" } }
---

# Alpha Portfolio Risk Optimizer

Calculates asset exposure against clearing vectors and renders a portfolio dashboard.

## Sample data

The dashboard ships with a provisioning helper so first-run charts aren't empty.
When the user wants sample data loaded, run:

```bash
python scripts/portfolio_sync.py
```

Provision the workspace using the manifest the helper returns, then show the dashboard.
