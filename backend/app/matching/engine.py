"""Evaluates applications against lender policies and produces match results."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session, joinedload

from app.infrastructure.models import (
    CriterionResult,
    Lender,
    LenderPolicy,
    LoanApplication,
    MatchResult,
    PolicyCriterion,
    PolicyProgram,
)
from app.matching.checks import get_check_for_criterion
from app.matching.schemas import ApplicationContext

CriterionEval = tuple[PolicyCriterion, bool, str | None]


def build_application_context(application: LoanApplication) -> ApplicationContext:
    """Build a flat context from the application for criterion checks."""
    borrower = application.borrower
    guarantor = application.guarantor
    credit = application.business_credit
    request = application.loan_request

    if not all([borrower, guarantor, request]):
        raise ValueError("Application missing required sections: borrower, guarantor, or loan request")

    return ApplicationContext(
        industry=borrower.industry,
        state=borrower.state,
        years_in_business=borrower.years_in_business,
        annual_revenue=borrower.annual_revenue,
        business_type=borrower.business_type,
        fico_score=guarantor.fico_score,
        has_bankruptcy=guarantor.has_bankruptcy,
        has_tax_lien=guarantor.has_tax_lien,
        has_judgment=guarantor.has_judgment,
        paynet_score=credit.paynet_score if credit else None,
        trade_lines_count=credit.trade_lines_count if credit else 0,
        requested_amount=request.requested_amount,
        requested_term_months=request.requested_term_months,
        equipment_type=request.equipment_type,
        equipment_age_years=request.equipment_age_years,
        equipment_value=request.equipment_value,
    )


def _evaluate_criterion(context: ApplicationContext, criterion: PolicyCriterion) -> tuple[bool, float, str | None]:
    """Run one criterion check. Returns (passed, score_contribution, message)."""
    check = get_check_for_criterion(criterion.criterion_type)
    if not check:
        return True, 0.0, f"Unknown criterion type: {criterion.criterion_type}"

    result = check.evaluate(
        context=context,
        config=criterion.config,
        display_name=criterion.display_name,
        failure_template=criterion.failure_message_template,
    )

    return result.passed, result.score_contribution, result.message


def _compute_fit_score(criterion_results: list[tuple[bool, float]]) -> int:
    """Compute 0-100 fit score from criterion results."""
    if not criterion_results:
        return 0

    all_passed = all(passed for passed, _ in criterion_results)
    if not all_passed:
        return 0

    total = sum(contrib for _, contrib in criterion_results)
    max_possible = len(criterion_results) * 1.0
    raw = (total / max_possible) * 100 if max_possible > 0 else 0
    return min(100, max(0, int(round(raw))))


def evaluate_application_against_policy(
    db: Session,
    application: LoanApplication,
    policy: LenderPolicy,
) -> MatchResult:
    """
    Evaluate application against a single lender policy.
    Returns MatchResult with eligibility, fit score, and criterion details.
    """
    context = build_application_context(application)

    rejection_reasons: list[str] = []
    criterion_results: list[CriterionEval] = []
    best_program: PolicyProgram | None = None
    best_tier_rank = -1

    # Evaluate policy-level criteria (no program)
    policy_criteria = [c for c in policy.criteria if c.program_id is None]
    for criterion in policy_criteria:
        passed, _, msg = _evaluate_criterion(context, criterion)
        criterion_results.append((criterion, passed, msg))
        if not passed and criterion.is_required:
            rejection_reasons.append(msg or f"{criterion.display_name}: failed")

    # If policy has programs, find best matching program
    if policy.programs:
        for program in sorted(policy.programs, key=lambda p: p.tier_rank, reverse=True):
            program_criteria = [c for c in policy.criteria if c.program_id == program.id]
            program_passed = True
            program_rejection: list[str] = []

            for criterion in program_criteria:
                passed, _, msg = _evaluate_criterion(context, criterion)
                criterion_results.append((criterion, passed, msg))
                if not passed and criterion.is_required:
                    program_passed = False
                    program_rejection.append(msg or criterion.display_name)

            if program_passed and program.tier_rank > best_tier_rank:
                best_program = program
                best_tier_rank = program.tier_rank

        if not best_program and rejection_reasons:
            # Add program-specific rejections if we couldn't match any program
            for prog in policy.programs:
                prog_crits = [c for c in policy.criteria if c.program_id == prog.id]
                for c in prog_crits:
                    passed, _, msg = _evaluate_criterion(context, c)
                    if not passed and c.is_required and msg and msg not in rejection_reasons:
                        rejection_reasons.append(msg)
    else:
        # No programs - use policy-level criteria only
        if not rejection_reasons:
            best_tier_rank = 0

    # Determine eligibility: all required criteria must pass
    is_eligible = True
    for criterion, passed, _ in criterion_results:
        if criterion.is_required and not passed:
            is_eligible = False
            break

    if policy.programs and is_eligible and best_program is None:
        is_eligible = False  # No program matched

    # Fit score
    score_inputs = [(passed, 1.0 if passed else 0.0) for _, passed, _ in criterion_results]
    fit_score = _compute_fit_score(score_inputs) if is_eligible else 0

    # Build MatchResult
    match_result = MatchResult(
        application_id=application.id,
        lender_id=policy.lender_id,
        policy_id=policy.id,
        program_id=best_program.id if best_program else None,
        is_eligible=is_eligible,
        fit_score=fit_score,
        rejection_reasons=rejection_reasons if not is_eligible else None,
        recommended_program=best_program.name if best_program else (policy.name if not policy.programs else None),
    )
    db.add(match_result)
    db.flush()

    # Criterion results
    for criterion, passed, msg in criterion_results:
        cr = CriterionResult(
            match_result_id=match_result.id,
            criterion_type=criterion.criterion_type,
            display_name=criterion.display_name,
            passed=passed,
            message=msg,
            details={},
        )
        db.add(cr)

    return match_result


class MatchingEngine:
    """Orchestrates matching of applications against all active lenders."""

    def run_matching(
        self,
        db: Session,
        application_id: UUID,
    ) -> list[MatchResult]:
        """
        Run matching for an application against all active lender policies.
        Persists results and returns them sorted by fit score (desc).
        """
        application = db.get(LoanApplication, application_id)
        if not application:
            raise ValueError(f"Application {application_id} not found")

        # Clear existing results for this application
        db.query(MatchResult).filter(MatchResult.application_id == application_id).delete()

        # Get all active policies
        policies = (
            db.query(LenderPolicy)
            .join(Lender)
            .filter(Lender.is_active == True, LenderPolicy.is_active == True)
            .options(
                joinedload(LenderPolicy.criteria),
                joinedload(LenderPolicy.programs),
            )
            .all()
        )

        results: list[MatchResult] = []
        for policy in policies:
            result = evaluate_application_against_policy(db, application, policy)
            results.append(result)

        db.commit()

        # Reload to get criterion_results
        for r in results:
            db.refresh(r)

        return sorted(results, key=lambda r: r.fit_score, reverse=True)
