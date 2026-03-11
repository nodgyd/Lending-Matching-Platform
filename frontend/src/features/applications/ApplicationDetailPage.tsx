import { useEffect, useState } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { api } from '../../api/client'
import type { Application, MatchResultDetail } from '../../types'

export function ApplicationDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [application, setApplication] = useState<Application | null>(null)
  const [matchResults, setMatchResults] = useState<MatchResultDetail[] | null>(null)
  const [loading, setLoading] = useState(true)
  const [matching, setMatching] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadApplication = () => {
    if (!id) return
    api
      .get<Application>(`/applications/${id}`)
      .then(setApplication)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    loadApplication()
  }, [id])

  const runMatching = () => {
    if (!id) return
    setMatching(true)
    setError(null)
    api
      .post<MatchResultDetail[]>(`/matching/applications/${id}/run`, {})
      .then((results) => {
        setMatchResults(results)
        loadApplication()
      })
      .catch((e) => setError(e.message))
      .finally(() => setMatching(false))
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="text-slate-500 text-sm font-medium">Loading...</div>
      </div>
    )
  }
  if (error && !application) {
    return (
      <div className="card p-6">
        <p className="text-red-600 font-medium">Error: {error}</p>
      </div>
    )
  }
  if (!application) return null

  const results = matchResults ?? application.match_results
  const hasResults = results && results.length > 0

  return (
    <div>
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-6 mb-8">
        <div>
          <Link
            to="/"
            className="inline-flex items-center gap-1 text-sm font-medium text-slate-600 hover:text-primary-600 mb-3"
          >
            ← Back to Applications
          </Link>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
            Application {application.id.slice(0, 8)}...
          </h1>
          <p className="text-slate-500 text-sm mt-1">
            {application.borrower?.business_name} • {application.status}
          </p>
          <p className="text-slate-400 text-xs font-mono mt-1" title="Application ID (for API)">
            ID: {application.id}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Link to={`/applications/${id}/edit`} className="btn-secondary">
            Edit
          </Link>
          <button
            onClick={() => {
              if (!window.confirm('Delete this application? This cannot be undone.')) return
              if (!id) return
              api.delete(`/applications/${id}`).then(() => navigate('/')).catch((e) => setError(e.message))
            }}
            className="btn-danger"
          >
            Delete
          </button>
          <button onClick={runMatching} disabled={matching} className="btn-primary">
            {matching ? 'Running Match...' : 'Run Lender Match'}
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-6 p-4 rounded-xl bg-red-50 border border-red-100 text-red-700 text-sm font-medium whitespace-pre-line">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <Section title="Borrower">
          {application.borrower && (
            <dl className="space-y-3">
              <Row label="Business" value={application.borrower.business_name} />
              <Row label="Industry" value={application.borrower.industry} />
              <Row label="State" value={application.borrower.state} />
              <Row label="Years in Business" value={String(application.borrower.years_in_business)} />
              <Row
                label="Annual Revenue"
                value={`$${application.borrower.annual_revenue?.toLocaleString()}`}
              />
            </dl>
          )}
        </Section>
        <Section title="Personal Guarantor">
          {application.guarantor && (
            <dl className="space-y-3">
              <Row label="FICO Score" value={String(application.guarantor.fico_score)} />
              <Row label="Bankruptcy" value={application.guarantor.has_bankruptcy ? 'Yes' : 'No'} />
              <Row label="Tax Lien" value={application.guarantor.has_tax_lien ? 'Yes' : 'No'} />
              <Row label="Judgment" value={application.guarantor.has_judgment ? 'Yes' : 'No'} />
            </dl>
          )}
        </Section>
        <Section title="Business Credit">
          {application.business_credit && (
            <dl className="space-y-3">
              <Row
                label="PayNet Score"
                value={
                  application.business_credit.paynet_score != null
                    ? String(application.business_credit.paynet_score)
                    : 'N/A'
                }
              />
              <Row
                label="Trade Lines"
                value={String(application.business_credit.trade_lines_count)}
              />
            </dl>
          )}
        </Section>
        <Section title="Loan Request">
          {application.loan_request && (
            <dl className="space-y-3">
              <Row
                label="Amount"
                value={`$${application.loan_request.requested_amount?.toLocaleString()}`}
              />
              <Row
                label="Term"
                value={`${application.loan_request.requested_term_months} months`}
              />
              <Row label="Equipment" value={application.loan_request.equipment_type} />
              {application.loan_request.equipment_age_years != null && (
                <Row
                  label="Equipment Age"
                  value={`${application.loan_request.equipment_age_years} years`}
                />
              )}
            </dl>
          )}
        </Section>
      </div>

      {hasResults && (
        <Section title="Lender Match Results">
          <div className="space-y-4">
            {(results as { lender_id: string; lender_name?: string; is_eligible: boolean; fit_score: number; rejection_reasons?: string[]; recommended_program?: string; criterion_results?: { display_name: string; passed: boolean; message?: string }[] }[])
              .sort((a, b) => (b.fit_score || 0) - (a.fit_score || 0))
              .map((r: { lender_id: string; lender_name?: string; is_eligible: boolean; fit_score: number; rejection_reasons?: string[]; recommended_program?: string; criterion_results?: { display_name: string; passed: boolean; message?: string }[] }, idx: number) => (
              <LenderResultCard key={r.lender_id || idx} result={r} />
            ))}
          </div>
        </Section>
      )}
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

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between gap-4 py-1.5 border-b border-slate-100 last:border-0">
      <dt className="text-slate-500 text-sm">{label}</dt>
      <dd className="font-medium text-slate-900 text-right text-sm">{value}</dd>
    </div>
  )
}

