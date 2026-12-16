from datetime import date

from fastapi.testclient import TestClient

from tedrisk.config import with_as_of
from tedrisk.site import RateLimiter, create_app


def test_limiter_blocks_then_recovers():
    r = RateLimiter(limit=2, window=60)
    assert r.allow("a", 0) and r.allow("a", 1) and not r.allow("a", 2)
    assert r.allow("b", 2) and r.allow("a", 61)


def test_site_serves_web_and_limits_only_the_api(tmp_path):
    (tmp_path / "index.html").write_text("<h1>hello</h1>", encoding="utf-8")
    client = TestClient(create_app(web=tmp_path, limit=1))
    assert "hello" in client.get("/").text
    assert client.get("/").headers["x-content-type-options"] == "nosniff"
    assert client.get("/api/nothing").status_code == 404
    assert client.get("/api/nothing").status_code == 429
    assert client.get("/").status_code == 200


def test_refresh_date_moves_the_pull_end_and_open_day():
    cfg = {"full_pull": {"end": None}, "contract_pull": {"end": None}, "market": {"as_of": None}}
    out = with_as_of(cfg, "2027-01-10")
    assert out["full_pull"]["end"] == date(2027, 1, 9) == out["contract_pull"]["end"]
    assert out["market"]["as_of"] == date(2027, 1, 10)
    assert with_as_of({"market": {"as_of": 1}}, None) == {"market": {"as_of": 1}}


def test_limit_follows_the_visitor_not_the_changing_proxy(tmp_path):
    client = TestClient(create_app(web=tmp_path, limit=1))
    first = {"cf-connecting-ip": "1.1.1.1", "x-forwarded-for": "1.1.1.1, 10.0.0.1"}
    again = {"cf-connecting-ip": "1.1.1.1", "x-forwarded-for": "1.1.1.1, 10.0.0.2"}
    assert client.get("/api/nothing", headers=first).status_code == 404
    assert client.get("/api/nothing", headers=again).status_code == 429
