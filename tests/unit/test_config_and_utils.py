"""Unit tests for configuration fallback, MySQL pooling options, and datetime utilities."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.config import DEFAULT_SQLITE_URL, _build_engine_options, get_config
from app.utils.datetime_utils import format_utc_iso, parse_iso_datetime


def test_config_sqlite_fallback_and_mysql_pool_options(monkeypatch: pytest.MonkeyPatch) -> None:
    """Falls back to local SQLite when DATABASE_URL is unset and enables MySQL pooling."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    dev_cfg = get_config("development")
    assert dev_cfg.SQLALCHEMY_DATABASE_URI == DEFAULT_SQLITE_URL
    assert dev_cfg.SQLALCHEMY_ENGINE_OPTIONS == {}

    mysql_url = "mysql+pymysql://user:pass@db:3306/network_routes"
    monkeypatch.setenv("DATABASE_URL", mysql_url)
    prod_cfg = get_config("production")
    assert prod_cfg.SQLALCHEMY_DATABASE_URI == mysql_url
    assert prod_cfg.SQLALCHEMY_ENGINE_OPTIONS == {"pool_pre_ping": True, "pool_recycle": 300}
    assert _build_engine_options("sqlite:///local.db") == {}


def test_datetime_utc_normalization_and_validation() -> None:
    """Normalizes timezone offsets to UTC and rejects malformed timestamps."""
    ist = timezone(timedelta(hours=5, minutes=30))
    aware_dt = datetime(2026, 2, 20, 20, 2, 0, tzinfo=ist)
    assert format_utc_iso(aware_dt) == "2026-02-20T14:32:00Z"

    parsed = parse_iso_datetime("2026-02-20T20:02:00+05:30")
    assert parsed == datetime(2026, 2, 20, 14, 32, 0)

    with pytest.raises(ValueError):
        parse_iso_datetime("")

    with pytest.raises(ValueError):
        parse_iso_datetime("12345678")
