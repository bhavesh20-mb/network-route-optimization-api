"""Health check endpoint."""

from __future__ import annotations

from sqlalchemy import text

from app.extensions import db
from app.schemas.error_schema import HealthResponseSchema
from app.utils.error_handlers import ApiBlueprint

health_blp = ApiBlueprint("health", __name__, description="Service health and readiness checks")


@health_blp.route("/health", methods=["GET"])
@health_blp.response(200, HealthResponseSchema)
def health_check() -> dict[str, str]:
    """Return service readiness status after verifying database connectivity."""
    db.session.execute(text("SELECT 1"))
    return {"status": "ok"}
