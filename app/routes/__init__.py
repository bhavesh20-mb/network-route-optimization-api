"""REST API routes."""

from app.routes.edges import edges_blp
from app.routes.health import health_blp
from app.routes.nodes import nodes_blp
from app.routes.routes import routes_blp

__all__ = ["health_blp", "nodes_blp", "edges_blp", "routes_blp"]
