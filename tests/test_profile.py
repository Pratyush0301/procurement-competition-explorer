import pandas as pd

from tedrisk import ted
from tedrisk.profile import as_list, notice_row, summarise


def test_quarter_and_window_and_query():
    start, end = ted.quarter_range("2025Q4")
    assert (str(start), str(end)) == ("2025-10-01", "2025-12-31")
    w = ted.sample_window("2025Q1", [10, 16])
    assert (str(w[0]), str(w[1])) == ("2025-02-10", "2025-02-16")
    q = ted.build_query("notice-type=can-standard", start, end, "POL")
    assert q.endswith("AND buyer-country=POL") and "publication-date>=20251001" in q


def test_as_list_handles_scalars_and_missing():
    assert as_list(None) == [] and as_list("x") == ["x"] and as_list(["a"]) == ["a"]


def test_notice_row_counts_are_capped_by_lots():
    n = {
        "publication-number": "1-2025",
        "buyer-country": ["POL"],
        "publication-date": "2025-03-03+01:00",
        "result-lot-identifier": ["LOT-1", "LOT-2"],
        "BT-759-LotResult": ["1", "3"],
        "winner-name": ["A", "B", "C"],
        "tender-value": ["10"],
        "procedure-type": "open",
        "customization-id": "eforms-sdk-1.10",
    }
    r = notice_row(n)
    assert r["lots"] == 2 and r["bids_known"] == 2 and r["single_bid"] == 1
    assert r["winner_named"] == 2 and r["value_known"] == 1 and r["estimate_known"] == 0
    assert r["eforms"] and r["competitive"] and r["country"] == "POL"


def test_summarise_pools_by_lots_not_notices():
    rows = pd.DataFrame(
        [notice_row({"buyer-country": ["DEU"], "result-lot-identifier": ["a"] * 9,
                     "BT-759-LotResult": ["2"] * 9}),
         notice_row({"buyer-country": ["DEU"], "result-lot-identifier": ["a"]})]
    )  # fmt: skip
    s = summarise(rows, ["country"]).iloc[0]
    assert s["notices"] == 2 and s["lots"] == 10 and s["bids_known"] == 0.9
