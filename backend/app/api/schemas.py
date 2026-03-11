"""Pydantic schemas for API request/response validation."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


# ----- Application Schemas -----

class BorrowerCreate(BaseModel):
    business_name: str
    industry: str
    state: str = Field(..., min_length=2, max_length=2)
    years_in_business: int = Field(..., ge=0)
    annual_revenue: Decimal = Field(..., ge=0)
    business_type: str | None = None
    ein: str | None = None


class GuarantorCreate(BaseModel):
    fico_score: int = Field(..., ge=300, le=850)
    has_bankruptcy: bool = False
    has_tax_lien: bool = False
    has_judgment: bool = False


class BusinessCreditCreate(BaseModel):
    paynet_score: int | None = Field(None, ge=0, le=100)
    trade_lines_count: int = Field(0, ge=0)


class LoanRequestCreate(BaseModel):
    requested_amount: Decimal = Field(..., ge=0)
    requested_term_months: int = Field(..., ge=1, le=84)
    equipment_type: str
    equipment_description: str | None = None
    equipment_age_years: int | None = Field(None, ge=0)
    equipment_value: Decimal | None = Field(None, ge=0)


class ApplicationCreate(BaseModel):
    borrower: BorrowerCreate
    guarantor: GuarantorCreate
    business_credit: BusinessCreditCreate | None = None
    loan_request: LoanRequestCreate


class ApplicationUpdate(BaseModel):
    status: str | None = None
    borrower: BorrowerCreate | None = None
    guarantor: GuarantorCreate | None = None
    business_credit: BusinessCreditCreate | None = None
    loan_request: LoanRequestCreate | None = None


class ApplicationSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: str
    created_at: datetime
    updated_at: datetime


class ApplicationDetail(ApplicationSummary):
    borrower: dict | None = None
    guarantor: dict | None = None
    business_credit: dict | None = None
    loan_request: dict | None = None
    match_results: list[dict] | None = None


# ----- Lender & Policy Schemas -----

class PolicyCriterionCreate(BaseModel):
    criterion_type: str
    display_name: str
    description: str | None = None
    config: dict = Field(default_factory=dict)
    is_required: bool = True
    failure_message_template: str | None = None
    program_id: UUID | None = None  # For existing programs
    program_index: int | None = None  # When creating: index into programs list


class PolicyProgramCreate(BaseModel):
    name: str
    tier_rank: int = 0
    min_loan_amount: Decimal | None = None
    max_loan_amount: Decimal | None = None
    min_term_months: int | None = None
    max_term_months: int | None = None
    config: dict | None = None


class LenderPolicyCreate(BaseModel):
    name: str
    criteria: list[PolicyCriterionCreate] = Field(default_factory=list)
    programs: list[PolicyProgramCreate] = Field(default_factory=list)


class LenderPolicyUpdate(BaseModel):
    name: str | None = None
    is_active: bool | None = None


class PolicyCriterionUpdate(BaseModel):
    display_name: str | None = None
    description: str | None = None
    config: dict | None = None
    is_required: bool | None = None
    failure_message_template: str | None = None
    program_id: UUID | None = None


class PolicyProgramUpdate(BaseModel):
    name: str | None = None
    tier_rank: int | None = None
    min_loan_amount: Decimal | None = None
    max_loan_amount: Decimal | None = None
    min_term_months: int | None = None
    max_term_months: int | None = None
    config: dict | None = None


class LenderCreate(BaseModel):
    name: str
    description: str | None = None
    is_active: bool = True
    policy: LenderPolicyCreate | None = None


class LenderUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


class PolicyCriterionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    criterion_type: str
    display_name: str
    description: str | None
    config: dict
    is_required: bool
    failure_message_template: str | None
    program_id: UUID | None


class PolicyProgramResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    tier_rank: int
    min_loan_amount: Decimal | None
    max_loan_amount: Decimal | None
    min_term_months: int | None
    max_term_months: int | None


class LenderPolicyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    version: int
    is_active: bool
    criteria: list[PolicyCriterionResponse] = []
    programs: list[PolicyProgramResponse] = []


class LenderSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    is_active: bool


class LenderDetail(LenderSummary):
    policies: list[LenderPolicyResponse] = []


# ----- Match Result Schemas -----

class CriterionResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    criterion_type: str
    display_name: str
    passed: bool
    message: str | None
    details: dict | None


class MatchResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lender_id: UUID
    lender_name: str | None = None
    policy_id: UUID
    program_id: UUID | None
    is_eligible: bool
    fit_score: int
    rejection_reasons: list[str] | None
    recommended_program: str | None
    criterion_results: list[CriterionResultResponse] = []
