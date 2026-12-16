"""Descriptive risk indicators with sample sizes, intervals and peer comparison.

Definitions are written down in docs/02_indicator_definitions.md. Test months are removed by
`analysis_frame` so that descriptive work cannot touch them.
"""

from __future__ import annotations

import math

import pandas as pd

MIN_LOTS = 30
MIN_NOTICES = 20
Z = 1.96


def wilson(k: float, n: float, z: float = Z) -> tuple[float, float]:
    """Wilson score interval for a proportion k/n."""
    if n <= 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def analysis_frame(
    df: pd.DataFrame, split: dict, date_col: str = "publication_date"
) -> pd.DataFrame:
    """Keep only train and tune months. Fails loudly if any test month is left."""
    last_tune = str(split["tune"][1])
    out = df[df[date_col].str[:10] <= last_tune]
    if out.empty or (out[date_col].str[:10] >= str(split["test"][0])).any():
        raise ValueError("analysis frame is empty or contains test months")
    return out


def period_of(date: str, split: dict) -> str:
    d = date[:10]
    for name in ("train", "tune", "test"):
        lo, hi = (str(x) for x in split[name])
        if lo <= d <= hi:
            return name
    return "outside"


def rate_table(
    df: pd.DataFrame, by: list[str], flag: str, min_n: int, peers: list[str] | None = None
) -> pd.DataFrame:
    """Share of rows with `flag` true, per group, with interval, display rule and peer gap.

    `peers` names the columns that define the peer group (a subset of `by`); the peer rate
    excludes the group's own rows.
    """
    g = df.groupby(by)[flag].agg(k="sum", n="count").reset_index()
    g["k"] = g["k"].astype(int)
    g["rate"] = g["k"] / g["n"]
    ci = [wilson(k, n) for k, n in zip(g["k"], g["n"], strict=True)]
    g["lo"], g["hi"] = [c[0] for c in ci], [c[1] for c in ci]
    g["reportable"] = g["n"] >= min_n
    if peers:
        tot = g.groupby(peers)[["k", "n"]].transform("sum")
        g["peer_n"] = tot["n"] - g["n"]
        g["peer_rate"] = (tot["k"] - g["k"]) / g["peer_n"].where(g["peer_n"] > 0)
        g["vs_peers"] = "not enough data"
        ok = g["reportable"] & g["peer_n"].ge(min_n)
        g.loc[ok, "vs_peers"] = "in line"
        g.loc[ok & (g["lo"] > g["peer_rate"]), "vs_peers"] = "above peers"
        g.loc[ok & (g["hi"] < g["peer_rate"]), "vs_peers"] = "below peers"
    return g


def concentration(
    pairs: pd.DataFrame, by: list[str], min_notices: int = MIN_NOTICES
) -> pd.DataFrame:
    """Supplier concentration per group from winner-notice pairs (columns: by, notice, winner)."""
    pairs = pairs.drop_duplicates([*by, "publication_number", "winner_key"])
    per = pairs.groupby([*by, "winner_key"]).size().rename("wins").reset_index()
    tot = per.groupby(by)["wins"].agg(pairs="sum", suppliers="count", top="max").reset_index()
    per = per.merge(tot[[*by, "pairs"]], on=by)
    per["sq"] = (per["wins"] / per["pairs"]) ** 2
    per["repeat_pairs"] = per["wins"].where(per["wins"] >= 3, 0)
    agg = per.groupby(by).agg(hhi=("sq", "sum"), repeat_pairs=("repeat_pairs", "sum")).reset_index()
    notices = pairs.groupby(by)["publication_number"].nunique().rename("notices").reset_index()
    out = tot.merge(agg, on=by).merge(notices, on=by)
    out["top_share"] = out["top"] / out["notices"]
    out["repeat_share"] = out["repeat_pairs"] / out["pairs"]
    out["reportable"] = out["notices"] >= min_notices
    return out.drop(columns=["top", "repeat_pairs"])


def persistence(df: pd.DataFrame, buyer: str, flag: str, cut: str, min_n: int = 10) -> dict:
    """Spearman correlation of buyers' rates before and after `cut` (a date string)."""
    early = df[df["publication_date"].str[:10] < cut]
    late = df[df["publication_date"].str[:10] >= cut]
    a = early.groupby(buyer)[flag].agg(rate="mean", n="count")
    b = late.groupby(buyer)[flag].agg(rate="mean", n="count")
    j = a.merge(b, left_index=True, right_index=True, suffixes=("_early", "_late"))
    j = j[(j["n_early"] >= min_n) & (j["n_late"] >= min_n)]
    rho = j["rate_early"].corr(j["rate_late"], method="spearman") if len(j) > 2 else math.nan
    return {"buyers": len(j), "spearman": rho}
