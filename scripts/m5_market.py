"""Milestone 5: supplier networks, segment statistics, open tenders, backtest and checks.

Award data: train and tune months only (test stays untouched until Milestone 6). Open tenders come
from contract notices, which contain no outcomes.
"""

import json

import pandas as pd

from tedrisk import indicators as ind
from tedrisk import market as mk
from tedrisk.config import load_config, resolve
from tedrisk.features import buyer_key

cfg = load_config()
split, M = cfg["split"], cfg["market"]
wh = resolve(cfg["paths"]["processed"]) / "warehouse"
out = resolve(cfg["paths"]["processed"]) / "market"
out.mkdir(parents=True, exist_ok=True)

notices = ind.analysis_frame(pd.read_parquet(wh / "notices.parquet"), split)
notices["buyer"] = buyer_key(notices)
info = notices.set_index("publication_number")
lots = ind.analysis_frame(pd.read_parquet(wh / "lots_linked.parquet"), split)
main = lots["publication_number"].map(info["main_cpv"]).fillna("")
lots["cpv2"], lots["cpv3"] = main.str[:2], main.str[:3]
lots["region"] = lots["cn_nuts"].fillna("").str[:3]
lots["value_eur"] = mk.to_eur(lots["cn_estimated_value"], lots["cn_currency"]).fillna(
    mk.to_eur(lots["estimated_value"], lots["estimated_currency"])
)
comp = lots[lots["competitive"] & (lots["align_status"] == "ok") & lots["tenders_received"].notna()]

levels = {" x ".join(k): mk.segment_stats(comp, list(k)) for k in mk.SEGMENT_LEVELS}
for name, table in levels.items():
    table.to_parquet(out / f"segments_{name.replace(' x ', '_')}.parquet")

# Supplier networks per country and CPV division, and the largest company suppliers in each.
winners = pd.read_parquet(wh / "winners.parquet")
pairs = winners.merge(
    notices[["publication_number", "buyer", "cpv_division"]], on="publication_number"
).rename(columns={"cpv_division": "cpv2"})
network = mk.supplier_network(pairs, ["country", "cpv2"])
network.to_parquet(out / "supplier_network.parquet")
firms = pairs[pairs["winner_key"].map(mk.is_company)]
top = (
    firms.drop_duplicates(["country", "cpv2", "publication_number", "winner_key"])
    .groupby(["country", "cpv2", "winner_key"])
    .agg(name=("winner_name", "first"), notices=("publication_number", "size"), buyers=("buyer", "nunique"))
    .reset_index()
    .sort_values(["country", "cpv2", "notices"], ascending=[True, True, False])
    .groupby(["country", "cpv2"])
    .head(5)
)  # fmt: skip
top.to_parquet(out / "top_suppliers.parquet")

# Open tenders, matched to the most specific segment of past awards.
cn = pd.read_parquet(wh / "contract_notices.parquet")
cl = pd.read_parquet(wh / "contract_lots.parquet")
all_awards = pd.read_parquet(wh / "notices.parquet", columns=["procedure_id"])
open_t = cn[
    (cn["first_deadline"] >= str(M["as_of"]))
    & cn["procedure_type"].isin(["open", "restricted"])
    & ~cn["procedure_id"].isin(set(all_awards["procedure_id"]))
    & cn["country"].isin(cfg["full_pull"]["countries"])
].copy()
# Drop rolling systems and placeholder dates: deadline near, and not far after the announcement.
deadline = pd.to_datetime(open_t["first_deadline"], errors="coerce")
window = (deadline - pd.to_datetime(open_t["published"])).dt.days
ahead = (deadline - pd.Timestamp(str(M["as_of"]))).dt.days
ordinary = (ahead <= M["max_days"]) & (window <= M["max_days"])
dropped_long = int((~ordinary).sum())
open_t = open_t[ordinary].copy()
region = (
    cl[cl["cn_nuts"] != ""].drop_duplicates("procedure_id").set_index("procedure_id")["cn_nuts"]
)
open_t["region"] = open_t["procedure_id"].map(region).fillna("").str[:3]
open_t["cpv2"] = open_t["cn_main_cpv"].str[:2]
open_t["cpv3"] = open_t["cn_main_cpv"].str[:3]
open_t = mk.match_segments(open_t.reset_index(drop=True), levels)
open_t = open_t.sort_values(
    ["country", "single_share", "median_tenders", "first_deadline"],
    ascending=[True, False, True, True],
)
open_t.to_parquet(out / "open_tenders.parquet")

