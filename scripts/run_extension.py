"""Sealed runner for the extension. Refuses to start on a broken seal or an existing run directory."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

DATA = os.path.join(PKG, "private", "upstream", "does-difficulty-matter", "data")
RUN_DIR = os.path.join(PKG, "results", "extension", "run-1")


def inner():
    from src import extension, pipeline
    progress = os.path.join(RUN_DIR, "progress.jsonl")
    integrity.append_progress(progress, {"t": time.time(), "event": "start"})
    base, kept, labels = pipeline.baseline(DATA)
    integrity.append_progress(progress, {"t": time.time(), "event": "clustered", "sizes": base["cluster_sizes"]})
    result = extension.analyse(kept, labels)
    result["baseline"] = {k: base[k] for k in ("after_mahalanobis", "k", "cluster_sizes", "kw_h", "kw_eta2")}
    with integrity.open_new(os.path.join(RUN_DIR, "result.json")) as f:
        json.dump(result, f, indent=1)
    integrity.append_progress(progress, {"t": time.time(), "event": "done", "outcome": result["outcome"]})
    print(json.dumps(result))


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    os.makedirs(RUN_DIR, exist_ok=False)
    receipt = integrity.run_with_receipt(
        [sys.executable, os.path.abspath(__file__), "--inner"], os.path.join(RUN_DIR, "receipt.json.gz"), cwd=PKG,
        inputs=[os.path.join(DATA, n) for n in sorted(os.listdir(DATA))])
    print(receipt["stdout"][-2000:])
    sys.exit(receipt["returncode"] or 0)


if __name__ == "__main__":
    inner() if "--inner" in sys.argv else main()
