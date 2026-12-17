"""REST endpoints for shortest-path calculation and query history retrieval."""

from __future__ import annotations

from typing import Any

from app.models.route_history import RouteHistory
from app.schemas.error_schema import ErrorResponseSchema
from app.schemas.route_schema import (
    RouteHistoryQuerySchema,
    RouteHistoryResponseSchema,
    ShortestRouteRequestSchema,
    ShortestRouteResponseSchema,
)
from app.services.history_service import HistoryService
from app.services.routing_service import RouteResult
from app.utils.error_handlers import ApiBlueprint

routes_blp = ApiBlueprint(
    "routes",
    __name__,
    url_prefix="/routes",
    description="Shortest route calculation and history operations",
)


@routes_blp.route("/shortest", methods=["POST"])
@routes_blp.arguments(ShortestRouteRequestSchema)
@routes_blp.response(200, ShortestRouteResponseSchema)
@routes_blp.alt_response(400, schema=ErrorResponseSchema, description="Invalid request or node")
@routes_blp.alt_response(404, schema=ErrorResponseSchema, description="No path exists")
def find_shortest_route(payload: dict[str, Any]) -> RouteResult:
    """Compute the minimum-latency directed path and persist successful lookups."""
    return HistoryService().calculate_and_record_shortest_route(
        source=payload["source"],
        destination=payload["destination"],
    )


@routes_blp.route("/history", methods=["GET"])
@routes_blp.arguments(RouteHistoryQuerySchema, location="query")
@routes_blp.response(200, RouteHistoryResponseSchema(many=True))
@routes_blp.alt_response(400, schema=ErrorResponseSchema, description="Invalid filter parameter")
def get_route_history(query_args: dict[str, Any]) -> list[RouteHistory]:
    """Retrieve persisted shortest-route query history with optional filters."""
    return HistoryService().list_history(
        source=query_args.get("source"),
        destination=query_args.get("destination"),
        limit=query_args.get("limit"),
        date_from=query_args.get("date_from"),
        date_to=query_args.get("date_to"),
    )
