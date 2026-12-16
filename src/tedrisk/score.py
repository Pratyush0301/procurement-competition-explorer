"""Estimate single-bid probability for announced tenders, using the training feature code.

Contract-notice lots are shaped like linked award lots and passed to `features.build`, so serving
and training share every transformation.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from tedrisk import model as md
from tedrisk.features import CATEGORICAL, build

FUTURE = "2999-01-01"  # no award notice yet; only needed to pass the population rule

LABELS = {
    "country": "country", "cpv2": "product division", "cpv3": "product group",
    "procedure_type": "procedure type", "cn_nature": "works, supplies or services",
    "region": "region", "cn_framework": "framework agreement", "main_activity": "buyer's activity",
    "buyer_legal_type": "type of buyer", "log_value_eur": "estimated value",
    "value_missing": "no estimated value given", "duration_months": "contract length",
    "log_lots": "number of lots", "n_criteria": "number of award criteria",
    "price_only": "price as only criterion", "has_quality": "quality criteria",
    "days_to_deadline": "days to the deadline", "eauction": "electronic auction",
    "reserved": "reserved contract", "month": "month of announcement",
    "hist_buyer_n": "buyer's past lots", "hist_buyer_rate": "buyer's past single-bid rate",
    "hist_buyerdiv_n": "buyer's past lots in this category",
    "hist_buyerdiv_rate": "buyer's past single-bid rate in this category",
    "hist_market_n": "past lots in this market",
    "hist_market_rate": "market's past single-bid rate",
}  # fmt: skip


def as_award_lots(cn: pd.DataFrame, cl: pd.DataFrame) -> pd.DataFrame:
    """Lots of the given contract notices, with the columns `features.build` expects."""
    meta = cn.rename(columns={"published": "cn_published", "n_lots": "cn_n_lots"})
    lots = cl[cl["publication_number"].isin(cn["publication_number"])].drop(columns="procedure_id")
    df = lots.merge(meta, on="publication_number")
    df["publication_date"] = FUTURE
    df["bids_usable"] = True
    df["lot_linked"] = True
    df["single_bid"] = False
    df["cpv_division"] = df["cn_main_cpv"].str[:2]
    return df


def features_for(cn, cl, buyers: pd.DataFrame, award_notices, award_lots) -> pd.DataFrame:
    """`buyers`: publication_number, country, buyer_id, buyer_name, buyer_legal_type of `cn`."""
    cols = ["publication_number", "country", "buyer_id", "buyer_name", "buyer_legal_type"]
    notices = pd.concat([award_notices[cols], buyers[cols]], ignore_index=True)
    table, _ = build(as_award_lots(cn, cl), notices, award_lots)
    return table


def predict(table: pd.DataFrame, booster, calibrator, vocab, features: list[str], top: int = 5):
    """Calibrated probability per lot and the largest contributions (in log-odds)."""
    x = md.encode(table, vocab, features)
    prob = calibrator.predict(booster.predict(x))
    contrib = booster.predict(x, pred_contrib=True)[:, :-1]
    order = np.argsort(-np.abs(contrib), axis=1)[:, :top]
    drivers = []
    for i, cols in enumerate(order):
        items = []
        for j in cols:
            f = features[j]
            value = table[f].iloc[i]
            if f in CATEGORICAL:
                shown = str(value) or "not given"
            elif pd.isna(value):
                shown = "not given"
            elif f.startswith("hist_") and f.endswith("_n") or f == "log_lots":
                shown = str(int(round(float(np.expm1(value)))))
            elif f == "log_value_eur":
                shown = f"EUR {10**value:,.0f}"
            elif f.endswith("_rate"):
                shown = f"{value:.0%}"
            else:
                shown = f"{value:g}"
            items.append(
                {
                    "factor": LABELS[f],
                    "value": shown,
                    "effect": "raises" if contrib[i, j] > 0 else "lowers",
                    "log_odds": round(float(contrib[i, j]), 3),
                }
            )
        drivers.append(items)
    return prob, drivers
