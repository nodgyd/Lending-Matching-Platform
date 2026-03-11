"""Lender and policy ORM models - extensible criteria structure."""

from datetime import datetime
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text, Integer
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database import Base


class Lender(Base):
    """Lender entity - represents a financing partner."""

    __tablename__ = "lenders"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    policies: Mapped[list["LenderPolicy"]] = relationship(
        "LenderPolicy", back_populates="lender", cascade="all, delete-orphan"
    )


class LenderPolicy(Base):
    """Lender credit policy - contains programs and criteria."""

    __tablename__ = "lender_policies"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    lender_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lenders.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    source_document: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )  # PDF path or URL
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    lender: Mapped["Lender"] = relationship(back_populates="policies")
    programs: Mapped[list["PolicyProgram"]] = relationship(
        "PolicyProgram", back_populates="policy", cascade="all, delete-orphan"
    )
    criteria: Mapped[list["PolicyCriterion"]] = relationship(
        "PolicyCriterion", back_populates="policy", cascade="all, delete-orphan"
    )


class PolicyProgram(Base):
    """Program/tier within a policy - e.g. Standard, Premier."""

    __tablename__ = "policy_programs"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    policy_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lender_policies.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    tier_rank: Mapped[int] = mapped_column(Integer, default=0)  # Higher = better tier
    min_loan_amount: Mapped[float | None] = mapped_column(Numeric(15, 2), nullable=True)
    max_loan_amount: Mapped[float | None] = mapped_column(Numeric(15, 2), nullable=True)
    min_term_months: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_term_months: Mapped[int | None] = mapped_column(Integer, nullable=True)
    config: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # Program-specific rules
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    policy: Mapped["LenderPolicy"] = relationship(back_populates="programs")


class PolicyCriterion(Base):
    """
    Extensible policy criterion - supports arbitrary check types.

    criterion_type: Identifies the check (e.g. fico_minimum, paynet_minimum, ...)
    config: JSON structure with type-specific parameters
    program_id: If set, criterion applies only to that program
    """

    __tablename__ = "policy_criteria"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    policy_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("lender_policies.id"), nullable=False
    )
    program_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("policy_programs.id"), nullable=True
    )
    criterion_type: Mapped[str] = mapped_column(String(100), nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    config: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True)
    failure_message_template: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )  # e.g. "FICO minimum is {min} but applicant has {actual}"
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    policy: Mapped["LenderPolicy"] = relationship(back_populates="criteria")
