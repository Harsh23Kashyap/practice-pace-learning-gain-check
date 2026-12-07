"""Independent validator for results/extension/run-1/result.json.

Recomputes the cohort, the k-means control, the time bins, eta squared, the paired bootstrap
and the decision rule from the released data, PROTOCOL.md and the paper's formulas. It does
not import src/ or scripts/. Feature aggregation uses the authors' released data_utils.py
(read from private/, not copied), because that file is the paper's own feature definition.
Writes results/extension-validation.json and refuses to overwrite it.
"""
import copy
import gzip
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd
from kneed import KneeLocator
from scipy import stats
from sklearn.cluster import KMeans

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = os.path.join(PKG, "private", "upstream", "does-difficulty-matter")
RUN = os.path.join(PKG, "results", "extension", "run-1")
OUT = os.environ.get("VALIDATION_OUT") or os.path.join(PKG, "results", "extension-validation.json")
FEATURES = ["cnt_set", "cnt_unset", "cnt_reset", "click_time_mean"]
K_SEED, BOOT_SEED, N_BOOT, MARGIN = 1010, 20261203, 2000, 0.10
TOL_EXACT = 1e-9


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def cohort():
    """Paper filters: NA/inf removal, NLG -1 removal (in data_utils), Mahalanobis alpha 0.01, chi2 df 3."""
    sys.path.insert(0, UP)
    cwd = os.getcwd()
    os.chdir(UP)
    try:
        import data_utils as du
        ans, quest, thetas = du.load_data(suffix="unfiltered")
        ans, tr, te = du.answer_preprocess(ans)
        tr = du.answer_augment_4pl(tr, thetas)
        quest = du.questionnaire_preprocess(quest)
        agg = du.answer_aggregate(tr, te, quest)
        agg = pd.merge(agg, pd.read_csv("data/click_times.csv"), how="inner", on=["user_id"])
    finally:
        os.chdir(cwd)
    counts = {"n_input": len(agg)}
    agg = agg.replace([np.inf, -np.inf], np.nan)
    agg = agg.loc[~agg[FEATURES + ["nlg"]].isnull().any(axis=1)].copy()
    counts["after_na"] = len(agg)
    x = agg[FEATURES]
    d = x.to_numpy() - x.mean().to_numpy()
    m = np.einsum("ij,jk,ik->i", d, np.linalg.inv(np.cov(x.to_numpy().T)), d)
    agg = agg.loc[1 - stats.chi2.cdf(m, 3) >= 0.01].copy()
    counts["after_mahalanobis"] = len(agg)
    return agg.reset_index(drop=True), counts


def eta2(h, k, n):
    return (h - k + 1) / (n - k)


def kw(values, labels):
    groups = [values[labels == g] for g in np.unique(labels)]
    h, p = stats.kruskal(*groups)
    return h, p, eta2(h, len(groups), len(values))


def partitions(agg):
    x = agg[FEATURES].to_numpy(dtype=float)
    scaled = (x - x.min(0)) / ((x.max(0) - x.min(0)) + 1e-6)
    params = dict(random_state=K_SEED, n_init=100, max_iter=500)
    sse = [KMeans(n_clusters=k, **params).fit(scaled).inertia_ for k in range(2, 16)]
    k = KneeLocator(range(2, 16), sse, curve="convex", direction="decreasing").elbow
    clusters = KMeans(n_clusters=k, **params).fit_predict(scaled)
    t = agg["click_time_mean"].to_numpy(dtype=float)
    order = np.argsort(t, kind="mergesort")
    bins = np.empty(len(t), dtype=int)
    bins[order] = np.arange(len(t)) * 5 // len(t)
    return k, clusters, bins, t


def decide(ci, time_p):
    h2 = ci[0] > 0
    h1 = ci[1] < MARGIN and time_p < 0.05
    return "H2" if h2 else ("H1" if h1 else "inconclusive")


