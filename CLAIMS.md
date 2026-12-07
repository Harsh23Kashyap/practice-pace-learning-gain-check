# Claims

Every sentence and number intended for the site or the email, with its evidence label and source.

## C1

On 75 participants, the 4-feature clusters explain more NLG variance than 5 equal time-between-actions groups by 0.219 eta squared, 95% paired bootstrap interval [-0.046, 0.448] (2,000 resamples), so the result is inconclusive.

- Label: actual local execution
- Evidence: results/extension/run-1/result.json#/delta_eta2, results/extension/run-1/result.json#/delta_ci95, results/extension/run-1/result.json#/outcome, results/extension/run-1/result.json#/n

## C2

The interval half-width of 0.247 is above the precision floor of 0.15 set before the run.

- Label: actual local execution
- Evidence: results/extension/run-1/result.json#/delta_ci95, PROTOCOL.md

## C3

Control: the paper's k-means partition (sizes 25, 14, 9, 8, 19) gives Kruskal-Wallis H(4) = 19.13, p = 0.00074, eta squared 0.216.

- Label: actual local execution
- Evidence: results/extension/run-1/result.json#/clusters, results/extension/run-1/result.json#/baseline/cluster_sizes

## C4

Time groups of 15 give H(4) = 3.80, p = 0.433, eta squared -0.003; mean NLG per group 0.389, 0.278, 0.567, 0.422, 0.356.

- Label: actual local execution
- Evidence: results/extension/run-1/result.json#/time_bins

## C5

Spearman rho between time between actions and NLG is -0.014 (p = 0.903, n = 75).

- Label: actual local execution
- Evidence: results/extension/run-1/result.json#/spearman_time_nlg

## C6

The paper and its released log report cluster sizes 24, 14, 9, 8, 20 and H(4) = 18.43 (p = 0.0010, eta squared 0.206); the released code run here gives 25, 14, 9, 8, 19 and H(4) = 19.13, one participant in a different cluster.

- Label: released-output replay
- Evidence: results/baseline/baseline.json#/released, results/baseline/baseline.json#/ours, BASELINE_FIDELITY.md

## C7

The high-gain cluster has the highest mean NLG: 0.719 with n = 19 here, 0.700 with n = 20 in the paper.

- Label: released-output replay
- Evidence: results/baseline/baseline.json#/ours/cluster_nlg_means, results/baseline/baseline.json#/released/means

## C8

A separate validator passes 23 of 23 checks and rejects 7 of 7 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests

## C9

A clean rerun matches 20 of 20 compared fields; a second bootstrap seed gives [-0.058, 0.441], bounds moving 0.012 and 0.007 within the 0.02 tolerance.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/seed_check

## C10

Not run: cluster stability across seeds and k, the df = 4 Mahalanobis variant, a split-half check, and tracing the one-participant difference.

- Label: unrun
- Evidence: PROTOCOL.md
