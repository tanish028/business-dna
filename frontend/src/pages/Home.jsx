import { Link } from 'react-router-dom'
import { useHealthCheck } from '../hooks/useHealthCheck.js'

const JOURNEY = [
  {
    step: '1',
    title: 'Business Genome',
    description: 'Upload sales, customer, support, inventory, and marketing data. BusinessDNA sequences it into one unified profile of how your business actually works.',
  },
  {
    step: '2',
    title: 'Business Pulse',
    description: 'A live vitals dashboard — overall Pulse Score plus revenue, customer, operations, marketing, and inventory health at a glance.',
  },
  {
    step: '3',
    title: 'Diagnosis',
    description: "A doctor's-style report: Symptoms, Evidence, Diagnosis (root cause), Severity, and Treatment Plan — each with a stated Confidence.",
  },
  {
    step: '4',
    title: 'Strategy Lab',
    description: '"What happens if..." — simulate a decision before you make it, with predicted impact and a stated confidence level.',
  },
  {
    step: '5',
    title: 'Executive Report',
    description: 'A downloadable summary of health, risks, root causes, and recommended actions — ready for a leadership meeting.',
  },
]

export default function Home() {
  const { data, isLoading, isError } = useHealthCheck()

  return (
    <div className="max-w-3xl">
      <h1 className="text-3xl font-bold tracking-tight text-navy">BusinessDNA</h1>
      <p className="mt-1 text-sm font-medium text-indigo-brand">Every business has a DNA. We help you read it.</p>
      <p className="mt-3 text-slate-600">
        BusinessDNA is an AI-powered Business Intelligence &amp; Decision Engine. Instead of
        isolated KPIs, it understands your business, diagnoses its health, explains root
        causes, simulates decisions, and generates executive action plans.
      </p>

      <div className="mt-6 rounded-xl border border-slate-200 bg-white p-4 text-sm">
        <span className="font-medium">Backend status: </span>
        {isLoading && <span className="text-slate-400">checking…</span>}
        {isError && <span className="text-critical">unreachable — is the API running?</span>}
        {data && <span className="text-emerald-brand">{data.status}</span>}
      </div>

      <Link
        to="/genome"
        className="mt-8 inline-block rounded-lg bg-indigo-brand px-5 py-2.5 text-white font-medium hover:opacity-90 transition-opacity"
      >
        Build your Business Genome
      </Link>

      <h2 className="mt-12 text-lg font-semibold text-navy">How it works</h2>
      <ol className="mt-4 space-y-4">
        {JOURNEY.map((item) => (
          <li key={item.step} className="flex gap-4">
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-indigo-50 text-sm font-semibold text-indigo-brand">
              {item.step}
            </span>
            <div>
              <p className="font-medium text-navy">{item.title}</p>
              <p className="text-sm text-slate-600">{item.description}</p>
            </div>
          </li>
        ))}
      </ol>
    </div>
  )
}
