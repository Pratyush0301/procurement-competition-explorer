"""Small client for the public TED search API (anonymous, read-only)."""

from __future__ import annotations

import calendar
import json
import time
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import requests


def quarter_range(q: str) -> tuple[date, date]:
    """'2025Q2' -> (2025-04-01, 2025-06-30)."""
    year, quarter = int(q[:4]), int(q[5])
    first = 3 * (quarter - 1) + 1
    return date(year, first, 1), date(year, first + 2, calendar.monthrange(year, first + 2)[1])


def sample_window(q: str, days: list[int]) -> tuple[date, date]:
    """One calendar window in the middle month of the quarter."""
    year, quarter = int(q[:4]), int(q[5])
    month = 3 * (quarter - 1) + 2
    return date(year, month, days[0]), date(year, month, days[1])


def date_clause(start: date, end: date) -> str:
    return f"publication-date>={start:%Y%m%d} AND publication-date<={end:%Y%m%d}"


def build_query(base: str, start: date, end: date, country: str | None = None) -> str:
    q = f"{base} AND {date_clause(start, end)}"
    return f"{q} AND buyer-country={country}" if country else q


def search(cfg: dict, query: str, fields: list[str], page: int = 1, limit: int | None = None):
    body = {
        "query": query,
        "fields": fields,
        "page": page,
        "limit": limit or cfg["page_size"],
        "scope": "ALL",
        "paginationMode": "PAGE_NUMBER",
    }
    last = None
    for attempt in range(cfg["retries"]):
        try:
            r = requests.post(cfg["url"], json=body, timeout=120)
            if r.status_code == 200:
                time.sleep(cfg["pause_seconds"])
                return r.json()
            last = f"HTTP {r.status_code}: {r.text[:300]}"
            if r.status_code < 500 and r.status_code != 429:
                break
        except requests.RequestException as e:
            last = str(e)
        time.sleep(2**attempt)
    raise RuntimeError(f"TED search failed: {last}")


def count(cfg: dict, query: str) -> int:
    return int(search(cfg, query, ["publication-number"], limit=1)["totalNoticeCount"])


def pages(cfg: dict, query: str, fields: list[str]) -> Iterator[list[dict]]:
    first = search(cfg, query, fields, 1)
    total = int(first["totalNoticeCount"])
    yield first["notices"]
    got, page = len(first["notices"]), 1
    while got < total:
        page += 1
        batch = search(cfg, query, fields, page)["notices"]
        if not batch:
            break
        got += len(batch)
        yield batch


def pull(cfg: dict, query: str, fields: list[str], out: Path) -> tuple[int, int]:
    """Write de-duplicated notices to a JSON-lines file; returns (rows written, API total).

    The file is written under a temporary name and renamed at the end, so an interrupted pull
    is repeated in full and a finished one is skipped.
    """
    if out.exists():
        n = sum(1 for _ in out.open(encoding="utf-8"))
        return n, n
    total = count(cfg, query)
    seen: set[str] = set()
    tmp = out.with_suffix(".part")
    with tmp.open("w", encoding="utf-8") as f:
        for batch in pages(cfg, query, fields):
            for n in batch:
                key = n["publication-number"]
                if key not in seen:
                    seen.add(key)
                    f.write(json.dumps(n, ensure_ascii=False) + "\n")
    tmp.replace(out)
    return len(seen), total
