"""Lender repository - lender and policy data access."""

from uuid import UUID

from sqlalchemy.orm import joinedload, Session

from app.infrastructure.models import Lender, LenderPolicy, PolicyCriterion, PolicyProgram
from app.repositories.base import BaseRepository


class LenderRepository(BaseRepository[Lender]):
    """Repository for lenders and policies."""

    def __init__(self, db: Session) -> None:
        super().__init__(db, Lender)

    def get_with_policies(self, id: UUID) -> Lender | None:
        """Fetch lender with policies, programs, and criteria."""
        return (
            self.db.query(Lender)
            .options(
                joinedload(Lender.policies)
                .joinedload(LenderPolicy.programs),
                joinedload(Lender.policies)
                .joinedload(LenderPolicy.criteria),
            )
            .filter(Lender.id == id)
            .first()
        )

    def list_active_lenders(self) -> list[Lender]:
        """List all active lenders."""
        return self.db.query(Lender).filter(Lender.is_active == True).all()

    def get_policy_with_criteria(self, policy_id: UUID) -> LenderPolicy | None:
        """Fetch policy with programs and criteria."""
        return (
            self.db.query(LenderPolicy)
            .options(
                joinedload(LenderPolicy.programs),
                joinedload(LenderPolicy.criteria),
                joinedload(LenderPolicy.lender),
            )
            .filter(LenderPolicy.id == policy_id)
            .first()
        )
