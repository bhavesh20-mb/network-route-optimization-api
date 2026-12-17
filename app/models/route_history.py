"""RouteHistory ORM model persisting successful shortest-path lookups."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db
from app.utils.datetime_utils import utc_now


class RouteHistory(db.Model):
    """Persisted shortest-path query stored in the `route_history` table."""

    __tablename__ = "route_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    destination: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    total_latency: Mapped[float] = mapped_column(Float, nullable=False)
    path: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        index=True,
    )

    def __repr__(self) -> str:
        return (
            f"<RouteHistory id={self.id} source={self.source!r} "
            f"destination={self.destination!r} total_latency={self.total_latency}>"
        )
