"""Business logic for managing network nodes."""

from __future__ import annotations

from app.models.node import Node
from app.repositories.node_repository import NodeRepository
from app.utils.exceptions import DuplicateResourceError, NotFoundError


class NodeService:
    """Service layer handling node creation, listing, and deletion."""

    def __init__(self, node_repo: NodeRepository | None = None) -> None:
        self._node_repo = node_repo or NodeRepository()

    def create_node(self, name: str) -> Node:
        """Create a new unique node or raise DuplicateResourceError."""
        if self._node_repo.get_by_name(name) is not None:
            raise DuplicateResourceError(f"Node '{name}' already exists.")
        return self._node_repo.create(name)

    def list_nodes(self) -> list[Node]:
        """Return all registered nodes."""
        return self._node_repo.list_all()

    def delete_node(self, node_id: int) -> None:
        """Delete a node by ID or raise NotFoundError if missing."""
        node = self._node_repo.get_by_id(node_id)
        if node is None:
            raise NotFoundError(f"Node with id {node_id} not found.")
        self._node_repo.delete(node)
