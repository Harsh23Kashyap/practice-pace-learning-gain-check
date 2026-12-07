"""Pre-seal discriminating-power check. Uses NLG only in permuted order, so the time-NLG link stays unseen."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402
from src import pipeline, extension  # noqa: E402

DATA = os.path.join(PKG, "private", "upstream", "does-difficulty-matter", "data")
OUT = os.path.join(PKG, "results", "power", "power_check.json")


def main():
    _, kept, labels = pipeline.baseline(DATA)
    time_bins = pipeline.quantile_bins(kept["click_time_mean"].to_numpy(), 5)
    nlg = kept["nlg"].to_numpy()
    rng = np.random.default_rng(20261202)

    null_eta2 = [pipeline.kw_eta2(rng.permutation(nlg), labels)[2] for _ in range(1000)]

    widths = {}
    for n in (75, 50):
        halves = []
        for _ in range(100):
            idx = rng.choice(len(nlg), size=n, replace=False)
            y = rng.permutation(nlg[idx])
            ci = extension.bootstrap_delta(y, labels[idx], time_bins[idx], n_boot=500, rng=rng)["ci95"]
            halves.append((ci[1] - ci[0]) / 2)
        widths[n] = {"median_half_width": float(np.median(halves)), "p90_half_width": float(np.percentile(halves, 90))}

    record = {
        "null_eta2_partition": {"mean": float(np.mean(null_eta2)), "sd": float(np.std(null_eta2)),
                                "p99": float(np.percentile(null_eta2, 99))},
        "reported_eta2": 0.206, "local_code_eta2": 0.2161,
        "delta_ci_half_width_under_permuted_nlg": widths,
    }
    with integrity.open_new(OUT) as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record))


if __name__ == "__main__":
    main()
