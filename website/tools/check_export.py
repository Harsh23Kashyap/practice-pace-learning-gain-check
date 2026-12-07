"""Accept a comparison card only if it matches the built data.json and claims.json. Usage: check_export.py <card.json>"""
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def main(path):
    card = json.load(open(path))
    data = json.load(open(os.path.join(SITE, "dist", "data.json")))
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for key in ("schema", "package_version", "data_sha256"):
        if card.get(key) != data.get(key):
            problems.append(f"{key} does not match data.json")
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not in claims.json")
    sel = card.get("selection", {})
    grouping = {"clusters": data["clusters"], "time": data["time_bins"]}.get(sel.get("grouping"))
    if grouping is None:
        problems.append("unknown grouping")
    else:
        i = sel.get("group_index")
        if not isinstance(i, int) or not 0 <= i < len(grouping["sizes"]):
            problems.append("group_index out of range")
        elif sel.get("participants") != grouping["sizes"][i]:
            problems.append("participant count differs from data.json")
        if sel.get("n") != data["n"]:
            problems.append("n differs from data.json")
        for key in ("kw_h", "kw_p", "eta2"):
            if card.get("grouping_stats", {}).get(key) != grouping[key]:
                problems.append(f"grouping_stats.{key} differs from data.json")
    comp = card.get("comparison", {})
    for key in ("delta_eta2", "delta_ci95", "outcome"):
        if comp.get(key) != data[key]:
            problems.append(f"comparison.{key} differs from data.json")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
