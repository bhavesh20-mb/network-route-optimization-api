"""Flask application factory for the Network Route Optimization API."""

from __future__ import annotations

from typing import Any

from dotenv import load_dotenv
from flask import Flask

from app.config import get_config
from app.extensions import api, db
from app.routes import edges_blp, health_blp, nodes_blp, routes_blp
from app.utils.error_handlers import register_error_handlers


def create_app(config_name: str | None = None, test_config: dict[str, Any] | None = None) -> Flask:
    """Create, configure, and return an initialized Flask application instance."""
    load_dotenv()

    app = Flask(__name__)
    app.config.from_object(get_config(config_name))

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    api.init_app(app)

    # Ensure ORM metadata is registered before table creation.
    from app import models as _models  # noqa: F401

    with app.app_context():
        db.create_all()

    api.register_blueprint(health_blp)
    api.register_blueprint(nodes_blp)
    api.register_blueprint(edges_blp)
    api.register_blueprint(routes_blp)

    register_error_handlers(app)

    return app
