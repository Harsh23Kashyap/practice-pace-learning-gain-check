# Gap

## Demonstrated

Schutt, Huber, Nasir, Conati and Andre (arXiv 2311.01934v1, LAK 2024) ran one online study of 90 Prolific participants on a maximum independent set puzzle, with three difficulty-adjustment conditions. Condition did not change normalized learning gain (NLG): Kruskal-Wallis H(2) = 1.31, p = 0.52. They then clustered 75 participants (after filters) by four practice features: counts of set, unset and reset actions, and mean time between actions. k-means with k = 5 gave clusters whose NLG differs, H(4) = 18.43, p = 0.0010, eta squared 0.206, with one high-gain cluster ("thoughtful searchers", n = 20, mean NLG 0.70) above three others after Benjamini-Hochberg correction. Assumptions: k fixed by the kneedle rule on one seed (random_state 1010), min-max scaled features, a Mahalanobis filter at alpha 0.01, and one task with one crowd sample.

## Reproducible here

- Released data and code at hcmlab/does-difficulty-matter commit da6fac3 run on a CPU in seconds.
- A separate implementation (src/pipeline.py) and the authors' own script both give 75 participants, k = 5 and H(4) = 19.13, p = 0.00074, eta squared 0.216, with sizes 25, 14, 9, 8, 19. This differs from the paper and from the released log (sizes 24, 14, 9, 8, 20; H = 18.43) by one participant changing cluster. The ordering of the paper holds. Details in BASELINE_FIDELITY.md.

## Weakness

- The clusters are described by Apriori rules over all four features, but the rules for the high-gain cluster and for the low-gain "strugglers" both lean on time between actions (Table 1: TimeBtwClicks med for cluster 4, TimeBtwClicks hi for cluster 1). The paper does not test whether a single feature, binned, separates NLG as well as the 4-feature partition. If it does, the behavior-cluster reading of the result reduces to "pace of play relates to learning".
- The Mahalanobis filter uses a chi-squared with 3 degrees of freedom for 4 features (code, not stated in the paper).
- Table 1 lists rules with confidence 0.577 and 0.500 although the text states a 0.6 confidence threshold.
- Cluster stability across seeds and k is not reported.

## Prior work

The paper itself compares conditions, clusters, and mines rules; it does not compare the cluster partition against single-feature partitions. No later work was searched at quick depth, so whether others ran this comparison is unknown.

## Outcomes

- Useful: a clear answer either way on whether the 4-feature partition carries more NLG signal than time between actions alone, at the full released cohort of 75.
- Tie: the bootstrap interval for the difference in eta squared covers both 0 and the 0.10 margin; reported as inconclusive at n = 75.
- Failure: the pipeline cannot reproduce the released partition (already partly the case: it reproduces the authors' code, not their log), or the bootstrap is unstable across reruns beyond the rerun tolerance.
