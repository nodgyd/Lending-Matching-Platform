"""Geographic policy checks."""

from app.matching.checks.base import BasePolicyCheck
from app.matching.schemas import ApplicationContext, CheckResult


class StateCheck(BasePolicyCheck):
    """Check state/geographic restrictions.

    Config:
        allowed_states: list[str] - 2-letter state codes (e.g. ["CA", "TX"])
        excluded_states: list[str] - States not eligible
    """

    def evaluate(
        self,
        context: ApplicationContext,
        config: dict,
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        allowed = [s.upper() for s in config.get("allowed_states", [])]
        excluded = [s.upper() for s in config.get("excluded_states", [])]
        state = context.state.upper()

        if allowed:
            passed = state in allowed
            if not passed:
                msg = failure_template or f"State '{context.state}' is not in eligible states"
            else:
                msg = f"State '{context.state}' is eligible"
        elif excluded:
            passed = state not in excluded
            if not passed:
                msg = failure_template or f"State '{context.state}' is excluded"
            else:
                msg = f"State '{context.state}' is not excluded"
        else:
            passed = True
            msg = "No state restrictions"

        return CheckResult(
            passed=passed,
            criterion_type="state",
            display_name=display_name,
            message=msg,
            details={"applicant_state": context.state, "allowed": allowed, "excluded": excluded},
            score_contribution=1.0 if passed else 0.0,
        )
