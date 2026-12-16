import math

import pandas as pd
import pytest

from tedrisk.indicators import (
    analysis_frame,
    concentration,
    period_of,
    persistence,
    rate_table,
    wilson,
)

SPLIT = {
    "train": ["2024-10-01", "2025-12-31"],
    "tune": ["2026-01-01", "2026-06-30"],
    "test": ["2026-07-01", "2026-12-14"],
}


def test_wilson_interval_basics():
    lo, hi = wilson(5, 10)
    assert lo < 0.5 < hi and 0 <= lo and hi <= 1
    assert wilson(0, 10)[0] == 0 and wilson(10, 10)[1] == 1
    assert math.isnan(wilson(0, 0)[0])
    assert wilson(50, 100)[1] - wilson(50, 100)[0] < wilson(5, 10)[1] - wilson(5, 10)[0]


def test_test_months_are_removed_and_period_labels():
    df = pd.DataFrame(
        {"publication_date": ["2025-01-05", "2026-06-30", "2026-07-01", "2026-12-01"]}
    )
    out = analysis_frame(df, SPLIT)
    assert out["publication_date"].tolist() == ["2025-01-05", "2026-06-30"]
    assert [period_of(d, SPLIT) for d in df["publication_date"]] == [
        "train",
        "tune",
        "test",
        "test",
    ]
    with pytest.raises(ValueError):
        analysis_frame(df.iloc[[2, 3]], SPLIT)


def test_rate_table_peer_gap_excludes_own_rows():
    rows = [("A", "x", True)] * 40 + [("B", "x", False)] * 40 + [("C", "x", False)] * 40
    df = pd.DataFrame(rows, columns=["buyer", "cat", "single"])
    t = rate_table(df, ["cat", "buyer"], "single", 30, peers=["cat"]).set_index("buyer")
    assert t.loc["A", "peer_rate"] == 0 and t.loc["A", "vs_peers"] == "above peers"
    assert t.loc["B", "peer_rate"] == pytest.approx(0.5) and t.loc["B", "vs_peers"] == "below peers"


def test_small_groups_are_not_reported():
    df = pd.DataFrame(
        {"buyer": ["A"] * 5 + ["B"] * 60, "cat": "x", "single": [True] * 5 + [False] * 60}
    )
    t = rate_table(df, ["cat", "buyer"], "single", 30, peers=["cat"]).set_index("buyer")
    assert not t.loc["A", "reportable"] and t.loc["A", "vs_peers"] == "not enough data"


def test_concentration_hhi_and_repeat_share():
    wins = ["s1"] * 3 + ["s2"] + ["s3"]
    pairs = pd.DataFrame({"buyer": "b", "publication_number": [f"n{i}" for i in range(5)],
                          "winner_key": wins})  # fmt: skip
    r = concentration(pairs, ["buyer"], min_notices=5).iloc[0]
    assert r["notices"] == 5 and r["suppliers"] == 3 and r["top_share"] == pytest.approx(0.6)
    assert r["hhi"] == pytest.approx(0.36 + 0.04 + 0.04)
    assert r["repeat_share"] == pytest.approx(0.6) and r["reportable"]


def test_persistence_needs_enough_lots_in_both_periods():
    rows = []
    for b, early, late in [("a", 0.9, 0.8), ("b", 0.5, 0.5), ("c", 0.1, 0.2), ("d", 0.3, 0.1)]:
        for i in range(20):
            rows.append((b, "2025-01-01", i < early * 20))
            rows.append((b, "2026-01-01", i < late * 20))
    rows.append(("e", "2025-01-01", True))
    df = pd.DataFrame(rows, columns=["buyer", "publication_date", "single"])
    r = persistence(df, "buyer", "single", "2025-10-01")
    assert r["buyers"] == 4 and r["spearman"] > 0.5
