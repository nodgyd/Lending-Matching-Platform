import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../../api/client'
import type { Lender } from '../../types'

export function LendersPage() {
  const [lenders, setLenders] = useState<Lender[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    api.get<Lender[]>('/lenders')
      .then(setLenders)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="text-slate-500 text-sm font-medium">Loading lenders...</div>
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

  return (
    <div>
      <h1 className="text-2xl font-bold text-slate-900 tracking-tight mb-2">Lender Policies</h1>
      <p className="text-slate-500 text-sm mb-6">
        View policies below. To add or edit lenders and policies, use the API (e.g. Swagger at{' '}
        <a
          href="http://localhost:8000/docs"
          target="_blank"
          rel="noreferrer"
          className="text-primary-600 hover:text-primary-700 font-medium"
        >
          http://localhost:8000/docs
        </a>
        ).
      </p>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {lenders.map((lender) => (
          <Link
            key={lender.id}
            to={`/lenders/${lender.id}`}
            className="card-hover block p-6"
          >
            <h2 className="font-semibold text-slate-900 mb-2">{lender.name}</h2>
            {lender.description && (
              <p className="text-sm text-slate-500 line-clamp-2 mb-4">{lender.description}</p>
            )}
            <span className="inline-flex items-center gap-1 text-sm font-medium text-primary-600">
              View policy →
            </span>
          </Link>
        ))}
      </div>
    </div>
  )
}
