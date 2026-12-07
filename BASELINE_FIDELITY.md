# Baseline fidelity

Written on 2026-12-02 before the baseline ran. The Verdict section was added after the run.

## Reported

- Paper: arXiv 2311.01934v1, Section 4.2 (method) and Section 5.2 (results).
- Cohort after filters: 86 participants with complete data, 6 removed for zero actions in a practice exercise, 5 removed as Mahalanobis outliers (alpha 0.01), 75 clustered.
- k chosen by the kneedle algorithm on k-means inertia: k = 5, cluster sizes 24, 14, 9, 8 and 20 (sum 75).
- NLG across clusters: Kruskal-Wallis H(4) = 18.43, p = 0.0010, eta squared 0.206.
- The authors release outputs: plots/click_type_num_time/log.json in https://github.com/hcmlab/does-difficulty-matter at commit da6fac3. Its first record gives H = 18.4315, eta squared 0.2062, cluster sizes [24, 14, 9, 8, 20] and cluster NLG means [0.215, 0.310, 0.556, 0.208, 0.700].

## Ours

- Check type: released-output replay. A separately written pipeline (src/pipeline.py) runs on the released CSV and JSON files and is compared with the released log. Nothing is retrained beyond k-means, which takes seconds.
- Slice: the full released dataset (90 participants in the files, 75 after filters). k-means on 75 rows cannot be split into a smaller slice without changing the clusters, and the whole run is a few seconds on a CPU.
- Settings that differ from the authors: Python 3.13 with numpy 2.3.5, pandas 2.3.3, scipy 1.16.3, scikit-learn 1.7.2 and kneed 0.8.5 (environment/uv.lock), where the authors pin numpy 1.21.2, pandas 1.3.0, scipy 1.7.0 and scikit-learn 1.3.2. k-means label numbers can change across scikit-learn versions, so sizes are compared as a multiset and clusters are matched by size.
- Kept from the authors' code: KMeans random_state 1010, n_init 100, max_iter 500; k searched over 2 to 15; Mahalanobis p-value from a chi-squared with 3 degrees of freedom (the paper does not state it; the code uses 3 for 4 features, which is kept for the replay).

## Tolerance

Stated before the run:
- Counts: 75 participants after filters, exactly.
- k = 5 exactly.
- Cluster sizes: the multiset {24, 14, 9, 8, 20} exactly.
- Kruskal-Wallis H on NLG: within 0.01 of 18.4315. Eta squared within 0.001 of 0.2062.
- Cluster NLG means: each within 0.001 of the released value after matching clusters by size.
- Any miss on counts, k or sizes is a failed replay; the next step is then to find the filter or seed that differs before any extension work.

## Verdict

Run on 2026-12-02. Receipts: results/baseline/baseline.json (our pipeline against the released log) and the private log of the authors' own script (private/upstream-run.log).

| Quantity | Paper and released log.json | Our pipeline | Authors' code at da6fac3, their pins, run here |
|---|---|---|---|
| Participants after NA filter | 80 (86 minus 6) | 80 | 80 |
| After Mahalanobis filter | 75 | 75 | 75 |
| k (kneedle) | 5 | 5 | 5 |
| Cluster sizes | 24, 14, 9, 8, 20 | 25, 14, 9, 8, 19 | 25, 14, 9, 8, 19 |
| NLG means, high-gain cluster | 0.700 (n = 20) | 0.719 (n = 19) | 0.719 (n = 19) |
| KW H(4) on NLG | 18.43 | 19.13 | 19.13 |
| p | 0.0010 | 0.00074 | 0.00074 |
| Eta squared | 0.206 | 0.216 | 0.216 |

- Against the stated tolerance this is a miss on the paper and the released log: 2 of the 5 cluster sizes differ by one participant, H differs by 0.69 and eta squared by 0.010.
- The miss is not in our pipeline. The authors' own clustering.py, run unmodified in a copy with the exact requirements.txt pins (Python 3.9, numpy 1.21.2, pandas 1.3.0, scikit-learn 1.3.2), gives the same partition and the same H = 19.126 as our separate implementation, to every printed digit. The released data and code at da6fac3 therefore do not produce the released log.json; one participant sits in a different cluster. The cause was not traced in the time box (candidates: a data file updated after the log was written, or a different seed or library build at the time).
- The paper's ordering holds: the high-gain cluster has the highest mean NLG (0.719 here, 0.700 reported) and, in the authors' code run, differs after Benjamini-Hochberg correction from the same three clusters as in the paper (p = 0.0006, 0.0044, 0.0036), while the fourth pair stays non-significant (p = 0.17).
- Decision: the extension uses the partition that the released code and data produce (sizes 25, 14, 9, 8, 19), because that is what anyone can reproduce from the release. The discrepancy with the paper is reported as a finding, not corrected.
