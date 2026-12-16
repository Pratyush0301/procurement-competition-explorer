"""Milestone 1a: count award notices per buyer country and quarter (no notice content pulled)."""

import pandas as pd

from tedrisk import ted
from tedrisk.config import load_config, resolve

cfg = load_config()
T = cfg["ted"]
rows = []
for q in T["quarters"]:
    start, end = ted.quarter_range(q)
    for c in T["countries"]:
        n = ted.count(T, ted.build_query(T["award_query"], start, end, c))
        rows.append({"quarter": q, "country": c, "notices": n})
    print(q, "done", flush=True)
out = resolve(cfg["paths"]["processed"]) / "volume.csv"
pd.DataFrame(rows).to_csv(out, index=False)
print(out)
