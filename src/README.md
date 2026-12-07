# src

- pipeline.py: our reimplementation of the paper's cohort filters (zero-action drop, Mahalanobis filter with df 3), min-max scaling, kneedle choice of k, k-means and the Kruskal-Wallis test with eta squared.
- extension.py: the sealed extension: 5 equal-count groups by mean time between actions, the paired bootstrap of the eta squared difference and the decision rule in PROTOCOL.md.

Both files are covered by results/freeze.json; editing them breaks the seal. Tests: tests/test_pipeline.py.
