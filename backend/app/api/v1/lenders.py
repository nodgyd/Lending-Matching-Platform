"""Lender and policy management API endpoints."""

from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from app.api.deps import DbSession

from app.api.schemas import (
    LenderCreate,
    LenderDetail,
    LenderSummary,
    LenderUpdate,
    LenderPolicyCreate,
    LenderPolicyUpdate,
    LenderPolicyResponse,
    PolicyCriterionCreate,
    PolicyCriterionUpdate,
    PolicyCriterionResponse,
    PolicyProgramCreate,
    PolicyProgramUpdate,
    PolicyProgramResponse,
)
from app.services import PolicyService

router = APIRouter(prefix="/lenders", tags=["lenders"])


@router.post("", response_model=LenderDetail)
def create_lender(data: LenderCreate, db: DbSession) -> dict:
    """Create a new lender with optional policy."""
    service = PolicyService(db)
    lender = service.create_lender(data)
    return _to_detail(lender)


@router.get("", response_model=list[LenderSummary])
def list_lenders(db: DbSession) -> list:
    """List all active lenders."""
    service = PolicyService(db)
    lenders = service.list_lenders()
    return [_to_summary(lender) for lender in lenders]


@router.get("/{id}", response_model=LenderDetail)
def get_lender(id: UUID, db: DbSession) -> dict:
    """Get lender with policies and criteria."""
    service = PolicyService(db)
    lender = service.get_lender(id)
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    return _to_detail(lender)


@router.patch("/{id}", response_model=LenderSummary)
def update_lender(id: UUID, data: LenderUpdate, db: DbSession) -> dict:
    service = PolicyService(db)
    lender = service.update_lender(id, data)
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    return _to_summary(lender)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lender(id: UUID, db: DbSession) -> None:
    """Delete a lender and all their policies. Related match results are removed."""
    service = PolicyService(db)
    if not service.delete_lender(id):
        raise HTTPException(status_code=404, detail="Lender not found")


@router.post("/{id}/policies", response_model=LenderPolicyResponse)
def add_policy(id: UUID, data: LenderPolicyCreate, db: DbSession) -> dict:
    """Add a new policy to a lender."""
    service = PolicyService(db)
    policy = service.add_policy(id, data)
    return _policy_to_response(policy)


