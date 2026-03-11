"""Loan request policy checks: amount, term, equipment."""

from decimal import Decimal

from app.matching.checks.base import BasePolicyCheck
from app.matching.schemas import ApplicationContext, CheckResult


class LoanAmountCheck(BasePolicyCheck):
    """Check loan amount within min/max.

    Config:
        min_amount: float - Minimum loan amount
        max_amount: float - Maximum loan amount
    """

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        min_amount = Decimal(str(config.get("min_amount", 0)))
        max_amount = config.get("max_amount")
        max_amount = Decimal(str(max_amount)) if max_amount is not None else None

        amount = context.requested_amount
        below_min = amount < min_amount
        above_max = max_amount is not None and amount > max_amount
        passed = not below_min and not above_max

        if below_min:
            msg = failure_template or f"Minimum loan amount is ${min_amount:,.0f} but requested ${amount:,.0f}"
        elif above_max:
            msg = failure_template or f"Maximum loan amount is ${max_amount:,.0f} but requested ${amount:,.0f}"
        else:
            msg = f"Loan amount ${amount:,.0f} is within range ${min_amount:,.0f} - ${max_amount:,.0f}" if max_amount else f"Loan amount ${amount:,.0f} meets minimum ${min_amount:,.0f}"

        return CheckResult(
            passed=passed,
            criterion_type="loan_amount",
            display_name=display_name,
            message=msg,
            details={
                "min_amount": float(min_amount),
                "max_amount": float(max_amount) if max_amount else None,
                "requested_amount": float(amount),
            },
            score_contribution=1.0 if passed else 0.0,
        )


class LoanTermCheck(BasePolicyCheck):
    """Check loan term within min/max months."""

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        min_term = config.get("min_term_months", 0)
        max_term = config.get("max_term_months")

        term = context.requested_term_months
        below_min = term < min_term
        above_max = max_term is not None and term > max_term
        passed = not below_min and not above_max

        if below_min:
            msg = failure_template or f"Minimum term is {min_term} months but requested {term}"
        elif above_max:
            msg = failure_template or f"Maximum term is {max_term} months but requested {term}"
        else:
            msg = f"Term {term} months is within range"

        return CheckResult(
            passed=passed,
            criterion_type="loan_term",
            display_name=display_name,
            message=msg,
            details={"min_term": min_term, "max_term": max_term, "requested_term": term},
            score_contribution=1.0 if passed else 0.0,
        )


class EquipmentTypeCheck(BasePolicyCheck):
    """Check equipment type against allowed/excluded list.

    Config:
        allowed_types: list[str] - Allowed equipment types
        excluded_types: list[str] - Excluded types (alternative to allowed)
    """

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        allowed = [t.lower() for t in config.get("allowed_types", [])]
        excluded = [t.lower() for t in config.get("excluded_types", [])]
        eq_type = context.equipment_type.lower()

        if allowed:
            passed = eq_type in allowed
            if not passed:
                msg = failure_template or f"Equipment type '{context.equipment_type}' not in allowed list"
            else:
                msg = f"Equipment type '{context.equipment_type}' is allowed"
        elif excluded:
            passed = eq_type not in excluded
            if not passed:
                msg = failure_template or f"Equipment type '{context.equipment_type}' is excluded"
            else:
                msg = f"Equipment type '{context.equipment_type}' is not excluded"
        else:
            passed = True
            msg = "No equipment type restrictions"

        return CheckResult(
            passed=passed,
            criterion_type="equipment_type",
            display_name=display_name,
            message=msg,
            details={"applicant_equipment": context.equipment_type},
            score_contribution=1.0 if passed else 0.0,
        )


class EquipmentAgeCheck(BasePolicyCheck):
    """Check maximum equipment age in years.

    Config:
        max_age_years: int - Maximum age of equipment
        allow_null: bool - If no age provided, pass (default True)
    """

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        max_age = config.get("max_age_years")
        allow_null = config.get("allow_null", True)

        if max_age is None:
            return CheckResult(
                passed=True,
                criterion_type="equipment_age",
                display_name=display_name,
                message="No equipment age restriction",
                details={"applicant_equipment_age": context.equipment_age_years},
            )

        if context.equipment_age_years is None:
            passed = allow_null
            msg = "Equipment age not provided" + (" (allowed)" if allow_null else " (required)")
        else:
            passed = context.equipment_age_years <= max_age
            if not passed:
                msg = failure_template or f"Maximum equipment age is {max_age} years but equipment is {context.equipment_age_years} years old"
            else:
                msg = f"Equipment age {context.equipment_age_years} years meets maximum {max_age}"

        return CheckResult(
            passed=passed,
            criterion_type="equipment_age",
            display_name=display_name,
            message=msg,
            details={"max_age": max_age, "applicant_equipment_age": context.equipment_age_years},
            score_contribution=1.0 if passed else 0.0,
        )
