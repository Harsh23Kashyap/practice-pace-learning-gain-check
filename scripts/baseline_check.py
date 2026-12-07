"""Released-output replay: compare src/pipeline.py with the authors' released log.json."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402
from src import pipeline  # noqa: E402

UPSTREAM = os.path.join(PKG, "private", "upstream", "does-difficulty-matter")
OUT = os.path.join(PKG, "results", "baseline", "baseline.json")


def main():
    with open(os.path.join(UPSTREAM, "plots", "click_type_num_time", "log.json")) as f:
        released = next(r for r in json.load(f) if r["type"] == "kruskal-wallis" and r["label_col"] == "nlg")
    ours, _, _ = pipeline.baseline(os.path.join(UPSTREAM, "data"))
    released_by_size = dict(zip(released["cnts"], released["means"]))
    ours_by_size = dict(zip(ours["cluster_sizes"], ours["cluster_nlg_means"]))
    checks = {
        "n_75": ours["after_mahalanobis"] == 75,
        "k_5": ours["k"] == 5,
        "sizes": sorted(ours["cluster_sizes"]) == sorted(released["cnts"]),
        "kw_h": abs(ours["kw_h"] - released["h_stat"]) <= 0.01,
        "eta2": abs(ours["kw_eta2"] - released["eta_sq"]) <= 0.001,
        "means": len(released_by_size) == len(released["cnts"]) and all(
            s in ours_by_size and abs(ours_by_size[s] - m) <= 0.001 for s, m in released_by_size.items()),
    }
    record = {"ours": ours, "released": {k: released[k] for k in ("h_stat", "p", "eta_sq", "cnts", "means")},
              "checks": checks, "within_tolerance": all(checks.values())}
    with integrity.open_new(OUT) as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"checks": checks, "kw_h": ours["kw_h"], "sizes": ours["cluster_sizes"],
                      "counts": [ours["n_input"], ours["after_na"], ours["after_mahalanobis"]]}))


if __name__ == "__main__":
    main()
