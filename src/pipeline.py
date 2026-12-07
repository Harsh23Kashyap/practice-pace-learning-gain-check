"""Separate implementation of the practice-behavior clustering in arXiv 2311.01934 (Section 4.2).

Written from the paper text and the released data layout; no upstream code is copied.
"""
import json
import os

import numpy as np
import pandas as pd
from kneed import KneeLocator
from scipy import stats
from sklearn.cluster import KMeans

FEATURES = ["cnt_set", "cnt_unset", "cnt_reset", "click_time_mean"]
SCORE_COLS = ["flow_score", "performance_score", "effort_score", "difficulty_score", "frustration_score"]
TIMING_COLS = ["time_set_mean", "time_unset_mean", "time_correct_mean"]
KMEANS_PARAMS = {"random_state": 1010, "n_init": 100, "max_iter": 500}


def normalized_gain(pre, post, max_score=3.0):
    pre = np.asarray(pre, dtype=float)
    post = np.asarray(post, dtype=float)
    gain = np.zeros_like(pre)
    up = post > pre
    down = post < pre
    gain[up] = (post[up] - pre[up]) / (max_score - pre[up])
    gain[down] = (post[down] - pre[down]) / pre[down]
    return gain


def participant_table(data_dir):
    ans = pd.read_csv(os.path.join(data_dir, "answer_unfiltered.csv"), index_col=0)
    quest = pd.read_csv(os.path.join(data_dir, "questionnaire_unfiltered.csv"), index_col=0)
    clicks = pd.read_csv(os.path.join(data_dir, "click_times.csv"), index_col=0)
    with open(os.path.join(data_dir, "4pl_thetas_unfiltered.json")) as f:
        thetas = json.load(f)

    ans["condition"] = ans["condition"].replace({"static-inc": "predef"})
    tests = ans[ans["phase"] != "train"]
    scores = tests.pivot_table(index="user_id", columns="phase", values="success", aggfunc="sum")
    table = pd.DataFrame({"pre": scores["pre-test"], "post": scores["post-test"]})
    table["nlg"] = normalized_gain(table["pre"], table["post"])
    # The paper's 2-SD NLG outlier filter removes exactly the participants with NLG = -1.
    table = table[table["nlg"] != -1]

    train = ans[ans["phase"] == "train"].copy()
    actions = train["cnt_set"] + train["cnt_unset"] + train["cnt_reset"]
    train["click_time"] = train["time"] / actions
    agg = train.groupby("user_id").agg(
        condition=("condition", "min"), cnt_set=("cnt_set", "sum"), cnt_unset=("cnt_unset", "sum"),
        cnt_reset=("cnt_reset", "sum"), click_time_mean=("click_time", "mean"))
    agg = agg.join(table, how="left")
    agg = agg.join(quest.set_index("user_id")[SCORE_COLS], how="left")
    agg["theta"] = pd.Series(thetas).reindex(agg.index).astype(float)
    agg = agg.join(clicks.set_index("user_id")[TIMING_COLS], how="inner")
    return agg


def filter_participants(agg, chi2_df=3, alpha=0.01):
    """NA and infinite removal, then Mahalanobis outlier removal on the 4 features."""
    needed = FEATURES + ["nlg", "pre", "post", "theta"] + SCORE_COLS + TIMING_COLS
    clean = agg.replace([np.inf, -np.inf], np.nan).dropna(subset=needed)
    x = clean[FEATURES].to_numpy(dtype=float)
    centred = x - x.mean(axis=0)
    inv_cov = np.linalg.inv(np.cov(x.T))
    d2 = np.einsum("ij,jk,ik->i", centred, inv_cov, centred)
    keep = stats.chi2.sf(d2, chi2_df) >= alpha
    return clean[keep].copy(), {"after_na": int(len(clean)), "after_mahalanobis": int(keep.sum())}


def min_max(frame):
    lo = frame.min()
    hi = frame.max()
    return (frame - lo) / ((hi - lo) + 1e-6)


def choose_k(x, k_range=range(2, 16), seed=KMEANS_PARAMS["random_state"]):
    params = dict(KMEANS_PARAMS, random_state=seed)
    inertia = [KMeans(n_clusters=k, **params).fit(x).inertia_ for k in k_range]
    return int(KneeLocator(list(k_range), inertia, curve="convex", direction="decreasing").elbow), inertia


def cluster(x, k, seed=KMEANS_PARAMS["random_state"]):
    return KMeans(n_clusters=k, **dict(KMEANS_PARAMS, random_state=seed)).fit_predict(x)


def kw_eta2(values, labels):
    """Kruskal-Wallis H and its eta squared, (H - k + 1) / (n - k), as in the paper."""
    values = np.asarray(values, dtype=float)
    labels = np.asarray(labels)
    groups = [values[labels == g] for g in np.unique(labels)]
    k = len(groups)
    h, p = stats.kruskal(*groups)
    return float(h), float(p), float((h - k + 1) / (len(values) - k))


def quantile_bins(values, n_bins):
    ranks = pd.Series(values).rank(method="first").to_numpy()
    return np.minimum(((ranks - 1) * n_bins // len(values)).astype(int), n_bins - 1)


def baseline(data_dir, chi2_df=3):
    agg = participant_table(data_dir)
    kept, counts = filter_participants(agg, chi2_df=chi2_df)
    x = min_max(kept[FEATURES]).to_numpy()
    k, inertia = choose_k(x)
    labels = cluster(x, k)
    h, p, eta2 = kw_eta2(kept["nlg"], labels)
    sizes = [int((labels == c).sum()) for c in range(k)]
    means = [float(kept["nlg"].to_numpy()[labels == c].mean()) for c in range(k)]
    return {"n_input": int(len(agg)), **counts, "k": k, "cluster_sizes": sizes, "cluster_nlg_means": means,
            "kw_h": h, "kw_p": p, "kw_eta2": eta2, "inertia": inertia}, kept, labels
