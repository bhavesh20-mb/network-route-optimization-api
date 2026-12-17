"""Business logic for managing directed network edges."""

from __future__ import annotations

from app.models.edge import Edge
from app.repositories.edge_repository import EdgeRepository
from app.repositories.node_repository import NodeRepository
from app.utils.exceptions import DuplicateResourceError, NotFoundError, ValidationError


class EdgeService:
    """Service layer handling edge creation, listing, and deletion."""

    def __init__(
        self,
        edge_repo: EdgeRepository | None = None,
        node_repo: NodeRepository | None = None,
    ) -> None:
        self._edge_repo = edge_repo or EdgeRepository()
        self._node_repo = node_repo or NodeRepository()

    def create_edge(self, source_name: str, destination_name: str, latency: float) -> Edge:
        """Validate endpoints and create a directed edge."""
        if source_name == destination_name:
            raise ValidationError("Self-loop edges are not allowed.")

        source_node = self._node_repo.get_by_name(source_name)
        if source_node is None:
            raise ValidationError(f"Source node '{source_name}' does not exist.")

        destination_node = self._node_repo.get_by_name(destination_name)
        if destination_node is None:
            raise ValidationError(f"Destination node '{destination_name}' does not exist.")

        if self._edge_repo.get_by_endpoints(source_node.id, destination_node.id) is not None:
            raise DuplicateResourceError(
                f"Edge from '{source_name}' to '{destination_name}' already exists."
            )

        return self._edge_repo.create(source_node.id, destination_node.id, latency)

    def list_edges(self) -> list[Edge]:
        """Return all directed edges."""
        return self._edge_repo.list_all()

    def delete_edge(self, edge_id: int) -> None:
        """Delete an edge by ID or raise NotFoundError if missing."""
        edge = self._edge_repo.get_by_id(edge_id)
        if edge is None:
            raise NotFoundError(f"Edge with id {edge_id} not found.")
        self._edge_repo.delete(edge)
