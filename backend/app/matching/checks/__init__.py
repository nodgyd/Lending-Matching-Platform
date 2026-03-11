"""
Policy check registry - maps criterion_type to check implementation.

To add a new check:
1. Create a class inheriting from BasePolicyCheck
2. Implement evaluate() with your logic
3. Register it in CHECK_REGISTRY
"""

from app.matching.checks.base import BasePolicyCheck
from app.matching.checks.fico import FicoCheck
from app.matching.checks.paynet import PayNetCheck
from app.matching.checks.business import (
    TimeInBusinessCheck,
    RevenueCheck,
    IndustryCheck,
)
from app.matching.checks.loan import (
    LoanAmountCheck,
    LoanTermCheck,
    EquipmentTypeCheck,
    EquipmentAgeCheck,
)
from app.matching.checks.geographic import StateCheck
from app.matching.checks.credit_flags import CreditFlagsCheck

CHECK_REGISTRY: dict[str, type[BasePolicyCheck]] = {
    "fico_minimum": FicoCheck,
    "fico_range": FicoCheck,
    "paynet_minimum": PayNetCheck,
    "paynet_range": PayNetCheck,
    "time_in_business": TimeInBusinessCheck,
    "minimum_revenue": RevenueCheck,
    "industry_exclusion": IndustryCheck,
    "loan_amount": LoanAmountCheck,
    "loan_term": LoanTermCheck,
    "equipment_type": EquipmentTypeCheck,
    "equipment_age": EquipmentAgeCheck,
    "state_restriction": StateCheck,
    "credit_flags": CreditFlagsCheck,
}


def get_check_for_criterion(criterion_type: str) -> BasePolicyCheck | None:
    """Return a check instance for the given criterion type."""
    check_class = CHECK_REGISTRY.get(criterion_type)
    if check_class:
        return check_class()
    return None
