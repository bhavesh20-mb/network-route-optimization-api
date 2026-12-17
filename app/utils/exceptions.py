"""Domain-specific exception classes."""

from __future__ import annotations

from typing import Any


class AppError(Exception):
    """Base application error mapped directly to an HTTP JSON error response."""

    status_code: int = 400

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        details: Any = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.details = details


class ValidationError(AppError):
    """Raised when input validation or domain constraints fail."""

    status_code = 400


class DuplicateResourceError(AppError):
    """Raised when attempting to create a duplicate node or directed edge."""

    status_code = 400


class NotFoundError(AppError):
    """Raised when a requested resource cannot be located."""

    status_code = 404


class NoPathFoundError(NotFoundError):
    """Raised when no directed path exists between source and destination."""

    def __init__(self, source: str, destination: str) -> None:
        super().__init__(f"No path exists between {source} and {destination}")
