"""Application lifecycle: CRUD and validation."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.api.schemas import (
    ApplicationCreate,
    ApplicationUpdate,
    BorrowerCreate,
    BusinessCreditCreate,
    GuarantorCreate,
    LoanRequestCreate,
)
from app.infrastructure.models import (
    Borrower,
    BusinessCredit,
    LoanApplication,
    LoanRequest,
    PersonalGuarantor,
)
from app.repositories import ApplicationRepository

# Optional sections for update; create payloads for upserts
_BorrowerData = BorrowerCreate
_GuarantorData = GuarantorCreate
_BusinessCreditData = BusinessCreditCreate | None
_LoanRequestData = LoanRequestCreate


class ApplicationService:
    """Application CRUD; persists borrower, guarantor, business_credit, loan_request."""

    __slots__ = ("_db", "_repo")

    def __init__(self, db: Session) -> None:
        self._db = db
        self._repo = ApplicationRepository(db)

    def create(self, data: ApplicationCreate) -> LoanApplication:
        app = LoanApplication(status="draft")
        self._db.add(app)
        self._db.flush()

        self._upsert_borrower(app.id, data.borrower)
        self._upsert_guarantor(app.id, data.guarantor)
        self._upsert_business_credit(app.id, data.business_credit)
        self._upsert_loan_request(app.id, data.loan_request)

        self._db.commit()
        self._db.refresh(app)
        return self._repo.get_with_relations(app.id)

    def get(self, id: UUID) -> LoanApplication | None:
        return self._repo.get_with_relations(id)

    def list(self, limit: int = 50, offset: int = 0) -> list[LoanApplication]:
        return self._repo.list_all(limit=limit, offset=offset)

    def update(self, id: UUID, data: ApplicationUpdate) -> LoanApplication | None:
        app = self._repo.get(id)
        if not app:
            return None

        if data.status is not None:
            app.status = data.status
        if data.borrower is not None:
            self._upsert_borrower(app.id, data.borrower)
        if data.guarantor is not None:
            self._upsert_guarantor(app.id, data.guarantor)
        if data.business_credit is not None:
            self._upsert_business_credit(app.id, data.business_credit)
        if data.loan_request is not None:
            self._upsert_loan_request(app.id, data.loan_request)

        self._db.commit()
        return self._repo.get_with_relations(id)

    def delete(self, id: UUID) -> bool:
        app = self._repo.get(id)
        if not app:
            return False
        self._db.delete(app)
        self._db.commit()
        return True

    def _upsert_borrower(self, app_id: UUID, data: _BorrowerData) -> None:
        existing = self._db.query(Borrower).filter(Borrower.application_id == app_id).first()
        if existing:
            existing.business_name = data.business_name
            existing.industry = data.industry
            existing.state = data.state
            existing.years_in_business = data.years_in_business
            existing.annual_revenue = data.annual_revenue
            existing.business_type = data.business_type
            existing.ein = data.ein
        else:
            self._db.add(
                Borrower(
                    application_id=app_id,
                    business_name=data.business_name,
                    industry=data.industry,
                    state=data.state,
                    years_in_business=data.years_in_business,
                    annual_revenue=data.annual_revenue,
                    business_type=data.business_type,
                    ein=data.ein,
                )
            )

    def _upsert_guarantor(self, app_id: UUID, data: _GuarantorData) -> None:
        existing = self._db.query(PersonalGuarantor).filter(PersonalGuarantor.application_id == app_id).first()
        if existing:
            existing.fico_score = data.fico_score
            existing.has_bankruptcy = data.has_bankruptcy
            existing.has_tax_lien = data.has_tax_lien
            existing.has_judgment = data.has_judgment
        else:
            self._db.add(
                PersonalGuarantor(
                    application_id=app_id,
                    fico_score=data.fico_score,
                    has_bankruptcy=data.has_bankruptcy,
                    has_tax_lien=data.has_tax_lien,
                    has_judgment=data.has_judgment,
                )
            )

    def _upsert_business_credit(self, app_id: UUID, data: _BusinessCreditData) -> None:
        existing = self._db.query(BusinessCredit).filter(BusinessCredit.application_id == app_id).first()
        if existing:
            if data:
                existing.paynet_score = data.paynet_score
                existing.trade_lines_count = data.trade_lines_count
            else:
                existing.paynet_score = None
                existing.trade_lines_count = 0
        else:
            self._db.add(
                BusinessCredit(
                    application_id=app_id,
                    paynet_score=data.paynet_score if data else None,
                    trade_lines_count=data.trade_lines_count if data else 0,
                )
            )

    def _upsert_loan_request(self, app_id: UUID, data: _LoanRequestData) -> None:
        existing = self._db.query(LoanRequest).filter(LoanRequest.application_id == app_id).first()
        if existing:
            existing.requested_amount = data.requested_amount
            existing.requested_term_months = data.requested_term_months
            existing.equipment_type = data.equipment_type
            existing.equipment_description = data.equipment_description
            existing.equipment_age_years = data.equipment_age_years
            existing.equipment_value = data.equipment_value
        else:
            self._db.add(
                LoanRequest(
                    application_id=app_id,
                    requested_amount=data.requested_amount,
                    requested_term_months=data.requested_term_months,
                    equipment_type=data.equipment_type,
                    equipment_description=data.equipment_description,
                    equipment_age_years=data.equipment_age_years,
                    equipment_value=data.equipment_value,
                )
            )
