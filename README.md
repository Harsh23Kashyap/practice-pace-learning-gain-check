# Time between actions and learning gain: a check of "Does Difficulty even Matter?"

An independent study of the paper by Schutt, Huber, Nasir, Conati and Andre, "Does Difficulty even Matter? Investigating Difficulty Adjustment and Practice Behavior in an Open-Ended Learning Task" (arXiv 2311.01934v1, LAK 2024). It uses the authors' released data and code (https://github.com/hcmlab/does-difficulty-matter, commit da6fac3).

- [Live study and interactive explorer](https://harsh23kashyap.github.io/practice-pace-learning-gain-check/)
- [GitHub repository](https://github.com/Harsh23Kashyap/practice-pace-learning-gain-check)

## The question

The paper clusters 75 learners by 4 practice-behaviour features with k-means (k = 5) and finds that one cluster has higher normalized learning gain (NLG). Does a single feature, mean time between actions, split into 5 equal groups, explain NLG as well as the 4-feature clusters?

## The finding

Inconclusive. On all 75 learners left after the paper's filters, the clusters explain 0.219 more eta squared than the time groups. The 95% paired bootstrap interval is [-0.046, 0.448] (2,000 resamples). Neither rule sealed before the run was met: the lower bound is not above 0, and the upper bound is not below the 0.10 margin.

- Control, the paper's clusters (sizes 25, 14, 9, 8, 19 of 75): Kruskal-Wallis H(4) = 19.13, p = 0.00074, eta squared 0.216.
- Method, 5 time groups of 15: H(4) = 3.80, p = 0.433, eta squared -0.003. Spearman rho between time and NLG = -0.014 (p = 0.903, n = 75).

Full results: FINDINGS.md. Each claim and its evidence file: CLAIMS.md and claims.json.

## What was reproduced, extended and measured

- Reproduced (released-output replay): the clustering and the NLG test. The released code gives sizes 25, 14, 9, 8, 19 and H(4) = 19.13; the paper and its released log give 24, 14, 9, 8, 20 and H(4) = 18.43. The authors' own unmodified script gives the first set, so the release and its log differ by one participant. The cause was not traced. The high-gain cluster has the highest mean NLG in both.
- Extended (actual local execution): the time-group comparison, run once under a sealed protocol (PROTOCOL.md, results/freeze.json).
- Checked: a separate validator (23 of 23 checks pass, 7 of 7 planted corruptions rejected) and a clean rerun (20 of 20 fields match; a second bootstrap seed moves the bounds by 0.012 and 0.007, inside the 0.02 tolerance).

## What the site does

website/ shows both groupings of the same 75 learners side by side, the evidence list, the interval chart for both bootstrap seeds, a finite playback of the steps and an export of the comparison as JSON. It shows only group-level statistics.

## How to run

The released data has no license, so it is not included. Fetch it first (environment/README.md, step 3) into private/upstream/does-difficulty-matter.

```
cd environment && uv sync --python 3.13 && cd ..
environment/.venv/bin/python -m pytest -q tests
cd website && npm ci && npm run build && npm run check && npm run preview
```

The saved outputs in results/ are kept as first results, and every script refuses to overwrite its own output. On a copy that already has results/, repeat a run with a new tag instead: `environment/.venv/bin/python -B scripts/rerun_clean.py run clean-2`. The validator writes results/extension-validation.json, so run it only on a copy without that file. The 4 files in scripts/ import an `integrity` helper (run receipts) from the private toolkit this study was built with; that helper is not part of this repository, so those scripts need it on PYTHONPATH. The tests, the validator and the site do not. Read each script's header before running it.

## Evidence labels

Labels used here and in claims.json: released-output replay, actual local execution, locally frozen, separately implemented local validation, clean rerun, locally QA checked, awaiting deployment, unrun.

## Limits

- n = 75 from one study, with no held-out set.
- One choice of 5 equal-count time groups; other cut points were not tried.
- The interval half-width of 0.247 is too wide to resolve a difference as small as the 0.10 margin.
- Not run: cluster stability across seeds and k, the Mahalanobis filter with df = 4, a split-half check.

## Licenses and credits

Our code is MIT (LICENSE). The paper's data and code have no license file and are used only privately; nothing from them is copied here. Other credits: THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Built by Harsh Kashyap. Not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
