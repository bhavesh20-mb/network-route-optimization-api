"""Marshmallow schemas for Node request validation and serialization."""

from __future__ import annotations

from marshmallow import Schema, fields

from app.schemas.fields import StrictString


class NodeCreateSchema(Schema):
    """Request payload schema for POST /nodes."""

    name = StrictString(
        required=True,
        metadata={"description": "Unique name of the network node.", "example": "ServerA"},
    )


class NodeResponseSchema(Schema):
    """Response schema representing a single network node."""

    id = fields.Int(required=True, metadata={"example": 1})
    name = fields.Str(required=True, metadata={"example": "ServerA"})
