# analysis/

Scripts that derive the paper's tables and figures from the committed outputs in
`../results/`. These do **not** re-scan or call any network service — they read the saved
scan/experiment results, so they run anywhere in seconds.

| Script | Reproduces | Reads |
|---|---|---|
| `reproduce_detection_table.py` | Table V (wild-corpus recall, Wilson CIs, combined, evade-all) and Finding 7 (layer complementarity: 22 unique Snyk catches, 92% → 74% without Snyk) | `results/fivelayer_132/fivelayer_merged.csv` |

Run from the repo root:

```bash
python3 analysis/reproduce_detection_table.py
```

The runtime-compliance numbers (Table II, Figs 3–4) and the taxonomy/payload-location
figures (Figs 5–6) are read off the JSON/CSV files in `../results/` and the manifest in
`../data/`; `../results/EXPERIMENTS_LOG.md` maps every cell to the run that produced it.
