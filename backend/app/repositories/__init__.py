"""Repository layer - data access abstraction."""

from app.repositories.application_repository import ApplicationRepository
from app.repositories.lender_repository import LenderRepository

__all__ = ["ApplicationRepository", "LenderRepository"]
