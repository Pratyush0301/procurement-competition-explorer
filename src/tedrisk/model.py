"""Single-bid models, baselines and metrics (protocol: docs/03_model_protocol.md)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier, early_stopping, log_evaluation
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from tedrisk.features import CATEGORICAL, NUMERIC

MIN_CATEGORY = 50
EPS = 1e-6


def vocabulary(train: pd.DataFrame, min_count: int = MIN_CATEGORY) -> dict[str, list[str]]:
    """Category levels seen often enough in train; everything else becomes `other`."""
    out = {}
    for c in CATEGORICAL:
        counts = train[c].value_counts()
        out[c] = sorted(str(x) for x in counts[counts >= min_count].index)
    return out


def encode(df: pd.DataFrame, vocab: dict[str, list[str]], columns: list[str]) -> pd.DataFrame:
    x = df[columns].copy()
    for c in columns:
        if c in vocab:
            values = df[c].where(df[c].isin(vocab[c]), "other")
            x[c] = pd.Categorical(values, categories=sorted({*vocab[c], "other"}))
    return x


def rate_baseline(train: pd.DataFrame, rows: pd.DataFrame, keys: list[str]) -> np.ndarray:
    """Single-bid rate of the group in train, falling back to the overall train rate."""
    rates = train.groupby(keys)["y"].mean().rename("p").reset_index()
    p = rows[keys].merge(rates, on=keys, how="left")["p"]
    return p.fillna(train["y"].mean()).to_numpy()


def fit_logistic(x: pd.DataFrame, y: pd.Series, c: float) -> Pipeline:
    cats = [col for col in x.columns if col in CATEGORICAL]
    nums = [col for col in x.columns if col in NUMERIC]
    pre = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), cats),
            (
                "num",
                Pipeline(
                    [
                        ("fill", SimpleImputer(strategy="median", add_indicator=True)),
                        ("scale", StandardScaler()),
                    ]
                ),
                nums,
            ),
        ]
    )
    model = Pipeline([("pre", pre), ("lr", LogisticRegression(C=c, max_iter=2000))])
    return model.fit(x, y)


def fit_lgbm(x, y, x_tune, y_tune, params: dict, seed: int) -> LGBMClassifier:
    model = LGBMClassifier(
        n_estimators=4000,
        learning_rate=0.05,
        feature_fraction=0.8,
        lambda_l2=1.0,
        random_state=seed,
        verbose=-1,
        **params,
    )
    model.fit(
        x, y, eval_set=[(x_tune, y_tune)], eval_metric="binary_logloss",
        callbacks=[early_stopping(100, verbose=False), log_evaluation(0)],
    )  # fmt: skip
    return model


def calibrate(p: np.ndarray, y: np.ndarray) -> IsotonicRegression:
    return IsotonicRegression(out_of_bounds="clip", y_min=EPS, y_max=1 - EPS).fit(p, y)


def ece(y: np.ndarray, p: np.ndarray, weight: np.ndarray | None = None, bins: int = 10) -> float:
    """Expected calibration error over equal-width probability bins."""
    weight = np.ones(len(y)) if weight is None else weight
    idx = np.minimum((p * bins).astype(int), bins - 1)
    total = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            gap = np.average(y[m], weights=weight[m]) - np.average(p[m], weights=weight[m])
            total += weight[m].sum() * abs(gap)
    return float(total / weight.sum())


def evaluate(y: np.ndarray, p: np.ndarray, weight: np.ndarray | None = None) -> dict:
    p = np.clip(p, EPS, 1 - EPS)
    return {
        "n": int(len(y)),
        "positive_rate": float(np.average(y, weights=weight)),
        "log_loss": float(log_loss(y, p, sample_weight=weight, labels=[0, 1])),
        "brier": float(brier_score_loss(y, p, sample_weight=weight)),
        "pr_auc": float(average_precision_score(y, p, sample_weight=weight)),
        "roc_auc": float(roc_auc_score(y, p, sample_weight=weight)),
        "ece": ece(y, p, weight),
    }


def cluster_bootstrap(
    y: np.ndarray, p_a: np.ndarray, p_b: np.ndarray, cluster: np.ndarray,
    n_boot: int = 200, seed: int = 0,
) -> dict:  # fmt: skip
    """95% intervals for (a - b) in log loss and PR-AUC, resampling whole procedures."""
    rng = np.random.default_rng(seed)
    codes, uniques = pd.factorize(cluster)
    pa, pb = np.clip(p_a, EPS, 1 - EPS), np.clip(p_b, EPS, 1 - EPS)
    d_loss, d_ap = [], []
    for _ in range(n_boot):
        w = np.bincount(rng.integers(0, len(uniques), len(uniques)), minlength=len(uniques))[codes]
        m = w > 0
        d_loss.append(
            log_loss(y[m], pa[m], sample_weight=w[m]) - log_loss(y[m], pb[m], sample_weight=w[m])
        )
        d_ap.append(
            average_precision_score(y[m], pa[m], sample_weight=w[m])
            - average_precision_score(y[m], pb[m], sample_weight=w[m])
        )
    out = {}
    for name, d in [("log_loss", d_loss), ("pr_auc", d_ap)]:
        out[name] = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]
    return out
