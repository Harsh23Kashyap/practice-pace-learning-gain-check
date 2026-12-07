# Ideas

## Candidates

1. Single-feature control: bin mean time between actions into 5 equal-count groups and compare its NLG eta squared with the 4-feature k-means partition (paired bootstrap). Cheap, uses the released data only.
2. Seed and k stability: rerun k-means over 100 seeds and k in 3 to 7 and report how often the high-gain cluster appears and how often the NLG test stays below p = 0.05.
3. Mahalanobis degrees of freedom: rerun with chi-squared df = 4 (the feature count) and report which participants change and whether H(4) moves.
4. Out-of-sample check of the rules: fit k-means on a random half and score the other half by nearest centroid, to see whether the cluster-NLG association holds on participants not used to build the clusters.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is the chosen paper itself (arXiv 2311.01934v1), which clusters on the four features and mines rules but does not compare against a single-feature partition.

## Chosen hypothesis

Candidate 1. Mechanism: the paper's own rules describe the high-gain and low-gain clusters mostly through time between actions, so if pace is what links practice behavior to learning, a 5-bin partition of that one feature should explain NLG about as well as the k-means partition.

- H1 (time carries the association): eta squared of NLG across time bins is not more than 0.10 below the cluster eta squared (upper 95% bootstrap bound of the difference below 0.10) and the time-bin Kruskal-Wallis test has p < 0.05.
- H2 (clusters add beyond time): the lower 95% bound of the difference is above 0.
- Anything else is inconclusive. If both H1 and H2 conditions hold (interval inside 0 to 0.10), the runner reports H2, and the write-up says the clusters add less than the margin. Given the expected interval half-width of 0.14 at n = 75 (results/power/power_check.json), H2 needs the time bins to explain at most about 0.07 of NLG variance, and H1 needs them to explain at least about 0.26.
