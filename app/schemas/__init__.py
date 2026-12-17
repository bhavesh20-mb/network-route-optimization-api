"""Marshmallow schemas package."""

from app.schemas.edge_schema import EdgeCreateSchema, EdgeResponseSchema
from app.schemas.error_schema import (
    ErrorResponseSchema,
    HealthResponseSchema,
    MessageResponseSchema,
)
from app.schemas.node_schema import NodeCreateSchema, NodeResponseSchema
from app.schemas.route_schema import (
    RouteHistoryQuerySchema,
    RouteHistoryResponseSchema,
    ShortestRouteRequestSchema,
    ShortestRouteResponseSchema,
)

__all__ = [
    "NodeCreateSchema",
    "NodeResponseSchema",
    "EdgeCreateSchema",
    "EdgeResponseSchema",
    "ShortestRouteRequestSchema",
    "ShortestRouteResponseSchema",
    "RouteHistoryQuerySchema",
    "RouteHistoryResponseSchema",
    "HealthResponseSchema",
    "MessageResponseSchema",
    "ErrorResponseSchema",
]
