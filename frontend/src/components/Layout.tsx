import { Link, useLocation } from 'react-router-dom'

interface LayoutProps {
  children: React.ReactNode
}

export function Layout({ children }: LayoutProps) {
  const location = useLocation()

  const navLink = (to: string, label: string) => {
    const isActive = location.pathname === to || (to !== '/' && location.pathname.startsWith(to))
    return (
      <Link
        to={to}
        className={`px-4 py-2.5 rounded-lg text-sm font-medium transition-colors ${
          isActive
            ? 'bg-primary-50 text-primary-700'
            : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
        }`}
      >
        {label}
      </Link>
    )
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-50/80">
      <header className="bg-white border-b border-slate-200/80 shadow-soft sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-14">
            <Link to="/" className="flex items-center gap-2">
              <span className="text-xl font-bold text-slate-900 tracking-tight">Lender Matching</span>
              <span className="hidden sm:inline text-xs font-medium text-slate-400 bg-slate-100 px-2 py-0.5 rounded">Platform</span>
            </Link>
            <nav className="flex items-center gap-1">
              {navLink('/', 'Applications')}
              {navLink('/applications/new', 'New Application')}
              {navLink('/lenders', 'Lender Policies')}
            </nav>
          </div>
        </div>
      </header>
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>
    </div>
  )
}
