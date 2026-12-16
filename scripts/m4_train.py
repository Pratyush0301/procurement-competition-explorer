"""Milestone 4: baselines, logistic regression and LightGBM on train and tune months only."""

import hashlib
import json
import pickle
import time

import numpy as np
import pandas as pd
import shap

from tedrisk import indicators as ind
from tedrisk import model as md
from tedrisk.config import load_config, resolve
from tedrisk.features import CATEGORICAL, GROUPS, NUMERIC, build

cfg = load_config()
split, seed = cfg["split"], cfg["seed"]
wh = resolve(cfg["paths"]["processed"]) / "warehouse"
out = resolve(cfg["paths"]["processed"]) / "models"
out.mkdir(parents=True, exist_ok=True)
t0 = time.time()

# Test months are removed before anything else is computed.
linked = ind.analysis_frame(pd.read_parquet(wh / "lots_linked.parquet"), split)
notices = ind.analysis_frame(pd.read_parquet(wh / "notices.parquet"), split)
lots = ind.analysis_frame(pd.read_parquet(wh / "lots.parquet"), split)
data, funnel = build(linked, notices, lots)
period = data["publication_date"].map(lambda d: ind.period_of(d, split))
assert set(period) <= {"train", "tune"}
train, tune = data[period == "train"], data[period == "tune"].reset_index(drop=True)
y_tr, y_tu = train["y"].to_numpy(), tune["y"].to_numpy()
lots_per = tune.groupby("publication_number")["y"].transform("size").to_numpy()
w_notice = 1.0 / lots_per
features = [*CATEGORICAL, *NUMERIC]
vocab = md.vocabulary(train)
x_tr, x_tu = md.encode(train, vocab, features), md.encode(tune, vocab, features)
print(f"train {len(train):,} tune {len(tune):,} ({time.time() - t0:.0f}s)", flush=True)

preds = {
    "B1 country rate": md.rate_baseline(train, tune, ["country"]),
    "B2 country x category rate": md.rate_baseline(train, tune, ["country", "cpv2"]),
    "B3 buyer past rate": tune["hist_buyer_rate"]
    .fillna(pd.Series(md.rate_baseline(train, tune, ["country"])))
    .to_numpy(),
}

search = []
best_lr = None
for c in (0.01, 0.1, 1.0):
    m = md.fit_logistic(x_tr, y_tr, c)
    p = m.predict_proba(x_tu)[:, 1]
    loss = md.evaluate(y_tu, p)["log_loss"]
    search.append({"model": "logistic", "C": c, "log_loss": loss})
    if best_lr is None or loss < best_lr[0]:
        best_lr = (loss, c, p)
    print("logistic", c, round(loss, 4), flush=True)
preds["logistic regression"] = best_lr[2]

best = None
for leaves in (31, 127):
    for child in (200, 1000):
        params = {"num_leaves": leaves, "min_child_samples": child}
        m = md.fit_lgbm(x_tr, y_tr, x_tu, y_tu, params, seed)
        p = m.predict_proba(x_tu)[:, 1]
        loss = md.evaluate(y_tu, p)["log_loss"]
        search.append(
            {"model": "lightgbm", **params, "rounds": m.best_iteration_, "log_loss": loss}
        )
        print("lgbm", params, m.best_iteration_, round(loss, 4), flush=True)
        if best is None or loss < best[0]:
            best = (loss, params, m, p)
_, params, lgbm, p_lgbm = best
preds["LightGBM"] = p_lgbm
rounds = int(lgbm.best_iteration_)

# Calibration: fit on 2026 Q1, check on 2026 Q2.
q1 = (tune["publication_date"].str[:10] <= "2026-03-31").to_numpy()
iso_q1 = md.calibrate(p_lgbm[q1], y_tu[q1])
calibration = {
    "Q2 raw": md.evaluate(y_tu[~q1], p_lgbm[~q1]),
    "Q2 calibrated on Q1": md.evaluate(y_tu[~q1], iso_q1.predict(p_lgbm[~q1])),
}
bins = []
pc = iso_q1.predict(p_lgbm[~q1])
idx = np.minimum((pc * 10).astype(int), 9)
for b in range(10):
    mask = idx == b
    if mask.any():
        bins.append(
            {
                "bin": f"{b / 10:.1f}-{(b + 1) / 10:.1f}",
                "lots": int(mask.sum()),
                "predicted": float(pc[mask].mean()),
                "observed": float(y_tu[~q1][mask].mean()),
            }
        )

