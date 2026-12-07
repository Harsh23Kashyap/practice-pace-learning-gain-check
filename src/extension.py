"""Extension: does mean time between actions alone carry the cluster-NLG association?"""
import numpy as np
from scipy import stats

from . import pipeline

N_BINS = 5
N_BOOT = 2000
SEED = 20261203
MARGIN = 0.10


def bootstrap_delta(nlg, cluster_labels, time_bins, n_boot=N_BOOT, rng=None):
    """Paired participant bootstrap of eta2(clusters) - eta2(time bins); partitions stay fixed per participant."""
    rng = rng if rng is not None else np.random.default_rng(SEED)
    nlg = np.asarray(nlg, dtype=float)
    deltas = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, len(nlg), len(nlg))
        y = nlg[idx]
        deltas[b] = pipeline.kw_eta2(y, cluster_labels[idx])[2] - pipeline.kw_eta2(y, time_bins[idx])[2]
    return {"ci95": [float(np.percentile(deltas, 2.5)), float(np.percentile(deltas, 97.5))],
            "sd": float(deltas.std())}


def classify(point_delta, ci95, time_p, margin=MARGIN):
    lo, hi = ci95
    if lo > 0:
        return "clusters add beyond time"
    if hi < margin and time_p < 0.05:
        return "time carries the association"
    return "inconclusive"


def analyse(kept, cluster_labels, n_boot=N_BOOT, seed=SEED):
    nlg = kept["nlg"].to_numpy(dtype=float)
    time = kept["click_time_mean"].to_numpy(dtype=float)
    time_bins = pipeline.quantile_bins(time, N_BINS)
    h_c, p_c, eta_c = pipeline.kw_eta2(nlg, cluster_labels)
    h_t, p_t, eta_t = pipeline.kw_eta2(nlg, time_bins)
    boot = bootstrap_delta(nlg, cluster_labels, time_bins, n_boot=n_boot, rng=np.random.default_rng(seed))
    delta = eta_c - eta_t
    rho, rho_p = stats.spearmanr(time, nlg)
    return {
        "n": int(len(nlg)),
        "clusters": {"kw_h": h_c, "kw_p": p_c, "eta2": eta_c},
        "time_bins": {"kw_h": h_t, "kw_p": p_t, "eta2": eta_t,
                      "bin_nlg_means": [float(nlg[time_bins == b].mean()) for b in range(N_BINS)],
                      "bin_sizes": [int((time_bins == b).sum()) for b in range(N_BINS)]},
        "delta_eta2": float(delta), "delta_ci95": boot["ci95"], "delta_boot_sd": boot["sd"],
        "spearman_time_nlg": {"rho": float(rho), "p": float(rho_p)},
        "outcome": classify(delta, boot["ci95"], p_t),
    }
