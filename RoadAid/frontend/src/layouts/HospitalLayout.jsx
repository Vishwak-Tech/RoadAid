
import { Outlet } from 'react-router-dom'
import { Hospital, ShieldCheck } from 'lucide-react'
import PortalNavigation from '../components/ui/PortalNavigation'

function HospitalLayout() {
  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
          <div className="flex items-center gap-2">
            <div className="rounded-lg bg-primary-light p-2">
              <ShieldCheck className="text-primary" size={22} />
            </div>

            <div>
              <h1 className="font-bold text-text-primary">RoadAid</h1>
              <p className="text-xs text-text-secondary">
                Hospital Portal
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 text-sm text-text-secondary">
            <Hospital size={18} />
            <span>ER Intake</span>
          </div>
        </div>
      </header>

      <PortalNavigation />

      <main className="mx-auto max-w-6xl px-4 py-6">
        <Outlet />
      </main>
    </div>
  )
}

export default HospitalLayout
