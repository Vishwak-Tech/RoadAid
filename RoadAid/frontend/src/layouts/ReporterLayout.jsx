
import { Outlet } from 'react-router-dom'
import { ShieldCheck } from 'lucide-react'
import PortalNavigation from '../components/ui/PortalNavigation'

function ReporterLayout() {
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-white">
        <div className="mx-auto flex max-w-6xl items-center gap-3 px-5 py-3">
          <div className="rounded-lg bg-primary-light p-2">
            <ShieldCheck className="text-primary" size={23} />
          </div>

          <div>
            <h1 className="text-lg font-bold leading-tight text-text-primary">
              RoadAid
            </h1>
            <p className="text-xs text-text-secondary">
              Emergency incident reporting
            </p>
          </div>
        </div>
      </header>

      {/* Portal Navigation */}
      <div className="border-b border-border bg-white">
        <div className="mx-auto max-w-6xl px-5">
          <PortalNavigation />
        </div>
      </div>

      {/* Main Content */}
      <main className="mx-auto w-full max-w-6xl px-5 py-7 sm:py-9">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="mt-6 border-t border-border bg-white px-5 py-5 text-center text-xs text-text-secondary">
        RoadAid Prototype · Emergency information for dispatcher review
      </footer>
    </div>
  )
}

export default ReporterLayout