# Backtest: rank segments on train months, look at what happened in tune months.
period = comp["publication_date"].map(lambda d: ind.period_of(d, split))
early, late = comp[period == "train"], comp[period == "tune"]
checks = {"backtest": {}, "stability": {}, "basis": {}}
for keys in (["country", "cpv3"], ["country", "cpv3", "region"]):
    name = " x ".join(keys)
    bt = mk.backtest(early, late, keys)
    checks["backtest"][name] = bt.to_dict("records")
    checks.setdefault("backtest_by_country", {})[name] = {
        c: mk.backtest(early[early["country"] == c], late[late["country"] == c], keys).to_dict(
            "records"
        )
        for c in cfg["full_pull"]["countries"]
    }
    a, b = mk.segment_stats(early, keys), mk.segment_stats(late, keys)
    j = a[a["reportable"]].merge(b[b["reportable"]], on=keys, suffixes=("_a", "_b"))
    checks["stability"][name] = {
        "segments": len(j),
        "spearman": float(j["single_share_a"].corr(j["single_share_b"], method="spearman")),
        "by_country": {
            c: float(g["single_share_a"].corr(g["single_share_b"], method="spearman"))
            for c, g in j.groupby("country")
        },
    }
    full = levels[name]
    strict = mk.segment_stats(comp[comp["bids_basis"] != "t-esubm"], keys)
    k = full[full["reportable"]].merge(strict[strict["reportable"]], on=keys, suffixes=("", "_t"))
    checks["basis"][name] = {
        "segments": len(k),
        "spearman": float(k["single_share"].corr(k["single_share_t"], method="spearman")),
        "median_abs_gap": float((k["single_share"] - k["single_share_t"]).abs().median()),
    }

checks["segments"] = {
    n: {"all": len(t), "reportable": int(t["reportable"].sum())} for n, t in levels.items()
}
matched = open_t["segment_level"].replace("", "no segment").value_counts()
checks["open"] = {
    "total": len(open_t),
    "dropped_long_running": dropped_long,
    "by_country": open_t["country"].value_counts().to_dict(),
    "matched": matched.to_dict(),
}
rep = levels["country x cpv3"]
checks["coverage"] = {
    "value_share": float(comp["value_eur"].notna().mean()),
    "company_name_share": float(pairs["winner_key"].map(mk.is_company).mean()),
    "company_by_country": pairs.assign(c=pairs["winner_key"].map(mk.is_company))
    .groupby("country")["c"].mean().to_dict(),
}  # fmt: skip
(out / "m5_checks.json").write_text(json.dumps(checks, indent=1), encoding="utf-8")

# A sample of flagged buyer groups for a person to read; nothing here has been reviewed.
flags = pd.read_parquet(
    resolve(cfg["paths"]["processed"]) / "indicators" / "single_buyer_division.parquet"
)
flags = flags[flags["vs_peers"] == "above peers"].sample(
    M["review_sample"], random_state=cfg["seed"]
)
single = comp[(comp["tenders_received"] == 1)].copy()
single["buyer"] = single["publication_number"].map(info["buyer"])
single["division"] = single["publication_number"].map(info["cpv_division"])
names = notices.drop_duplicates("buyer").set_index("buyer")["buyer_name"]
S = ["# Review sample: buyer groups flagged \"above peers\"", "",
     "**Not reviewed.** A random sample for a person to read against the original notices. For each "
     "row, ask: is the single-bid flag right (one tender in the notice), and is there an obvious "
     "reason (one possible supplier, small niche, framework call-off)?", ""]  # fmt: skip
for _, r in flags.iterrows():
    ex = single[(single["buyer"] == r["buyer"]) & (single["division"] == r["division"])]
    links = ex["publication_number"].drop_duplicates().head(3)
    S += [f"## {names.get(r['buyer'], r['buyer'])} ({r['country']}, CPV {r['division']})",
          f"Single-bid {r['k']}/{r['n']} lots ({r['rate']:.0%}); peers {r['peer_rate']:.0%}.",
          "Examples: " + ", ".join(f"[{p}](https://ted.europa.eu/en/notice/-/detail/{p})" for p in links),
          "Verdict: ", ""]  # fmt: skip
(resolve(cfg["paths"]["reports"]) / "05_review_sample.md").write_text(
    "\n".join(S), encoding="utf-8"
)
print(json.dumps(checks, indent=1))
