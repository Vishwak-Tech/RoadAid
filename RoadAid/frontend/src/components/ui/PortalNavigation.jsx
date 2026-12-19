import { NavLink } from 'react-router-dom'
import { ClipboardList, RadioTower, Hospital } from 'lucide-react'

const portals = [
  { label: 'Reporter', path: '/', icon: ClipboardList, end: true },
  { label: 'Dispatcher', path: '/dispatcher', icon: RadioTower },
  { label: 'Hospital', path: '/hospital', icon: Hospital },
]

function PortalNavigation() {
  return (
    <nav
      aria-label="Portal navigation"
      className="flex flex-wrap items-center gap-2 border-b border-border bg-white px-4 py-2"
    >
      {portals.map(({ label, path, icon: Icon, end }) => (
        <NavLink
          key={path}
          to={path}
          end={end}
          className={({ isActive }) =>
            `flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
              isActive
                ? 'bg-primary-light text-primary'
                : 'text-text-secondary hover:bg-primary-light hover:text-primary'
            }`
          }
        >
          <Icon size={16} />
          {label}
        </NavLink>
      ))}
    </nav>
  )
}

export default PortalNavigation