import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../../api/client'
import type { Borrower, Guarantor, BusinessCredit, LoanRequest } from '../../types'

const INDUSTRIES = [
  'Construction', 'Transportation', 'Manufacturing', 'Agriculture',
  'Medical', 'Technology', 'Retail', 'Food & Beverage', 'Other',
]

const EQUIPMENT_TYPES = [
  'construction', 'transportation', 'manufacturing', 'agriculture',
  'medical', 'technology', 'office', 'other',
]

const STATES = [
  'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
  'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
  'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
  'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
  'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY',
]

const initialBorrower: Borrower = {
  business_name: '',
  industry: '',
  state: '',
  years_in_business: 0,
  annual_revenue: 0,
  business_type: undefined,
  ein: undefined,
}

const initialGuarantor: Guarantor = {
  fico_score: 650,
  has_bankruptcy: false,
  has_tax_lien: false,
  has_judgment: false,
}

const initialCredit: BusinessCredit = {
  paynet_score: undefined,
  trade_lines_count: 0,
}

const initialRequest: LoanRequest = {
  requested_amount: 50000,
  requested_term_months: 36,
  equipment_type: 'construction',
  equipment_description: '',
  equipment_age_years: undefined,
  equipment_value: undefined,
}

export function NewApplicationPage() {
  const navigate = useNavigate()
  const [borrower, setBorrower] = useState<Borrower>(initialBorrower)
  const [guarantor, setGuarantor] = useState<Guarantor>(initialGuarantor)
  const [businessCredit, setBusinessCredit] = useState<BusinessCredit>(initialCredit)
  const [loanRequest, setLoanRequest] = useState<LoanRequest>(initialRequest)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    api
      .post<{ id: string }>('/applications', {
        borrower,
        guarantor,
        business_credit: businessCredit,
        loan_request: loanRequest,
      })
      .then((data) => navigate(`/applications/${data.id}`))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }

  return (
    <div>
      <h1 className="text-2xl font-bold text-slate-900 tracking-tight mb-2">New Loan Application</h1>
      <p className="text-slate-500 text-sm mb-6">Submit a new application to match with lender programs.</p>
      {error && (
        <div className="mb-6 p-4 rounded-xl bg-red-50 border border-red-100 text-red-700 text-sm font-medium whitespace-pre-line">
          {error}
        </div>
      )}
      <form onSubmit={handleSubmit} className="space-y-8">
        <Section title="Borrower / Business">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Field label="Business Name" required>
              <input
                type="text"
                value={borrower.business_name}
                onChange={(e) => setBorrower({ ...borrower, business_name: e.target.value })}
                className="input"
                required
              />
            </Field>
            <Field label="Industry" required>
              <select
                value={borrower.industry}
                onChange={(e) => setBorrower({ ...borrower, industry: e.target.value })}
                className="input"
                required
              >
                <option value="">Select...</option>
                {INDUSTRIES.map((i) => (
                  <option key={i} value={i.toLowerCase()}>
                    {i}
                  </option>
                ))}
              </select>
            </Field>
            <Field label="State" required>
              <select
                value={borrower.state}
                onChange={(e) => setBorrower({ ...borrower, state: e.target.value })}
                className="input"
                required
              >
                <option value="">Select...</option>
                {STATES.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </Field>
            <Field label="Years in Business" required>
              <input
                type="number"
                min={0}
                value={borrower.years_in_business || ''}
                onChange={(e) =>
                  setBorrower({ ...borrower, years_in_business: parseInt(e.target.value) || 0 })
                }
                className="input"
                required
              />
            </Field>
            <Field label="Annual Revenue ($)" required>
              <input
                type="number"
                min={0}
                value={borrower.annual_revenue || ''}
                onChange={(e) =>
                  setBorrower({ ...borrower, annual_revenue: parseFloat(e.target.value) || 0 })
                }
                className="input"
                required
              />
            </Field>
          </div>
        </Section>

        <Section title="Personal Guarantor">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Field label="FICO Score (300-850)" required>
              <input
                type="number"
                min={300}
                max={850}
                value={guarantor.fico_score}
                onChange={(e) =>
                  setGuarantor({ ...guarantor, fico_score: parseInt(e.target.value) || 0 })
                }
                className="input"
              />
            </Field>
            <div className="flex flex-col gap-2">
              <label className="font-medium text-slate-700 text-sm">Credit History</label>
              <div className="flex flex-wrap gap-6">
                <label className="flex items-center gap-2 text-sm text-slate-600 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={guarantor.has_bankruptcy}
                    onChange={(e) =>
                      setGuarantor({ ...guarantor, has_bankruptcy: e.target.checked })
                    }
                    className="rounded border-slate-300 text-primary-600 focus:ring-primary-500"
                  />
                  Bankruptcy
                </label>
                <label className="flex items-center gap-2 text-sm text-slate-600 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={guarantor.has_tax_lien}
                    onChange={(e) =>
                      setGuarantor({ ...guarantor, has_tax_lien: e.target.checked })
                    }
                    className="rounded border-slate-300 text-primary-600 focus:ring-primary-500"
                  />
                  Tax Lien
                </label>
                <label className="flex items-center gap-2 text-sm text-slate-600 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={guarantor.has_judgment}
                    onChange={(e) =>
                      setGuarantor({ ...guarantor, has_judgment: e.target.checked })
                    }
                    className="rounded border-slate-300 text-primary-600 focus:ring-primary-500"
                  />
                  Judgment
                </label>
              </div>
            </div>
          </div>
        </Section>

        <Section title="Business Credit">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Field label="PayNet Score (optional)">
              <input
                type="number"
                min={0}
                max={100}
                value={businessCredit.paynet_score ?? ''}
                onChange={(e) =>
                  setBusinessCredit({
                    ...businessCredit,
                    paynet_score: e.target.value ? parseInt(e.target.value) : undefined,
                  })
                }
                className="input"
                placeholder="Leave blank if N/A"
              />
            </Field>
            <Field label="Trade Lines Count">
              <input
                type="number"
                min={0}
                value={businessCredit.trade_lines_count}
                onChange={(e) =>
                  setBusinessCredit({
                    ...businessCredit,
                    trade_lines_count: parseInt(e.target.value) || 0,
                  })
                }
                className="input"
              />
            </Field>
          </div>
        </Section>

        <Section title="Loan Request">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Field label="Requested Amount ($)" required>
              <input
                type="number"
                min={0}
                value={loanRequest.requested_amount || ''}
                onChange={(e) =>
                  setLoanRequest({
                    ...loanRequest,
                    requested_amount: parseFloat(e.target.value) || 0,
                  })
                }
                className="input"
                required
              />
            </Field>
            <Field label="Term (months)" required>
              <input
                type="number"
                min={1}
                max={84}
                value={loanRequest.requested_term_months || ''}
                onChange={(e) =>
                  setLoanRequest({
                    ...loanRequest,
                    requested_term_months: parseInt(e.target.value) || 0,
                  })
                }
                className="input"
                required
              />
            </Field>
            <Field label="Equipment Type" required>
              <select
                value={loanRequest.equipment_type}
                onChange={(e) =>
                  setLoanRequest({ ...loanRequest, equipment_type: e.target.value })
                }
                className="input"
                required
              >
                {EQUIPMENT_TYPES.map((t) => (
                  <option key={t} value={t}>
                    {t}
                  </option>
                ))}
              </select>
            </Field>
            <Field label="Equipment Age (years)">
              <input
                type="number"
                min={0}
                value={loanRequest.equipment_age_years ?? ''}
                onChange={(e) =>
                  setLoanRequest({
                    ...loanRequest,
                    equipment_age_years: e.target.value ? parseInt(e.target.value) : undefined,
                  })
                }
                className="input"
                placeholder="Optional"
              />
            </Field>
            <Field label="Equipment Value ($)" className="md:col-span-2">
              <input
                type="number"
                min={0}
                value={loanRequest.equipment_value ?? ''}
                onChange={(e) =>
                  setLoanRequest({
                    ...loanRequest,
                    equipment_value: e.target.value ? parseFloat(e.target.value) : undefined,
                  })
                }
                className="input"
                placeholder="Optional"
              />
            </Field>
          </div>
        </Section>

        <div className="flex gap-3">
          <button type="submit" disabled={loading} className="btn-primary">
            {loading ? 'Creating...' : 'Create Application'}
          </button>
        </div>
      </form>
    </div>
  )
}

function Section({
  title,
  children,
}: {
  title: string
  children: React.ReactNode
}) {
  return (
    <div className="card p-6">
      <h2 className="text-lg font-semibold text-slate-900 mb-4">{title}</h2>
      {children}
    </div>
  )
}

function Field({
  label,
  required,
  children,
  className = '',
}: {
  label: string
  required?: boolean
  children: React.ReactNode
  className?: string
}) {
  return (
    <div className={className}>
      <label className="block font-medium text-slate-700 text-sm mb-1.5">
        {label} {required && <span className="text-red-500">*</span>}
      </label>
      {children}
    </div>
  )
}
