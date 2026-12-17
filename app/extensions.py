"""Application extensions and database dialect hooks."""

from __future__ import annotations

import sqlite3
from typing import Any

from flask import jsonify
from flask_smorest import Api
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase
from werkzeug.exceptions import HTTPException


class Base(DeclarativeBase):
    """SQLAlchemy 2.x declarative base class."""


class CustomApi(Api):
    """flask-smorest Api subclass enforcing uniform JSON error payloads."""

    def handle_http_exception(self, error: HTTPException) -> tuple[Any, int]:
        """Serialize Werkzeug HTTP and webargs validation exceptions uniformly."""
        status_code = error.code or 500
        payload: dict[str, Any] = {"error": error.description or error.name}

        data = getattr(error, "data", None)
        if isinstance(data, dict):
            messages = data.get("messages")
            if messages:
                payload["error"] = "Invalid request payload"
                payload["details"] = messages

        return jsonify(payload), status_code


db = SQLAlchemy(model_class=Base)
api = CustomApi()


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection: Any, _connection_record: Any) -> None:
    """Ensure SQLite enforces ON DELETE CASCADE foreign key constraints."""
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
