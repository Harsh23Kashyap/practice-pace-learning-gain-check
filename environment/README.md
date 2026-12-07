# Environment setup

1. Install uv (0.11.31 used here) and let it fetch CPython 3.13.
2. `cd environment && uv sync --python 3.13` installs the exact versions in uv.lock into environment/.venv.
3. Fetch the released data: `git clone https://github.com/hcmlab/does-difficulty-matter private/upstream/does-difficulty-matter && git -C private/upstream/does-difficulty-matter checkout da6fac3f7bde3f630ea386dd634e46acf707f30b`. Check the sha256 values in FEASIBILITY.md. The repository has no license, so it stays under private/.
4. Tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.
5. Baseline replay: `environment/.venv/bin/python scripts/baseline_check.py` (refuses to overwrite results/baseline/baseline.json).
6. Extension (sealed): `environment/.venv/bin/python scripts/run_extension.py`. It checks results/freeze.json first and refuses to reuse results/extension/run-1.
