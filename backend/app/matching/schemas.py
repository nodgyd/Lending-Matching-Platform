"""Matching engine schemas - input context and check results."""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any


@dataclass
class ApplicationContext:
    """Normalized application data for matching - derived from full application."""

    # Borrower
    industry: str
    state: str
    years_in_business: int
    annual_revenue: Decimal
    business_type: str | None

    # Guarantor
    fico_score: int
    has_bankruptcy: bool
    has_tax_lien: bool
    has_judgment: bool

    # Business Credit
    paynet_score: int | None
    trade_lines_count: int

    # Loan Request
    requested_amount: Decimal
    requested_term_months: int
    equipment_type: str
    equipment_age_years: int | None
    equipment_value: Decimal | None


@dataclass
class CheckResult:
    """Result of a single criterion check."""

    passed: bool
    criterion_type: str
    display_name: str
    message: str | None = None
    details: dict[str, Any] | None = None
    score_contribution: float = 0.0  # 0-1 for fit score calculation
