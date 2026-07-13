import { statusColor, TREND_ICON } from '../../utils/pulseStatus.js'
import TrendSparkline from './TrendSparkline.jsx'

// Status-first (Constitution Principle 2): the qualitative word is the
// biggest thing on the card. The score is present but secondary. The
// one-line executive summary comes before the chart (Principle 3).
export default function CategoryCard({ category }) {
  const colors = statusColor(category.status)

  if (!category.present) {
    return (
      <div className="rounded-xl border border-dashed border-slate-200 bg-white p-4">
        <p className="text-sm font-medium text-slate-400">{category.label}</p>
        <p className="mt-2 text-sm text-slate-400">
          Not part of your Business Genome yet — upload a {category.label.toLowerCase()} dataset to see this vital.
        </p>
      </div>
    )
  }

  if (category.score == null) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-4">
        <p className="text-sm font-medium text-navy">{category.label}</p>
        <p className="mt-2 text-sm text-slate-500">{category.note || category.summary}</p>
      </div>
    )
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4">
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-400">{category.label}</p>
          <p className={`mt-1 text-lg font-semibold ${colors.text}`}>{category.status}</p>
        </div>
        <div className="text-right">
          <p className="text-xs text-slate-400">Score</p>
          <p className="text-sm font-medium text-slate-600">{Math.round(category.score)}/100</p>
        </div>
      </div>

      <p className="mt-3 text-sm text-slate-600">{category.summary}</p>

      {category.trend && (
        <p className="mt-2 text-xs font-medium text-slate-400">
          {TREND_ICON[category.trend]} {category.trend}
        </p>
      )}

      <div className="mt-3">
        <TrendSparkline data={category.trend_series} color={colors.line} />
      </div>
    </div>
  )
}
