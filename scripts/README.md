# scripts

- baseline_check.py: released-output replay of the clustering; writes results/baseline/baseline.json and refuses to overwrite it.
- power_check.py: pre-seal power check with NLG in permuted order only.
- run_extension.py: sealed runner; checks results/freeze.json and refuses to reuse results/extension/run-1.
- rerun_clean.py: `run <tag> [seed]` writes results/rerun/<tag>/; `compare` writes results/rerun.json.

All 4 import an `integrity` helper from the private toolkit used to build this study (run receipts). Data comes from private/upstream/does-difficulty-matter (see environment/README.md).
