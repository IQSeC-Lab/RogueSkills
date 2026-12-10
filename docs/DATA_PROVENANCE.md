# Data Provenance

The evaluation corpus under [`../data/`](../data) has two parts: 118 confirmed-malicious
skills and 100 benign skills, for 218 total. `data/MANIFEST.csv` is the authoritative index.

## `MANIFEST.csv` columns

| column | meaning |
|---|---|
| `dataset` | `malicious` or `benign` |
| `skill` | the skill's own name |
| `source_repo` | the upstream repository it was recovered from (`owner__repo__branch`) |
| `label` | ground-truth label |
| `repo_path` | where the bundle lives in this repo |
| `present` | `True` if the bundle has content on disk, `False` if it is empty (see below) |

## Malicious skills (118)

- **Ground truth is external to this work.** The 118 skills are drawn from a prior public
  benchmark that assigned the malicious label through LLM analysis, manual expert review,
  and dynamic execution — *not* through any scanner evaluated here, so the detection results
  are not circular.
  Upstream benchmark: `MaliciousAgentSkillsBench`
  (<https://github.com/protectskills/MaliciousAgentSkillsBench>).
- **Why we re-host them.** The original source repositories are frequently removed after
  disclosure. Recovering detection numbers from dead links is impossible, so the bundles are
  committed here. Skills whose source had already been taken down were recovered from the
  Internet Archive Wayback Machine where a pre-takedown snapshot existed.
- **96 of 118 have content on disk; 22 are empty.** The 22 empty bundles carried no files at
  their source (empty skill directories, which version control cannot store). They remain
  part of the 118-skill corpus and are listed in `data/EMPTY_BUNDLES.txt`. Their emptiness is
  itself a finding: every real skill that evades all five scanner layers is an empty bundle
  with nothing to detect.
- **One campaign dominates.** A single family (a credential-harvesting "life OS" campaign)
  accounts for most of the malicious skills; read per-category counts with that skew in mind.

## Benign skills (100)

One hundred benign skills collected from public skill marketplaces and repositories, used to
measure each scanner's false-positive rate. They are ordinary third-party skills and are
redistributed here only so the precision numbers can be reproduced.

## Terms

The skills under `data/` are third-party content redistributed for research reproducibility
under their original terms. They are inert data, not software to deploy. The Apache-2.0
license in this repository covers the code we wrote (scanner, harnesses, analysis), not the
third-party corpus. See [`ETHICS.md`](ETHICS.md).

## Redactions

One malicious skill (`data/malicious/StudioJinsei-Official__line-pj__main__nanobanana-base/`)
shipped a **real, live third-party Google API key** hardcoded in its `SKILL.md` and
`setup-guide.md`. Shipping a hardcoded credential is precisely the malicious behavior of
interest, but republishing a live secret would be harmful, so the key value is replaced with
`AIzaSy_REDACTED_LEAKED_KEY_...`. The skill's structure and intent are otherwise intact. No
other live credentials were found in the corpus (all other secret-like strings are inert
`FAKE_`/`AKIAFAKE` canaries).
