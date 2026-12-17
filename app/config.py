"""Application configuration classes for local, testing, and production environments."""

from __future__ import annotations

import os
from typing import Any

DEFAULT_SQLITE_URL = "sqlite:///network_routes.db"


def _resolve_database_url() -> str:
    url = os.getenv("DATABASE_URL", "").strip()
    return url or DEFAULT_SQLITE_URL


def _build_engine_options(database_uri: str) -> dict[str, Any]:
    if database_uri.startswith("mysql"):
        return {
            "pool_pre_ping": True,
            "pool_recycle": 300,
        }
    return {}


class BaseConfig:
    """Base Flask and OpenAPI configuration."""

    TESTING = False
    DEBUG = False
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    API_TITLE = "Network Route Optimization API"
    API_VERSION = "1.0.0"
    OPENAPI_VERSION = "3.0.3"
    OPENAPI_URL_PREFIX = "/"
    OPENAPI_JSON_PATH = "openapi.json"
    OPENAPI_SWAGGER_UI_PATH = "/docs"
    OPENAPI_SWAGGER_UI_URL = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:  # noqa: N802
        return _resolve_database_url()

    @property
    def SQLALCHEMY_ENGINE_OPTIONS(self) -> dict[str, Any]:  # noqa: N802
        return _build_engine_options(self.SQLALCHEMY_DATABASE_URI)


class DevelopmentConfig(BaseConfig):
    """Local development configuration."""

    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"


class TestingConfig(BaseConfig):
    """Isolated in-memory SQLite configuration for automated tests."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS: dict[str, Any] = {}


class ProductionConfig(BaseConfig):
    """Production configuration."""

    DEBUG = False


CONFIG_MAP: dict[str, type[BaseConfig]] = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(config_name: str | None = None) -> BaseConfig:
    """Instantiate configuration object for the requested environment name."""
    env_name = (config_name or os.getenv("FLASK_ENV") or "development").strip().lower()
    config_cls = CONFIG_MAP.get(env_name, DevelopmentConfig)
    return config_cls()