function LenderResultCard({
  result,
}: {
  result: {
    lender_name?: string
    lender_id: string
    is_eligible: boolean
    fit_score: number
    rejection_reasons?: string[]
    recommended_program?: string
    criterion_results?: { display_name: string; passed: boolean; message?: string }[]
  }
}) {
  const [expanded, setExpanded] = useState(false)
  return (
    <div
      className={`rounded-xl border overflow-hidden transition-colors ${
        result.is_eligible
          ? 'border-emerald-200 bg-emerald-50/40'
          : 'border-red-200/80 bg-red-50/30'
      }`}
    >
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full px-5 py-4 flex items-center justify-between text-left hover:bg-white/50 transition-colors"
      >
        <div className="flex flex-wrap items-center gap-3">
          <span
            className={`w-3 h-3 rounded-full shrink-0 ${
              result.is_eligible ? 'bg-emerald-500' : 'bg-red-500'
            }`}
          />
          <span className="font-semibold text-slate-900">
            {result.lender_name || result.lender_id}
          </span>
          {result.is_eligible && (
            <span className="text-sm text-emerald-700 font-medium">
              Fit: {result.fit_score}% • {result.recommended_program}
            </span>
          )}
        </div>
        <span className="text-slate-400 text-sm">{expanded ? '▼' : '▶'}</span>
      </button>
      {expanded && (
        <div className="px-5 pb-5 pt-0 border-t border-slate-200/80">
          {result.rejection_reasons && result.rejection_reasons.length > 0 && (
            <div className="mt-4">
              <p className="font-medium text-red-700 text-sm mb-2">Rejection reasons:</p>
              <ul className="list-disc list-inside text-sm text-red-600 space-y-1">
                {result.rejection_reasons.map((reason, i) => (
                  <li key={i}>{reason}</li>
                ))}
              </ul>
            </div>
          )}
          {result.criterion_results && result.criterion_results.length > 0 && (
            <div className="mt-4">
              <p className="font-medium text-slate-700 text-sm mb-2">Criteria:</p>
              <ul className="space-y-2">
                {result.criterion_results.map((cr, i) => (
                  <li
                    key={i}
                    className={`flex items-start gap-2 text-sm ${
                      cr.passed ? 'text-emerald-700' : 'text-red-700'
                    }`}
                  >
                    <span>{cr.passed ? '✓' : '✗'}</span>
                    <span>
                      {cr.display_name}: {cr.message || (cr.passed ? 'Met' : 'Not met')}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
