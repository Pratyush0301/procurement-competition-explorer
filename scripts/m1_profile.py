"""Milestone 1c: completeness per country from the sample weeks; country recommendation.

Selection rule, written before the results were seen:
  pass = pooled bids-known share >= 0.90, bids-known share >= 0.80 in every quarter with at
         least 100 lots, and at least 4,000 award notices per year (from the full counts).
  recommend the three passing countries with the most notices; report the next ones as reserves.
"""

import json

import pandas as pd

from tedrisk.config import load_config, resolve
from tedrisk.profile import notice_row, summarise

cfg = load_config()
raw, proc, reports = (resolve(cfg["paths"][k]) for k in ("raw", "processed", "reports"))
quarters = cfg["ted"]["quarters"]
days = cfg["ted"]["sample_days"]

vol = pd.read_csv(proc / "volume.csv")
rows = []
for q in quarters:
    path = raw / f"award_{q}.jsonl"
    if not path.exists():
        continue
    for line in path.open(encoding="utf-8"):
        r = notice_row(json.loads(line))
        r["quarter"] = q
        rows.append(r)
df = pd.DataFrame(rows)
df = df[df["country"].isin(cfg["ted"]["countries"])]  # drops the few non-EU buyers

yearly_counts = vol.assign(year=vol["quarter"].str[:4])


def evaluate(frame: pd.DataFrame, years: list[str]) -> pd.DataFrame:
    """Apply the selection rule to the given rows; volumes are the mean over the given years."""
    by_country = summarise(frame, ["country"])
    by_cq = summarise(frame, ["country", "quarter"])
    per_year = (
        yearly_counts[yearly_counts["year"].isin(years)]
        .groupby(["country", "year"])["notices"].sum().groupby("country").mean()
        .rename("notices_per_year")
    )  # fmt: skip
    worst = by_cq[by_cq["lots"] >= 100].groupby("country")["bids_known"].min()
    t = by_country.merge(per_year, on="country", how="left")
    t = t.merge(worst.rename("min_quarter_bids"), on="country", how="left")
    t["pass"] = (
        (t["bids_known"] >= 0.90)
        & (t["min_quarter_bids"] >= 0.80)
        & (t["notices_per_year"] >= 4000)
    )
    return t.sort_values("notices_per_year", ascending=False)


by_q = summarise(df, ["quarter"])
complete_years = [
    y for y in sorted({q[:4] for q in quarters}) if sum(q[:4] == y for q in quarters) == 4
]
yearly = (
    yearly_counts.groupby(["country", "year"])["notices"]
    .sum()
    .unstack()
    .reindex(columns=complete_years)
)
table = evaluate(df, complete_years)
chosen = table[table["pass"]].head(3)["country"].tolist()
reserve = table[table["pass"]].iloc[3:6]["country"].tolist()
USABLE = cfg["ted"]["usable_from"]
late_years = [y for y in complete_years if y > USABLE[:4]]
table_late = evaluate(df[df["quarter"] >= USABLE], late_years)
chosen_late = table_late[table_late["pass"]].head(3)["country"].tolist()
reserve_late = table_late[table_late["pass"]].iloc[3:6]["country"].tolist()


def pct(x):
    return "n/a" if pd.isna(x) else f"{x:.0%}"


lines = [
    "# Milestone 1: TED data volume and completeness",
    "",
    f"Sample: one calendar week (days {days[0]}-{days[1]} "
    f"of the middle month) per quarter, {quarters[0]} to {quarters[-1]}, all award notices "
    f"(`can-standard`); {len(df):,} notices, {int(df['lots'].sum()):,} lot results. "
    "Volumes are full counts from the API.",
    "",
    "Shares are over lot results and approximate: the API returns parallel lists per lot and "
    "they are compared with the number of lot identifiers, capped at 1. Notices with no lot "
    "identifier count as one lot. The week is one sample per quarter, not a random sample.",
    "",
    "## Selection rule (fixed before looking at results)",
    "",
    "Pass if pooled bids-known share >= 90%, >= 80% in every quarter with 100+ lots, and "
    ">= 4,000 award notices a year. Recommend the three passing countries with the most notices.",
    "",
    "## By country (sample weeks pooled, rule as pre-set)",
    "",
]
COLS = (
    "| country | notices/year | lots | bids known | single-bid | winner named | value known "
    "| estimate known | winner size | eForms | competitive | worst quarter bids | pass |"
)


def render(t: pd.DataFrame) -> list[str]:
    out = [COLS, "|" + "---|" * 13]
    for _, r in t.iterrows():
        cells = [
            r["country"], f"{r['notices_per_year']:,.0f}", int(r["lots"]), pct(r["bids_known"]),
            pct(r["single_bid"]), pct(r["winner_named"]), pct(r["value_known"]),
            pct(r["estimate_known"]), pct(r["winner_size"]), pct(r["eforms"]),
            pct(r["competitive"]), pct(r["min_quarter_bids"]), "yes" if r["pass"] else "no",
        ]  # fmt: skip
        out.append("| " + " | ".join(str(c) for c in cells) + " |")
    return out


lines += render(table)
lines += ["", "## EU-wide by quarter", ""]
lines += [
    "| quarter | notices | lots | bids known | eForms | single-bid |",
    "|---|---|---|---|---|---|",
]
lines += [
    f"| {r['quarter']} | {int(r['notices'])} | {int(r['lots'])} | {pct(r['bids_known'])} "
    f"| {pct(r['eforms'])} | {pct(r['single_bid'])} |"
    for _, r in by_q.iterrows()
]
lines += ["", "## Award notices per year, full counts", ""]
lines += [
    "| country | " + " | ".join(yearly.columns) + " |",
    "|---|" + "---|" * len(yearly.columns),
]
lines += [
    f"| {c} | " + " | ".join(f"{int(v):,}" if pd.notna(v) else "n/a" for v in row) + " |"
    for c, row in yearly.iterrows()
]
lines += [
    "",
    f"## Result of the rule as pre-set: {', '.join(chosen) or 'none passes'}",
    "",
    f"Reserves in order: {', '.join(reserve) or 'none'}.",
    "",
    "## Post-hoc sensitivity (added after seeing the results above)",
    "",
    "Bids-received data is much less complete before 2024Q4 (see the quarterly table), which "
    "pulls down the 'worst quarter' test for large countries. Because the modelling window would "
    f"start at {USABLE} anyway, the same rule was re-applied to {USABLE} onward (volumes: mean of "
    f"{', '.join(late_years)}). This is a judgement made after the fact, not a pre-set result.",
    "",
]
lines += render(table_late)
lines += [
    "",
    f"Result from {USABLE}: {', '.join(chosen_late) or 'none passes'}. "
    f"Reserves: {', '.join(reserve_late) or 'none'}.",
]
(reports / "01_completeness.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
(reports / "01_recommended_countries.json").write_text(
    json.dumps(
        {
            "rule_as_preset": chosen,
            "reserve_preset": reserve,
            "rule_from_usable_window": chosen_late,
            "reserve_window": reserve_late,
        }
    ),
    encoding="utf-8",
)
print("\n".join(lines))
