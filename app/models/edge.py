"""Edge ORM model representing a directed weighted network link."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Float, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db

if TYPE_CHECKING:
    from app.models.node import Node


class Edge(db.Model):
    """Directed edge between two nodes stored in the `edges` table."""

    __tablename__ = "edges"
    __table_args__ = (
        UniqueConstraint(
            "source_node_id",
            "destination_node_id",
            name="uq_edges_source_destination",
        ),
        CheckConstraint("latency > 0", name="ck_edges_latency_positive"),
        CheckConstraint("source_node_id != destination_node_id", name="ck_edges_no_self_loop"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_node_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("nodes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    destination_node_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("nodes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    latency: Mapped[float] = mapped_column(Float, nullable=False)

    source_node: Mapped[Node] = relationship(
        "Node",
        foreign_keys=[source_node_id],
        back_populates="outgoing_edges",
    )
    destination_node: Mapped[Node] = relationship(
        "Node",
        foreign_keys=[destination_node_id],
        back_populates="incoming_edges",
    )

    @property
    def source(self) -> str:
        """Return the source node's human-readable name."""
        return self.source_node.name

    @property
    def destination(self) -> str:
        """Return the destination node's human-readable name."""
        return self.destination_node.name

    def __repr__(self) -> str:
        return (
            f"<Edge id={self.id} source_node_id={self.source_node_id} "
            f"destination_node_id={self.destination_node_id} latency={self.latency}>"
        )
