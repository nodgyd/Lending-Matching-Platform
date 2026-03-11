import { useEffect, useState } from 'react'
import { useNavigate, useParams, Link } from 'react-router-dom'
import { api } from '../../api/client'
import type { Application, Borrower, Guarantor, BusinessCredit, LoanRequest } from '../../types'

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

function Section({ title, children }: { title: string; children: React.ReactNode }) {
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

export function EditApplicationPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [borrower, setBorrower] = useState<Borrower | null>(null)
  const [guarantor, setGuarantor] = useState<Guarantor | null>(null)
  const [businessCredit, setBusinessCredit] = useState<BusinessCredit | null>(null)
  const [loanRequest, setLoanRequest] = useState<LoanRequest | null>(null)

  useEffect(() => {
    if (!id) return
    api
      .get<Application>(`/applications/${id}`)
      .then((app) => {
        if (app.borrower) setBorrower(app.borrower)
        if (app.guarantor) setGuarantor(app.guarantor)
        if (app.business_credit) setBusinessCredit(app.business_credit)
        else setBusinessCredit({ paynet_score: undefined, trade_lines_count: 0 })
        if (app.loan_request) setLoanRequest(app.loan_request)
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [id])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!id || !borrower || !guarantor || !loanRequest) return
    setSaving(true)
    setError(null)
    api
      .patch(`/applications/${id}`, {
        borrower,
        guarantor,
        business_credit: businessCredit || { paynet_score: undefined, trade_lines_count: 0 },
        loan_request: loanRequest,
      })
      .then(() => navigate(`/applications/${id}`))
      .catch((err) => setError(err.message))
      .finally(() => setSaving(false))
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="text-slate-500 text-sm font-medium">Loading...</div>
      </div>
    )
  }
  if (error && !borrower) {
    return (
      <div className="card p-6">
        <p className="text-red-600 font-medium">Error: {error}</p>
      </div>
    )
  }
  if (!borrower || !guarantor || !loanRequest) return null

  return (
    <div>
      <Link
        to={`/applications/${id}`}
        className="inline-flex items-center gap-1 text-sm font-medium text-slate-600 hover:text-primary-600 mb-4"
      >
        ← Back to Application
      </Link>
      <h1 className="text-2xl font-bold text-slate-900 tracking-tight mb-2">Edit Application</h1>
      <p className="text-slate-500 text-sm mb-6">Update application details and save.</p>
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
                  <option key={i} value={i.toLowerCase()}>{i}</option>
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
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </Field>
            <Field label="Years in Business" required>
              <input
                type="number"
                min={0}
                value={borrower.years_in_business ?? ''}
                onChange={(e) => setBorrower({ ...borrower, years_in_business: parseInt(e.target.value) || 0 })}
                className="input"
                required
              />
            </Field>
            <Field label="Annual Revenue ($)" required>
              <input
                type="number"
                min={0}
                value={borrower.annual_revenue ?? ''}
                onChange={(e) => setBorrower({ ...borrower, annual_revenue: parseFloat(e.target.value) || 0 })}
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
                onChange={(e) => setGuarantor({ ...guarantor, fico_score: parseInt(e.target.value) || 0 })}
                className="input"
              />
            </Field>
            <div className="flex flex-wrap gap-6 items-center">
              <label className="flex items-center gap-2 text-sm text-slate-600 cursor-pointer">
                <input
                  type="checkbox"
                  checked={guarantor.has_bankruptcy}
                  onChange={(e) => setGuarantor({ ...guarantor, has_bankruptcy: e.target.checked })}
                  className="rounded border-slate-300 text-primary-600 focus:ring-primary-500"
                />
                Bankruptcy
              </label>
              <label className="flex items-center gap-2 text-sm text-slate-600 cursor-pointer">
                <input
                  type="checkbox"
                  checked={guarantor.has_tax_lien}
                  onChange={(e) => setGuarantor({ ...guarantor, has_tax_lien: e.target.checked })}
                  className="rounded border-slate-300 text-primary-600 focus:ring-primary-500"
                />
                Tax Lien
              </label>
              <label className="flex items-center gap-2 text-sm text-slate-600 cursor-pointer">
                <input
                  type="checkbox"
                  checked={guarantor.has_judgment}
                  onChange={(e) => setGuarantor({ ...guarantor, has_judgment: e.target.checked })}
                  className="rounded border-slate-300 text-primary-600 focus:ring-primary-500"
                />
                Judgment
              </label>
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
                value={businessCredit?.paynet_score ?? ''}
                onChange={(e) => setBusinessCredit({ ...businessCredit!, paynet_score: e.target.value ? parseInt(e.target.value) : undefined })}
                className="input"
              />
            </Field>
            <Field label="Trade Lines Count">
              <input
                type="number"
                min={0}
                value={businessCredit?.trade_lines_count ?? 0}
                onChange={(e) => setBusinessCredit({ ...businessCredit!, trade_lines_count: parseInt(e.target.value) || 0 })}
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
                value={loanRequest.requested_amount ?? ''}
                onChange={(e) => setLoanRequest({ ...loanRequest, requested_amount: parseFloat(e.target.value) || 0 })}
                className="input"
                required
              />
            </Field>
            <Field label="Term (months)" required>
              <input
                type="number"
                min={1}
                max={84}
                value={loanRequest.requested_term_months ?? ''}
                onChange={(e) => setLoanRequest({ ...loanRequest, requested_term_months: parseInt(e.target.value) || 0 })}
                className="input"
                required
              />
            </Field>
            <Field label="Equipment Type" required>
              <select
                value={loanRequest.equipment_type}
                onChange={(e) => setLoanRequest({ ...loanRequest, equipment_type: e.target.value })}
                className="input"
                required
              >
                {EQUIPMENT_TYPES.map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </Field>
            <Field label="Equipment Age (years)">
              <input
                type="number"
                min={0}
                value={loanRequest.equipment_age_years ?? ''}
                onChange={(e) => setLoanRequest({ ...loanRequest, equipment_age_years: e.target.value ? parseInt(e.target.value) : undefined })}
                className="input"
              />
            </Field>
          </div>
        </Section>
        <div className="flex gap-3">
          <button type="submit" disabled={saving} className="btn-primary">
            {saving ? 'Saving...' : 'Save Changes'}
          </button>
          <Link to={`/applications/${id}`} className="btn-secondary">
            Cancel
          </Link>
        </div>
      </form>
    </div>
  )
}
