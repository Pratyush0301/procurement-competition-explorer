"""Milestone 5: write the market and opportunity report from the saved tables."""

import json

import pandas as pd

from tedrisk.config import load_config, resolve

cfg = load_config()
d = resolve(cfg["paths"]["processed"]) / "market"
c = json.loads((d / "m5_checks.json").read_text(encoding="utf-8"))
net = pd.read_parquet(d / "supplier_network.parquet")
COUNTRIES = cfg["full_pull"]["countries"]

R = ["# Milestone 5: supplier markets and the opportunity view", ""]
R += ["Award data: train and tune months (2024-10 to 2026-06). Test months are untouched. A "
      "segment is country x CPV group, optionally x region; it is shown only with at least 30 lots "
      "from at least 10 notices. Thin past competition is a guide for a bidder, not a "
      "recommendation and not evidence of wrongdoing.", ""]  # fmt: skip

R += ["## 1. Buyer-supplier networks (country x CPV division)", "",
      "Medians over markets with at least 100 winner-notice pairs.", "",
      "| country | markets | buyers | suppliers | top-5 supplier share | suppliers with one buyer | repeat share |",
      "|---|---|---|---|---|---|---|"]  # fmt: skip
big = net[net["pairs"] >= 100]
for country, g in big.groupby("country"):
    m = g[["buyers", "suppliers", "top5_share", "one_buyer_share", "repeat_share"]].median()
    R.append(f"| {country} | {len(g)} | {m['buyers']:.0f} | {m['suppliers']:.0f} | {m['top5_share']:.1%} "
             f"| {m['one_buyer_share']:.1%} | {m['repeat_share']:.1%} |")  # fmt: skip
R += ["", "Most suppliers in a market win from a single buyer. Winners are matched by name, so spelling "
      "variants make markets look less concentrated than they are.", ""]  # fmt: skip

R += ["## 2. Does the ranking hold up later?", "",
      "Segments were ranked by single-bid share on the train months, split into bands, and the "
      "share observed in the tune months is shown (past → later), within each country.", ""]  # fmt: skip
for name, by_country in c["backtest_by_country"].items():
    R += [f"**{name}**", "", "| country | lowest band → highest band |", "|---|---|"]
    R += [f"| {k} | " + ", ".join(f"{r['past_share']:.0%}→{r['later_share']:.0%}" for r in v) + " |"
          for k, v in by_country.items()]  # fmt: skip
    st = c["stability"][name]
    R += ["", f"Rank correlation of segment shares between the two periods: {st['spearman']:.2f} over "
          f"{st['segments']} segments (" + ", ".join(f"{k} {v:.2f}" for k, v in st["by_country"].items()) + ").", ""]  # fmt: skip
R += ["The order carries over in all three countries. The highest band in Germany and France falls "
      "back somewhat later, as expected when the most extreme segments are picked. Fewer than five "
      "bands appear where many segments tie. These are lots, so large notices weigh more.", ""]  # fmt: skip

R += ["## 3. Open tenders", ""]
o = c["open"]
R += [f"{o['total']:,} open or restricted tenders with a deadline within {cfg['market']['max_days']} days "
      f"of {cfg['market']['as_of']} and not yet awarded (" + ", ".join(f"{k} {v:,}" for k, v in o["by_country"].items())
      + f"). {o['dropped_long_running']:,} with longer windows (rolling systems, placeholder dates) were dropped. "
      "Past-competition match: " + ", ".join(f"{k}: {v:,}" for k, v in o["matched"].items()) + ".", ""]  # fmt: skip
R += ["The list is ranked within each country by the matched segment's past single-bid share. The top "
      "entries are specialised supplies and services (in Poland, medical supplies and their repair), "
      "where one possible supplier may be the reason (not tested). A user needs to filter by their own "
      "category.", ""]  # fmt: skip

R += ["## 4. Checks", "", "| check | result |", "|---|---|"]
for name, b in c["basis"].items():
    R.append(f"| {name}: shares without the electronic-only bid counts | rank correlation {b['spearman']:.2f}, "
             f"median gap {b['median_abs_gap'] * 100:.1f} points ({b['segments']} segments) |")  # fmt: skip
cov = c["coverage"]
R += [f"| lots with a value in EUR | {cov['value_share']:.0%} |",
      "| winner names with a company legal form | " + ", ".join(f"{k} {v:.0%}" for k, v in cov["company_by_country"].items()) + " |",
      "| reportable segments | " + ", ".join(f"{k}: {v['reportable']:,} of {v['all']:,}" for k, v in c["segments"].items()) + " |", ""]  # fmt: skip
R += ["## Limits", "",
      f"- **French supplier names mostly cannot be shown.** Only {cov['company_by_country']['FRA']:.0%} of French "
      "winner names carry a legal form, so the rule that protects natural persons hides most French "
      f"firms. Germany ({cov['company_by_country']['DEU']:.0%}) and Poland ({cov['company_by_country']['POL']:.0%}) are usable.",
      f"- Typical contract value is known for only {cov['value_share']:.0%} of lots; show it with its count or not at all.",
      "- Winner size is not linked to lots, so the SME share of tenders is used instead.",
      "- Region comes from the contract notice, so unlinked awards count only in country segments.",
      "- Not done: comparison with published single-bid figures, and the manual review of flagged "
      "notices (`05_review_sample.md` lists 10 for a person to check).", ""]  # fmt: skip
(resolve(cfg["paths"]["reports"]) / "05_market_opportunity.md").write_text(
    "\n".join(R), encoding="utf-8"
)
print("\n".join(R))
