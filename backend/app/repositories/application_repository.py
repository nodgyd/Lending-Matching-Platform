"""Application repository - loan application data access."""

from uuid import UUID

from sqlalchemy.orm import joinedload, Session

from app.infrastructure.models import LoanApplication, MatchResult
from app.repositories.base import BaseRepository


class ApplicationRepository(BaseRepository[LoanApplication]):
    """Repository for loan applications."""

    def __init__(self, db: Session) -> None:
        super().__init__(db, LoanApplication)

    def get_with_relations(self, id: UUID) -> LoanApplication | None:
        """Fetch application with all related entities."""
        return (
            self.db.query(LoanApplication)
            .options(
                joinedload(LoanApplication.borrower),
                joinedload(LoanApplication.guarantor),
                joinedload(LoanApplication.business_credit),
                joinedload(LoanApplication.loan_request),
                joinedload(LoanApplication.match_results).joinedload(
                    MatchResult.criterion_results
                ),
            )
            .filter(LoanApplication.id == id)
            .first()
        )

    def create(self, status: str = "draft") -> LoanApplication:
        """Create a new empty application."""
        app = LoanApplication(status=status)
        return self.add(app)
