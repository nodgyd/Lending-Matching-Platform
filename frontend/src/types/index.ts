/**
 * Shared TypeScript types for API responses and forms.
 */

export interface Borrower {
  business_name: string
  industry: string
  state: string
  years_in_business: number
  annual_revenue: number
  business_type?: string
  ein?: string
}

export interface Guarantor {
  fico_score: number
  has_bankruptcy: boolean
  has_tax_lien: boolean
  has_judgment: boolean
}

export interface BusinessCredit {
  paynet_score?: number
  trade_lines_count: number
}

export interface LoanRequest {
  requested_amount: number
  requested_term_months: number
  equipment_type: string
  equipment_description?: string
  equipment_age_years?: number
  equipment_value?: number
}

export interface Application {
  id: string
  status: string
  created_at: string
  updated_at: string
  borrower?: Borrower
  guarantor?: Guarantor
  business_credit?: BusinessCredit
  loan_request?: LoanRequest
  match_results?: MatchResultSummary[]
}

export interface MatchResultSummary {
  id: string
  lender_id: string
  policy_id: string
  is_eligible: boolean
  fit_score: number
  rejection_reasons?: string[]
  recommended_program?: string
}

export interface CriterionResult {
  criterion_type: string
  display_name: string
  passed: boolean
  message?: string
  details?: Record<string, unknown>
}

export interface MatchResultDetail {
  id: string
  lender_id: string
  lender_name?: string
  policy_id: string
  program_id?: string
  is_eligible: boolean
  fit_score: number
  rejection_reasons?: string[]
  recommended_program?: string
  criterion_results: CriterionResult[]
}

export interface Lender {
  id: string
  name: string
  description?: string
  is_active: boolean
  policies?: LenderPolicy[]
}

export interface PolicyCriterion {
  id: string
  criterion_type: string
  display_name: string
  description?: string
  config: Record<string, unknown>
  is_required: boolean
  failure_message_template?: string
  program_id?: string
}

export interface PolicyProgram {
  id: string
  name: string
  tier_rank: number
  min_loan_amount?: number
  max_loan_amount?: number
  min_term_months?: number
  max_term_months?: number
}

export interface LenderPolicy {
  id: string
  name: string
  version: number
  is_active: boolean
  criteria: PolicyCriterion[]
  programs: PolicyProgram[]
}
