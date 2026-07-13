import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useDashboardQuery } from '../hooks/useDashboard.js'
import GenomeSequencing from '../components/genome/GenomeSequencing.jsx'
import CategoryCard from '../components/pulse/CategoryCard.jsx'
import { statusColor } from '../utils/pulseStatus.js'
import { getSessionId } from '../utils/session.js'

export default function Dashboard() {
  const location = useLocation()
  const cameFromGenome = Boolean(location.state?.fromGenome)
  const [showCeremony, setShowCeremony] = useState(cameFromGenome)
  const hasSession = Boolean(getSessionId())
  const query = useDashboardQuery()

  if (!hasSession) {
    return <EmptyPulse />
  }

  if (showCeremony) {
    return (
      <GenomeSequencing
        isReady={query.isSuccess}
        onDone={() => setShowCeremony(false)}
        onSkip={() => setShowCeremony(false)}
      />
    )
  }

  if (query.isLoading) {
    return (
      <div className="flex min-h-[40vh] items-center justify-center">
        <p className="text-sm text-slate-400">Reading your Business Pulse…</p>
      </div>
    )
  }

  if (query.isError) {
    return (
      <div className="max-w-lg">
        <h1 className="text-2xl font-semibold text-navy">Business Pulse</h1>
        <p className="mt-2 text-sm text-critical">
          Couldn't reach the BusinessDNA engine — {query.error?.message || 'unknown error'}.
        </p>
        <button
          type="button"
          onClick={() => query.refetch()}
          className="mt-4 text-sm font-medium text-indigo-brand hover:underline"
        >
          Try again
        </button>
      </div>
    )
  }

  const data = query.data
  if (!data || data.status === 'empty') {
    return <EmptyPulse message={data?.message} />
  }

  const overall = data.overall
  const colors = statusColor(overall.status)

  return (
    <div className="max-w-4xl">
      <h1 className="text-2xl font-semibold text-navy">Business Pulse</h1>
      <p className="mt-1 text-sm text-slate-500">How healthy is this company, right now?</p>

      <div className={`mt-6 rounded-2xl border border-slate-200 ${colors.bg} p-6 shadow-sm`}>
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Overall</p>
        <p className={`mt-1 text-4xl font-bold ${colors.text}`}>{overall.status}</p>
        <p className="mt-3 max-w-xl text-slate-700">{overall.summary}</p>

        <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-4">
          <Stat label="Pulse Score" value={`${Math.round(overall.score)}/100`} />
          <Stat label="Risk" value={overall.risk_level} />
          <Stat label="Growth Potential" value={overall.growth_potential} />
          <Stat label="Confidence" value={`${Math.round(overall.confidence)}%`} />
        </div>
      </div>

      <div className="mt-8 grid grid-cols-1 gap-4 sm:grid-cols-2">
        {data.categories.map((c) => (
          <CategoryCard key={c.key} category={c} />
        ))}
      </div>

      <div className="mt-8 flex gap-6">
        <Link to="/diagnosis" className="text-sm font-medium text-indigo-brand hover:underline">
          See the Diagnosis →
        </Link>
        <Link to="/genome" className="text-sm font-medium text-slate-400 hover:text-slate-600">
          Add more data
        </Link>
      </div>
    </div>
  )
}

function Stat({ label, value }) {
  return (
    <div>
      <p className="text-xs text-slate-500">{label}</p>
      <p className="mt-0.5 text-lg font-semibold text-navy">{value}</p>
    </div>
  )
}

function EmptyPulse({ message }) {
  return (
    <div className="max-w-lg">
      <h1 className="text-2xl font-semibold text-navy">Business Pulse</h1>
      <p className="mt-3 text-slate-600">
        {message || 'Your Business Pulse will appear here once your Business Genome is ready.'}
      </p>
      <p className="mt-2 text-sm text-slate-500">
        Once you upload sales, customer, support, inventory, or marketing data, BusinessDNA
        shows an overall health status, risk level, and growth potential here — no raw numbers
        first, just a clear read on how the business is doing.
      </p>
      <Link
        to="/genome"
        className="mt-6 inline-block rounded-lg bg-indigo-brand px-5 py-2.5 font-medium text-white transition-opacity hover:opacity-90"
      >
        Build your Business Genome
      </Link>
    </div>
  )
}
