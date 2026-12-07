"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def study_fields():
    run = load("results/extension/run-1/result.json")
    seed2 = load("results/rerun/seed-2/result.json")
    base = load("results/baseline/baseline.json")
    assert load("results/rerun.json")["matched"] is True, "rerun did not match"
    ours, rel = base["ours"], base["released"]
    # The run lists clusters in k-means label order; match each to the released log's cluster by mean NLG so both read in one order.
    order = [min(range(5), key=lambda j: abs(ours["cluster_nlg_means"][j] - m)) for m in rel["means"]]
    assert sorted(order) == list(range(5)), "cluster matching is not one to one"
    sizes = [run["baseline"]["cluster_sizes"][j] for j in order]
    assert sizes == [ours["cluster_sizes"][j] for j in order]
    high = max(range(5), key=lambda i: rel["means"][i])
    return {
        "n": run["n"],
        "clusters": {"sizes": sizes, "kw_h": run["clusters"]["kw_h"], "kw_p": run["clusters"]["kw_p"], "eta2": run["clusters"]["eta2"],
                     "high_gain_index": high, "high_gain_mean": ours["cluster_nlg_means"][order[high]]},
        "time_bins": {"sizes": run["time_bins"]["bin_sizes"], "means": run["time_bins"]["bin_nlg_means"], "kw_h": run["time_bins"]["kw_h"],
                      "kw_p": run["time_bins"]["kw_p"], "eta2": run["time_bins"]["eta2"]},
        "delta_eta2": run["delta_eta2"], "delta_ci95": run["delta_ci95"], "seed2_ci95": seed2["delta_ci95"], "outcome": run["outcome"],
        "spearman": run["spearman_time_nlg"],
        "paper_log": {"sizes": rel["cnts"], "kw_h": rel["h_stat"], "kw_p": rel["p"], "eta2": rel["eta_sq"], "high_gain_mean": rel["means"][high]},
    }


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data.update(study_fields())
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
