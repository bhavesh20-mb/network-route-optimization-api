"""UTC timestamp generation, parsing, and ISO-8601 formatting utilities."""

from __future__ import annotations

from datetime import UTC, datetime


def utc_now() -> datetime:
    """Return current UTC datetime truncated to whole-second precision."""
    return datetime.now(UTC).replace(microsecond=0)


def normalize_to_utc_naive(dt: datetime) -> datetime:
    """Normalize an aware or naive datetime to naive UTC for cross-DB queries."""
    if dt.tzinfo is None:
        return dt
    return dt.astimezone(UTC).replace(tzinfo=None)


def format_utc_iso(dt: datetime) -> str:
    """Format a datetime as an ISO-8601 UTC string ending in 'Z'."""
    utc_dt = dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt.astimezone(UTC)
    return utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso_datetime(raw_value: str) -> datetime:
    """Parse an ISO-8601 date or timestamp string into a naive UTC datetime."""
    if not isinstance(raw_value, str) or not raw_value.strip():
        raise ValueError("Timestamp must be a non-empty ISO-8601 string.")

    cleaned = raw_value.strip()
    # Reject compact numeric strings without separators (e.g., "12345678")
    if "-" not in cleaned and ":" not in cleaned:
        raise ValueError(f"Invalid ISO-8601 timestamp format: {raw_value}")

    parsed = datetime.fromisoformat(cleaned)
    return normalize_to_utc_naive(parsed)
