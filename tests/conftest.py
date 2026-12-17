"""Shared pytest fixtures for the Network Route Optimization API test suite."""

from __future__ import annotations

from collections.abc import Generator

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app import create_app
from app.extensions import db


@pytest.fixture()
def app() -> Generator[Flask, None, None]:
    """Create and configure a fresh Flask application instance for each test."""
    application = create_app(config_name="testing")
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture()
def client(app: Flask) -> FlaskClient:
    """Return a Flask test client bound to the isolated test application."""
    return app.test_client()