overall = {k: md.evaluate(y_tu, p) for k, p in preds.items()}
per_notice = {k: md.evaluate(y_tu, p, w_notice) for k, p in preds.items()}
by_country = {
    c: {k: md.evaluate(y_tu[g], p[g]) for k, p in preds.items()}
    for c in sorted(tune["country"].unique())
    for g in [(tune["country"] == c).to_numpy()]
}
baselines = [k for k in preds if k.startswith("B")]
best_base = min(baselines, key=lambda k: overall[k]["log_loss"])
cluster = tune["procedure_id"].to_numpy()
diffs = {
    "LightGBM - best baseline": md.cluster_bootstrap(y_tu, p_lgbm, preds[best_base], cluster),
    "LightGBM - logistic": md.cluster_bootstrap(
        y_tu, p_lgbm, preds["logistic regression"], cluster
    ),
}
print("bootstrap done", f"({time.time() - t0:.0f}s)", flush=True)

ablation = {}
for name, cols in GROUPS.items():
    keep = [c for c in features if c not in cols]
    m = md.fit_lgbm(x_tr[keep], y_tr, x_tu[keep], y_tu, params, seed)
    ablation[name] = (
        md.evaluate(y_tu, m.predict_proba(x_tu[keep])[:, 1])["log_loss"]
        - overall["LightGBM"]["log_loss"]
    )
    print("without", name, round(ablation[name], 4), flush=True)

transfer = {}
for c in sorted(tune["country"].unique()):
    keep = [f for f in features if f != "country"]
    fit_rows, held = train[train["country"] != c], (tune["country"] == c).to_numpy()
    voc = md.vocabulary(fit_rows)
    m = md.fit_lgbm(
        md.encode(fit_rows, voc, keep), fit_rows["y"],
        md.encode(tune[~held], voc, keep), y_tu[~held], params, seed,
    )  # fmt: skip
    p = m.predict_proba(md.encode(tune[held], voc, keep))[:, 1]
    transfer[c] = md.evaluate(y_tu[held], p)
    print("held out", c, round(transfer[c]["log_loss"], 4), flush=True)

sample = x_tu.sample(min(5000, len(x_tu)), random_state=seed)
values = shap.TreeExplainer(lgbm).shap_values(sample)
values = values[1] if isinstance(values, list) else values
importance = pd.Series(np.abs(values).mean(axis=0), index=features).sort_values(ascending=False)

lgbm.booster_.save_model(str(out / "lgbm.txt"), num_iteration=rounds)
iso_all = md.calibrate(p_lgbm, y_tu)
with open(out / "calibrator.pkl", "wb") as f:
    pickle.dump(iso_all, f)
data.to_parquet(out / "features_train_tune.parquet")

results = {
    "funnel": funnel, "train": len(train), "tune": len(tune), "search": search,
    "overall": overall, "per_notice": per_notice, "by_country": by_country,
    "best_baseline": best_base, "diffs": diffs, "calibration": calibration, "bins": bins,
    "ablation": ablation, "transfer": transfer, "shap": importance.round(4).to_dict(),
}  # fmt: skip
(out / "m4_results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")

code = b"".join(
    resolve(p).read_bytes().replace(b"\r\n", b"\n")
    for p in [
        "src/tedrisk/features.py",
        "src/tedrisk/model.py",
        "src/tedrisk/clean.py",
        "src/tedrisk/contracts.py",
    ]  # fmt: skip
)
frozen = {
    "model": "lightgbm",
    "params": {
        **params,
        "n_estimators": rounds,
        "learning_rate": 0.05,
        "feature_fraction": 0.8,
        "lambda_l2": 1.0,
        "seed": seed,
    },  # fmt: skip
    "logistic_C": best_lr[1],
    "best_baseline": best_base,
    "features": features,
    "min_category_count": md.MIN_CATEGORY,
    "train": [str(x) for x in split["train"]],
    "calibration": "isotonic fitted on all tune months",
    "test": [str(x) for x in split["test"]],
    "code_sha256": hashlib.sha256(code).hexdigest(),
    "model_sha256": hashlib.sha256((out / "lgbm.txt").read_bytes()).hexdigest(),
}
resolve("config/model_frozen.json").write_text(
    json.dumps(frozen, indent=2) + "\n", encoding="utf-8"
)
print("done", f"{time.time() - t0:.0f}s")
