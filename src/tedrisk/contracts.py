"""Contract notices (the tender announcement) as notice and lot tables, and the link to awards.

Only information published before the award is kept, so it can be used as a model feature.
A lot value or date is used only when its list is as long as the list of lots.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from tedrisk.clean import _num, buyer_country
from tedrisk.profile import first, non_empty


def _day(x: Any) -> str:
    return str(x)[:10] if x else ""


def _aligned(values: Any, k: int) -> list:
    v = non_empty(values)
    if len(v) == k and k > 0:
        return v
    if len(v) == 1 and k > 0:  # one value for the whole notice, shared by its lots
        return v * k
    return [None] * k


def contract_rows(n: dict, countries: list[str] | None = None) -> tuple[dict, list[dict]]:
    ids = [str(x) for x in non_empty(n.get("identifier-lot"))]
    k = len(ids)
    pub = _day(first(n.get("publication-date")))
    est, cur = (
        _aligned(n.get("estimated-value-lot"), k),
        _aligned(n.get("estimated-value-cur-lot"), k),
    )
    dead = _aligned(n.get("deadline-receipt-tender-date-lot"), k)
    nuts = _aligned(n.get("BT-5071-Lot"), k)
    nature = _aligned(n.get("contract-nature-main-lot"), k)
    dur, unit = (
        _aligned(n.get("duration-period-value-lot"), k),
        _aligned(n.get("duration-period-unit-lot"), k),
    )
    fw = _aligned(n.get("framework-agreement-lot"), k)
    crit = [str(x) for x in non_empty(n.get("award-criterion-type-lot"))]
    deadlines = [d for d in (_day(x) for x in dead) if d]
    notice = {
        "publication_number": n.get("publication-number", ""),
        "procedure_id": first(n.get("procedure-identifier")),
        "country": buyer_country(n, countries),
        "buyer_id": first(n.get("buyer-identifier")),
        "published": pub,
        "procedure_type": first(n.get("procedure-type")),
        "n_lots": k,
        "cn_main_cpv": str(first(n.get("classification-cpv"))),
        "n_criteria": len(crit),
        "price_only": bool(crit) and set(crit) == {"price"},
        "has_quality": "quality" in crit,
        "first_deadline": min(deadlines) if deadlines else "",
        "main_activity": first(n.get("main-activity")),
        "legal_basis": first(n.get("legal-basis")),
        "eauction": any(
            x is True or str(x).lower() == "true"
            for x in non_empty(n.get("electronic-auction-lot"))
        ),
        "reserved": any(str(x) != "none" for x in non_empty(n.get("reserved-procurement-lot"))),
        "lots_max_allowed": first(n.get("lots-max-allowed-proc")),
    }
    lots = [
        {
            "publication_number": notice["publication_number"],
            "procedure_id": notice["procedure_id"],
            "lot_id": ids[i],
            "cn_estimated_value": _num(est[i]),
            "cn_currency": cur[i],
            "cn_deadline": _day(dead[i]),
            "cn_nuts": str(nuts[i]) if nuts[i] else "",
            "cn_nature": str(nature[i]) if nature[i] else "",
            "cn_duration": _num(dur[i]),
            "cn_duration_unit": str(unit[i]) if unit[i] else "",
            "cn_framework": str(fw[i]) if fw[i] else "",
        }
        for i in range(k)
    ]
    return notice, lots


def build_contract_tables(notices, countries: list[str] | None = None):
    nrows, lrows = [], []
    for n in notices:
        a, b = contract_rows(n, countries)
        nrows.append(a)
        lrows += b
    cn, cl = pd.DataFrame(nrows), pd.DataFrame(lrows)
    if cn.empty:
        return cn, cl
    # a procedure can be announced more than once (corrections, re-publication): keep the first
    cn = cn.sort_values(["procedure_id", "published", "publication_number"])
    first_pub = cn.drop_duplicates("procedure_id")[["procedure_id", "publication_number"]]
    cl = cl.merge(first_pub, on=["procedure_id", "publication_number"])
    cl = cl.drop_duplicates(["procedure_id", "lot_id"])
    cn = cn.drop_duplicates("procedure_id")
    return cn, cl


def link_lots(lots: pd.DataFrame, notices: pd.DataFrame, cn: pd.DataFrame, cl: pd.DataFrame):
    """Add contract-notice columns to award lots; the two `*_linked` flags say how far it got."""
    df = lots.merge(
        notices[["publication_number", "procedure_id"]], on="publication_number", how="left"
    )
    proc = cn[["procedure_id", "published", "n_lots", "n_criteria", "price_only", "has_quality",
               "first_deadline", "main_activity", "eauction", "reserved", "cn_main_cpv"]].rename(
        columns={"n_lots": "cn_n_lots", "published": "cn_published"})  # fmt: skip
    df = df.merge(proc, on="procedure_id", how="left")
    df["procedure_linked"] = df["cn_published"].notna()
    lot_cols = [c for c in cl.columns if c.startswith("cn_")]
    df = df.merge(
        cl[["procedure_id", "lot_id", *lot_cols]], on=["procedure_id", "lot_id"], how="left"
    )
    df["lot_linked"] = df["procedure_linked"] & df["cn_nuts"].notna()
    return df
