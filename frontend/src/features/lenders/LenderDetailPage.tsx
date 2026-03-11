import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { api } from '../../api/client'
import type { Lender } from '../../types'

export function LenderDetailPage() {
  const { id } = useParams<{ id: string }>()
  const [lender, setLender] = useState<Lender | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    api
      .get<Lender>(`/lenders/${id}`)
      .then(setLender)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="text-slate-500 text-sm font-medium">Loading...</div>
      </div>
    )
  }
  if (error) {
    return (
      <div className="card p-6">
        <p className="text-red-600 font-medium">Error: {error}</p>
      </div>
    )
  }
  if (!lender) return null

  return (
    <div>
      <Link
        to="/lenders"
        className="inline-flex items-center gap-1 text-sm font-medium text-slate-600 hover:text-primary-600 mb-4"
      >
        ← Back to Lenders
      </Link>
      <p className="text-slate-500 text-sm mb-6">
        To edit or delete this lender or its policies, use the API (e.g.{' '}
        <a
          href="http://localhost:8000/docs"
          target="_blank"
          rel="noreferrer"
          className="text-primary-600 hover:text-primary-700 font-medium"
        >
          Swagger docs
        </a>
        ).
      </p>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">{lender.name}</h1>
        {lender.description && (
          <p className="text-slate-500 mt-2">{lender.description}</p>
        )}
      </div>
      <div className="space-y-6">
        {lender.policies?.map((policy) => (
          <div key={policy.id} className="card p-6">
            <h2 className="text-lg font-semibold text-slate-900 mb-5">{policy.name}</h2>
            {policy.programs && policy.programs.length > 0 && (
              <div className="mb-6">
                <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wider mb-3">Programs</h3>
                <div className="space-y-3">
                  {policy.programs
                    .sort((a, b) => (b.tier_rank || 0) - (a.tier_rank || 0))
                    .map((prog) => (
                      <div
                        key={prog.id}
                        className="p-4 bg-slate-50 rounded-lg border border-slate-100 text-sm"
                      >
                        <span className="font-medium text-slate-900">{prog.name}</span>
                        {prog.min_loan_amount != null && (
                          <span className="text-slate-600 ml-2">
                            ${prog.min_loan_amount?.toLocaleString()}
                            {prog.max_loan_amount != null &&
                              ` - $${prog.max_loan_amount.toLocaleString()}`}
                          </span>
                        )}
                        {prog.min_term_months != null && (
                          <span className="text-slate-600 ml-2">
                            • {prog.min_term_months}-{prog.max_term_months || '?'} months
                          </span>
                        )}
                      </div>
                    ))}
                </div>
              </div>
            )}
            <div>
              <h3 className="text-sm font-semibold text-slate-600 uppercase tracking-wider mb-3">Criteria</h3>
              <ul className="space-y-3">
                {policy.criteria?.map((c) => (
                  <li
                    key={c.id}
                    className="flex flex-wrap items-start gap-3 p-4 bg-slate-50 rounded-lg border border-slate-100"
                  >
                    <span className="font-medium text-slate-800 shrink-0">
                      {c.display_name}
                    </span>
                    <span className="text-slate-600 text-sm">
                      {c.criterion_type} •{' '}
                      {Object.entries(c.config)
                        .map(([k, v]) => `${k}: ${JSON.stringify(v)}`)
                        .join(', ')}
                    </span>
                    {c.is_required && (
                      <span className="text-xs bg-amber-100 text-amber-800 px-2 py-0.5 rounded font-medium">
                        Required
                      </span>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