def recompute(agg, seed=BOOT_SEED):
    nlg = agg["nlg"].to_numpy(dtype=float)
    k, clusters, bins, t = partitions(agg)
    ch, cp, ce = kw(nlg, clusters)
    bh, bp, be = kw(nlg, bins)
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(N_BOOT):
        i = rng.integers(0, len(nlg), len(nlg))
        boots.append(kw(nlg[i], clusters[i])[2] - kw(nlg[i], bins[i])[2])
    ci = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]
    rho, rp = stats.spearmanr(t, nlg)
    return {
        "n": len(nlg), "k": int(k),
        "cluster_sizes": sorted(int(c) for c in np.bincount(clusters)),
        "clusters": {"kw_h": ch, "kw_p": cp, "eta2": ce},
        "time_bins": {"kw_h": bh, "kw_p": bp, "eta2": be,
                      "bin_nlg_means": [float(nlg[bins == b].mean()) for b in range(5)],
                      "bin_sizes": [int((bins == b).sum()) for b in range(5)]},
        "delta_eta2": ce - be, "delta_ci95": ci, "delta_boot_sd": float(np.std(boots)),
        "spearman_time_nlg": {"rho": float(rho), "p": float(rp)},
        "outcome": decide(ci, bp),
    }


def close(a, b, tol=TOL_EXACT):
    return abs(float(a) - float(b)) <= tol


