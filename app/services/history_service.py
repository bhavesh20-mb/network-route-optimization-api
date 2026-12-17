"""Service orchestrating shortest-route computation and query history persistence."""

from __future__ import annotations

from datetime import datetime

from app.models.route_history import RouteHistory
from app.repositories.edge_repository import EdgeRepository
from app.repositories.node_repository import NodeRepository
from app.repositories.route_history_repository import RouteHistoryRepository
from app.services.routing_service import RouteResult, find_shortest_path
from app.utils.exceptions import NoPathFoundError, ValidationError


class HistoryService:
    """Coordinates shortest-path lookup and route history queries."""

    def __init__(
        self,
        node_repo: NodeRepository | None = None,
        edge_repo: EdgeRepository | None = None,
        history_repo: RouteHistoryRepository | None = None,
    ) -> None:
        self._node_repo = node_repo or NodeRepository()
        self._edge_repo = edge_repo or EdgeRepository()
        self._history_repo = history_repo or RouteHistoryRepository()

    def calculate_and_record_shortest_route(self, source: str, destination: str) -> RouteResult:
        """Compute the shortest directed route and persist successful lookups."""
        if self._node_repo.get_by_name(source) is None:
            raise ValidationError(f"Source node '{source}' does not exist.")
        if self._node_repo.get_by_name(destination) is None:
            raise ValidationError(f"Destination node '{destination}' does not exist.")

        adjacency = self._edge_repo.get_adjacency_map()
        result = find_shortest_path(adjacency, source, destination)
        if result is None:
            raise NoPathFoundError(source, destination)

        self._history_repo.create(
            source=source,
            destination=destination,
            total_latency=float(result.total_latency),
            path=result.path,
        )
        return result

    def list_history(
        self,
        *,
        source: str | None = None,
        destination: str | None = None,
        limit: int | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> list[RouteHistory]:
        """Query persisted route history records with optional filters."""
        return self._history_repo.query(
            source=source,
            destination=destination,
            limit=limit,
            date_from=date_from,
            date_to=date_to,
        )
