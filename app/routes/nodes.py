"""REST endpoints for managing network nodes."""

from __future__ import annotations

from typing import Any

from app.models.node import Node
from app.schemas.error_schema import ErrorResponseSchema, MessageResponseSchema
from app.schemas.node_schema import NodeCreateSchema, NodeResponseSchema
from app.services.node_service import NodeService
from app.utils.error_handlers import ApiBlueprint

nodes_blp = ApiBlueprint(
    "nodes",
    __name__,
    url_prefix="/nodes",
    description="Network node operations",
)


@nodes_blp.route("", methods=["POST"])
@nodes_blp.arguments(NodeCreateSchema)
@nodes_blp.response(201, NodeResponseSchema)
@nodes_blp.alt_response(400, schema=ErrorResponseSchema, description="Invalid or duplicate node")
def create_node(payload: dict[str, Any]) -> Node:
    """Create a new unique network node."""
    return NodeService().create_node(payload["name"])


@nodes_blp.route("", methods=["GET"])
@nodes_blp.response(200, NodeResponseSchema(many=True))
def list_nodes() -> list[Node]:
    """List all registered network nodes."""
    return NodeService().list_nodes()


@nodes_blp.route("/<int:node_id>", methods=["DELETE"])
@nodes_blp.response(200, MessageResponseSchema)
@nodes_blp.alt_response(404, schema=ErrorResponseSchema, description="Node not found")
def delete_node(node_id: int) -> dict[str, str]:
    """Delete a network node and cascade-delete its connected edges."""
    NodeService().delete_node(node_id)
    return {"message": f"Node {node_id} deleted."}
