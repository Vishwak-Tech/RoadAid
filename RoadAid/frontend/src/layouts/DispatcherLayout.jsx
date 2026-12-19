
import { NavLink, Outlet } from "react-router-dom";
import {
  Activity,
  Map,
  ClipboardList,
  Hospital,
  ShieldCheck,
} from "lucide-react";
import PortalNavigation from "../components/ui/PortalNavigation";

const navigation = [
  { label: "Overview", path: "/dispatcher", icon: Activity },
  { label: "Live Map", path: "/dispatcher/map", icon: Map },
  { label: "Incidents", path: "/dispatcher/incidents", icon: ClipboardList },
  { label: "Hospitals", path: "/dispatcher/hospitals", icon: Hospital },
];

function DispatcherLayout() {
  return (
    <div className="min-h-screen bg-background md:flex">
      <aside className="w-full border-b border-border bg-white md:min-h-screen md:w-64 md:shrink-0 md:border-b-0 md:border-r">
        <div className="flex items-center gap-2 border-b border-border p-5">
          <div className="rounded-lg bg-primary-light p-2">
            <ShieldCheck className="text-primary" size={22} />
          </div>

          <div>
            <h1 className="font-bold text-text-primary">RoadAid</h1>
            <p className="text-xs text-text-secondary">
              Dispatcher Console
            </p>
          </div>
        </div>

        <nav
          aria-label="Dispatcher navigation"
          className="flex gap-2 overflow-x-auto p-3 md:flex-col"
        >
          {navigation.map(({ label, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              end={path === "/dispatcher"}
              className={({ isActive }) =>
                `flex shrink-0 items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-primary-light text-primary"
                    : "text-text-secondary hover:bg-primary-light hover:text-primary"
                }`
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>

      <div className="min-w-0 flex-1">
        <header className="flex h-16 items-center justify-between border-b border-border bg-white px-5">
          <span className="text-sm font-medium text-text-primary">
            Emergency Operations
          </span>

          <span className="rounded-full bg-green-50 px-3 py-1 text-xs font-medium text-green-700">
            Prototype Mode
          </span>
        </header>

        <PortalNavigation />

        <main className="p-4 md:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export default DispatcherLayout;
