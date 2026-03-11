"""Base class for all policy checks - Strategy pattern."""

from abc import ABC, abstractmethod
from typing import Any

from app.matching.schemas import ApplicationContext, CheckResult


class BasePolicyCheck(ABC):
    """Abstract base for policy criterion evaluation."""

    @abstractmethod
    def evaluate(
        self,
        context: ApplicationContext,
        config: dict[str, Any],
        display_name: str,
        failure_template: str | None = None,
    ) -> CheckResult:
        """
        Evaluate application against criterion config.

        Args:
            context: Application data to evaluate
            config: Criterion-specific parameters from PolicyCriterion.config
            display_name: Human-readable criterion name
            failure_template: Optional message template for failures

        Returns:
            CheckResult with pass/fail and details
        """
        ...
