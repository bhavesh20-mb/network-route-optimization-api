"""Repository for Node persistence and queries."""

from __future__ import annotations

from sqlalchemy import select

from app.extensions import db
from app.models.node import Node


class NodeRepository:
    """Data-access layer for the `nodes` table."""

    def get_by_id(self, node_id: int) -> Node | None:
        """Fetch a node by primary key."""
        return db.session.get(Node, node_id)

    def get_by_name(self, name: str) -> Node | None:
        """Fetch a node by its unique name."""
        stmt = select(Node).where(Node.name == name)
        return db.session.execute(stmt).scalar_one_or_none()

    def list_all(self) -> list[Node]:
        """Return all nodes ordered by ID ascending."""
        stmt = select(Node).order_by(Node.id.asc())
        return list(db.session.execute(stmt).scalars().all())

    def create(self, name: str) -> Node:
        """Persist a new node and return the refreshed ORM instance."""
        node = Node(name=name)
        db.session.add(node)
        db.session.commit()
        db.session.refresh(node)
        return node

    def delete(self, node: Node) -> None:
        """Delete a node and cascade-delete connected edges."""
        db.session.delete(node)
        db.session.commit()
