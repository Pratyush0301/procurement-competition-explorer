"""Pre-award features for the single-bid model (protocol: docs/03_model_protocol.md).

History is computed only from award notices published strictly before the announcement date.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

PLN_TO_EUR = 0.23
SHRINK = 20.0
MODEL_PROCEDURES = ("open", "restricted")

CATEGORICAL = [
    "country", "cpv2", "cpv3", "procedure_type", "cn_nature", "region", "cn_framework",
    "main_activity", "buyer_legal_type",
]  # fmt: skip
HISTORY = [
    "hist_buyer_n", "hist_buyer_rate", "hist_buyerdiv_n", "hist_buyerdiv_rate",
    "hist_market_n", "hist_market_rate",
]  # fmt: skip
NUMERIC = [
    "log_value_eur", "value_missing", "duration_months", "log_lots", "n_criteria", "price_only",
    "has_quality", "days_to_deadline", "eauction", "reserved", "month", *HISTORY,
]  # fmt: skip
GROUPS = {
    "buyer history": HISTORY[:4],
    "market history": HISTORY[4:],
    "category": ["cpv2", "cpv3"],
    "country and region": ["country", "region"],
    "buyer type": ["main_activity", "buyer_legal_type"],
    "tender design": [
        "procedure_type",
        "cn_nature",
        "cn_framework",
        "log_lots",
        "n_criteria",
        "price_only",
        "has_quality",
        "days_to_deadline",
        "eauction",
        "reserved",
        "duration_months",
    ],  # fmt: skip
    "value": ["log_value_eur", "value_missing"],
    "season": ["month"],
}


def buyer_key(notices: pd.DataFrame) -> pd.Series:
    ident = notices["buyer_id"].where(notices["buyer_id"] != "", notices["buyer_name"])
    return notices["country"] + ":" + ident


def _date(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s.astype(str).str[:10].replace("", None)).astype("datetime64[ns]")


def asof_counts(rows: pd.DataFrame, events: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """For each row, lots and single bids among events with the same keys and date < row asof."""
    daily = events.groupby([*keys, "date"])["single"].agg(k="sum", n="count").reset_index()
    daily = daily.sort_values("date", kind="stable")
    daily[["k", "n"]] = daily.groupby(keys)[["k", "n"]].cumsum()
    left = rows[[*keys, "asof"]].assign(_row=np.arange(len(rows))).sort_values("asof")
    out = pd.merge_asof(
        left, daily, left_on="asof", right_on="date", by=keys,
        direction="backward", allow_exact_matches=False,
    ).sort_values("_row")  # fmt: skip
    return pd.DataFrame(
        {"k": out["k"].fillna(0).to_numpy(float), "n": out["n"].fillna(0).to_numpy(float)},
        index=rows.index,
    )


def add_history(rows: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """rows: asof, country, cpv2, buyer. events: date, single, country, cpv2, buyer."""
    c = asof_counts(rows, events, ["country"])
    base = c["k"] / c["n"].where(c["n"] > 0)
    m = asof_counts(rows, events, ["country", "cpv2"])
    market = (m["k"] + SHRINK * base) / (m["n"] + SHRINK)
    out = rows.copy()
    out["hist_market_n"], out["hist_market_rate"] = np.log1p(m["n"]), market
    for name, keys in [("buyer", ["buyer"]), ("buyerdiv", ["buyer", "cpv2"])]:
        h = asof_counts(rows, events, keys)
        out[f"hist_{name}_n"] = np.log1p(h["n"])
        out[f"hist_{name}_rate"] = (h["k"] + SHRINK * market) / (h["n"] + SHRINK)
    return out


def population(linked: pd.DataFrame) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    """Apply the protocol's inclusion rules and report how many lots remain after each."""
    funnel = [("award lots", len(linked))]
    df = linked[linked["procedure_type"].isin(MODEL_PROCEDURES)]
    funnel.append(("open or restricted procedure", len(df)))
    df = df[df["bids_usable"]]
    funnel.append(("usable bid count of at least one", len(df)))
    df = df[df["lot_linked"]]
    funnel.append(("linked to a contract notice", len(df)))
    df = df[df["cn_published"] < df["publication_date"].str[:10]]
    funnel.append(("announced before the award notice", len(df)))
    return df, funnel


def build(
    linked: pd.DataFrame, notices: pd.DataFrame, lots: pd.DataFrame
) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    """Feature table with target `y` for the model population."""
    notices = notices.assign(buyer=buyer_key(notices))
    info = notices.set_index("publication_number")
    ev = lots[lots["bids_usable"] & lots["competitive"]]
    events = pd.DataFrame(
        {
            "date": _date(ev["publication_date"]),
            "single": ev["single_bid"].astype(bool),
            "country": ev["country"],
            "cpv2": ev["cpv_division"],
            "buyer": ev["publication_number"].map(info["buyer"]),
        }
    )
    df, funnel = population(linked)
    df = df.reset_index(drop=True)
    df["asof"] = _date(df["cn_published"])
    df["buyer"] = df["publication_number"].map(info["buyer"])
    df["buyer_legal_type"] = df["publication_number"].map(info["buyer_legal_type"])
    cpv = df["cn_main_cpv"].fillna("").astype(str)
    df["cpv2"] = cpv.str[:2].where(cpv != "", df["cpv_division"])
    df["cpv3"] = cpv.str[:3]
    df["region"] = df["cn_nuts"].fillna("").str[:3]
    rate = df["cn_currency"].map({"EUR": 1.0, "PLN": PLN_TO_EUR})
    value = pd.to_numeric(df["cn_estimated_value"], errors="coerce") * rate.astype(float)
    df["log_value_eur"] = np.log10(value.where(value > 0))
    df["value_missing"] = df["log_value_eur"].isna().astype(int)
    per = df["cn_duration_unit"].map({"DAY": 1 / 30.4, "WEEK": 7 / 30.4, "MONTH": 1, "YEAR": 12})
    df["duration_months"] = pd.to_numeric(df["cn_duration"], errors="coerce") * per.astype(float)
    df["log_lots"] = np.log1p(df["cn_n_lots"].astype(float))
    days = (_date(df["cn_deadline"]) - df["asof"]).dt.days
    df["days_to_deadline"] = days.where(days >= 0)
    df["month"] = df["asof"].dt.month
    for c in ("price_only", "has_quality", "eauction", "reserved"):
        df[c] = df[c].astype(bool).astype(int)
    df["n_criteria"] = df["n_criteria"].astype(float)
    df = add_history(df, events)
    df["y"] = df["single_bid"].astype(bool).astype(int)
    for c in CATEGORICAL:
        df[c] = df[c].fillna("").astype(str)
    keep = ["publication_number", "procedure_id", "lot_id", "publication_date", "asof", "y"]
    return df[[*keep, *CATEGORICAL, *NUMERIC]], funnel
