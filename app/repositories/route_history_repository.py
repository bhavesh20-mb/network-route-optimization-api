"""Repository for RouteHistory persistence and filtered queries."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import select

from app.extensions import db
from app.models.route_history import RouteHistory


class RouteHistoryRepository:
    """Data-access layer for the `route_history` table."""

    def create(
        self,
        source: str,
        destination: str,
        total_latency: float,
        path: list[str],
    ) -> RouteHistory:
        """Persist a successful route lookup record."""
        record = RouteHistory(
            source=source,
            destination=destination,
            total_latency=float(total_latency),
            path=path,
        )
        db.session.add(record)
        db.session.commit()
        db.session.refresh(record)
        return record

    def query(
        self,
        *,
        source: str | None = None,
        destination: str | None = None,
        limit: int | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> list[RouteHistory]:
        """Query persisted route history ordered newest-first with optional filters."""
        stmt = select(RouteHistory)

        if source is not None:
            stmt = stmt.where(RouteHistory.source == source)
        if destination is not None:
            stmt = stmt.where(RouteHistory.destination == destination)
        if date_from is not None:
            stmt = stmt.where(RouteHistory.created_at >= date_from)
        if date_to is not None:
            stmt = stmt.where(RouteHistory.created_at <= date_to)

        stmt = stmt.order_by(RouteHistory.created_at.desc(), RouteHistory.id.desc())

        if limit is not None:
            stmt = stmt.limit(limit)

        return list(db.session.execute(stmt).scalars().all())
