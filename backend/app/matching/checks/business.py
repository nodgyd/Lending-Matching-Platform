"""Business-related policy checks: time in business, revenue, industry."""

from decimal import Decimal

from app.matching.checks.base import BasePolicyCheck
from app.matching.schemas import ApplicationContext, CheckResult


class TimeInBusinessCheck(BasePolicyCheck):
    """Check minimum years in business.

    Config:
        min_years: int - Minimum years in business
    """

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        min_years = config.get("min_years", 0)

        passed = context.years_in_business >= min_years
        if not passed:
            msg = failure_template or f"Minimum {min_years} years in business required, applicant has {context.years_in_business}"
            msg = msg.replace("{min}", str(min_years)).replace("{actual}", str(context.years_in_business))
        else:
            msg = f"Business has {context.years_in_business} years (min {min_years})"

        excess_years = max(0, context.years_in_business - min_years)
        score_contribution = 1.0 + min(excess_years * 0.05, 0.2) if passed else 0.0

        return CheckResult(
            passed=passed,
            criterion_type="time_in_business",
            display_name=display_name,
            message=msg,
            details={"required_min": min_years, "applicant_years": context.years_in_business},
            score_contribution=min(score_contribution, 1.0),
        )


class RevenueCheck(BasePolicyCheck):
    """Check minimum annual revenue.

    Config:
        min_revenue: float - Minimum annual revenue in USD
    """

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        min_revenue = Decimal(str(config.get("min_revenue", 0)))
        app_revenue = context.annual_revenue

        passed = app_revenue >= min_revenue
        if not passed:
            msg = failure_template or f"Minimum revenue ${min_revenue:,.0f} required, applicant has ${app_revenue:,.0f}"
        else:
            msg = f"Revenue ${app_revenue:,.0f} meets minimum ${min_revenue:,.0f}"

        score_contribution = 1.0 if passed else 0.0

        return CheckResult(
            passed=passed,
            criterion_type="minimum_revenue",
            display_name=display_name,
            message=msg,
            details={"required_min": float(min_revenue), "applicant_revenue": float(app_revenue)},
            score_contribution=score_contribution,
        )


class IndustryCheck(BasePolicyCheck):
    """Check industry exclusions (or inclusions).

    Config:
        excluded_industries: list[str] - Industries not eligible (case-insensitive match)
        included_industries: list[str] (optional) - If set, only these industries allowed
    """

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        excluded = [i.lower() for i in config.get("excluded_industries", [])]
        included = [i.lower() for i in config.get("included_industries", [])] or None

        industry_lower = context.industry.lower()

        if included:
            passed = industry_lower in included
            if not passed:
                msg = failure_template or f"Industry '{context.industry}' is not in allowed list: {included}"
            else:
                msg = f"Industry '{context.industry}' is in allowed list"
        elif excluded:
            passed = industry_lower not in excluded
            if not passed:
                msg = failure_template or f"Industry '{context.industry}' is excluded"
            else:
                msg = f"Industry '{context.industry}' is not excluded"
        else:
            passed = True
            msg = "No industry restrictions"

        return CheckResult(
            passed=passed,
            criterion_type="industry",
            display_name=display_name,
            message=msg,
            details={"applicant_industry": context.industry, "excluded": excluded, "included": included},
            score_contribution=1.0 if passed else 0.0,
        )
