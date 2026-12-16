"""Supplier markets and the opportunity view: networks, segment statistics, open tenders.

Segments are country x CPV group (x region). All statistics describe published award notices;
thin past competition is a guide for a bidder, not a recommendation and not a finding.
"""

from __future__ import annotations

import re

import pandas as pd

from tedrisk.features import PLN_TO_EUR
from tedrisk.indicators import wilson

MIN_LOTS = 30
MIN_NOTICES = 10
SEGMENT_LEVELS = (
    ["country", "cpv3", "region"],
    ["country", "cpv3"],
    ["country", "cpv2"],
)

# Legal-form markers as whole words of a normalised name. Sole traders (e.K.) and civil-law
# partnerships (GbR) are left out on purpose: their names are usually people's names.
_COMPANY = re.compile(
    r"(?<!\w)(gmbh|ggmbh|mbh|ag|kg|kgaa|ohg|se|ug|eg|e v|sa|s a|sas|sasu|sarl|s a r l|eurl|snc|"
    r"scop|sp z o o|sp j|sp k|spółka|ltd|limited|bv|b v|nv|n v|s r o|a s|s r l|srl|s p a|spa|ab)"
    r"(?!\w)"
)


def is_company(name_key: str) -> bool:
    """True if a normalised winner name carries a legal-form marker (heuristic for display)."""
    return bool(_COMPANY.search(name_key))


def supplier_network(pairs: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Describe the buyer-supplier graph of each market from (buyer, notice, winner) rows."""
    pairs = pairs.drop_duplicates([*by, "buyer", "publication_number", "winner_key"])
    edges = pairs.groupby([*by, "buyer", "winner_key"]).size().rename("notices").reset_index()
    suppliers = edges.groupby([*by, "winner_key"])["notices"].agg(wins="sum", buyers="count")
    suppliers = suppliers.reset_index()
    total = suppliers.groupby(by)["wins"].transform("sum")
    suppliers["share"] = suppliers["wins"] / total
    ranked = suppliers.sort_values(
        [*by, "wins", "winner_key"], ascending=[True] * len(by) + [False, True]
    )
    out = suppliers.groupby(by).agg(
        suppliers=("winner_key", "count"),
        pairs=("wins", "sum"),
        hhi=("share", lambda s: float((s**2).sum())),
        one_buyer_share=("buyers", lambda s: float((s == 1).mean())),
    )
    out["top5_share"] = ranked.groupby(by).head(5).groupby(by)["share"].sum()
    g = edges.groupby(by)
    out["buyers"] = g["buyer"].nunique()
    out["edges"] = g.size()
    repeat = edges.assign(rep=edges["notices"].where(edges["notices"] >= 3, 0))
    out["repeat_share"] = repeat.groupby(by)["rep"].sum() / g["notices"].sum()
    return out.reset_index()


def to_eur(value: pd.Series, currency: pd.Series) -> pd.Series:
    rate = currency.map({"EUR": 1.0, "PLN": PLN_TO_EUR}).astype(float)
    v = pd.to_numeric(value, errors="coerce") * rate
    return v.where(v > 0)


def segment_stats(lots: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Competition in each segment; `lots` are competitive lots with a usable or zero bid count."""
    lots = lots[lots[by].ne("").all(axis=1)]
    used = lots[lots["tenders_received"] >= 1]
    g = used.groupby(by)
    out = g.agg(
        lots=("tenders_received", "size"),
        notices=("publication_number", "nunique"),
        single=("tenders_received", lambda s: int((s == 1).sum())),
        median_tenders=("tenders_received", "median"),
        median_value_eur=("value_eur", "median"),
        value_n=("value_eur", "count"),
    )
    sme = used[(used["bids_basis"] == "tenders") & used["sme_tenders"].notna()].groupby(by)
    out["sme_share"] = sme["sme_tenders"].sum() / sme["tenders_received"].sum()
    out["no_tender_share"] = lots.groupby(by)["tenders_received"].agg(
        lambda s: float((s == 0).mean())
    )
    out["single_share"] = out["single"] / out["lots"]
    ci = [wilson(k, n) for k, n in zip(out["single"], out["lots"], strict=True)]
    out["lo"], out["hi"] = [c[0] for c in ci], [c[1] for c in ci]
    out["reportable"] = (out["lots"] >= MIN_LOTS) & (out["notices"] >= MIN_NOTICES)
    return out.reset_index()


def open_tenders(
    cn: pd.DataFrame,
    cl: pd.DataFrame,
    awarded: set,
    countries: list[str],
    as_of: str,
    max_days: int,
) -> tuple[pd.DataFrame, int]:
    """Announced open or restricted tenders still open on `as_of`, without rolling systems."""
    df = cn[
        (cn["first_deadline"] >= as_of)
        & cn["procedure_type"].isin(["open", "restricted"])
        & ~cn["procedure_id"].isin(awarded)
        & cn["country"].isin(countries)
    ]
    deadline = pd.to_datetime(df["first_deadline"], errors="coerce")
    window = (deadline - pd.to_datetime(df["published"])).dt.days
    ahead = (deadline - pd.Timestamp(as_of)).dt.days
    ordinary = (ahead <= max_days) & (window <= max_days)
    dropped = int((~ordinary).sum())
    df = df[ordinary].copy()
    nuts = cl[cl["cn_nuts"] != ""].drop_duplicates("procedure_id")
    df["region"] = df["procedure_id"].map(nuts.set_index("procedure_id")["cn_nuts"])
    df["region"] = df["region"].fillna("").str[:3]
    df["cpv2"] = df["cn_main_cpv"].str[:2]
    df["cpv3"] = df["cn_main_cpv"].str[:3]
    return df.reset_index(drop=True), dropped


def match_segments(open_tenders: pd.DataFrame, levels: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Attach to each open tender the most specific reportable segment of past awards."""
    cols = ["lots", "notices", "single_share", "lo", "hi", "median_tenders", "sme_share",
            "median_value_eur", "value_n"]  # fmt: skip
    out = open_tenders.copy()
    out["segment_level"] = ""
    for c in cols:
        out[c] = float("nan")
    for keys in SEGMENT_LEVELS:
        name = " x ".join(keys)
        seg = levels[name]
        seg = seg[seg["reportable"]][[*keys, *cols]]
        hit = out.loc[out["segment_level"] == "", keys]
        found = hit.reset_index().merge(seg, on=keys, how="inner").set_index("index")
        out.loc[found.index, cols] = found[cols].astype(float)
        out.loc[found.index, "segment_level"] = name
    return out


def backtest(
    early: pd.DataFrame, late: pd.DataFrame, by: list[str], bands: int = 5
) -> pd.DataFrame:
    """Does a segment's past single-bid share predict later lots? Observed late share per band."""
    seg = segment_stats(early, by)
    seg = seg[seg["reportable"]][[*by, "single_share"]]
    used = late[late["tenders_received"] >= 1].merge(seg, on=by, how="inner")
    used["band"] = pd.qcut(used["single_share"], bands, labels=False, duplicates="drop") + 1
    used["single_later"] = used["tenders_received"] == 1
    return used.groupby("band").agg(
        past_share=("single_share", "mean"),
        later_share=("single_later", "mean"),
        later_lots=("single_later", "size"),
    ).reset_index()  # fmt: skip
