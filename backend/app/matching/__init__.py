"""Matching engine - extensible lender eligibility evaluation."""

from app.matching.engine import MatchingEngine
from app.matching.schemas import ApplicationContext, CheckResult

__all__ = ["MatchingEngine", "ApplicationContext", "CheckResult"]
