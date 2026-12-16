import pandas as pd

from tedrisk.contracts import build_contract_tables, contract_rows, link_lots


def cn(**kw):
    base = {
        "publication-number": "10-2025",
        "procedure-identifier": "p1",
        "buyer-country": ["POL"],
        "publication-date": "2025-03-03+01:00",
        "identifier-lot": ["LOT-1", "LOT-2"],
        "estimated-value-lot": ["100", "200"],
        "estimated-value-cur-lot": ["PLN", "PLN"],
        "deadline-receipt-tender-date-lot": ["2025-04-01+02:00"],
        "award-criterion-type-lot": ["price", "quality"],
        "BT-5071-Lot": ["PL911", "PL911"],
    }
    base.update(kw)
    return base


def test_values_align_per_lot_and_single_values_are_shared():
    notice, lots = contract_rows(cn())
    assert [x["cn_estimated_value"] for x in lots] == [100, 200]
    assert [x["cn_deadline"] for x in lots] == ["2025-04-01", "2025-04-01"]
    assert (
        notice["has_quality"]
        and not notice["price_only"]
        and notice["first_deadline"] == "2025-04-01"
    )


def test_misaligned_values_are_left_empty():
    _, lots = contract_rows(cn(**{"estimated-value-lot": ["100", "200", "300"]}))
    assert all(x["cn_estimated_value"] is None for x in lots)


def test_republished_procedure_keeps_first_notice_and_links_to_award_lots():
    second = cn(**{"publication-number": "20-2025", "publication-date": "2025-03-10+01:00"})
    ntab, ltab = build_contract_tables([second, cn()])
    assert ntab["publication_number"].tolist() == ["10-2025"] and len(ltab) == 2
    awards = pd.DataFrame(
        {"publication_number": ["99-2025"] * 3, "lot_id": ["LOT-1", "LOT-2", "LOT-9"]}
    )
    nots = pd.DataFrame({"publication_number": ["99-2025"], "procedure_id": ["p1"]})
    out = link_lots(awards, nots, ntab, ltab)
    assert out["procedure_linked"].all()
    assert out["lot_linked"].tolist() == [True, True, False]
    assert out.loc[0, "cn_estimated_value"] == 100
