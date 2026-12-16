import json

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from tedrisk import api


@pytest.fixture()
def client(tmp_path):
    meta = {"countries": ["DEU"], "model": {"test": {}}}
    (tmp_path / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    tables = {
        "countries": [{"country": "DEU", "rate": 0.2}],
        "categories": [{"country": "DEU", "cpv2": "45", "n": 10, "rate": float("nan")}],
        "top_suppliers": [{"country": "DEU", "cpv2": "45", "name": "A GmbH", "notices": 3,
                           "buyers": 2}],
        "buyers": [{"country": "DEU", "buyer_name": "Stadt Köln", "buyer_hash": "abc", "n": 40,
                    "k": 4, "categories": 1}],
        "buyer_categories": [{"country": "DEU", "buyer_name": "Stadt Köln", "buyer_hash": "abc",
                              "cpv2": "45", "rate": 0.1, "examples": ["1-2026"]}],
        "segments": [{"country": "DEU", "cpv3": "451", "cpv2": "45", "level": "country x cpv3",
                      "lots": 40}],
        "opportunities": [
            {"publication_number": p, "country": "DEU", "cpv2": c, "region": "DE1",
             "probability": v, "single_share": v, "first_deadline": d}
            for p, c, v, d in [("10-2026", "45", 0.2, "2027-01-02"),
                               ("11-2026", "33", 0.9, "2027-02-02")]
        ],
        "tender_lots": [{"publication_number": "10-2026", "lot_id": "LOT-1", "probability": 0.2,
                         "drivers": json.dumps([{"factor": "country"}])}],
    }  # fmt: skip
    for name, rows in tables.items():
        pd.DataFrame(rows).to_parquet(tmp_path / f"{name}.parquet", index=False)
    store = api.Store(tmp_path)
    api.app.dependency_overrides[api.get_store] = lambda: store
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def test_meta_carries_the_caveat_and_source(client):
    body = client.get("/meta").json()
    assert "not findings or accusations" in body["caveat"] and "TED" in body["source"]


def test_missing_values_are_null_and_unknown_country_is_404(client):
    assert client.get("/categories", params={"country": "DEU"}).json()[0]["rate"] is None
    assert client.get("/categories", params={"country": "ITA"}).status_code == 404
    assert client.get("/categories", params={"country": "deu"}).status_code == 422


def test_buyer_search_and_detail_link_to_notices(client):
    found = client.get("/buyers", params={"country": "DEU", "q": "köln"}).json()
    assert found["total"] == 1
    detail = client.get("/buyers/abc").json()
    assert detail["by_category"][0]["examples"][0].endswith("/1-2026")
    assert client.get("/buyers/zzz").status_code == 404


def test_opportunities_sort_and_filter(client):
    items = client.get("/opportunities", params={"country": "DEU"}).json()["items"]
    assert [x["publication_number"] for x in items] == ["11-2026", "10-2026"]
    by_date = client.get("/opportunities", params={"country": "DEU", "sort": "deadline"}).json()
    assert by_date["items"][0]["publication_number"] == "10-2026"
    only = client.get("/opportunities", params={"country": "DEU", "cpv2": "45"}).json()
    assert only["total"] == 1
    bad = client.get("/opportunities", params={"country": "DEU", "limit": 1000})
    assert bad.status_code == 422


def test_tender_checker(client):
    body = client.get("/tenders/10-2026").json()
    assert body["lots_detail"][0]["drivers"] == [{"factor": "country"}]
    assert client.get("/tenders/999-2026").status_code == 404
