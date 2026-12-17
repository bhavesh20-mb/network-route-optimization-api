"""Repository for Edge persistence, adjacency extraction, and queries."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models.edge import Edge


class EdgeRepository:
    """Data-access layer for the `edges` table."""

    def get_by_id(self, edge_id: int) -> Edge | None:
        """Fetch an edge by primary key with endpoint nodes loaded."""
        stmt = (
            select(Edge)
            .options(joinedload(Edge.source_node), joinedload(Edge.destination_node))
            .where(Edge.id == edge_id)
        )
        return db.session.execute(stmt).scalar_one_or_none()

    def get_by_endpoints(self, source_node_id: int, destination_node_id: int) -> Edge | None:
        """Fetch an existing directed edge between two node IDs."""
        stmt = select(Edge).where(
            Edge.source_node_id == source_node_id,
            Edge.destination_node_id == destination_node_id,
        )
        return db.session.execute(stmt).scalar_one_or_none()

    def list_all(self) -> list[Edge]:
        """Return all directed edges ordered by ID ascending."""
        stmt = (
            select(Edge)
            .options(joinedload(Edge.source_node), joinedload(Edge.destination_node))
            .order_by(Edge.id.asc())
        )
        return list(db.session.execute(stmt).scalars().all())

    def create(self, source_node_id: int, destination_node_id: int, latency: float) -> Edge:
        """Persist a directed edge and return it with loaded node relationships."""
        edge = Edge(
            source_node_id=source_node_id,
            destination_node_id=destination_node_id,
            latency=latency,
        )
        db.session.add(edge)
        db.session.commit()
        created = self.get_by_id(edge.id)
        assert created is not None
        return created

    def delete(self, edge: Edge) -> None:
        """Delete an edge."""
        db.session.delete(edge)
        db.session.commit()

    def get_adjacency_map(self) -> dict[str, list[tuple[str, float]]]:
        """Build a directed adjacency list mapping node names to (neighbor, latency) tuples."""
        adjacency: dict[str, list[tuple[str, float]]] = {}
        for edge in self.list_all():
            adjacency.setdefault(edge.source, []).append((edge.destination, edge.latency))
        return adjacency
