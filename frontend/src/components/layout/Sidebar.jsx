import { NavLink } from 'react-router-dom'

// Nav labels use BusinessDNA's branded vocabulary — the destination screen's
// identity, not a generic feature name. See docs/IMPLEMENTATION_PLAN.md,
// section 5.
const links = [
  { to: '/', label: 'Home', end: true },
  { to: '/genome', label: 'Business Genome' },
  { to: '/pulse', label: 'Business Pulse' },
  { to: '/diagnosis', label: 'Diagnosis' },
  { to: '/strategy-lab', label: 'Strategy Lab' },
  { to: '/report', label: 'Executive Report' },
]

export default function Sidebar() {
  return (
    <nav className="w-56 shrink-0 border-r border-slate-200 bg-white py-6 px-3 hidden md:block">
      <ul className="space-y-1">
        {links.map((link) => (
          <li key={link.to}>
            <NavLink
              to={link.to}
              end={link.end}
              className={({ isActive }) =>
                `block rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-indigo-50 text-indigo-brand'
                    : 'text-slate-600 hover:bg-slate-100'
                }`
              }
            >
              {link.label}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  )
}
