"""PayNet score policy checks."""

from app.matching.checks.base import BasePolicyCheck
from app.matching.schemas import ApplicationContext, CheckResult


class PayNetCheck(BasePolicyCheck):
    """Check PayNet/business credit score.

    Config:
        min: int - Minimum PayNet score (optional, if None then N/A)
        max: int (optional) - Maximum score
        allow_null: bool - If True, null score passes when no min (default True)
    """

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        min_score = config.get("min")
        max_score = config.get("max", 100)
        allow_null = config.get("allow_null", True)

        if min_score is None and allow_null:
            return CheckResult(
                passed=True,
                criterion_type="paynet",
                display_name=display_name,
                message="PayNet score not required",
                details={"applicant_paynet": context.paynet_score},
            )

        if context.paynet_score is None:
            if min_score is None:
                passed = True
                msg = "PayNet not required; applicant has no score"
            else:
                passed = False
                msg = failure_template or f"PayNet minimum is {min_score} but applicant has no PayNet score"
        else:
            passed = (min_score or 0) <= context.paynet_score <= (max_score or 100)
            if not passed:
                msg = failure_template or f"PayNet minimum is {min_score} but applicant has {context.paynet_score}"
                msg = msg.replace("{min}", str(min_score)).replace("{actual}", str(context.paynet_score))
            else:
                msg = f"PayNet score {context.paynet_score} meets minimum {min_score}"

        score_contribution = 1.0 if passed else 0.0

        return CheckResult(
            passed=passed,
            criterion_type="paynet",
            display_name=display_name,
            message=msg,
            details={
                "required_min": min_score,
                "applicant_paynet": context.paynet_score,
            },
            score_contribution=score_contribution,
        )
