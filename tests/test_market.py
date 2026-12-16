import pandas as pd
import pytest

from tedrisk.market import (
    backtest,
    is_company,
    match_segments,
    segment_stats,
    supplier_network,
)


def lots(n, tenders, cpv3="331", region="PL9", country="POL", notices=None):
    return pd.DataFrame(
        {
            "country": country, "cpv3": cpv3, "cpv2": cpv3[:2], "region": region,
            "publication_number": [f"{cpv3}{region}{i % (notices or n)}" for i in range(n)],
            "tenders_received": tenders, "bids_basis": "tenders", "sme_tenders": 0.0,
            "value_eur": 100.0,
        }
    )  # fmt: skip


def test_company_heuristic_keeps_firms_and_drops_people():
    for name in ["müller gmbh", "urtica sp z o o", "acme s a", "dupont sas", "x e v"]:
        assert is_company(name), name
    for name in [
        "jan kowalski",
        "firma handlowa anna nowak",
        "hans meier e k",
        "meier gbr",
        "agata",
    ]:
        assert not is_company(name), name


def test_supplier_network_measures():
    pairs = pd.DataFrame(
        {
            "market": "m",
            "buyer": ["b1", "b1", "b1", "b2"],
            "publication_number": ["1", "2", "3", "4"],
            "winner_key": ["s1", "s1", "s1", "s2"],
        }
    )
    r = supplier_network(pairs, ["market"]).iloc[0]
    assert (r["buyers"], r["suppliers"], r["edges"], r["pairs"]) == (2, 2, 2, 4)
    assert r["hhi"] == pytest.approx(0.75**2 + 0.25**2)
    assert r["repeat_share"] == pytest.approx(0.75) and r["top5_share"] == pytest.approx(1)
    assert r["one_buyer_share"] == 1


def test_segment_needs_enough_lots_and_notices():
    a = segment_stats(lots(40, 1), ["country", "cpv3"]).iloc[0]
    assert a["reportable"] and a["single_share"] == 1
    b = segment_stats(lots(40, 2, notices=3), ["country", "cpv3"]).iloc[0]
    assert not b["reportable"]
    c = segment_stats(lots(4, [0, 1, 2, 3]), ["country", "cpv3"]).iloc[0]
    assert c["no_tender_share"] == 0.25 and c["median_tenders"] == 2 and c["lots"] == 3


def test_open_tender_takes_the_most_specific_reportable_segment():
    past = pd.concat([lots(40, 1), lots(5, 3, region="PL2")], ignore_index=True)
    levels = {
        " x ".join(k): segment_stats(past, list(k))
        for k in (["country", "cpv3", "region"], ["country", "cpv3"], ["country", "cpv2"])
    }
    new = pd.DataFrame(
        {"country": "POL", "cpv3": ["331", "331", "999"], "cpv2": ["33", "33", "99"],
         "region": ["PL9", "PL2", "PL9"]}
    )  # fmt: skip
    out = match_segments(new, levels)
    assert out["segment_level"].tolist() == ["country x cpv3 x region", "country x cpv3", ""]


def test_backtest_orders_bands_by_past_share():
    early = pd.concat([lots(40, 1, cpv3="111"), lots(40, 4, cpv3="222")], ignore_index=True)
    out = backtest(early, early, ["country", "cpv3"], bands=2)
    assert out["later_share"].tolist() == [0.0, 1.0]
