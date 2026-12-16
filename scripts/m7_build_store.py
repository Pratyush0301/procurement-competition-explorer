"""Milestone 7: build the compact tables the API serves (all months, after the final test)."""

import hashlib
import json
import pickle

import lightgbm as lgb
import numpy as np
import pandas as pd

from tedrisk import indicators as ind
from tedrisk import market as mk
from tedrisk import model as md
from tedrisk import score
from tedrisk.config import load_config, resolve
from tedrisk.cpv import label
from tedrisk.features import build, buyer_key

cfg = load_config()
split, M, countries = cfg["split"], cfg["market"], cfg["full_pull"]["countries"]
wh = resolve(cfg["paths"]["processed"]) / "warehouse"
models = resolve(cfg["paths"]["processed"]) / "models"
out = resolve(cfg["serving"]["dir"])
out.mkdir(parents=True, exist_ok=True)

notices = pd.read_parquet(wh / "notices.parquet")
lots = pd.read_parquet(wh / "lots.parquet")
linked = pd.read_parquet(wh / "lots_linked.parquet")
winners = pd.read_parquet(wh / "winners.parquet")
notices["buyer"] = buyer_key(notices)
notices["buyer_hash"] = notices["buyer"].map(lambda k: hashlib.sha1(k.encode()).hexdigest()[:12])
info = notices.set_index("publication_number")
for col in ["buyer", "buyer_hash"]:
    lots[col] = lots["publication_number"].map(info[col])
lots["cpv2"] = lots["cpv_division"]

usable = lots[lots["bids_usable"] & lots["competitive"]].copy()
usable["single"] = usable["single_bid"].astype(bool)
known = notices[notices["procedure_type"] != ""].copy()
known["no_call"] = known["procedure_type"] == "neg-wo-call"
known["cpv2"] = known["cpv_division"]

# Countries
single = ind.rate_table(usable, ["country"], "single", ind.MIN_LOTS).set_index("country")
per_notice = (
    usable.groupby(["country", "publication_number"])["single"].mean().groupby("country").mean()
)
no33 = usable[usable["cpv2"] != "33"].groupby("country")["single"].mean()
nocall = ind.rate_table(known, ["country"], "no_call", ind.MIN_NOTICES).set_index("country")
country_table = single[["k", "n", "rate", "lo", "hi"]].assign(
    notice_weighted=per_notice,
    without_medical=no33,
    no_call_rate=nocall["rate"],
    notices=notices.groupby("country").size(),
    buyers=notices.groupby("country")["buyer"].nunique(),
).reset_index()  # fmt: skip

# Categories
cats = ind.rate_table(usable, ["country", "cpv2"], "single", ind.MIN_LOTS, peers=["country"])
cats["median_tenders"] = usable.groupby(["country", "cpv2"])["tenders_received"].median().to_numpy()
pairs = winners.merge(
    notices[["publication_number", "buyer", "cpv_division"]], on="publication_number"
).rename(columns={"cpv_division": "cpv2"})
network = mk.supplier_network(pairs, ["country", "cpv2"])
cats = cats.merge(network, on=["country", "cpv2"], how="left")
cats["label"] = cats["cpv2"].map(label)
firms = pairs[pairs["winner_key"].map(mk.is_company)]
top = (
    firms.drop_duplicates(["country", "cpv2", "publication_number", "winner_key"])
    .groupby(["country", "cpv2", "winner_key"])
    .agg(
        name=("winner_name", "first"),
        notices=("publication_number", "size"),
        buyers=("buyer", "nunique"),
    )
    .reset_index()
    .sort_values(["country", "cpv2", "notices"], ascending=[True, True, False])
    .groupby(["country", "cpv2"])
    .head(10)
    .drop(columns="winner_key")
)

# Buyers by category
keys = ["country", "cpv2", "buyer"]
bs = ind.rate_table(usable, keys, "single", ind.MIN_LOTS, peers=["country", "cpv2"])
conc = ind.concentration(pairs, keys)
bd = bs.merge(conc, on=keys, how="outer", suffixes=("", "_c"))
bd = bd[bd["reportable"].eq(True) | bd["reportable_c"].eq(True)].copy()
examples = (
    usable[usable["single"]]
    .drop_duplicates([*keys, "publication_number"])
    .sort_values("publication_date", ascending=False)
    .groupby(keys)["publication_number"]
    .agg(lambda s: list(s.head(5)))
)
bd = bd.merge(examples.rename("examples").reset_index(), on=keys, how="left")
names = (
    notices.sort_values("publication_date").groupby("buyer")[["buyer_name", "buyer_hash"]].last()
)
bd = bd.join(names, on="buyer")
bd["label"] = bd["cpv2"].map(label)
overall = usable.groupby("buyer")["single"].agg(k="sum", n="count")
buyers = (
    bd.groupby("buyer")
    .agg(country=("country", "first"), categories=("cpv2", "size"))
    .join(names)
    .join(overall)
    .reset_index(drop=True)
)

# Segments for the opportunity view
main = lots["publication_number"].map(info["main_cpv"]).fillna("")
seg_lots = linked.assign(
    cpv2=main.str[:2].to_numpy(), cpv3=main.str[:3].to_numpy(),
    region=linked["cn_nuts"].fillna("").str[:3],
    value_eur=mk.to_eur(linked["cn_estimated_value"], linked["cn_currency"]).fillna(
        mk.to_eur(linked["estimated_value"], linked["estimated_currency"])
    ),
)  # fmt: skip
seg_lots = seg_lots[
    seg_lots["competitive"]
    & (seg_lots["align_status"] == "ok")
    & seg_lots["tenders_received"].notna()
]
levels = {" x ".join(k): mk.segment_stats(seg_lots, list(k)) for k in mk.SEGMENT_LEVELS}
segments = pd.concat(
    [t[t["reportable"]].assign(level=name) for name, t in levels.items()], ignore_index=True
).drop(columns="reportable")

