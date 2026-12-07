"""Clean rerun of the sealed extension into results/rerun/<tag>/ (never overwrites).

Usage: rerun_clean.py run <tag> [seed]   re-runs the baseline clustering (control) and the time bins (method)
       rerun_clean.py compare            writes results/rerun.json from run-1, clean-1 and seed-2
Run with python -B, PYTHONDONTWRITEBYTECODE=1 and an empty PYTHONPYCACHEPREFIX so no cached bytecode is read.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

DATA = os.path.join(PKG, "private", "upstream", "does-difficulty-matter", "data")
ROOT = os.path.join(PKG, "results", "rerun")
FIELDS = ["n", "clusters.kw_h", "clusters.kw_p", "clusters.eta2", "time_bins.kw_h", "time_bins.kw_p",
          "time_bins.eta2", "time_bins.bin_nlg_means", "time_bins.bin_sizes", "delta_eta2", "delta_ci95",
          "delta_boot_sd", "spearman_time_nlg.rho", "spearman_time_nlg.p", "outcome", "baseline.after_mahalanobis",
          "baseline.k", "baseline.cluster_sizes", "baseline.kw_h", "baseline.kw_eta2"]


def run(tag, seed=None):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    from src import extension, pipeline
    out = os.path.join(ROOT, tag)
    os.makedirs(out, exist_ok=False)
    base, kept, labels = pipeline.baseline(DATA)
    result = extension.analyse(kept, labels) if seed is None else extension.analyse(kept, labels, seed=int(seed))
    result["baseline"] = {k: base[k] for k in ("after_mahalanobis", "k", "cluster_sizes", "kw_h", "kw_eta2")}
    result["bootstrap_seed"] = int(seed) if seed is not None else extension.SEED
    with integrity.open_new(os.path.join(out, "result.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"tag": tag, "outcome": result["outcome"], "ci": result["delta_ci95"]}))


def get(d, path):
    for p in path.split("."):
        d = d[p]
    return d


def compare():
    def load(p):
        with open(os.path.join(PKG, p)) as f:
            return json.load(f)
    a = load("results/extension/run-1/result.json")
    b = load("results/rerun/clean-1/result.json")
    c = load("results/rerun/seed-2/result.json")
    diffs = [{"field": f, "sealed": get(a, f), "rerun": get(b, f)} for f in FIELDS if get(a, f) != get(b, f)]
    moves = [abs(x - y) for x, y in zip(a["delta_ci95"], c["delta_ci95"])]
    seed_ok = max(moves) <= 0.02 and a["outcome"] == c["outcome"]
    py = sys.executable
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment/.venv (uv.lock, no rebuild); python -B, PYTHONDONTWRITEBYTECODE=1, "
                       "empty PYTHONPYCACHEPREFIX so src/__pycache__ is not read",
        "commands": [f"{py} -B scripts/rerun_clean.py run clean-1",
                     f"{py} -B scripts/rerun_clean.py run seed-2 20261204",
                     f"{py} -B scripts/rerun_clean.py compare"],
        "compared": FIELDS,
        "excluded_fields": ["progress.jsonl timestamps", "receipt seconds", "bootstrap_seed (rerun-only field)"],
        "tolerances": {"same seed": "exact equality of every compared field (PROTOCOL.md, Rerun tolerance)",
                       "seed 20261204": "each interval bound within 0.02 and the same outcome label"},
        "matched": not diffs and seed_ok,
        "differences": diffs,
        "seed_check": {"seed": c["bootstrap_seed"], "ci95": c["delta_ci95"], "sealed_ci95": a["delta_ci95"],
                       "bound_moves": moves, "outcome": c["outcome"], "within_tolerance": seed_ok},
    }
    with integrity.open_new(os.path.join(PKG, "results", "rerun.json")) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "differences": diffs, "seed_check": rec["seed_check"]}, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        compare()