@router.patch("/{lender_id}/policies/{policy_id}", response_model=LenderPolicyResponse)
def update_policy(
    lender_id: UUID, policy_id: UUID, data: LenderPolicyUpdate, db: DbSession
) -> dict:
    """Update a policy (name, is_active)."""
    service = PolicyService(db)
    policy = service.get_policy(policy_id)
    if not policy or str(policy.lender_id) != str(lender_id):
        raise HTTPException(status_code=404, detail="Policy not found")
    updated = service.update_policy(
        policy_id, name=data.name, is_active=data.is_active
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Policy not found")
    policy = service.get_policy(policy_id)
    return _policy_to_response(policy)


@router.delete("/{lender_id}/policies/{policy_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_policy(lender_id: UUID, policy_id: UUID, db: DbSession) -> None:
    """Delete a policy and its criteria/programs. Related match results are removed."""
    service = PolicyService(db)
    policy = service.repo.get_policy_with_criteria(policy_id)
    if not policy or str(policy.lender_id) != str(lender_id):
        raise HTTPException(status_code=404, detail="Policy not found")
    if not service.delete_policy(policy_id):
        raise HTTPException(status_code=404, detail="Policy not found")


# ----- Policy criteria (extensibility: edit policies after creation) -----

@router.post(
    "/{lender_id}/policies/{policy_id}/criteria",
    response_model=PolicyCriterionResponse,
)
def add_criterion(
    lender_id: UUID,
    policy_id: UUID,
    data: PolicyCriterionCreate,
    db: DbSession,
) -> dict:
    """Add a criterion to an existing policy."""
    service = PolicyService(db)
    crit = service.add_criterion(policy_id, lender_id, data)
    if not crit:
        raise HTTPException(status_code=404, detail="Policy not found")
    return _criterion_to_response(crit)


@router.patch(
    "/{lender_id}/policies/{policy_id}/criteria/{criterion_id}",
    response_model=PolicyCriterionResponse,
)
def update_criterion(
    lender_id: UUID,
    policy_id: UUID,
    criterion_id: UUID,
    data: PolicyCriterionUpdate,
    db: DbSession,
) -> dict:
    """Update a criterion."""
    service = PolicyService(db)
    crit = service.update_criterion(criterion_id, policy_id, lender_id, data)
    if not crit:
        raise HTTPException(status_code=404, detail="Criterion or policy not found")
    return _criterion_to_response(crit)


@router.delete(
    "/{lender_id}/policies/{policy_id}/criteria/{criterion_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_criterion(
    lender_id: UUID,
    policy_id: UUID,
    criterion_id: UUID,
    db: DbSession,
) -> None:
    """Remove a criterion from a policy."""
    service = PolicyService(db)
    if not service.delete_criterion(criterion_id, policy_id, lender_id):
        raise HTTPException(status_code=404, detail="Criterion or policy not found")


# ----- Policy programs (extensibility) -----

@router.post(
    "/{lender_id}/policies/{policy_id}/programs",
    response_model=PolicyProgramResponse,
)
def add_program(
    lender_id: UUID,
    policy_id: UUID,
    data: PolicyProgramCreate,
    db: DbSession,
) -> dict:
    """Add a program to an existing policy."""
    service = PolicyService(db)
    prog = service.add_program(policy_id, lender_id, data)
    if not prog:
        raise HTTPException(status_code=404, detail="Policy not found")
    return _program_to_response(prog)


@router.patch(
    "/{lender_id}/policies/{policy_id}/programs/{program_id}",
    response_model=PolicyProgramResponse,
)
def update_program(
    lender_id: UUID,
    policy_id: UUID,
    program_id: UUID,
    data: PolicyProgramUpdate,
    db: DbSession,
) -> dict:
    """Update a program."""
    service = PolicyService(db)
    prog = service.update_program(program_id, policy_id, lender_id, data)
    if not prog:
        raise HTTPException(status_code=404, detail="Program or policy not found")
    return _program_to_response(prog)


@router.delete(
    "/{lender_id}/policies/{policy_id}/programs/{program_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_program(
    lender_id: UUID,
    policy_id: UUID,
    program_id: UUID,
    db: DbSession,
) -> None:
    """Remove a program from a policy."""
    service = PolicyService(db)
    if not service.delete_program(program_id, policy_id, lender_id):
        raise HTTPException(status_code=404, detail="Program or policy not found")


def _criterion_to_response(c) -> dict:
    return {
        "id": c.id,
        "criterion_type": c.criterion_type,
        "display_name": c.display_name,
        "description": c.description,
        "config": c.config,
        "is_required": c.is_required,
        "failure_message_template": c.failure_message_template,
        "program_id": c.program_id,
    }


def _program_to_response(p) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "tier_rank": p.tier_rank,
        "min_loan_amount": float(p.min_loan_amount) if p.min_loan_amount else None,
        "max_loan_amount": float(p.max_loan_amount) if p.max_loan_amount else None,
        "min_term_months": p.min_term_months,
        "max_term_months": p.max_term_months,
    }


def _to_summary(lender) -> dict:
    return {
        "id": lender.id,
        "name": lender.name,
        "description": lender.description,
        "is_active": lender.is_active,
    }


def _to_detail(lender) -> dict:
    result = _to_summary(lender)
    result["policies"] = [_policy_to_response(p) for p in (lender.policies or [])]
    return result


def _policy_to_response(policy) -> dict:
    return {
        "id": policy.id,
        "name": policy.name,
        "version": policy.version,
        "is_active": policy.is_active,
        "criteria": [
            {
                "id": c.id,
                "criterion_type": c.criterion_type,
                "display_name": c.display_name,
                "description": c.description,
                "config": c.config,
                "is_required": c.is_required,
                "failure_message_template": c.failure_message_template,
                "program_id": c.program_id,
            }
            for c in (policy.criteria or [])
        ],
        "programs": [
            {
                "id": p.id,
                "name": p.name,
                "tier_rank": p.tier_rank,
                "min_loan_amount": float(p.min_loan_amount) if p.min_loan_amount else None,
                "max_loan_amount": float(p.max_loan_amount) if p.max_loan_amount else None,
                "min_term_months": p.min_term_months,
                "max_term_months": p.max_term_months,
            }
            for p in (policy.programs or [])
        ],
    }
