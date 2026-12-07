import os
import sys

import numpy as np
import pandas as pd
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)

from src import extension, pipeline  # noqa: E402


def test_normalized_gain_matches_paper_formula():
    gain = pipeline.normalized_gain([1, 2, 2, 0], [3, 1, 2, 2])
    assert gain.tolist() == pytest.approx([1.0, -0.5, 0.0, 2 / 3])


def test_kw_eta2_formula():
    values = np.arange(12, dtype=float)
    labels = np.repeat([0, 1, 2], 4)
    h, _, eta2 = pipeline.kw_eta2(values, labels)
    assert eta2 == pytest.approx((h - 2) / 9)


def test_quantile_bins_are_balanced():
    bins = pipeline.quantile_bins(np.random.default_rng(0).normal(size=75), 5)
    assert np.bincount(bins).tolist() == [15] * 5


def test_mahalanobis_filter_drops_far_point():
    rng = np.random.default_rng(1)
    frame = pd.DataFrame(rng.normal(size=(60, 4)), columns=pipeline.FEATURES)
    frame.loc[0, pipeline.FEATURES] = [12, -12, 12, -12]
    for col in ["nlg", "pre", "post", "theta"] + pipeline.SCORE_COLS + pipeline.TIMING_COLS:
        frame[col] = 0.0
    kept, counts = pipeline.filter_participants(frame)
    assert 0 not in kept.index and counts["after_na"] == 60


def test_classify_rules():
    assert extension.classify(0.2, [0.05, 0.3], 0.5) == "clusters add beyond time"
    assert extension.classify(-0.1, [-0.2, 0.05], 0.01) == "time carries the association"
    assert extension.classify(-0.1, [-0.2, 0.05], 0.20) == "inconclusive"
    assert extension.classify(0.05, [-0.1, 0.2], 0.01) == "inconclusive"


def test_runner_refuses_existing_run_dir(tmp_path, monkeypatch):
    sys.path.insert(0, os.path.join(PKG, "scripts"))
    import run_extension
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: [])
    run_dir = tmp_path / "run-1"
    run_dir.mkdir()
    monkeypatch.setattr(run_extension, "RUN_DIR", str(run_dir))
    with pytest.raises(FileExistsError):
        run_extension.main()


def test_runner_refuses_broken_seal(monkeypatch):
    sys.path.insert(0, os.path.join(PKG, "scripts"))
    import run_extension
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        run_extension.main()
