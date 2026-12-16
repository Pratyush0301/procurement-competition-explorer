"""Milestone 3a: pull standard contract notices for the chosen countries, by country and month."""

import calendar
from datetime import date

from tedrisk import ted
from tedrisk.config import load_config, resolve

cfg = load_config()
T, P = cfg["ted"], cfg["contract_pull"]
out = resolve(P["subdir"])
out.mkdir(parents=True, exist_ok=True)
start, end = P["start"], P["end"]
y, m = start.year, start.month
while date(y, m, 1) <= end:
    first = date(y, m, 1)
    last = min(date(y, m, calendar.monthrange(y, m)[1]), end)
    for c in P["countries"]:
        path = out / f"contract_{c}_{y}-{m:02d}_to_{last:%Y%m%d}.jsonl"
        query = ted.build_query(P["query"], first, last, c)
        n, total = ted.pull(T, query, P["fields"], path)
        if n == total:  # a complete newer file replaces an earlier partial one of the same month
            for old in out.glob(f"contract_{c}_{y}-{m:02d}_to_*.jsonl"):
                if old != path:
                    old.unlink()
        flag = "" if n == total else "  <-- differs from API total"
        print(f"{c} {y}-{m:02d}: {n} written, API total {total}{flag}", flush=True)
    y, m = (y + 1, 1) if m == 12 else (y, m + 1)
