
import { Outlet } from 'react-router-dom'
import { ShieldCheck } from 'lucide-react'

function ReporterLayout() {
  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-white">
        <div className="mx-auto flex max-w-3xl items-center gap-2 px-4 py-4">
          <div className="rounded-lg bg-primary-light p-2">
            <ShieldCheck className="text-primary" size={22} />
          </div>

          <div>
            <h1 className="text-lg font-bold text-text-primary">RoadAid</h1>
            <p className="text-xs text-text-secondary">
              Emergency incident reporting
            </p>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-3xl px-4 py-6">
        <Outlet />
      </main>

      <footer className="px-4 py-5 text-center text-xs text-text-secondary">
        RoadAid Prototype · Emergency information for dispatcher review
      </footer>
    </div>
  )
}

export default ReporterLayout
