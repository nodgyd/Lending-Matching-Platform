"""Application CRUD and lifecycle API."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import ApplicationRepo, DbSession
from app.api.schemas import (
    ApplicationCreate,
    ApplicationDetail,
    ApplicationSummary,
    ApplicationUpdate,
)
from app.infrastructure.models import Lender, LoanApplication
from app.services import ApplicationService

router = APIRouter(prefix="/applications", tags=["applications"])

MSG_APPLICATION_NOT_FOUND = "Application not found"


def _service(db: Session) -> ApplicationService:
    return ApplicationService(db)


@router.post("", response_model=ApplicationDetail)
def create_application(
    data: ApplicationCreate,
    db: DbSession,
    repo: ApplicationRepo,
) -> dict:
    app = _service(db).create(data)
    return _to_detail(app, db)


@router.get("", response_model=list[ApplicationSummary])
def list_applications(
    db: DbSession,
    repo: ApplicationRepo,
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    apps = _service(db).list(limit=limit, offset=offset)
    return [_to_summary(a) for a in apps]


@router.get("/{id}", response_model=ApplicationDetail)
def get_application(id: UUID, db: DbSession, repo: ApplicationRepo) -> dict:
    app = _service(db).get(id)
    if not app:
        raise HTTPException(status_code=404, detail=MSG_APPLICATION_NOT_FOUND)
    return _to_detail(app, db)


@router.patch("/{id}", response_model=ApplicationDetail)
def update_application(
    id: UUID,
    data: ApplicationUpdate,
    db: DbSession,
    repo: ApplicationRepo,
) -> dict:
    app = _service(db).update(id, data)
    if not app:
        raise HTTPException(status_code=404, detail=MSG_APPLICATION_NOT_FOUND)
    return _to_detail(app, db)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
def delete_application(id: UUID, db: DbSession, repo: ApplicationRepo) -> None:
    if not _service(db).delete(id):
        raise HTTPException(status_code=404, detail=MSG_APPLICATION_NOT_FOUND)


def _to_summary(app: LoanApplication) -> dict:
    return {
        "id": app.id,
        "status": app.status,
        "created_at": app.created_at,
        "updated_at": app.updated_at,
    }


def _to_detail(app: LoanApplication, db: Session | None = None) -> dict:
    result: dict = {
        "id": app.id,
        "status": app.status,
        "created_at": app.created_at,
        "updated_at": app.updated_at,
        "borrower": _serialize_borrower(app.borrower),
        "guarantor": _serialize_guarantor(app.guarantor),
        "business_credit": _serialize_business_credit(app.business_credit),
        "loan_request": _serialize_loan_request(app.loan_request),
        "match_results": None,
    }
    if app.match_results and db:
        result["match_results"] = _serialize_match_results(app.match_results, db)
    return result


def _serialize_borrower(borrower) -> dict | None:
    if not borrower:
        return None
    return {
        "business_name": borrower.business_name,
        "industry": borrower.industry,
        "state": borrower.state,
        "years_in_business": borrower.years_in_business,
        "annual_revenue": float(borrower.annual_revenue),
        "business_type": borrower.business_type,
        "ein": borrower.ein,
    }


def _serialize_guarantor(guarantor) -> dict | None:
    if not guarantor:
        return None
    return {
        "fico_score": guarantor.fico_score,
        "has_bankruptcy": guarantor.has_bankruptcy,
        "has_tax_lien": guarantor.has_tax_lien,
        "has_judgment": guarantor.has_judgment,
    }


def _serialize_business_credit(credit) -> dict | None:
    if not credit:
        return None
    return {
        "paynet_score": credit.paynet_score,
        "trade_lines_count": credit.trade_lines_count,
    }


def _serialize_loan_request(request) -> dict | None:
    if not request:
        return None
    return {
        "requested_amount": float(request.requested_amount),
        "requested_term_months": request.requested_term_months,
        "equipment_type": request.equipment_type,
        "equipment_description": request.equipment_description,
        "equipment_age_years": request.equipment_age_years,
        "equipment_value": float(request.equipment_value) if request.equipment_value else None,
    }


def _serialize_match_results(match_results, db: Session) -> list[dict]:
    out = []
    for mr in match_results:
        lender = db.get(Lender, mr.lender_id) if mr.lender_id else None
        out.append({
            "id": mr.id,
            "lender_id": mr.lender_id,
            "lender_name": lender.name if lender else None,
            "policy_id": mr.policy_id,
            "is_eligible": mr.is_eligible,
            "fit_score": mr.fit_score,
            "rejection_reasons": mr.rejection_reasons,
            "recommended_program": mr.recommended_program,
            "criterion_results": [
                {"criterion_type": cr.criterion_type, "display_name": cr.display_name, "passed": cr.passed, "message": cr.message, "details": cr.details}
                for cr in (mr.criterion_results or [])
            ],
        })
    return out
