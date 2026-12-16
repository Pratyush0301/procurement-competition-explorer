"""Milestone 6: score the frozen model on the test months, once.

`--check` runs the safeguards on train and tune months only and never reads a test outcome.
Without it, the same safeguards run first, then a lock is written and the test is scored.
"""

import hashlib
import json
import pickle
import sys
from datetime import datetime

import lightgbm as lgb
import numpy as np
import pandas as pd

from tedrisk import indicators as ind
from tedrisk import model as md
from tedrisk.config import load_config, resolve
from tedrisk.features import build, population

CHECK_ONLY = "--check" in sys.argv
cfg = load_config()
split = cfg["split"]
wh = resolve(cfg["paths"]["processed"]) / "warehouse"
models = resolve(cfg["paths"]["processed"]) / "models"
lock = resolve("config/test_run.lock")
frozen = json.loads(resolve("config/model_frozen.json").read_text(encoding="utf-8"))
features = frozen["features"]

if lock.exists() and not CHECK_ONLY:
    sys.exit(f"The test has already been run: {lock.read_text(encoding='utf-8')}")

# 1. Nothing frozen has changed.
code = b"".join(
    resolve(p).read_bytes().replace(b"\r\n", b"\n")
    for p in [
        "src/tedrisk/features.py",
        "src/tedrisk/model.py",
        "src/tedrisk/clean.py",
        "src/tedrisk/contracts.py",
    ]  # fmt: skip
)
assert hashlib.sha256(code).hexdigest() == frozen["code_sha256"], "frozen code has changed"
digest = hashlib.sha256((models / "lgbm.txt").read_bytes()).hexdigest()
assert digest == frozen["model_sha256"], "frozen model file has changed"
assert [str(x) for x in split["test"]] == frozen["test"], "test period has changed"

tables = {n: pd.read_parquet(wh / f"{n}.parquet") for n in ["lots_linked", "notices", "lots"]}
booster = lgb.Booster(model_file=str(models / "lgbm.txt"))
with open(models / "calibrator.pkl", "rb") as f:
    iso = pickle.load(f)

# 2. Rebuilding train and tune reproduces what was trained on and the reported tune score.
early = {n: ind.analysis_frame(t, split) for n, t in tables.items()}
data, _ = build(early["lots_linked"], early["notices"], early["lots"])
saved = pd.read_parquet(models / "features_train_tune.parquet")
key = ["publication_number", "lot_id"]
pd.testing.assert_frame_equal(
    data.sort_values(key).reset_index(drop=True),
    saved.sort_values(key).reset_index(drop=True),
    check_dtype=False,
)
period = data["publication_date"].map(lambda d: ind.period_of(d, split))
train, tune = data[period == "train"], data[period == "tune"]
vocab = md.vocabulary(train, frozen["min_category_count"])
tune_loss = md.evaluate(tune["y"].to_numpy(), booster.predict(md.encode(tune, vocab, features)))[
    "log_loss"
]
reported = json.loads((models / "m4_results.json").read_text(encoding="utf-8"))
assert abs(tune_loss - reported["overall"]["LightGBM"]["log_loss"]) < 1e-6, "tune score differs"
print(f"checks passed: hashes match, {len(data):,} rows rebuilt, tune log loss {tune_loss:.4f}")
if CHECK_ONLY:
    sys.exit(0)

# 3. Lock, then score the test months.
stamp = {"run_at": datetime.now().isoformat(timespec="seconds"), "model_sha256": digest}
lock.write_text(json.dumps(stamp), encoding="utf-8")

full, _ = build(tables["lots_linked"], tables["notices"], tables["lots"])
lo, hi = frozen["test"]
in_test = full["publication_date"].str[:10].between(lo, hi)
test = full[in_test].reset_index(drop=True)
period_lots = tables["lots_linked"][
    tables["lots_linked"]["publication_date"].str[:10].between(lo, hi)
]

