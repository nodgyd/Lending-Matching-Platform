"""Tests for matching engine and policy checks."""

import os
from decimal import Decimal
from uuid import uuid4

import pytest

from app.matching.schemas import ApplicationContext
from app.matching.checks import FicoCheck, LoanAmountCheck, TimeInBusinessCheck


@pytest.fixture
def sample_context() -> ApplicationContext:
    return ApplicationContext(
        industry="construction",
        state="CA",
        years_in_business=5,
        annual_revenue=Decimal("500000"),
        business_type="llc",
        fico_score=720,
        has_bankruptcy=False,
        has_tax_lien=False,
        has_judgment=False,
        paynet_score=65,
        trade_lines_count=10,
        requested_amount=Decimal("75000"),
        requested_term_months=36,
        equipment_type="construction",
        equipment_age_years=3,
        equipment_value=Decimal("80000"),
    )


class TestFicoCheck:
    def test_passes_when_above_minimum(self, sample_context: ApplicationContext):
        check = FicoCheck()
        result = check.evaluate(
            sample_context, {"min": 650}, "FICO Score", None
        )
        assert result.passed is True
        assert "720" in (result.message or "")

    def test_fails_when_below_minimum(self, sample_context: ApplicationContext):
        check = FicoCheck()
        result = check.evaluate(
            sample_context, {"min": 750}, "FICO Score", None
        )
        assert result.passed is False
        assert "750" in (result.message or "")
        assert "720" in (result.message or "")


class TestLoanAmountCheck:
    def test_passes_when_in_range(self, sample_context: ApplicationContext):
        check = LoanAmountCheck()
        result = check.evaluate(
            sample_context,
            {"min_amount": 10000, "max_amount": 100000},
            "Loan Amount",
            None,
        )
        assert result.passed is True

    def test_fails_when_above_max(self, sample_context: ApplicationContext):
        check = LoanAmountCheck()
        result = check.evaluate(
            sample_context,
            {"min_amount": 10000, "max_amount": 50000},
            "Loan Amount",
            None,
        )
        assert result.passed is False
        assert "50000" in (result.message or "")
        assert "75000" in (result.message or "")


class TestTimeInBusinessCheck:
    def test_passes_when_meets_minimum(self, sample_context: ApplicationContext):
        check = TimeInBusinessCheck()
        result = check.evaluate(
            sample_context, {"min_years": 3}, "Time in Business", None
        )
        assert result.passed is True

    def test_fails_when_below_minimum(self, sample_context: ApplicationContext):
        ctx = ApplicationContext(
            industry="construction",
            state="CA",
            years_in_business=1,
            annual_revenue=Decimal("500000"),
            business_type="llc",
            fico_score=720,
            has_bankruptcy=False,
            has_tax_lien=False,
            has_judgment=False,
            paynet_score=65,
            trade_lines_count=10,
            requested_amount=Decimal("75000"),
            requested_term_months=36,
            equipment_type="construction",
            equipment_age_years=3,
            equipment_value=Decimal("80000"),
        )
        check = TimeInBusinessCheck()
        result = check.evaluate(ctx, {"min_years": 3}, "Time in Business", None)
        assert result.passed is False


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("DATABASE_URL"),
    reason="DATABASE_URL not set; skip integration test",
)
def test_matching_engine_full_run_eligibility_and_rejection_reasons():
    """
    Integration test: run matching engine against real DB with minimal lender policy.
    Asserts eligibility decision and rejection reasons are accurate and clear.
    """
    from app.infrastructure.database import get_db_context
    from app.infrastructure.models import (
        Lender,
        LenderPolicy,
        PolicyCriterion,
        LoanApplication,
        Borrower,
        PersonalGuarantor,
        BusinessCredit,
        LoanRequest,
    )
    from app.matching.engine import MatchingEngine

    engine = MatchingEngine()

    with get_db_context() as db:
        # Create one lender with one policy: FICO min 700, loan amount 10k–100k
        lender = Lender(name=f"Test Lender {uuid4()}", is_active=True)
        db.add(lender)
        db.flush()

        policy = LenderPolicy(lender_id=lender.id, name="Test Policy", is_active=True)
        db.add(policy)
        db.flush()

        db.add(
            PolicyCriterion(
                policy_id=policy.id,
                program_id=None,
                criterion_type="fico_minimum",
                display_name="FICO Score",
                config={"min": 700},
                is_required=True,
                failure_message_template="FICO minimum is {min} but applicant has {actual}",
            )
        )
        db.add(
            PolicyCriterion(
                policy_id=policy.id,
                program_id=None,
                criterion_type="loan_amount",
                display_name="Loan Amount",
                config={"min_amount": 10000, "max_amount": 100000},
                is_required=True,
            )
        )
        db.flush()

        # Application that fails FICO (650 < 700) but would pass loan amount
        app = LoanApplication(status="submitted")
        db.add(app)
        db.flush()

        db.add(
            Borrower(
                application_id=app.id,
                business_name="Test Co",
                industry="construction",
                state="CA",
                years_in_business=5,
                annual_revenue=500000,
            )
        )
        db.add(
            PersonalGuarantor(
                application_id=app.id,
                fico_score=650,
                has_bankruptcy=False,
                has_tax_lien=False,
                has_judgment=False,
            )
        )
        db.add(
            BusinessCredit(
                application_id=app.id,
                paynet_score=60,
                trade_lines_count=5,
            )
        )
        db.add(
            LoanRequest(
                application_id=app.id,
                requested_amount=50000,
                requested_term_months=36,
                equipment_type="construction",
            )
        )
        db.flush()

    # Run matching in a new session so we see committed data
    with get_db_context() as db:
        results = engine.run_matching(db, app.id)

    assert len(results) >= 1
    our_result = next((r for r in results if r.policy_id == policy.id), None)
    assert our_result is not None
    assert our_result.is_eligible is False
    assert our_result.fit_score == 0
    assert our_result.rejection_reasons is not None
    assert any("700" in str(x) and "650" in str(x) for x in our_result.rejection_reasons)
