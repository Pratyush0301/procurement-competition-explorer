"""Monitoring: compare the frozen model's estimates with what happened, month by month."""

import json
import pickle

import lightgbm as lgb
import pandas as pd

from tedrisk import indicators as ind
from tedrisk import model as md
from tedrisk.config import load_config, resolve
from tedrisk.features import build

cfg = load_config()
wh = resolve(cfg["paths"]["processed"]) / "warehouse"
models = resolve(cfg["paths"]["processed"]) / "models"
frozen = json.loads(resolve("config/model_frozen.json").read_text(encoding="utf-8"))
tables = {n: pd.read_parquet(wh / f"{n}.parquet") for n in ["lots_linked", "notices", "lots"]}
data, _ = build(tables["lots_linked"], tables["notices"], tables["lots"])
period = data["publication_date"].map(lambda d: ind.period_of(d, cfg["split"]))
saved = pd.read_parquet(models / "features_train_tune.parquet")
train = saved[saved["publication_date"].map(lambda d: ind.period_of(d, cfg["split"])) == "train"]
vocab = md.vocabulary(train, frozen["min_category_count"])
booster = lgb.Booster(model_file=str(models / "lgbm.txt"))
with open(models / "calibrator.pkl", "rb") as f:
    calibrator = pickle.load(f)

recent = data[~period.isin(["train", "tune"])].copy()
recent["p"] = calibrator.predict(booster.predict(md.encode(recent, vocab, frozen["features"])))
recent["month"] = recent["publication_date"].str[:7]
rows = ["| month | country | lots | predicted | observed | log loss |", "|---|---|---|---|---|---|"]
for (month, country), g in recent.groupby(["month", "country"]):
    m = md.evaluate(g["y"].to_numpy(), g["p"].to_numpy())
    rows.append(
        f"| {month} | {country} | {m['n']:,} | {g['p'].mean():.1%} | {m['positive_rate']:.1%} "
        f"| {m['log_loss']:.3f} |"
    )
reference = json.loads((models / "m6_test_results.json").read_text(encoding="utf-8"))
text = [
    "# Model monitoring", "",
    f"Final test log loss: {reference['overall']['LightGBM calibrated']['log_loss']:.3f}. "
    "Look into months where predicted and observed differ by more than 5 points or log loss rises "
    "well above the test value.", "",
    *rows, "",
]  # fmt: skip
(resolve(cfg["paths"]["reports"]) / "monitoring.md").write_text("\n".join(text), encoding="utf-8")
print("\n".join(text))
