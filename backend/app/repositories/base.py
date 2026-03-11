"""Base repository with common CRUD operations."""

from typing import Generic, TypeVar
from uuid import UUID

from sqlalchemy.orm import Session

from app.infrastructure.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Generic repository with common operations."""

    def __init__(self, db: Session, model: type[ModelType]) -> None:
        self.db = db
        self.model = model

    def get(self, id: UUID) -> ModelType | None:
        return self.db.get(self.model, id)

    def get_or_raise(self, id: UUID, resource_name: str = "Resource") -> ModelType:
        obj = self.get(id)
        if obj is None:
            from app.core.exceptions import NotFoundError
            raise NotFoundError(resource_name, str(id))
        return obj

    def list_all(self, limit: int = 100, offset: int = 0) -> list[ModelType]:
        return self.db.query(self.model).offset(offset).limit(limit).all()

    def add(self, entity: ModelType) -> ModelType:
        self.db.add(entity)
        self.db.flush()
        return entity
