"""Milestone 3c: write the indicator and exploratory report from the saved indicator tables."""

import pandas as pd

from tedrisk.config import load_config, resolve

cfg = load_config()
d = resolve(cfg["paths"]["processed"]) / "indicators"


def t(name):
    return pd.read_parquet(d / f"{name}.parquet")


def pct(x):
    return "n/a" if pd.isna(x) else f"{x:.1%}"


def table(df, cols, fmt):
    rows = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        rows.append("| " + " | ".join(fmt.get(c, str)(r[c]) for c in cols) + " |")
    return rows


def ci(r):
    return f"{pct(r['rate'])} ({pct(r['lo'])}-{pct(r['hi'])})"


R = ["# Milestone 3: indicators and descriptive analysis", ""]
R += ["Months analysed: train and tune only (2024-10-01 to 2026-06-30). Test months are excluded in "
      "code. Definitions: `docs/02_indicator_definitions.md`. All numbers are risk indicators on "
      "published notices, not findings about any buyer or company.", ""]  # fmt: skip

sc = t("single_country")
sc["share"] = sc.apply(ci, axis=1)
R += ["## 1. Single-bid share by country (competitive procedures, usable lots)", ""]
R += table(sc, ["country", "n", "k", "share"], {"n": lambda x: f"{x:,}", "k": lambda x: f"{x:,}"})
R += ["", "n = lots with at least one tender, k = lots with exactly one. Interval: 95% Wilson, which "
      "treats lots as independent; lots in one notice are not, so the true uncertainty is wider.", ""]  # fmt: skip

s = t("single_sensitivity")
R += ["## 2. Sensitivity of the country levels", ""]
R += table(s, ["country", "notice_weighted", "no_div33", "median_lots_per_notice", "p95_lots_per_notice"],
           {"notice_weighted": pct, "no_div33": pct, "median_lots_per_notice": lambda x: f"{x:.0f}",
            "p95_lots_per_notice": lambda x: f"{x:.0f}"})  # fmt: skip
R += ["", "notice_weighted = mean over notices of the notice's single-bid share; no_div33 = lot share "
      "without CPV division 33 (medical equipment, pharmaceuticals). Poland falls from 55% of lots "
      "to 50% per notice and 38% without division 33, so a large part of the Polish level comes from pharmaceutical "
      "and medical lots (a plausible reason is products with one possible supplier; not tested here). Germany and France barely move.", ""]  # fmt: skip

b = t("single_country_basis")
b["share"] = b.apply(ci, axis=1)
R += ["## 3. By bid-count basis", ""]
R += table(b, ["country", "bids_basis", "n", "share"], {"n": lambda x: f"{x:,}"})
R += ["", "`tenders` = total tenders received; `t-esubm` = electronic submissions only (used when the "
      "total is missing). The two bases give similar shares in Germany and France; in Poland they "
      "differ by 1.6 points. The basis is kept as a column in the warehouse.", ""]  # fmt: skip

nat = t("single_country_nature")
nat["share"] = nat.apply(ci, axis=1)
R += ["## 4. By contract nature", ""]
R += table(nat, ["country", "contract_nature", "n", "share"], {"n": lambda x: f"{x:,}"})
R += ["", "Works have far fewer single bids than supplies in all three countries.", ""]

nc = t("nocall_country")
nc["share"] = nc.apply(ci, axis=1)
R += ["## 5. Negotiation without a call for competition (share of notices)", ""]
R += table(nc, ["country", "n", "share"], {"n": lambda x: f"{x:,}"})
R += ["", "Includes lawful uses (urgency, a single possible supplier, extensions). It is an "
      "exposure measure, not a breach rate.", ""]  # fmt: skip

sm = t("sme_country")
R += ["## 6. SME share of tenders", ""]
R += table(sm, ["country", "lots", "sme", "total", "sme_bid_share"],
           {"lots": lambda x: f"{x:,}", "sme": lambda x: f"{x:,.0f}", "total": lambda x: f"{x:,.0f}",
            "sme_bid_share": pct})  # fmt: skip
