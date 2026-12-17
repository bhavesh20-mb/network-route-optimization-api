"""Marshmallow schemas for Edge request validation and serialization."""

from __future__ import annotations

from typing import Any

from marshmallow import Schema, ValidationError, fields, validates_schema

from app.schemas.fields import StrictPositiveFloat, StrictString


class EdgeCreateSchema(Schema):
    """Request payload schema for POST /edges."""

    source = StrictString(
        required=True,
        metadata={"description": "Source node name.", "example": "ServerA"},
    )
    destination = StrictString(
        required=True,
        metadata={"description": "Destination node name.", "example": "ServerB"},
    )
    latency = StrictPositiveFloat(
        required=True,
        metadata={"description": "Positive edge latency (> 0).", "example": 12.5},
    )

    @validates_schema
    def validate_no_self_loop(self, data: dict[str, Any], **kwargs: Any) -> None:
        """Reject edges whose source and destination point to the same node."""
        if data.get("source") == data.get("destination"):
            raise ValidationError("Source and destination must be different nodes.")


class EdgeResponseSchema(Schema):
    """Response schema representing a directed network edge."""

    id = fields.Int(required=True, metadata={"example": 1})
    source = fields.Str(required=True, metadata={"example": "ServerA"})
    destination = fields.Str(required=True, metadata={"example": "ServerB"})
    latency = fields.Float(required=True, metadata={"example": 12.5})
