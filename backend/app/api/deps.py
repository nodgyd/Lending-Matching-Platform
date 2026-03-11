"""FastAPI dependencies - DB session, repositories, etc."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.infrastructure.database import get_db
from app.repositories import ApplicationRepository, LenderRepository

# Type aliases for cleaner dependency injection
DbSession = Annotated[Session, Depends(get_db)]


def get_application_repo(db: DbSession) -> ApplicationRepository:
    return ApplicationRepository(db)


def get_lender_repo(db: DbSession) -> LenderRepository:
    return LenderRepository(db)


ApplicationRepo = Annotated[ApplicationRepository, Depends(get_application_repo)]
LenderRepo = Annotated[LenderRepository, Depends(get_lender_repo)]
