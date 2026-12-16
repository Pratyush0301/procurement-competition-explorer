import pandas as pd

from tedrisk.features import add_history, asof_counts, population


def events(rows):
    df = pd.DataFrame(rows, columns=["date", "single", "country", "cpv2", "buyer"])
    df["date"] = pd.to_datetime(df["date"]).astype("datetime64[ns]")
    return df


def row(asof, buyer="b"):
    df = pd.DataFrame(
        {"asof": pd.to_datetime([asof]), "country": "POL", "cpv2": "33", "buyer": buyer}
    )
    df["asof"] = df["asof"].astype("datetime64[ns]")
    return df


def test_history_uses_only_strictly_earlier_awards():
    ev = events([("2025-01-01", True, "POL", "33", "b"), ("2025-02-01", False, "POL", "33", "b"),
                 ("2025-03-01", True, "POL", "33", "b")])  # fmt: skip
    for day, k, n in [("2025-01-01", 0, 0), ("2025-02-01", 1, 1), ("2025-03-02", 2, 3)]:
        c = asof_counts(row(day), ev, ["buyer"]).iloc[0]
        assert (c["k"], c["n"]) == (k, n)


def test_future_awards_never_change_a_feature():
    past = [("2025-01-01", True, "POL", "33", "b"), ("2025-01-02", False, "POL", "33", "c")]
    future = [("2025-06-01", True, "POL", "33", "b")] * 50
    a = add_history(row("2025-03-01"), events(past))
    b = add_history(row("2025-03-01"), events(past + future))
    pd.testing.assert_frame_equal(a, b)


def test_rows_keep_their_order_and_new_buyer_falls_back_to_market():
    ev = events([("2025-01-01", True, "POL", "33", "b")])
    rows = pd.concat([row("2025-05-01", "b"), row("2025-02-01", "new")], ignore_index=True)
    out = add_history(rows, ev)
    assert out["buyer"].tolist() == ["b", "new"]
    assert out.loc[1, "hist_buyer_n"] == 0
    assert out.loc[1, "hist_buyer_rate"] == out.loc[1, "hist_market_rate"]


def test_population_funnel():
    df = pd.DataFrame(
        {
            "procedure_type": ["open", "open", "neg-w-call", "open", "open"],
            "bids_usable": [True, False, True, True, True],
            "lot_linked": [True, True, True, False, True],
            "cn_published": ["2025-01-01", "2025-01-01", "2025-01-01", None, "2025-09-01"],
            "publication_date": ["2025-05-01"] * 5,
        }
    )
    out, funnel = population(df)
    assert len(out) == 1 and [n for _, n in funnel] == [5, 4, 3, 2, 1]
