"""Load the project config; paths resolve relative to the project root."""

from __future__ import annotations

import os
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(os.environ.get("TEDRISK_ROOT", Path(__file__).resolve().parents[2]))


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    with open(Path(path) if path else ROOT / "config" / "config.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    return with_as_of(cfg, os.environ.get("TEDRISK_AS_OF"))


def with_as_of(cfg: dict[str, Any], as_of: str | None) -> dict[str, Any]:
    """A data refresh moves the build day: pull up to the day before, list tenders open on it."""
    if as_of:
        day = date.fromisoformat(as_of)
        for section in ("full_pull", "contract_pull"):
            if section in cfg:
                cfg[section]["end"] = day - timedelta(days=1)
        if "market" in cfg:
            cfg["market"]["as_of"] = day
    return cfg


def resolve(rel: str | Path) -> Path:
    p = Path(rel)
    return p if p.is_absolute() else ROOT / p
