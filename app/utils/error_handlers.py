"""Global Flask error handlers and strict request argument parsing."""

from __future__ import annotations

from typing import Any

from flask import Flask, jsonify
from flask.wrappers import Response
from flask_smorest import Blueprint
from marshmallow import Schema
from marshmallow import ValidationError as MarshmallowValidationError
from webargs.flaskparser import FlaskParser
from werkzeug.exceptions import BadRequest, UnsupportedMediaType

from app.utils.exceptions import AppError


class StrictFlaskParser(FlaskParser):
    """Webargs parser that maps all validation and JSON errors to 400 Bad Request."""

    DEFAULT_VALIDATION_STATUS = 400

    def handle_error(
        self,
        error: MarshmallowValidationError,
        req: Any,
        schema: Schema,
        *,
        error_status_code: int | None,
        error_headers: dict[str, str] | None,
    ) -> None:
        """Raise 400 validation exception with structured details."""
        raise AppError(
            message="Invalid request payload",
            status_code=400,
            details=error.messages,
        ) from error


class ApiBlueprint(Blueprint):
    """Project-wide flask-smorest Blueprint using StrictFlaskParser."""

    ARGUMENTS_PARSER = StrictFlaskParser()


def register_error_handlers(app: Flask) -> None:
    """Register global JSON error handlers on the Flask application."""

    @app.errorhandler(AppError)
    def handle_app_error(exc: AppError) -> tuple[Response, int]:
        payload: dict[str, Any] = {"error": exc.message}
        if exc.details is not None:
            payload["details"] = exc.details
        return jsonify(payload), exc.status_code

    @app.errorhandler(BadRequest)
    def handle_bad_request(exc: BadRequest) -> tuple[Response, int]:
        return jsonify({"error": exc.description or "Bad request"}), 400

    @app.errorhandler(UnsupportedMediaType)
    def handle_unsupported_media_type(exc: UnsupportedMediaType) -> tuple[Response, int]:
        return jsonify({"error": exc.description or "Content-Type must be application/json"}), 400

    @app.errorhandler(404)
    def handle_not_found(_exc: Exception) -> tuple[Response, int]:
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def handle_internal_error(_exc: Exception) -> tuple[Response, int]:
        return jsonify({"error": "Internal server error"}), 500