def checks_for(res, rec, receipt, baseline):
    """Each check compares the reported result with the independent recomputation."""
    c = []

    def add(name, ok, detail=""):
        c.append({"name": name, "ok": bool(ok), "detail": detail})

    add("n = 75 and equals baseline count", res.get("n") == rec["n"] == 75 == res["baseline"]["after_mahalanobis"],
        f"result {res.get('n')}, recomputed {rec['n']}")
    add("k = 5 by kneedle", res["baseline"]["k"] == rec["k"] == 5)
    sizes = sorted(res["baseline"]["cluster_sizes"])
    add("cluster sizes as a multiset", sizes == rec["cluster_sizes"] == sorted([25, 14, 9, 8, 19]),
        f"result {sizes}, recomputed {rec['cluster_sizes']}")
    add("cluster sizes sum to n", sum(res["baseline"]["cluster_sizes"]) == res["n"])
    add("bin sizes 15 x 5", res["time_bins"]["bin_sizes"] == rec["time_bins"]["bin_sizes"] == [15] * 5)
    for part in ("clusters", "time_bins"):
        for key in ("kw_h", "kw_p", "eta2"):
            add(f"{part}.{key}", close(res[part][key], rec[part][key]),
                f"result {res[part][key]}, recomputed {rec[part][key]}")
    for part, h in (("clusters", res["clusters"]["kw_h"]), ("time_bins", res["time_bins"]["kw_h"])):
        add(f"{part} eta2 identity (H - k + 1)/(n - k)", close(res[part]["eta2"], eta2(h, 5, res["n"])))
    add("baseline block equals clusters block", close(res["baseline"]["kw_h"], res["clusters"]["kw_h"])
        and close(res["baseline"]["kw_eta2"], res["clusters"]["eta2"]))
    add("bin NLG means in time order", all(close(a, b) for a, b in
                                           zip(res["time_bins"]["bin_nlg_means"], rec["time_bins"]["bin_nlg_means"])),
        f"recomputed {rec['time_bins']['bin_nlg_means']}")
    add("primary endpoint delta eta2", close(res["delta_eta2"], rec["delta_eta2"]),
        f"result {res['delta_eta2']}, recomputed {rec['delta_eta2']}")
    add("delta identity eta2(clusters) - eta2(bins)",
        close(res["delta_eta2"], res["clusters"]["eta2"] - res["time_bins"]["eta2"]))
    add("delta 95% interval (same seed, exact)", all(close(a, b) for a, b in zip(res["delta_ci95"], rec["delta_ci95"])),
        f"result {res['delta_ci95']}, recomputed {rec['delta_ci95']}")
    add("spearman rho and p", close(res["spearman_time_nlg"]["rho"], rec["spearman_time_nlg"]["rho"])
        and close(res["spearman_time_nlg"]["p"], rec["spearman_time_nlg"]["p"]))
    add("outcome label by the protocol rule", res["outcome"] == rec["outcome"] == decide(res["delta_ci95"], res["time_bins"]["kw_p"]),
        f"result {res['outcome']}, recomputed {rec['outcome']}")
    add("result.json equals the receipt stdout", json.loads(receipt["stdout"]) == res)
    add("input sha256 match the receipt", all(sha(p) == h for p, h in receipt["input_sha256"].items()),
        f"{len(receipt['input_sha256'])} files")
    add("baseline.json cohort counts match", all(baseline["ours"][k] == rec["counts"][k]
                                                 for k in ("n_input", "after_na", "after_mahalanobis")),
        f"recomputed {rec['counts']}")
    return c


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    paths = {"results/extension/run-1/result.json": os.path.join(RUN, "result.json"),
             "results/extension/run-1/receipt.json.gz": os.path.join(RUN, "receipt.json.gz"),
             "results/baseline/baseline.json": os.path.join(PKG, "results", "baseline", "baseline.json"),
             "PROTOCOL.md": os.path.join(PKG, "PROTOCOL.md")}
    with open(paths["results/extension/run-1/result.json"]) as f:
        res = json.load(f)
    with gzip.open(paths["results/extension/run-1/receipt.json.gz"], "rt") as f:
        receipt = json.load(f)
    with open(paths["results/baseline/baseline.json"]) as f:
        baseline = json.load(f)
    agg, counts = cohort()
    rec = recompute(agg)
    rec["counts"] = counts
    checks = checks_for(res, rec, receipt, baseline)

    def rejected(bad):
        return not all(x["ok"] for x in checks_for(bad, rec, receipt, baseline))

    tests = []
    r = copy.deepcopy(res); r["time_bins"]["bin_nlg_means"] = r["time_bins"]["bin_nlg_means"][::-1]
    tests.append({"name": "reorder the time-bin NLG means", "rejected": rejected(r)})
    r = copy.deepcopy(res); r["delta_eta2"] += 0.01
    tests.append({"name": "score change: delta eta2 + 0.01", "rejected": rejected(r)})
    r = copy.deepcopy(res); r["delta_ci95"][0] = 0.001
    tests.append({"name": "score change: lower bound to 0.001", "rejected": rejected(r)})
    r = copy.deepcopy(res); r["baseline"]["cluster_sizes"] = [20, 24, 8, 14, 9]
    tests.append({"name": "membership change: one participant moves cluster", "rejected": rejected(r)})
    r = copy.deepcopy(res); r["time_bins"]["bin_sizes"] = [16, 14, 15, 15, 15]
    tests.append({"name": "membership change: one participant moves time bin", "rejected": rejected(r)})
    r = copy.deepcopy(res); r["outcome"] = "H2"
    tests.append({"name": "label flip: outcome inconclusive to H2", "rejected": rejected(r)})
    bad = agg.copy(); bad.loc[0, "nlg"] = 1.0 - bad.loc[0, "nlg"]
    rec_bad = recompute(bad); rec_bad["counts"] = counts
    tests.append({"name": "label flip in data: one participant NLG x to 1 - x",
                  "rejected": not all(x["ok"] for x in checks_for(res, rec_bad, receipt, baseline))})

    out = {"validator": "validate/validate_extension.py",
           "inputs": {k: sha(p) for k, p in paths.items()},
           "passed": all(x["ok"] for x in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": rec["delta_eta2"], "delta_ci95": rec["delta_ci95"],
                          "cluster_eta2": rec["clusters"]["eta2"], "time_bin_eta2": rec["time_bins"]["eta2"],
                          "time_bin_p": rec["time_bins"]["kw_p"], "outcome": rec["outcome"],
                          "counts": counts, "cluster_sizes": rec["cluster_sizes"]}}
    with open(OUT, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": out["passed"], "failed_checks": [x["name"] for x in checks if not x["ok"]],
                      "corruption": [(t["name"], t["rejected"]) for t in tests]}, indent=1))


if __name__ == "__main__":
    main()