# Open tenders, with names, segment statistics and model estimates
cn = pd.read_parquet(wh / "contract_notices.parquet")
cl = pd.read_parquet(wh / "contract_lots.parquet")
open_t, dropped = mk.open_tenders(
    cn, cl, set(notices["procedure_id"]), countries, str(M["as_of"]), M["max_days"]
)
wanted = set(open_t["publication_number"])
raw_names = {}
for f in sorted(resolve(cfg["contract_pull"]["subdir"]).glob("contract_*.jsonl")):
    for line in f.open(encoding="utf-8"):
        n = json.loads(line)
        if n["publication-number"] in wanted:
            v = n.get("buyer-name")
            v = next(iter(v.values()), []) if isinstance(v, dict) else v
            v = v[0] if isinstance(v, list) and v else v
            raw_names[n["publication-number"]] = str(v or "")
legal = (
    notices.sort_values("publication_date")
    .groupby(["country", "buyer_id"])["buyer_legal_type"]
    .last()
)
cn_buyers = open_t[["publication_number", "country", "buyer_id"]].copy()
cn_buyers["buyer_name"] = cn_buyers["publication_number"].map(raw_names).fillna("")
cn_buyers["buyer_legal_type"] = [
    legal.get((c, b), "") for c, b in zip(cn_buyers["country"], cn_buyers["buyer_id"], strict=True)
]

frozen = json.loads(resolve("config/model_frozen.json").read_text(encoding="utf-8"))
features = frozen["features"]
saved = pd.read_parquet(models / "features_train_tune.parquet")
train = saved[saved["publication_date"].map(lambda d: ind.period_of(d, split)) == "train"]
vocab = md.vocabulary(train, frozen["min_category_count"])
booster = lgb.Booster(model_file=str(models / "lgbm.txt"))
with open(models / "calibrator.pkl", "rb") as fh:
    calibrator = pickle.load(fh)

table = score.features_for(open_t, cl, cn_buyers, notices, lots)
prob, drivers = score.predict(table, booster, calibrator, vocab, features)
tender_lots = table[["publication_number", "lot_id"]].assign(
    probability=prob, drivers=[json.dumps(d, ensure_ascii=False) for d in drivers]
)

open_t = mk.match_segments(open_t, levels)
estimate = tender_lots.groupby("publication_number")["probability"].agg(
    probability="mean", probability_min="min", probability_max="max", lots_estimated="size"
)
opportunities = open_t.join(estimate, on="publication_number")
opportunities["buyer_name"] = opportunities["publication_number"].map(raw_names).fillna("")
opportunities["label"] = opportunities["cpv2"].map(label)
opportunities = opportunities[[
    "publication_number", "country", "buyer_name", "cpv2", "cpv3", "label", "region",
    "published", "first_deadline", "n_lots", "procedure_type", "segment_level", "single_share",
    "lo", "hi", "lots", "median_tenders", "sme_share", "median_value_eur", "value_n",
    "probability", "probability_min", "probability_max", "lots_estimated",
]]  # fmt: skip

# Parity: the serving path must give the training features for the same lots.
test = linked[linked["publication_date"].str[:10] >= frozen["test"][0]]
full, _ = build(test, notices, lots)
sample = full.sample(min(3000, len(full)), random_state=cfg["seed"])
s_cn = cn[cn["procedure_id"].isin(set(sample["procedure_id"]))]
award_of = sample.drop_duplicates("procedure_id").set_index("procedure_id")["publication_number"]
s_buyers = s_cn[["publication_number", "country", "procedure_id"]].copy()
for col in ["buyer_id", "buyer_name", "buyer_legal_type"]:
    s_buyers[col] = s_buyers["procedure_id"].map(award_of).map(info[col])
served = score.features_for(s_cn, cl, s_buyers, notices, lots)
both = sample.merge(served, on=["procedure_id", "lot_id"], suffixes=("", "_s"))
parity = {}
for f in features:
    a, b = both[f], both[f"{f}_s"]
    same = (a == b) if f in md.CATEGORICAL else np.isclose(a, b, equal_nan=True)
    parity[f] = float(np.mean(same))
worst = sorted(parity.items(), key=lambda x: x[1])[:4]
print(f"parity on {len(both):,} lots; least equal: {[(k, round(v, 4)) for k, v in worst]}")
assert min(v for k, v in parity.items() if k != "procedure_type") > 0.99, "serving features differ"

test_results = json.loads((models / "m6_test_results.json").read_text(encoding="utf-8"))
meta = {
    "countries": countries,
    "data_from": str(notices["publication_date"].min()),
    "data_to": str(notices["publication_date"].max()),
    "open_as_of": str(M["as_of"]),
    "open_dropped_long_running": dropped,
    "minimum": {"lots": ind.MIN_LOTS, "notices_for_concentration": ind.MIN_NOTICES},
    "model": {
        "test_period": frozen["test"],
        "test": test_results["overall"]["LightGBM calibrated"],
        "baseline_log_loss": test_results["overall"][frozen["best_baseline"]]["log_loss"],
    },
}
(out / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
tables = {
    "countries": country_table, "categories": cats, "top_suppliers": top, "buyers": buyers,
    "buyer_categories": bd.drop(columns="buyer"), "segments": segments,
    "opportunities": opportunities, "tender_lots": tender_lots,
}  # fmt: skip
for name, t in tables.items():
    t.to_parquet(out / f"{name}.parquet", index=False)
    print(name, len(t))
print(f"store: {sum(p.stat().st_size for p in out.iterdir()) / 1e6:.1f} MB")
