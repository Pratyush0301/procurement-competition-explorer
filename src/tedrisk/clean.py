"""Turn TED award notices (parallel lists from the API) into notice, lot and winner tables.

Alignment rules, validated against the notice XML for one day of notices (see reports/02):
- bid statistics (BT-759 values with BT-760 types) are laid out lot by lot, every lot with the
  same number of statistics; a notice is used only if its lists have that regular shape;
- "tenders received" is the statistic of type `tenders`; if a lot has none, the electronic
  submissions count (`t-esubm`) is used and flagged;
- values are used only where the list length equals the number of lots.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

import pandas as pd

from tedrisk.profile import first, non_empty

COMPETITIVE = {"open", "restricted", "neg-w-call", "comp-dial", "innovation"}


def _num(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v > 0 else None  # -1 and 0 are placeholders for "unknown" in these fields


def _aligned(values: Any, lots: int) -> list:
    v = non_empty(values)
    return v if len(v) == lots and lots > 0 else [None] * lots


def lot_rows(n: dict) -> list[dict]:
    """One row per lot result of an award notice."""
    ids = [str(x) for x in non_empty(n.get("result-lot-identifier"))]
    k = len(ids)
    counts = [str(x) for x in non_empty(n.get("BT-759-LotResult"))]
    types = [str(x) for x in non_empty(n.get("BT-760-LotResult"))]
    status, per = "ok", 0
    if k == 0 or not counts:
        status = "no_stats"
    elif len(counts) != len(types) or len(counts) % k:
        status = "misaligned"
    else:
        per = len(counts) // k
        groups = {tuple(types[i * per : (i + 1) * per]) for i in range(k)}
        if len(groups) > 1:
            status = "misaligned"
    est = _aligned(n.get("estimated-value-lot"), k)
    est_cur = _aligned(n.get("estimated-value-cur-lot"), k)
    res = _aligned(n.get("result-value-lot"), k)
    res_cur = _aligned(n.get("result-value-cur-lot"), k)
    t_lots = [str(x) for x in non_empty(n.get("tender-lot-identifier"))]
    t_vals = non_empty(n.get("tender-value"))
    t_cur = non_empty(n.get("tender-value-cur"))
    t_aligned = len(t_lots) == len(t_vals) and len(t_vals) > 0
    base = {
        "publication_number": n.get("publication-number", ""),
        "align_status": status,
    }
    rows = []
    for i, lot in enumerate(ids):
        stats: dict[str, int] = {}
        if status == "ok":
            for c, t in zip(
                counts[i * per : (i + 1) * per], types[i * per : (i + 1) * per], strict=True
            ):
                if c.isdigit():
                    stats.setdefault(t, int(c))
        if "tenders" in stats:
            received, basis = stats["tenders"], "tenders"
        elif "t-esubm" in stats:
            received, basis = stats["t-esubm"], "t-esubm"
        else:
            received, basis = None, None
        vals = [
            (_num(v), str(t_cur[j]) if j < len(t_cur) else None)
            for j, (lid, v) in enumerate(zip(t_lots, t_vals, strict=False))
            if t_aligned and lid == lot
        ]
        vals = [(v, c) for v, c in vals if v is not None]
        rows.append(
            {
                **base,
                "lot_id": lot,
                "tenders_received": received,
                "bids_basis": basis,
                "sme_tenders": stats.get("t-sme"),
                "estimated_value": _num(est[i]),
                "estimated_currency": est_cur[i],
                "result_value": _num(res[i]),
                "result_currency": res_cur[i],
                "tender_value_min": min((v for v, _ in vals), default=None),
                "tender_value_max": max((v for v, _ in vals), default=None),
                "tender_value_currency": vals[0][1] if vals else None,
                "n_tender_values": len(vals),
            }
        )
    return collapse_lots(rows)


def collapse_lots(rows: list[dict]) -> list[dict]:
    """A lot can be listed more than once (several results for one lot). Keep the first row and
    record how many there were and whether their bid counts disagree."""
    groups: dict[str, list[dict]] = {}
    for r in rows:
        groups.setdefault(r["lot_id"], []).append(r)
    out = []
    for g in groups.values():
        r = dict(g[0])
        r["n_result_rows"] = len(g)
        r["bids_conflict"] = len({x["tenders_received"] for x in g}) > 1
        out.append(r)
    return out


def normalise_name(s: str) -> str:
    s = re.sub(r"[^\w\s]", " ", s.casefold())
    return re.sub(r"\s+", " ", s).strip()


def winner_names(n: dict) -> list[str]:
    """Distinct winner names, in order of appearance, from the first language given."""
    wn = n.get("winner-name")
    if isinstance(wn, dict):
        wn = next(iter(wn.values()), [])
    out: dict[str, None] = {}
    for x in non_empty(wn):
        out.setdefault(str(x).strip())
    return list(out)


def buyer_country(n: dict, countries: list[str] | None) -> str:
    """First buyer country; with several buyers, the first one that is in the pulled set."""
    found = [str(x) for x in non_empty(n.get("buyer-country"))]
    for c in found:
        if countries is None or c in countries:
            return c
    return found[0] if found else ""


def notice_row(n: dict, n_lots: int, countries: list[str] | None = None) -> dict:
    cpv = [str(x) for x in non_empty(n.get("classification-cpv"))]
    division = Counter(c[:2] for c in cpv).most_common(1)
    buyer = n.get("buyer-name")
    if isinstance(buyer, dict):
        buyer = next(iter(buyer.values()), [])
    return {
        "publication_number": n.get("publication-number", ""),
        "publication_date": first(n.get("publication-date"))[:10],
        "country": buyer_country(n, countries),
        "buyer_countries": ",".join(sorted(set(str(x) for x in non_empty(n.get("buyer-country"))))),
        "buyer_name": first(buyer),
        "buyer_id": first(n.get("buyer-identifier")),
        "buyer_legal_type": first(n.get("buyer-legal-type")),
        "procedure_type": first(n.get("procedure-type")),
        "procedure_id": first(n.get("procedure-identifier")),
        "contract_nature": first(n.get("contract-nature-main-proc")),
        "framework": first(n.get("framework-agreement-lot")),
        "cpv_division": division[0][0] if division else "",
        "main_cpv": cpv[0] if cpv else "",
        "n_lots": n_lots,
        "n_winners": len(winner_names(n)),
        "competitive": first(n.get("procedure-type")) in COMPETITIVE,
    }


def build_tables(
    notices, countries: list[str] | None = None
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    nrows, lrows, wrows = [], [], []
    for n in notices:
        lots = lot_rows(n)
        nrows.append(notice_row(n, len(lots), countries))
        lrows += lots
        for name in winner_names(n):
            wrows.append(
                {
                    "publication_number": n.get("publication-number", ""),
                    "country": buyer_country(n, countries),
                    "winner_name": name,
                    "winner_key": normalise_name(name),
                }
            )
    return pd.DataFrame(nrows), pd.DataFrame(lrows), pd.DataFrame(wrows)


def add_flags(lots: pd.DataFrame, notices: pd.DataFrame) -> pd.DataFrame:
    """Join notice attributes and compute the single-bid flag (lots with at least one tender)."""
    keep = ["publication_number", "country", "buyer_name", "procedure_type", "competitive",
            "publication_date", "cpv_division", "contract_nature"]  # fmt: skip
    df = lots.merge(notices[keep], on="publication_number", how="left")
    usable = (df["align_status"] == "ok") & df["tenders_received"].notna()
    df["bids_usable"] = usable & (df["tenders_received"] >= 1)
    df["single_bid"] = (df["tenders_received"] == 1).where(df["bids_usable"])
    return df
