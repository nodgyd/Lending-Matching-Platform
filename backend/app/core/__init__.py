"""Core module - configuration, exceptions, shared utilities."""

from app.core.exceptions import (
    NotFoundError,
    ValidationError as AppValidationError,
)

__all__ = ["NotFoundError", "AppValidationError"]
