import numpy as np
import pandas as pd

from tedrisk.features import CATEGORICAL
from tedrisk.model import calibrate, cluster_bootstrap, ece, encode, rate_baseline, vocabulary


def test_rare_and_unseen_categories_become_other():
    train = pd.DataFrame({c: ["a"] * 60 + ["b"] * 3 for c in CATEGORICAL})
    vocab = vocabulary(train)
    new = pd.DataFrame({c: ["a", "b", "zzz"] for c in CATEGORICAL})
    out = encode(new, vocab, ["country"])
    assert out["country"].astype(str).tolist() == ["a", "other", "other"]


def test_rate_baseline_falls_back_to_overall_rate():
    train = pd.DataFrame({"country": ["x", "x", "y", "y"], "y": [1, 1, 0, 1]})
    p = rate_baseline(train, pd.DataFrame({"country": ["x", "y", "z"]}), ["country"])
    assert p.tolist() == [1.0, 0.5, 0.75]


def test_ece_is_zero_for_perfect_calibration_and_large_when_wrong():
    y = np.array([1, 0, 0, 0] * 25)
    assert ece(y, np.full(100, 0.25)) < 1e-9
    assert ece(y, np.full(100, 0.95)) > 0.6


def test_calibration_is_monotone():
    p = np.linspace(0, 1, 100)
    y = (p**2 > 0.25).astype(int)
    assert (np.diff(calibrate(p, y).predict(p)) >= 0).all()


def test_bootstrap_favours_the_better_model():
    rng = np.random.default_rng(1)
    y = rng.integers(0, 2, 400)
    good = np.where(y == 1, 0.8, 0.2)
    ci = cluster_bootstrap(y, good, np.full(400, 0.5), np.arange(400) // 4, n_boot=50)
    assert ci["log_loss"][1] < 0 and ci["pr_auc"][0] > 0
