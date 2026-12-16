"""Completeness metrics for TED award notices (lot-level approximations, see notes)."""

from __future__ import annotations

from typing import Any

import pandas as pd

COMPETITIVE = {"open", "restricted", "neg-w-call", "comp-dial", "innovation", "oth-single"}


def as_list(v: Any) -> list:
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def non_empty(v: Any) -> list:
    return [x for x in as_list(v) if x not in (None, "", [], {})]


def first(v: Any, default: str = "") -> str:
    items = non_empty(v)
    return str(items[0]) if items else default


def notice_row(n: dict) -> dict:
    """One row per notice. Lot results are counted from the lot identifiers of the results;
    other fields are compared with that count and capped at 1, because the API returns
    parallel lists whose alignment with lots is only approximate."""
    lots = max(len(non_empty(n.get("result-lot-identifier"))), 1)
    bids = [str(x) for x in non_empty(n.get("BT-759-LotResult"))]
    numeric = [int(b) for b in bids if b.isdigit()]
    return {
        "publication_number": n.get("publication-number", ""),
        "country": first(n.get("buyer-country")),
        "date": first(n.get("publication-date"))[:10],
        "lots": lots,
        "bids_known": min(len(numeric), lots),
        "single_bid": min(sum(b == 1 for b in numeric), lots),
        "winner_named": min(len(non_empty(n.get("winner-name"))), lots),
        "winner_size": min(len(non_empty(n.get("winner-size"))), lots),
        "value_known": min(
            max(len(non_empty(n.get("tender-value"))), len(non_empty(n.get("result-value-lot")))),
            lots,
        ),
        "estimate_known": min(len(non_empty(n.get("estimated-value-lot"))), lots),
        "eforms": bool(non_empty(n.get("customization-id"))),
        "competitive": first(n.get("procedure-type")) in COMPETITIVE,
        "buyer_named": bool(non_empty(n.get("buyer-name"))),
        "cpv_known": bool(non_empty(n.get("classification-cpv"))),
    }


def summarise(rows: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Shares are over lot results, except the notice-level flags (eforms, competitive...)."""
    g = rows.groupby(by)
    out = pd.DataFrame(
        {
            "notices": g.size(),
            "lots": g["lots"].sum(),
            "bids_known": g["bids_known"].sum() / g["lots"].sum(),
            "single_bid": g["single_bid"].sum() / g["bids_known"].sum().where(lambda s: s > 0),
            "winner_named": g["winner_named"].sum() / g["lots"].sum(),
            "winner_size": g["winner_size"].sum() / g["lots"].sum(),
            "value_known": g["value_known"].sum() / g["lots"].sum(),
            "estimate_known": g["estimate_known"].sum() / g["lots"].sum(),
            "eforms": g["eforms"].mean(),
            "competitive": g["competitive"].mean(),
        }
    )
    return out.reset_index()
