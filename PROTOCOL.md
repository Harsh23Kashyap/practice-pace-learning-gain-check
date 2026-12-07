# Protocol: does time between actions alone carry the cluster-NLG association?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal` (results/freeze.json). Nothing in the primary endpoint has been computed.

## Question

In the released data of arXiv 2311.01934v1, does a 5-bin partition of mean time between actions explain normalized learning gain (NLG) as well as the paper's 4-feature k-means partition?

## Hypothesis

H1: time between actions carries the association (the cluster partition is not more than 0.10 eta squared better, and the time bins alone show a Kruskal-Wallis effect at p < 0.05). H2: the 4-feature partition adds beyond time (difference in eta squared above 0). Mechanism: the paper's Apriori rules describe the high-gain and the low-gain "struggler" clusters mainly through time between actions (Table 1).

## Data

Released files at https://github.com/hcmlab/does-difficulty-matter commit da6fac3 (sha256 in FEASIBILITY.md): answer_unfiltered.csv, questionnaire_unfiltered.csv, click_times.csv, 4pl_thetas_unfiltered.json. 90 participants in the files, pseudonymous ids. Only cluster-level and bin-level statistics are reported; no per-participant rows leave private/.

## Evaluation cohort

The 75 participants left after the paper's filters as implemented in src/pipeline.py (NA and infinite removal, NLG = -1 removal, Mahalanobis alpha 0.01 with chi-squared df 3). This is the whole released cohort; there is no held-out set. Before the seal, the development use was the baseline replay (cluster NLG, already released by the authors) and a power check with NLG in permuted order. The smallest cohort that clears the precision floor is all 75: at n = 50 the median interval half-width is 0.21, above the floor of 0.15.

## Methods

- Cluster partition: k-means on min-max scaled features (k = 5 by kneedle over k = 2 to 15, random_state 1010, n_init 100, max_iter 500), the partition the released code produces (sizes 25, 14, 9, 8, 19).
- Time partition: mean time between actions over the 12 practice exercises, split into 5 equal-count bins by rank (15 per bin).
- Statistic for each partition: Kruskal-Wallis H on NLG and eta squared (H - k + 1) / (n - k), the paper's formula.
- Code: src/pipeline.py, src/extension.py, runner scripts/run_extension.py, tests in tests/test_pipeline.py.

## Control

The paper's own 4-feature k-means partition with the same number of groups (5), on the same 75 participants. Both partitions see the same practice data and neither sees NLG.

## Primary endpoint

Delta = eta squared (clusters) minus eta squared (time bins), with a 95% paired percentile bootstrap interval (2,000 resamples of participants, seed 20261203, partitions fixed per participant). Numerical targets: H1 if the upper bound is below 0.10 and the time-bin p < 0.05; H2 if the lower bound is above 0. If both hold, report H2 with the note that the gain is below the margin.

## Analysis plan

- Independent unit: participant (n = 75). No clustering of units beyond the partitions themselves.
- Equivalence margin for a tie: 0.10 eta squared, about half the reported cluster effect of 0.206.
- Discriminating power (results/power/power_check.json, NLG permuted): the cluster partition's eta squared under the null has mean -0.001, SD 0.038, 99th percentile 0.111, so the paper's 0.206 (and 0.216 here) is resolvable. The delta interval half-width has median 0.144 and 90th percentile 0.182 at n = 75.
- Design change before the seal: the first draft required the lower bound above +0.10 for H2. With a half-width of 0.14 that needs delta above about 0.24, more than the whole cluster effect, so H2 could not be shown. The H2 threshold was moved to 0. The H1 rule was kept.
- Minimum detectable effect: with half-width 0.144, the design resolves H2 only if delta exceeds about 0.14 and H1 only if delta is below about -0.04.
- Discordant-pair floor: not applicable (no paired binary outcome).
- Inconclusive: any interval that meets neither rule.
- Mechanism check: Spearman correlation between time between actions and NLG, and the NLG mean per time bin. H1 is read as mechanism-consistent only if the bin means are not flat (time-bin p < 0.05, already part of the H1 rule); the bin profile is reported in full either way.
- Seeds: k-means 1010 (paper), bootstrap 20261203.

## Secondary measures

- Time-bin NLG means and sizes, Spearman rho and p.
- Cluster H, p and eta squared, as a check against the baseline (H = 19.13).

## Costs

CPU only, under a minute (2,000 bootstraps of two Kruskal-Wallis tests on 75 rows). No downloads beyond the released repository, no paid tools.

## Rerun tolerance

A clean rerun with the same seeds must give identical numbers (deterministic code). With a different bootstrap seed, each interval bound must move by at most 0.02 and the outcome label must not change; if it does, the result is reported as seed-sensitive.

## Failure handling

The runner refuses to start if the seal check fails or results/extension/run-1 exists. A failed run keeps its directory, receipt and progress log; a correction goes into AMENDMENT-1.md and results/extension/run-2. If the clustering does not give sizes 25, 14, 9, 8, 19, the run is stopped and reported as a baseline drift.

## Validation scope

The baseline was validated against the authors' own script (same partition, same H to every printed digit) and against the released log (one participant differs, see BASELINE_FIDELITY.md). The extension statistic is checked by unit tests of the eta squared formula, the binning and the decision rule; there is no independent second implementation of the bootstrap.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Seed and k stability, the df = 4 Mahalanobis variant and the split-half check (IDEAS.md candidates 2 to 4).
- Tracing why the released log differs from the released code by one participant.
