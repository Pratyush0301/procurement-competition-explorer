"""Milestone 3b: compute descriptive indicators on train and tune months and write the tables."""

import pandas as pd

from tedrisk import indicators as ind
from tedrisk.config import load_config, resolve

cfg = load_config()
split = cfg["split"]
wh = resolve(cfg["paths"]["processed"]) / "warehouse"
out = resolve(cfg["paths"]["processed"]) / "indicators"
out.mkdir(parents=True, exist_ok=True)

notices = ind.analysis_frame(pd.read_parquet(wh / "notices.parquet"), split)
lots = ind.analysis_frame(pd.read_parquet(wh / "lots.parquet"), split)
winners = pd.read_parquet(wh / "winners.parquet")
winners = winners[winners["publication_number"].isin(notices["publication_number"])]

notices["buyer"] = (
    notices["country"]
    + ":"
    + notices["buyer_id"].where(notices["buyer_id"] != "", notices["buyer_name"])
)
buyer_of = notices.set_index("publication_number")["buyer"]
lots["buyer"] = lots["publication_number"].map(buyer_of)
lots["division"] = lots["cpv_division"]
lots["period"] = lots["publication_date"].map(lambda d: ind.period_of(d, split))
notices["division"] = notices["cpv_division"]
notices["period"] = notices["publication_date"].map(lambda d: ind.period_of(d, split))
assert set(lots["period"]) <= {"train", "tune"}

usable = lots[lots["bids_usable"] & lots["competitive"]].copy()
usable["single"] = usable["single_bid"].astype(bool)
nocall = notices[notices["procedure_type"] != ""].copy()
nocall["no_call"] = nocall["procedure_type"] == "neg-wo-call"

tables = {
    "single_country": ind.rate_table(usable, ["country"], "single", ind.MIN_LOTS),
    "single_country_basis": ind.rate_table(
        usable, ["country", "bids_basis"], "single", ind.MIN_LOTS
    ),
    "single_country_division": ind.rate_table(
        usable, ["country", "division"], "single", ind.MIN_LOTS, peers=["country"]
    ),
    "single_country_nature": ind.rate_table(
        usable, ["country", "contract_nature"], "single", ind.MIN_LOTS
    ),
    "single_country_month": ind.rate_table(
        usable.assign(month=usable["publication_date"].str[:7]), ["country", "month"], "single", 1
    ),
    "single_buyer_division": ind.rate_table(
        usable,
        ["country", "division", "buyer"],
        "single",
        ind.MIN_LOTS,
        peers=["country", "division"],
    ),
    "nocall_country": ind.rate_table(nocall, ["country"], "no_call", ind.MIN_NOTICES),
    "nocall_country_division": ind.rate_table(
        nocall, ["country", "division"], "no_call", ind.MIN_LOTS, peers=["country"]
    ),
}
pairs = winners.merge(notices[["publication_number", "buyer", "division"]], on="publication_number")
pairs["country"] = pairs["buyer"].str[:3]
tables["supplier_buyer_division"] = ind.concentration(pairs, ["country", "division", "buyer"])
tables["supplier_country_division"] = ind.concentration(pairs, ["country", "division"])

sme = usable[(usable["bids_basis"] == "tenders") & usable["sme_tenders"].notna()]
sme_t = (
    sme.groupby("country")
    .agg(lots=("lot_id", "count"), sme=("sme_tenders", "sum"), total=("tenders_received", "sum"))
    .reset_index()
)
sme_t["sme_bid_share"] = sme_t["sme"] / sme_t["total"]
tables["sme_country"] = sme_t
tables["persistence"] = pd.DataFrame(
    [
        {"country": c, **ind.persistence(g, "buyer", "single", "2025-10-01")}
        for c, g in usable.groupby("country")
    ]
)
# Sensitivity: lots are not independent (a notice can hold hundreds of lots), so also report the
# share per notice (mean of notice-level shares), and the share without CPV division 33
# (medical equipment and pharmaceuticals), which dominates Poland.
per_notice = usable.groupby(["country", "publication_number"])["single"].mean().reset_index()
sens = (
    per_notice.groupby("country")["single"]
    .agg(notice_weighted="mean", notices="count")
    .reset_index()
)
no33 = (
    usable[usable["division"] != "33"]
    .groupby("country")["single"]
    .agg(no_div33="mean", lots_no33="count")
)
sens = sens.merge(no33.reset_index(), on="country")
lots_per = (
    usable.groupby(["country", "publication_number"])
    .size()
    .groupby("country")
    .agg(median_lots_per_notice="median", p95_lots_per_notice=lambda x: x.quantile(0.95))
)
tables["single_sensitivity"] = sens.merge(lots_per.reset_index(), on="country")
usable["single_adj"] = usable["single"].astype(float) - usable.groupby(["country", "division"])[
    "single"
].transform("mean")
tables["persistence_adjusted"] = pd.DataFrame(
    [
        {"country": c, **ind.persistence(g, "buyer", "single_adj", "2025-10-01")}
        for c, g in usable.groupby("country")
    ]
)
for name, t in tables.items():
    t.to_parquet(out / f"{name}.parquet")
    print(name, t.shape)
