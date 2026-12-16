"""Milestone 3d: clean the contract notices, link them to award lots, report link rates."""

import json
import os

import pandas as pd

from tedrisk import indicators as ind
from tedrisk.config import load_config, resolve
from tedrisk.contracts import build_contract_tables, link_lots

cfg = load_config()
P = cfg["contract_pull"]
wh = resolve(cfg["paths"]["processed"]) / "warehouse"
files = sorted(resolve(P["subdir"]).glob("contract_*.jsonl"))
notices, seen = [], set()
for f in files:
    for line in f.open(encoding="utf-8"):
        n = json.loads(line)
        if n["publication-number"] not in seen:
            seen.add(n["publication-number"])
            notices.append(n)
cn, cl = build_contract_tables(notices, P["countries"])
cn.to_parquet(wh / "contract_notices.parquet")
cl.to_parquet(wh / "contract_lots.parquet")

award_n = pd.read_parquet(wh / "notices.parquet")
award_l = pd.read_parquet(wh / "lots.parquet")
linked = link_lots(award_l, award_n, cn, cl)
linked.to_parquet(wh / "lots_linked.parquet")
a = ind.analysis_frame(linked, cfg["split"])
a["quarter"] = pd.PeriodIndex(a["publication_date"].str[:10], freq="Q").astype(str)


def pct(x):
    return "n/a" if pd.isna(x) else f"{x:.1%}"


report_name = "refresh_link.md" if os.environ.get("TEDRISK_AS_OF") else "03b_contract_link.md"
R = ["# Milestone 3: contract notices and the link to awards", ""]
months = sorted({f.name.split("_")[2] for f in files})
R += [f"Contract notices: {len(seen):,} read from {len(files)} monthly files ({months[0]} to "
      f"{months[-1]}); {len(cn):,} distinct procedures after dropping repeated announcements; "
      f"{len(cl):,} lots. Award lots analysed: train and tune months only ({len(a):,}).", ""]  # fmt: skip
R += ["## Link rate (award lot to its contract notice)", ""]
rows = ["| group | award lots | procedure found | lot found |", "|---|---|---|---|"]
for key, g in [*a.groupby("country"), *a.groupby("quarter")]:
    rows.append(
        f"| {key} | {len(g):,} | {pct(g['procedure_linked'].mean())} | {pct(g['lot_linked'].mean())} |"
    )
R += rows
R += ["", "A procedure is matched by its procedure identifier, a lot by identifier within it. Awards "
      "in early quarters have a lower rate because their announcements may predate the first "
      "contract month pulled.", ""]  # fmt: skip

lk = a[a["lot_linked"]]
R += ["## Pre-award fields on linked lots", ""]
rows = ["| country | linked lots | estimated value | deadline | place (NUTS) | duration | price-only criteria |",
        "|---|---|---|---|---|---|---|"]  # fmt: skip
for c, g in lk.groupby("country"):
    rows.append(
        f"| {c} | {len(g):,} | {pct(g['cn_estimated_value'].notna().mean())} "
        f"| {pct((g['cn_deadline'] != '').mean())} | {pct((g['cn_nuts'] != '').mean())} "
        f"| {pct(g['cn_duration'].notna().mean())} | {pct(g['price_only'].mean())} |"
    )
R += rows + [""]

u = lk[lk["bids_usable"] & lk["competitive"]].copy()
u["single"] = u["single_bid"].astype(bool)
u["days_to_deadline"] = (
    pd.to_datetime(u["cn_deadline"].replace("", None)) - pd.to_datetime(u["cn_published"])
).dt.days
u["deadline_band"] = pd.cut(
    u["days_to_deadline"],
    [-1, 14, 30, 45, 60, 1000],
    labels=["<=14", "15-30", "31-45", "46-60", ">60"],
)
u["lots_band"] = pd.cut(u["cn_n_lots"], [0, 1, 3, 10, 10000], labels=["1", "2-3", "4-10", ">10"])
u["value_band"] = u.groupby(["country", "cn_currency"])["cn_estimated_value"].transform(
    lambda s: (
        pd.qcut(s, 4, labels=["Q1 low", "Q2", "Q3", "Q4 high"]) if s.notna().sum() > 400 else None
    )
)
R += ["## Single-bid share against pre-award fields (linked, usable, competitive lots)", "",
      "Descriptive only. Value bands are quartiles within country and currency.", ""]  # fmt: skip
for col, label in [("price_only", "price is the only award criterion"), ("deadline_band", "days from announcement to tender deadline"),
                   ("lots_band", "lots in the procedure"), ("value_band", "estimated value quartile")]:  # fmt: skip
    t = ind.rate_table(u.dropna(subset=[col]), ["country", col], "single", ind.MIN_LOTS)
    wide = t.pivot(index=col, columns="country", values="rate")
    cnt = t.pivot(index=col, columns="country", values="n")
    R += [
        f"**{label}**",
        "",
        "| band | " + " | ".join(f"{c} (n)" for c in wide.columns) + " |",
        "|---|" + "---|" * len(wide.columns),
    ]
    for i in wide.index:
        R.append(
            f"| {i} | "
            + " | ".join(f"{pct(wide.loc[i, c])} ({cnt.loc[i, c]:,.0f})" for c in wide.columns)
            + " |"
        )
    R.append("")
fresh = cn[cn["first_deadline"] >= "2026-12-16"]
R += ["## Open tenders in the data", "",
      f"Contract notices with a first tender deadline on or after 2026-12-16: {len(fresh):,} "
      f"({', '.join(f'{c} {n:,}' for c, n in fresh.groupby('country').size().items())}). "
      "These feed the opportunity view in a later milestone.", ""]  # fmt: skip
R += ["## What this means for the model", "",
      "- Most award lots link to an announcement (France least, about two in three). From 2025Q2 the overall rate is 84-88%; 2024Q4 is 66%, so early training months lose more lots, and which lots link may not be random.",
      "- Deadline, place and (outside Germany) duration are usable features. Estimated value is missing for 66-89% of linked lots: it needs a missing-value flag and cannot carry the model. The value quartiles rest on the few lots that have it.",
      "- Differences in single-bid share by field are not adjusted for category or nature. For example, lower shares for price-only tenders in Germany may reflect which categories use price only; not tested.",
      "- The price-only flag and criteria counts are per procedure, not per lot.", ""]  # fmt: skip
(resolve(cfg["paths"]["reports"]) / report_name).write_text("\n".join(R), encoding="utf-8")
print("\n".join(R))
