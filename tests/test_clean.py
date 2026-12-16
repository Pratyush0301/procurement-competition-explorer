import pandas as pd

from tedrisk.clean import add_flags, build_tables, lot_rows, normalise_name, winner_names


def notice(**kw):
    base = {
        "publication-number": "1-2025",
        "buyer-country": ["DEU"],
        "publication-date": "2025-03-03+01:00",
        "procedure-type": "open",
        "result-lot-identifier": ["LOT-1", "LOT-2"],
        "BT-759-LotResult": ["3", "2", "1", "1", "1", "1"],
        "BT-760-LotResult": ["tenders", "t-esubm", "t-sme"] * 2,
    }
    base.update(kw)
    return base


def test_total_tenders_come_from_the_tenders_statistic_not_every_statistic():
    rows = lot_rows(notice())
    assert [r["tenders_received"] for r in rows] == [3, 1]
    assert {r["bids_basis"] for r in rows} == {"tenders"}
    assert [r["sme_tenders"] for r in rows] == [1, 1]


def test_fallback_to_electronic_submissions_is_flagged():
    n = notice(**{"BT-759-LotResult": ["4", "2"], "BT-760-LotResult": ["t-esubm", "t-esubm"]})
    rows = lot_rows(n)
    assert [(r["tenders_received"], r["bids_basis"]) for r in rows] == [
        (4, "t-esubm"),
        (2, "t-esubm"),
    ]


def test_irregular_shapes_are_marked_not_guessed():
    odd = notice(**{"BT-759-LotResult": ["3", "2", "1"], "BT-760-LotResult": ["tenders"] * 3})
    assert {r["align_status"] for r in lot_rows(odd)} == {"misaligned"}
    mixed = notice(**{"BT-759-LotResult": ["3", "2", "1", "1"],
                      "BT-760-LotResult": ["tenders", "t-sme", "tenders", "t-esubm"]})  # fmt: skip
    assert {r["align_status"] for r in lot_rows(mixed)} == {"misaligned"}
    assert {r["align_status"] for r in lot_rows(notice(**{"BT-759-LotResult": []}))} == {"no_stats"}
    assert all(r["tenders_received"] is None for r in lot_rows(odd))


def test_values_only_when_aligned_and_placeholders_dropped():
    n = notice(**{"result-value-lot": ["100.5", "-1"], "tender-lot-identifier": ["LOT-1", "LOT-1"],
                  "tender-value": ["10", "20"], "tender-value-cur": ["EUR", "EUR"],
                  "estimated-value-lot": ["5"]})  # fmt: skip
    r = lot_rows(n)
    assert r[0]["result_value"] == 100.5 and r[1]["result_value"] is None
    assert r[0]["tender_value_min"] == 10 and r[0]["tender_value_max"] == 20
    assert r[1]["n_tender_values"] == 0
    assert r[0]["estimated_value"] is None  # one value for two lots: not aligned


def test_winners_are_deduplicated_and_normalised():
    n = notice(**{"winner-name": {"deu": ["Müller GmbH", "Müller GmbH", "Alpha AG"]}})
    assert winner_names(n) == ["Müller GmbH", "Alpha AG"]
    assert normalise_name("  Müller  GmbH. ") == "müller gmbh"


def test_single_bid_excludes_zero_tender_and_unusable_lots():
    notices = [notice(**{"BT-759-LotResult": ["1", "0", "1", "0", "1", "0"]}),
               notice(**{"publication-number": "2-2025", "BT-759-LotResult": ["5"],
                         "BT-760-LotResult": ["tenders"]})]  # fmt: skip
    n_df, l_df, w_df = build_tables(notices)
    flagged = add_flags(l_df, n_df)
    ok = flagged[flagged["publication_number"] == "1-2025"].set_index("lot_id")
    assert ok.loc["LOT-1", "single_bid"] == True  # noqa: E712
    assert pd.isna(ok.loc["LOT-2", "single_bid"])  # zero tenders: not part of the rate
    bad = flagged[flagged["publication_number"] == "2-2025"]
    assert (~bad["bids_usable"]).all() and bad["single_bid"].isna().all()
    assert len(n_df) == 2 and len(w_df) == 0


def test_repeated_lot_is_collapsed_and_conflicts_flagged():
    base = {"result-lot-identifier": ["LOT-1", "LOT-1"], "BT-760-LotResult": ["tenders"] * 2}
    r = lot_rows(notice(**base, **{"BT-759-LotResult": ["4", "4"]}))
    assert len(r) == 1 and r[0]["n_result_rows"] == 2 and not r[0]["bids_conflict"]
    assert lot_rows(notice(**base, **{"BT-759-LotResult": ["4", "2"]}))[0]["bids_conflict"]


def test_country_is_the_pulled_one_when_buyers_differ():
    from tedrisk.clean import buyer_country

    n = {"buyer-country": ["NLD", "DEU"]}
    assert buyer_country(n, ["DEU", "POL", "FRA"]) == "DEU"
    assert buyer_country(n, None) == "NLD"
