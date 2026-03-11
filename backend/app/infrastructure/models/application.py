"""Loan application and related ORM models."""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    Integer,
    Enum as SQLEnum,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database import Base
from app.domain.value_objects import BusinessType, EquipmentType

if TYPE_CHECKING:
    from app.infrastructure.models.matching import MatchResult


class Borrower(Base):
    """Business/borrower entity."""

    __tablename__ = "borrowers"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    application_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("loan_applications.id"), nullable=False
    )
    business_name: Mapped[str] = mapped_column(String(255), nullable=False)
    industry: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(2), nullable=False)
    years_in_business: Mapped[int] = mapped_column(Integer, nullable=False)
    annual_revenue: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    business_type: Mapped[str] = mapped_column(String(50), nullable=True)
    ein: Mapped[str | None] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    application: Mapped["LoanApplication"] = relationship(back_populates="borrower")


class PersonalGuarantor(Base):
    """Personal guarantor with FICO and credit history."""

    __tablename__ = "personal_guarantors"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    application_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("loan_applications.id"), nullable=False
    )
    fico_score: Mapped[int] = mapped_column(Integer, nullable=False)
    has_bankruptcy: Mapped[bool] = mapped_column(Boolean, default=False)
    has_tax_lien: Mapped[bool] = mapped_column(Boolean, default=False)
    has_judgment: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    application: Mapped["LoanApplication"] = relationship(back_populates="guarantor")


class BusinessCredit(Base):
    """Business credit profile (PayNet, trade lines)."""

    __tablename__ = "business_credits"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    application_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("loan_applications.id"), nullable=False
    )
    paynet_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    trade_lines_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    application: Mapped["LoanApplication"] = relationship(back_populates="business_credit")


class LoanRequest(Base):
    """Loan request details - amount, term, equipment."""

    __tablename__ = "loan_requests"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    application_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("loan_applications.id"), nullable=False
    )
    requested_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    requested_term_months: Mapped[int] = mapped_column(Integer, nullable=False)
    equipment_type: Mapped[str] = mapped_column(String(50), nullable=False)
    equipment_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    equipment_age_years: Mapped[int | None] = mapped_column(Integer, nullable=True)
    equipment_value: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    application: Mapped["LoanApplication"] = relationship(back_populates="loan_request")


class LoanApplication(Base):
    """Main loan application aggregating borrower, guarantor, credit, and request."""

    __tablename__ = "loan_applications"

    id: Mapped[UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    status: Mapped[str] = mapped_column(
        String(20), default="draft"
    )  # draft, submitted, underwriting, completed
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSONB, nullable=True)

    borrower: Mapped["Borrower | None"] = relationship(
        "Borrower", back_populates="application", uselist=False, cascade="all, delete-orphan"
    )
    guarantor: Mapped["PersonalGuarantor | None"] = relationship(
        "PersonalGuarantor",
        back_populates="application",
        uselist=False,
        cascade="all, delete-orphan",
    )
    business_credit: Mapped["BusinessCredit | None"] = relationship(
        "BusinessCredit",
        back_populates="application",
        uselist=False,
        cascade="all, delete-orphan",
    )
    loan_request: Mapped["LoanRequest | None"] = relationship(
        "LoanRequest",
        back_populates="application",
        uselist=False,
        cascade="all, delete-orphan",
    )
    match_results: Mapped[list["MatchResult"]] = relationship(
        "MatchResult",
        back_populates="application",
        cascade="all, delete-orphan",
    )
