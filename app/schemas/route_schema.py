"""Marshmallow schemas for shortest route lookup and route history queries."""

from __future__ import annotations

from marshmallow import Schema, fields

from app.schemas.fields import (
    CleanNumber,
    StrictPositiveInt,
    StrictString,
    UTCIsoDateTimeField,
)


class ShortestRouteRequestSchema(Schema):
    """Request payload schema for POST /routes/shortest."""

    source = StrictString(
        required=True,
        metadata={"description": "Origin node name.", "example": "ServerA"},
    )
    destination = StrictString(
        required=True,
        metadata={"description": "Target node name.", "example": "ServerD"},
    )


class ShortestRouteResponseSchema(Schema):
    """Response schema for POST /routes/shortest."""

    total_latency = CleanNumber(required=True, metadata={"example": 23.4})
    path = fields.List(
        fields.Str(),
        required=True,
        metadata={"example": ["ServerA", "ServerB", "ServerD"]},
    )


class RouteHistoryQuerySchema(Schema):
    """Query parameter schema for GET /routes/history."""

    source = StrictString(
        required=False,
        metadata={"description": "Filter by exact source node name."},
    )
    destination = StrictString(
        required=False,
        metadata={"description": "Filter by exact destination node name."},
    )
    limit = StrictPositiveInt(
        required=False,
        metadata={"description": "Maximum number of history records to return."},
    )
    date_from = UTCIsoDateTimeField(
        required=False,
        metadata={"description": "Inclusive start timestamp in ISO-8601 format."},
    )
    date_to = UTCIsoDateTimeField(
        required=False,
        metadata={"description": "Inclusive end timestamp in ISO-8601 format."},
    )


class RouteHistoryResponseSchema(Schema):
    """Response item schema for GET /routes/history."""

    id = fields.Int(required=True, metadata={"example": 1})
    source = fields.Str(required=True, metadata={"example": "ServerA"})
    destination = fields.Str(required=True, metadata={"example": "ServerD"})
    total_latency = CleanNumber(required=True, metadata={"example": 23.4})
    path = fields.List(
        fields.Str(),
        required=True,
        metadata={"example": ["ServerA", "ServerB", "ServerD"]},
    )
    created_at = UTCIsoDateTimeField(
        required=True,
        metadata={"format": "date-time", "example": "2026-02-20T14:32:00Z"},
    )
