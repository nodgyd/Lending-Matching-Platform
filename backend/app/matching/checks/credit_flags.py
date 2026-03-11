"""Credit history flag checks - bankruptcy, tax lien, judgment."""

from app.matching.checks.base import BasePolicyCheck
from app.matching.schemas import ApplicationContext, CheckResult


class CreditFlagsCheck(BasePolicyCheck):
    """Check for disqualifying credit events.

    Config:
        allow_bankruptcy: bool - If False, bankruptcy disqualifies
        allow_tax_lien: bool - If False, tax lien disqualifies
        allow_judgment: bool - If False, judgment disqualifies
    """

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        allow_bankruptcy = config.get("allow_bankruptcy", False)
        allow_tax_lien = config.get("allow_tax_lien", False)
        allow_judgment = config.get("allow_judgment", False)

        failures = []
        if not allow_bankruptcy and context.has_bankruptcy:
            failures.append("bankruptcy")
        if not allow_tax_lien and context.has_tax_lien:
            failures.append("tax lien")
        if not allow_judgment and context.has_judgment:
            failures.append("judgment")

        passed = len(failures) == 0
        if not passed:
            msg = failure_template or f"Applicant has disqualifying credit events: {', '.join(failures)}"
        else:
            msg = "No disqualifying credit events"

        return CheckResult(
            passed=passed,
            criterion_type="credit_flags",
            display_name=display_name,
            message=msg,
            details={
                "has_bankruptcy": context.has_bankruptcy,
                "has_tax_lien": context.has_tax_lien,
                "has_judgment": context.has_judgment,
                "failures": failures,
            },
            score_contribution=1.0 if passed else 0.0,
        )
