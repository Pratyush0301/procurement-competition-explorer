"""Milestone 1b: pull one sample week of award notices per quarter (all countries)."""

from tedrisk import ted
from tedrisk.config import load_config, resolve

cfg = load_config()
T = cfg["ted"]
raw = resolve(cfg["paths"]["raw"])
raw.mkdir(parents=True, exist_ok=True)
for q in T["quarters"]:
    start, end = ted.sample_window(q, T["sample_days"])
    query = ted.build_query(T["award_query"], start, end)
    n, total = ted.pull(T, query, T["fields"], raw / f"award_{q}.jsonl")
    flag = "" if n == total else "  <-- differs from API total"
    print(f"{q} {start}..{end}: {n} written, API total {total}{flag}", flush=True)
