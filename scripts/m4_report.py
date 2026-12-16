"""Milestone 4: write the model report from data/processed/models/m4_results.json."""

import json

from tedrisk.config import load_config, resolve

cfg = load_config()
r = json.loads(
    (resolve(cfg["paths"]["processed"]) / "models" / "m4_results.json").read_text(encoding="utf-8")
)
ov, base = r["overall"], r["best_baseline"]
lgb = ov["LightGBM"]
METRICS = ["log_loss", "brier", "pr_auc", "roc_auc", "ece"]


def table(title, rows):
    out = [f"| {title} | " + " | ".join(METRICS) + " |", "|---|" + "---|" * len(METRICS)]
    out += [
        f"| {k} | " + " | ".join(f"{v[m]:.3f}" for m in METRICS) + " |" for k, v in rows.items()
    ]
    return out


def interval(pair):
    return f"{pair[0]:+.3f} to {pair[1]:+.3f}"


R = ["# Milestone 4: single-bid model (train and tune months only)", ""]
R += ["Protocol: `docs/03_model_protocol.md`. Test months were not loaded. **These numbers are "
      "optimistic**: the tune months chose the settings. The number that counts is the single test "
      "run of Milestone 6.", ""]  # fmt: skip
R += ["## Population", "", "| step | lots |", "|---|---|"]
R += [f"| {name} | {n:,} |" for name, n in r["funnel"]]
R += ["", f"Train {r['train']:,} lots, tune {r['tune']:,} lots. Single-bid rate on tune: "
      f"{lgb['positive_rate']:.1%}. PR-AUC of a random ranking equals that rate.", ""]  # fmt: skip
R += ["## Results on tune (lower is better for log_loss, brier, ece)", ""] + table("model", ov)
d1, d2 = r["diffs"]["LightGBM - best baseline"], r["diffs"]["LightGBM - logistic"]
R += ["", f"Best baseline by log loss: {base}. LightGBM minus that baseline, 95% bootstrap over "
      f"procedures: log loss {interval(d1['log_loss'])}, PR-AUC {interval(d1['pr_auc'])}. "
      f"LightGBM minus logistic regression: log loss {interval(d2['log_loss'])}, PR-AUC "
      f"{interval(d2['pr_auc'])}.", ""]  # fmt: skip
R += ["### Weighted per notice", "",
      "Each notice counts once, so large multi-lot notices do not dominate.", ""]  # fmt: skip
R += table("model", r["per_notice"])
R += ["", "## By country", ""]
for c, rows in r["by_country"].items():
    R += [f"**{c}** (single-bid rate {rows['LightGBM']['positive_rate']:.1%}, "
          f"{rows['LightGBM']['n']:,} lots)", ""] + table("model", rows) + [""]  # fmt: skip
R += ["## Calibration (isotonic fitted on 2026 Q1, checked on Q2)", ""]
R += table("LightGBM", r["calibration"])
R += ["", "| predicted band | lots | mean predicted | observed |", "|---|---|---|---|"]
R += [
    f"| {b['bin']} | {b['lots']:,} | {b['predicted']:.1%} | {b['observed']:.1%} |"
    for b in r["bins"]
]
R += ["", "## Hypotheses", "", "**(a) Buyer history is the strongest single predictor: not "
      "supported.** Rise in tune log loss when a feature group is removed (a negative value means "
      "the model did slightly better without it):", "", "| group removed | change in log loss |",
      "|---|---|"]  # fmt: skip
R += [f"| {k} | {v:+.4f} |" for k, v in sorted(r["ablation"].items(), key=lambda x: -x[1])]
R += ["", "Groups overlap (a buyer's history also reflects what it buys), so removal understates "
      "each group. Mean absolute SHAP value, top ten:", "", "| feature | mean abs SHAP |", "|---|---|"]  # fmt: skip
R += [f"| {k} | {v:.3f} |" for k, v in list(r["shap"].items())[:10]]
gain = 1 - lgb["log_loss"] / ov[base]["log_loss"]
R += ["", f"**(b) LightGBM beats the best baseline only slightly: supported.** Log loss is {gain:.1%} "
      f"lower ({ov[base]['log_loss']:.3f} to {lgb['log_loss']:.3f}), PR-AUC "
      f"{ov[base]['pr_auc']:.3f} to {lgb['pr_auc']:.3f}. The gain is consistent but modest, and "
      "smaller still over logistic regression.", ""]  # fmt: skip
R += ["**(c) Performance drops on a country not trained on: supported.**", "",
      "| country | log loss, trained with it | trained without it | its country-rate baseline |",
      "|---|---|---|---|"]  # fmt: skip
R += [f"| {c} | {r['by_country'][c]['LightGBM']['log_loss']:.3f} | {t['log_loss']:.3f} | "
      f"{r['by_country'][c]['B1 country rate']['log_loss']:.3f} |" for c, t in r["transfer"].items()]  # fmt: skip
pol = r["transfer"]["POL"]["log_loss"], r["by_country"]["POL"]["B1 country rate"]["log_loss"]
R += ["", f"Trained on Germany and France only, the model is worse on Poland ({pol[0]:.3f}) than "
      f"knowing Poland's own average ({pol[1]:.3f}). The model must not be used for a country it "
      "has not seen.", ""]  # fmt: skip
R += ["## Limits", "",
      "- Only linked lots with a usable bid count are modelled; the funnel shows what is lost, and "
      "the loss may not be random.",
      "- History starts in October 2024, so early training rows have little of it and later rows "
      "much more.",
      "- France is predicted much less well than Germany or Poland.",
      "- Lots of one procedure are strongly related; see the per-notice table and the "
      "procedure-level bootstrap.",
      "- The bid count is partly the electronic-submission count (see `02_cleaning.md`).",
      "- A high predicted probability means weak expected competition, not wrongdoing.", ""]  # fmt: skip
(resolve(cfg["paths"]["reports"]) / "04_model.md").write_text("\n".join(R), encoding="utf-8")
print("written", len(R), "lines")
