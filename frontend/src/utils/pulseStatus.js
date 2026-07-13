// Status-first design (BusinessDNA Constitution, Principle 2): every status
// word maps to one color used consistently for the overall Pulse card and
// every category card, so a judge can read health at a glance without
// reading a single number.
export const STATUS_COLORS = {
  Healthy: { text: 'text-emerald-brand', bg: 'bg-emerald-50', line: '#10b981' },
  Stable: { text: 'text-indigo-brand', bg: 'bg-indigo-50', line: '#4f46e5' },
  Risky: { text: 'text-warning', bg: 'bg-orange-50', line: '#f97316' },
  Critical: { text: 'text-critical', bg: 'bg-red-50', line: '#ef4444' },
}

export function statusColor(status) {
  return STATUS_COLORS[status] || { text: 'text-slate-500', bg: 'bg-slate-100', line: '#94a3b8' }
}

export const TREND_ICON = {
  Improving: '▲',
  Declining: '▼',
  Flat: '▬',
}
