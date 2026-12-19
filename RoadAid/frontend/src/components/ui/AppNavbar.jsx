
import { NavLink } from 'react-router-dom'
import {
  ShieldCheck,
  ClipboardList,
  RadioTower,
  Hospital,
} from 'lucide-react'

const navigation = [
  {
    label: 'Reporter',
    path: '/',
    icon: ClipboardList,
    end: true,
  },
  {
    label: 'Dispatcher',
    path: '/dispatcher',
    icon: RadioTower,
  },
  {
    label: 'Hospital',
    path: '/hospital',
    icon: Hospital,
  },
]

function AppNavbar() {
  return (
    <header className="sticky top-0 z-50 border-b border-border bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-col gap-3 px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
        {/* Branding */}
        <NavLink to="/" className="flex items-center gap-2">
          <div className="rounded-lg bg-primary-light p-2">
            <ShieldCheck className="text-primary" size={22} />
          </div>

          <div>
            <h1 className="text-lg font-bold text-text-primary">
              RoadAid
            </h1>
            <p className="text-xs text-text-secondary">
              Emergency response platform
            </p>
          </div>
        </NavLink>

        {/* Navigation */}
        <nav
          aria-label="Main navigation"
          className="flex items-center gap-1 rounded-xl bg-slate-50 p-1"
        >
          {navigation.map(({ label, path, icon: Icon, end }) => (
            <NavLink
              key={path}
              to={path}
              end={end}
              className={({ isActive }) =>
                `flex flex-1 items-center justify-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors sm:flex-none ${
                  isActive
                    ? 'bg-white text-primary shadow-sm'
                    : 'text-slate-600 hover:bg-white hover:text-primary'
                }`
              }
            >
              <Icon size={16} />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      </div>
    </header>
  )
}

export default AppNavbar
