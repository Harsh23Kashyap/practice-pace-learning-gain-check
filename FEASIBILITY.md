# Feasibility

Checked 2026-12-02 on an Apple silicon laptop, CPU only.

## Tools

| Tool | Version | Source |
|---|---|---|
| uv | 0.11.31 | Homebrew |
| CPython | 3.13.14 | uv-managed |
| numpy, pandas, scipy, scikit-learn, kneed, pytest | 2.3.5, 2.3.3, 1.16.3, 1.7.2, 0.8.5, 8.4.2 | PyPI wheels, pinned in environment/pyproject.toml and environment/uv.lock |

Install commands used: `cd environment && uv lock --python 3.13 && uv sync --python 3.13`.

## Inputs

Released data from https://github.com/hcmlab/does-difficulty-matter at commit da6fac3f7bde3f630ea386dd634e46acf707f30b, kept in private/upstream/ (no LICENSE file):

| File | sha256 |
|---|---|
| data/answer_unfiltered.csv | f1f52640cd0733fc69ef1897e80c5d36f8dac1fb98e052c46145275a3e37d01b |
| data/questionnaire_unfiltered.csv | 480b21329244b2e9b1fb2a2a561fcc7119ab2153788ee89f780fa5e75b8e3b49 |
| data/click_times.csv | 2cc7d3c1c38a47393809a7f78e7034fc64f4c5ccb15a9e14ab600fc1ecaeef18 |
| data/4pl_thetas_unfiltered.json | bec21096102f04f2d7235b05ffd068c599027127ec562c38d0c4fe460d29af29 |
| plots/click_type_num_time/log.json (released outputs) | 997299aea06ed4fc3b527e362824ffd9258c3ad43b109f2b765dd7b2027c0fa5 |

## Preflight

- Unit tests: 7 of 7 pass (`environment/.venv/bin/python -m pytest -q tests`).
- Baseline replay: completed in one `prt heavy` call; wall time not recorded.
- The authors' script also ran here once, in a throwaway private venv with their exact pins (Python 3.9, x86_64 interpreter): `uv venv --python 3.9 private/upstream-venv && VIRTUAL_ENV=private/upstream-venv uv pip install -r private/upstream/does-difficulty-matter/requirements.txt`. The venv (406 MB) was deleted after the run; the log is private/upstream-run.log.
- Power check: 1,000 permutations plus 200 x 500 bootstrap resamples, completed in one `prt heavy` call; wall time not recorded.
- Extension cost: 2,000 bootstrap resamples, estimated (not measured) at under a minute.
