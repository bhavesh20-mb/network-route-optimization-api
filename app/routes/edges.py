"""REST endpoints for managing directed network edges."""

from __future__ import annotations

from typing import Any

from app.models.edge import Edge
from app.schemas.edge_schema import EdgeCreateSchema, EdgeResponseSchema
from app.schemas.error_schema import ErrorResponseSchema, MessageResponseSchema
from app.services.edge_service import EdgeService
from app.utils.error_handlers import ApiBlueprint

edges_blp = ApiBlueprint(
    "edges",
    __name__,
    url_prefix="/edges",
    description="Network edge operations",
)


@edges_blp.route("", methods=["POST"])
@edges_blp.arguments(EdgeCreateSchema)
@edges_blp.response(201, EdgeResponseSchema)
@edges_blp.alt_response(400, schema=ErrorResponseSchema, description="Invalid or duplicate edge")
def create_edge(payload: dict[str, Any]) -> Edge:
    """Create a new directed weighted edge between two existing nodes."""
    return EdgeService().create_edge(
        source_name=payload["source"],
        destination_name=payload["destination"],
        latency=payload["latency"],
    )


@edges_blp.route("", methods=["GET"])
@edges_blp.response(200, EdgeResponseSchema(many=True))
def list_edges() -> list[Edge]:
    """List all directed network edges."""
    return EdgeService().list_edges()


@edges_blp.route("/<int:edge_id>", methods=["DELETE"])
@edges_blp.response(200, MessageResponseSchema)
@edges_blp.alt_response(404, schema=ErrorResponseSchema, description="Edge not found")
def delete_edge(edge_id: int) -> dict[str, str]:
    """Delete a directed edge by ID."""
    EdgeService().delete_edge(edge_id)
    return {"message": f"Edge {edge_id} deleted."}
