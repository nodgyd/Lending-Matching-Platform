"""FICO score policy checks."""

from app.matching.checks.base import BasePolicyCheck
from app.matching.schemas import ApplicationContext, CheckResult


class FicoCheck(BasePolicyCheck):
    """Check FICO score against minimum or range.

    Config:
        min: int - Minimum FICO score required
        max: int (optional) - Maximum FICO (for range)
    """

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        min_score = config.get("min")
        max_score = config.get("max", 850)

        if min_score is None:
            return CheckResult(
                passed=True,
                criterion_type="fico",
                display_name=display_name,
                message="No FICO requirement",
                details={"applicant_fico": context.fico_score},
            )

        passed = min_score <= context.fico_score <= max_score
        score_contribution = 1.0 if passed else 0.0
        if passed and context.fico_score > min_score:
            # Bonus for exceeding minimum
            excess = min(context.fico_score - min_score, 100)
            score_contribution = 1.0 + (excess / 200)  # Cap at 1.5

        if not passed:
            msg = failure_template or f"FICO minimum is {min_score} but applicant has {context.fico_score}"
            msg = msg.replace("{min}", str(min_score)).replace("{actual}", str(context.fico_score))
        else:
            msg = f"FICO score {context.fico_score} meets minimum {min_score}"

        return CheckResult(
            passed=passed,
            criterion_type="fico",
            display_name=display_name,
            message=msg,
            details={
                "required_min": min_score,
                "required_max": max_score,
                "applicant_fico": context.fico_score,
            },
            score_contribution=min(score_contribution, 1.0),
        )
