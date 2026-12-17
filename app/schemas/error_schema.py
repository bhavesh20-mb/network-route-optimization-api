"""Shared status, deletion message, and error response schemas."""

from __future__ import annotations

from marshmallow import Schema, fields


class HealthResponseSchema(Schema):
    """Response schema for GET /health."""

    status = fields.Str(required=True, metadata={"example": "ok"})


class MessageResponseSchema(Schema):
    """Generic message response schema for delete operations."""

    message = fields.Str(required=True, metadata={"example": "Resource deleted"})


class ErrorResponseSchema(Schema):
    """Structured JSON error schema."""

    error = fields.Str(required=True, metadata={"example": "Validation error"})
    details = fields.Raw(required=False)
