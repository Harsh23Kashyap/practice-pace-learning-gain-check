# Exposure ledger

What outcome data was seen before the seal, and by which step.

| Date | Step | Data seen | Outcome exposure |
|---|---|---|---|
| 2026-12-02 | Reading | Paper Tables 1 and 2, Section 5.2 numbers; released log.json | NLG means per k-means cluster (released by the authors) |
| 2026-12-02 | Baseline replay (ours and the authors' code) | NLG by k-means cluster on the 75 participants; pairwise cluster tests | Cluster eta squared 0.216 seen. NLG by time-between-actions bins not computed |
| 2026-12-02 | Discriminating-power check (scripts/power_check.py) | Cluster labels, time bins, NLG in permuted order only | None for the time-NLG link: NLG was shuffled before every statistic |
