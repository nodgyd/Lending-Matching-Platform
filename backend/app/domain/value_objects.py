"""Value objects - immutable domain concepts."""

from dataclasses import dataclass
from enum import Enum
from typing import Any


class EquipmentType(str, Enum):
    """Standard equipment categories for lending."""

    CONSTRUCTION = "construction"
    TRANSPORTATION = "transportation"
    MANUFACTURING = "manufacturing"
    AGRICULTURE = "agriculture"
    MEDICAL = "medical"
    TECHNOLOGY = "technology"
    OFFICE = "office"
    OTHER = "other"


class BusinessType(str, Enum):
    """Business structure types."""

    SOLE_PROPRIETORSHIP = "sole_proprietorship"
    LLC = "llc"
    S_CORP = "s_corp"
    C_CORP = "c_corp"
    PARTNERSHIP = "partnership"


@dataclass(frozen=True)
class Money:
    """Monetary value with currency."""

    amount: float
    currency: str = "USD"

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("Amount cannot be negative")


@dataclass(frozen=True)
class CreditScoreRange:
    """Min/max credit score range."""

    minimum: int
    maximum: int = 850

    def __post_init__(self) -> None:
        if not 300 <= self.minimum <= 850:
            raise ValueError("Minimum must be between 300 and 850")
        if not 300 <= self.maximum <= 850:
            raise ValueError("Maximum must be between 300 and 850")
        if self.minimum > self.maximum:
            raise ValueError("Minimum cannot exceed maximum")

    def contains(self, score: int) -> bool:
        return self.minimum <= score <= self.maximum