R += ["", "Only lots with an SME count and a total-tenders count. Coverage is small for France "
      "(7.6k lots), so the French figure is the least reliable.", ""]  # fmt: skip

sup = t("supplier_buyer_division")
sup = sup[sup["reportable"]]
med = sup.groupby("country")[["notices", "suppliers", "top_share", "hhi", "repeat_share"]].median()
R += ["## 7. Supplier concentration per buyer and category", ""]
R += [f"Groups with at least 20 notices: {len(sup):,} "
      f"({', '.join(f'{c} {n:,}' for c, n in sup.groupby('country').size().items())}). "
      "Median per group:", ""]  # fmt: skip
med = med.reset_index()
R += table(med, ["country", "notices", "suppliers", "top_share", "hhi", "repeat_share"],
           {"notices": lambda x: f"{x:.0f}", "suppliers": lambda x: f"{x:.0f}", "top_share": pct,
            "hhi": lambda x: f"{x:.3f}", "repeat_share": pct})  # fmt: skip
R += ["", "Poland has a much higher repeat-winner share (a few suppliers win many notices from the "
      "same buyer). A plausible reason is repeated purchases of the same products, which was not tested. Winners are "
      "counted per notice and matched by name.", ""]  # fmt: skip

bd = t("single_buyer_division")
rep = bd[bd["reportable"]]
vs = rep.groupby("country")["vs_peers"].value_counts(normalize=True).unstack().fillna(0)
R += ["## 8. Buyers against their peers", ""]
R += [f"Buyer-category groups: {len(bd):,}; with at least 30 usable lots: {len(rep):,} "
      f"({rep['buyer'].nunique():,} buyers). Share of reportable groups by comparison with the "
      "other buyers of the same country and category:", ""]  # fmt: skip
vs = vs.reset_index()
R += table(vs, ["country", "above peers", "in line", "below peers"],
           {"above peers": pct, "in line": pct, "below peers": pct})  # fmt: skip
R += ["", f"Only {len(rep) / len(bd):.1%} of groups reach the display minimum; most buyers publish "
      "too few lots for a buyer-level indicator. Intervals ignore multiple testing, so a share of "
      "'above peers' is expected by chance and proves nothing about an individual buyer.", ""]  # fmt: skip

p = t("persistence").merge(t("persistence_adjusted"), on="country", suffixes=("", "_adj"))
R += ["## 9. Stability over time", ""]
R += ["Spearman correlation of a buyer's single-bid share in 2024-10..2025-09 and 2025-10..2026-06 "
      "(buyers with at least 10 usable competitive lots in both). 'Adjusted' subtracts the "
      "country-category average first, so it measures the buyer, not the product mix.", ""]  # fmt: skip
R += table(p, ["country", "buyers", "spearman", "spearman_adj"],
           {"spearman": lambda x: f"{x:.2f}", "spearman_adj": lambda x: f"{x:.2f}"})  # fmt: skip
R += ["", "Buyer rates persist, strongly in Poland and weakly in France, and persistence falls once "
      "the category mix is removed (Poland 0.71 to 0.48, Germany 0.39 to 0.24, France 0.26 to 0.18). "
      "So part of 'buyer history' is what the buyer buys. This bears on hypothesis (a) of the plan, "
      "which stays untested until the model.", ""]  # fmt: skip

cd = t("single_country_division")
cd = cd[cd["reportable"]]
R += ["## 10. Spread across categories", ""]
R += table(cd.groupby("country")["rate"].describe().reset_index(),
           ["country", "count", "min", "50%", "max"],
           {"count": lambda x: f"{x:.0f}", "min": pct, "50%": pct, "max": pct})  # fmt: skip
R += ["", "Single-bid share by CPV division (divisions with at least 30 lots): the spread inside a "
      "country is larger than the gap between Germany and France, so country comparisons without "
      "category adjustment can mislead.", ""]  # fmt: skip
(resolve(cfg["paths"]["reports"]) / "03_indicators.md").write_text("\n".join(R), encoding="utf-8")
print("\n".join(R))