_, funnel = population(period_lots)
assert len(test) == funnel[-1][1]
y = test["y"].to_numpy()
raw = booster.predict(md.encode(test, vocab, features))
logistic = md.fit_logistic(md.encode(train, vocab, features), train["y"], frozen["logistic_C"])
country = md.rate_baseline(train, test, ["country"])
preds = {
    "B1 country rate": country,
    "B2 country x category rate": md.rate_baseline(train, test, ["country", "cpv2"]),
    "B3 buyer past rate": test["hist_buyer_rate"].fillna(pd.Series(country)).to_numpy(),
    "logistic regression": logistic.predict_proba(md.encode(test, vocab, features))[:, 1],
    "LightGBM": raw,
    "LightGBM calibrated": iso.predict(raw),
}
base = frozen["best_baseline"]
weight = 1.0 / test.groupby("publication_number")["y"].transform("size").to_numpy()
cluster = test["procedure_id"].to_numpy()
p = preds["LightGBM calibrated"]
bins, idx = [], np.minimum((p * 10).astype(int), 9)
for b in range(10):
    m = idx == b
    if m.any():
        bins.append({"bin": f"{b / 10:.1f}-{(b + 1) / 10:.1f}", "lots": int(m.sum()),
                     "predicted": float(p[m].mean()), "observed": float(y[m].mean())})  # fmt: skip
results = {
    **stamp,
    "funnel": funnel,
    "overall": {k: md.evaluate(y, v) for k, v in preds.items()},
    "per_notice": {k: md.evaluate(y, v, weight) for k, v in preds.items()},
    "by_country": {
        c: {k: md.evaluate(y[g], v[g]) for k, v in preds.items()}
        for c in sorted(test["country"].unique())
        for g in [(test["country"] == c).to_numpy()]
    },
    "diffs": {
        f"LightGBM calibrated - {other}": md.cluster_bootstrap(y, p, preds[other], cluster, 500)
        for other in [base, "logistic regression"]
    },
    "bins": bins,
}
(models / "m6_test_results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")

METRICS = ["log_loss", "brier", "pr_auc", "roc_auc", "ece"]


def table(rows):
    out = ["| model | " + " | ".join(METRICS) + " |", "|---|" + "---|" * len(METRICS)]
    out += [
        f"| {k} | " + " | ".join(f"{v[m]:.3f}" for m in METRICS) + " |" for k, v in rows.items()
    ]
    return out


ov = results["overall"]
R = ["# Milestone 6: final test", ""]
R += [f"Run once on {stamp['run_at']} with the settings in `config/model_frozen.json` (model hash "
      f"{digest[:12]}). Test awards: {lo} to {hi}. Nothing was changed after seeing these numbers.", ""]  # fmt: skip
R += ["## Population", "", "| step | lots |", "|---|---|"]
R += [f"| {n} | {v:,} |" for n, v in funnel]
R += ["", f"Single-bid rate: {ov['LightGBM']['positive_rate']:.1%} (tune: "
      f"{reported['overall']['LightGBM']['positive_rate']:.1%}).", "", "## Results", ""]  # fmt: skip
R += table(ov)
R += ["", "Tune, for comparison:", ""] + table(reported["overall"])
for name, d in results["diffs"].items():
    R += ["", f"{name}, 95% bootstrap over procedures: log loss {d['log_loss'][0]:+.3f} to "
          f"{d['log_loss'][1]:+.3f}, PR-AUC {d['pr_auc'][0]:+.3f} to {d['pr_auc'][1]:+.3f}."]  # fmt: skip
R += ["", "## Weighted per notice", ""] + table(results["per_notice"])
R += ["", "## By country", ""]
for c, rows in results["by_country"].items():
    one = rows["LightGBM"]
    R += [f"**{c}** (single-bid rate {one['positive_rate']:.1%}, {one['n']:,} lots)", ""]
    R += table(rows) + [""]
R += ["## Calibration of the calibrated model", "",
      "| predicted band | lots | mean predicted | observed |", "|---|---|---|---|"]  # fmt: skip
R += [f"| {b['bin']} | {b['lots']:,} | {b['predicted']:.1%} | {b['observed']:.1%} |" for b in bins]
(resolve(cfg["paths"]["reports"]) / "06_final_test.md").write_text(
    "\n".join(R) + "\n", encoding="utf-8"
)
print("\n".join(R))
