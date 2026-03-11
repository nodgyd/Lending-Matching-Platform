"""Underwriting and lender-matching API."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException

from app.api.deps import DbSession
from app.api.schemas import CriterionResultResponse, MatchResultResponse
from app.services import ApplicationService, MatchingService

router = APIRouter(prefix="/matching", tags=["matching"])

MSG_APPLICATION_NOT_FOUND = "Application not found"
MSG_APPLICATION_INCOMPLETE = "Application incomplete: borrower, guarantor, and loan request required"


@router.post("/applications/{application_id}/run", response_model=list[MatchResultResponse])
def run_matching(application_id: UUID, db: DbSession) -> list[dict]:
    """Run lender matching for an application. Returns per-lender eligibility and reasoning."""
    app = ApplicationService(db).get(application_id)
    if not app:
        raise HTTPException(status_code=404, detail=MSG_APPLICATION_NOT_FOUND)
    if not app.borrower or not app.guarantor or not app.loan_request:
        raise HTTPException(status_code=400, detail=MSG_APPLICATION_INCOMPLETE)

    results = MatchingService(db).run(application_id)
    return [_match_to_response(item) for item in results]


def _match_to_response(item: dict) -> dict:
    result = item["result"]
    return {
        "id": result.id,
        "lender_id": result.lender_id,
        "lender_name": item.get("lender_name"),
        "policy_id": result.policy_id,
        "program_id": result.program_id,
        "is_eligible": result.is_eligible,
        "fit_score": result.fit_score,
        "rejection_reasons": result.rejection_reasons,
        "recommended_program": result.recommended_program,
        "criterion_results": [
            {
                "criterion_type": cr.criterion_type,
                "display_name": cr.display_name,
                "passed": cr.passed,
                "message": cr.message,
                "details": cr.details,
            }
            for cr in (result.criterion_results or [])
        ],
    }
