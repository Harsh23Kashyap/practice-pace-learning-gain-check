# Findings

Paper: Schutt, Huber, Nasir, Conati and Andre, "Does Difficulty even Matter?", arXiv 2311.01934v1 (LAK 2024). Data and code: https://github.com/hcmlab/does-difficulty-matter at commit da6fac3.

## Primary result

Question: in the released data, does splitting participants into 5 equal groups by mean time between actions explain normalized learning gain (NLG) as well as the paper's 4-feature k-means clusters?

The result is inconclusive. On all 75 participants left after the paper's filters, the clusters explain more NLG variance than the time groups by 0.219 eta squared. The 95% paired bootstrap interval is [-0.046, 0.448] (2,000 resamples, seed 20261203). That interval meets neither sealed rule. H2 (clusters add beyond time) needed a lower bound above 0, and the bound is -0.046. H1 (time carries the effect) needed an upper bound below 0.10 and a time-group p below 0.05, and both targets were missed. The interval half-width is 0.247, above the precision floor of 0.15 set before the run, so the cohort is too small to separate the two readings. Label: actual local execution.

## Control beside it

Control: the paper's own k-means partition into 5 clusters (sizes 25, 14, 9, 8, 19 of 75). Kruskal-Wallis H(4) = 19.13, p = 0.00074, eta squared 0.216.

Method: 5 time groups of 15 participants each. H(4) = 3.80, p = 0.433, eta squared -0.003. Mean NLG per time group, fastest to slowest: 0.389, 0.278, 0.567, 0.422, 0.356. Spearman rho between time and NLG is -0.014 (p = 0.903, n = 75). The point estimate favours the clusters, and time between actions alone shows no NLG effect in this cohort.

## Baseline replay

The released code and data do not reproduce the released log exactly. The paper and its log.json report cluster sizes 24, 14, 9, 8, 20 and H(4) = 18.43 (p = 0.0010, eta squared 0.206). Our implementation gives 25, 14, 9, 8, 19 and H(4) = 19.13. The authors' own clustering.py, run unmodified with their requirements.txt pins, gives the same 25, 14, 9, 8, 19 and H = 19.126 as our implementation. So the difference is between the release and its log, and it comes down to one participant who lands in a different cluster. We did not trace the cause. The paper's ordering holds: the high-gain cluster has the highest mean NLG (0.719 with n = 19 here, 0.700 with n = 20 in the paper). Label: released-output replay.

## Checks

- Separate validator (validate/validate_extension.py, no shared code with the runner): 23 of 23 checks pass, and it rejects 7 of 7 planted corruptions. It recomputes delta 0.21889 and the same interval. Label: separately implemented local validation.
- Clean rerun in the same locked environment: 20 of 20 compared fields match exactly. With a second bootstrap seed (20261204) the interval is [-0.058, 0.441]. The bounds move by 0.012 and 0.007, inside the 0.02 tolerance, and the outcome stays inconclusive. Label: clean rerun.

## What failed

- The baseline replay misses the stated tolerance on cluster sizes (2 of 5 differ by one participant), on H (off by 0.69) and on eta squared (off by 0.010). The extension used the partition that the release produces.
- Neither hypothesis reached its numerical target.

## Limits

- n = 75 from one study. No held-out set exists, so the extension ran on the same cohort used for the baseline replay.
- The equal-count time split is a single choice of 5 groups. Other cut points were not tried.
- The equivalence margin of 0.10 is about half the reported cluster effect. A smaller true difference cannot be resolved at this n.
- Only group-level statistics are reported. No per-participant rows leave private storage.

## Unrun

- Cluster stability across k-means seeds and across k.
- The Mahalanobis filter with chi-squared df = 4 instead of the released df = 3.
- A split-half check of the cluster-NLG association.
- Tracing why the released log differs from the released code by one participant.
