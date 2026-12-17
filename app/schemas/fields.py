"""Custom strict Marshmallow fields for API contract enforcement."""

from __future__ import annotations

import math
from datetime import datetime
from typing import Any

from marshmallow import fields

from app.utils.datetime_utils import format_utc_iso, parse_iso_datetime


class StrictString(fields.String):
    """Non-empty, non-whitespace string field capped at 255 characters."""

    default_error_messages = {
        "invalid": "Value must be a string.",
        "blank": "Value must not be empty or whitespace.",
        "too_long": "Value must not exceed 255 characters.",
    }

    def _deserialize(self, value: Any, attr: str | None, data: Any, **kwargs: Any) -> str:
        if not isinstance(value, str):
            raise self.make_error("invalid")
        cleaned = value.strip()
        if not cleaned:
            raise self.make_error("blank")
        if len(cleaned) > 255:
            raise self.make_error("too_long")
        return cleaned


class StrictPositiveFloat(fields.Float):
    """Positive numeric field rejecting booleans, strings, non-finite, and <= 0 values."""

    default_error_messages = {
        "invalid": "Latency must be a positive number.",
        "non_positive": "Latency must be greater than 0.",
    }

    def _deserialize(self, value: Any, attr: str | None, data: Any, **kwargs: Any) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise self.make_error("invalid")
        numeric = float(value)
        if not math.isfinite(numeric):
            raise self.make_error("invalid")
        if numeric <= 0:
            raise self.make_error("non_positive")
        return numeric


class CleanNumber(fields.Number):
    """Numeric serialization field preserving integer 0 as 0."""

    def _serialize(
        self,
        value: Any,
        attr: str | None,
        obj: Any,
        **kwargs: Any,
    ) -> int | float | None:
        if value is None:
            return None
        if value == 0:
            return 0
        return float(value)


class StrictPositiveInt(fields.Integer):
    """Positive integer field for query parameters (rejects floats, bools, and <= 0)."""

    default_error_messages = {
        "invalid": "Limit must be a positive integer.",
    }

    def _deserialize(self, value: Any, attr: str | None, data: Any, **kwargs: Any) -> int:
        if isinstance(value, bool):
            raise self.make_error("invalid")
        if isinstance(value, int):
            parsed = value
        elif isinstance(value, str):
            stripped = value.strip()
            is_signed_digits = bool(
                stripped and (stripped.isdigit() or (stripped[0] == "-" and stripped[1:].isdigit()))
            )
            if not is_signed_digits:
                raise self.make_error("invalid")
            parsed = int(stripped)
        else:
            raise self.make_error("invalid")

        if parsed <= 0:
            raise self.make_error("invalid")
        return parsed


class UTCIsoDateTimeField(fields.String):
    """ISO-8601 datetime field parsing input to naive UTC and formatting output with 'Z'."""

    default_error_messages = {
        "invalid": "Invalid ISO-8601 timestamp format.",
    }

    def _deserialize(self, value: Any, attr: str | None, data: Any, **kwargs: Any) -> datetime:
        if not isinstance(value, str):
            raise self.make_error("invalid")
        try:
            return parse_iso_datetime(value)
        except ValueError as exc:
            raise self.make_error("invalid") from exc

    def _serialize(self, value: Any, attr: str | None, obj: Any, **kwargs: Any) -> str | None:
        if value is None:
            return None
        return format_utc_iso(value)
