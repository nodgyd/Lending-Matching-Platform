"""Match result ORM models."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database import Base

if TYPE_CHECKING:
    from app.infrastructure.models.application import LoanApplication


class MatchResult(Base):
    """Result of matching an application to a lender."""

    __tablename__ = "match_results"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    application_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("loan_applications.id"), nullable=False
    )
    lender_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lenders.id"), nullable=False
    )
    policy_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lender_policies.id"), nullable=False
    )
    program_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("policy_programs.id"), nullable=True
    )
    is_eligible: Mapped[bool] = mapped_column(Boolean, nullable=False)
    fit_score: Mapped[int] = mapped_column(
        default=0
    )  # 0-100, 0 if ineligible
    rejection_reasons: Mapped[list[str] | None] = mapped_column(JSONB, nullable=True)
    recommended_program: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    application: Mapped["LoanApplication"] = relationship(
        "LoanApplication", back_populates="match_results"
    )
    criterion_results: Mapped[list["CriterionResult"]] = relationship(
        "CriterionResult",
        back_populates="match_result",
        cascade="all, delete-orphan",
    )


class CriterionResult(Base):
    """Individual criterion check result - what passed/failed and why."""

    __tablename__ = "criterion_results"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    match_result_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("match_results.id"), nullable=False
    )
    criterion_type: Mapped[str] = mapped_column(String(100), nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    details: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    match_result: Mapped["MatchResult"] = relationship(back_populates="criterion_results")
