"""Milestone 2b: clean the pulled notices into Parquet tables and write the checks report."""

import json
import os

import pandas as pd

from tedrisk.clean import add_flags, build_tables
from tedrisk.config import load_config, resolve

cfg = load_config()
P = cfg["full_pull"]
files = sorted(resolve(P["subdir"]).glob("award_*.jsonl"))
notices, seen = [], set()
per_file = {}
for f in files:
    n_file = 0
    for line in f.open(encoding="utf-8"):
        n = json.loads(line)
        n_file += 1
        if n["publication-number"] not in seen:
            seen.add(n["publication-number"])
            notices.append(n)
    per_file[f.name] = n_file
n_df, l_df, w_df = build_tables(notices, P["countries"])
lots = add_flags(l_df, n_df)
out = resolve(cfg["paths"]["processed"]) / "warehouse"
out.mkdir(parents=True, exist_ok=True)
n_df.to_parquet(out / "notices.parquet")
lots.to_parquet(out / "lots.parquet")
w_df.to_parquet(out / "winners.parquet")


def pct(x):
    return "n/a" if pd.isna(x) else f"{x:.1%}"


report_name = "refresh_cleaning.md" if os.environ.get("TEDRISK_AS_OF") else "02_cleaning.md"
rep = ["# Milestone 2: cleaned tables and checks", ""]
dup = sum(per_file.values()) - len(notices)
rep += [
    f"Files read: {len(files)}; notice rows read {sum(per_file.values()):,}; "
    f"distinct notices {len(notices):,}; duplicates dropped {dup:,}.",
    f"Dates: {n_df['publication_date'].min()} to {n_df['publication_date'].max()}.",
    f"Notices with buyers in more than one country: "
    f"{(n_df['buyer_countries'].str.contains(',')).sum():,}.",
    f"Lots listed more than once in a notice (collapsed): {(lots['n_result_rows'] > 1).sum():,}; "
    f"of these, bid counts disagree in {lots['bids_conflict'].sum():,}.",
    "",
    "## Tables",
    "",
    f"- notices: {len(n_df):,} rows; lots: {len(lots):,} rows; winners: {len(w_df):,} rows "
    f"({w_df['winner_key'].nunique():,} distinct names).",
    "",
    "## Per country",
    "",
    "| country | notices | lots | lots in aligned notices | tenders basis | esubm fallback "
    "| no stats | single-bid (all) | single-bid (competitive) | zero-tender lots "
    "| result value | tender value | estimate |",
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
]
for c, g in lots.groupby("country"):
    ok = g[g["align_status"] == "ok"]
    u = g[g["bids_usable"]]
    comp = u[u["competitive"]]
    rep.append(
        f"| {c} | {g['publication_number'].nunique():,} | {len(g):,} | {pct(len(ok) / len(g))} "
        f"| {pct((g['bids_basis'] == 'tenders').mean())} "
        f"| {pct((g['bids_basis'] == 't-esubm').mean())} "
        f"| {pct((g['align_status'] == 'no_stats').mean())} "
        f"| {pct(u['single_bid'].mean())} | {pct(comp['single_bid'].mean())} "
        f"| {pct((ok['tenders_received'] == 0).mean())} "
        f"| {pct(g['result_value'].notna().mean())} | {pct((g['n_tender_values'] > 0).mean())} "
        f"| {pct(g['estimated_value'].notna().mean())} |"
    )
rep += ["", "## Procedure types (share of notices)", ""]
pt = n_df.groupby(["country", "procedure_type"]).size().unstack(0).fillna(0)
pt = (pt / pt.sum()).sort_values(pt.columns[0], ascending=False)
rep += ["| procedure | " + " | ".join(pt.columns) + " |", "|---|" + "---|" * len(pt.columns)]
rep += [
    f"| {i or '(empty)'} | " + " | ".join(f"{v:.1%}" for v in r) + " |" for i, r in pt.iterrows()
]
rep += ["", "## Single-bid share by month (usable lots, competitive procedures)", ""]
u = lots[lots["bids_usable"] & lots["competitive"]].copy()
u["month"] = u["publication_date"].str[:7]
m = u.pivot_table(index="month", columns="country", values="single_bid", aggfunc="mean")
rep += ["| month | " + " | ".join(m.columns) + " |", "|---|" + "---|" * len(m.columns)]
rep += [f"| {i} | " + " | ".join(pct(v) for v in r) + " |" for i, r in m.iterrows()]
rep += ["", "## Integrity checks", ""]
checks = {
    "no duplicate (notice, lot) rows": not lots.duplicated(["publication_number", "lot_id"]).any(),
    "every lot belongs to a notice": lots["country"].notna().all(),
    "tenders received are non-negative integers": (lots["tenders_received"].dropna() >= 0).all(),
    "single_bid only where bids_usable": lots.loc[~lots["bids_usable"], "single_bid"].isna().all(),
    "all buyers are in the pulled countries": set(n_df["country"]) <= set(P["countries"]),
    "no negative values": all((lots[c].dropna() > 0).all() for c in
                              ["estimated_value", "result_value", "tender_value_min"]),
}  # fmt: skip
rep += [f"- {'PASS' if ok else 'FAIL'}: {k}" for k, ok in checks.items()]
rep += ["", "Per-file counts are compared with the API totals in `data/processed/m2_pull.log`.", ""]
(resolve(cfg["paths"]["reports"]) / report_name).write_text("\n".join(rep), encoding="utf-8")
print("\n".join(rep))
raise SystemExit(0 if all(checks.values()) else 1)
