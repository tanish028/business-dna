import { useEffect, useState } from 'react'

// The Constitution's "signature experience": shown once, right after upload,
// while the real GET /api/dashboard computation is in flight. The last step
// only completes when `isReady` actually goes true — if the real computation
// is slow, the UI holds on "Learning Patterns" rather than lying about being
// done. Skippable at any point.
const STEPS = ['Reading Sales', 'Reading Customers', 'Finding Relationships', 'Learning Patterns']
const STEP_INTERVAL_MS = 800
const COMPLETE_HOLD_MS = 600
const LAST_INDEX = STEPS.length - 1

export default function GenomeSequencing({ isReady, onDone, onSkip }) {
  const [tick, setTick] = useState(0)

  useEffect(() => {
    if (tick >= LAST_INDEX) return
    const timer = setTimeout(() => setTick((v) => v + 1), STEP_INTERVAL_MS)
    return () => clearTimeout(timer)
  }, [tick])

  const finished = tick >= LAST_INDEX && isReady

  useEffect(() => {
    if (!finished) return
    const timer = setTimeout(onDone, COMPLETE_HOLD_MS)
    return () => clearTimeout(timer)
  }, [finished, onDone])

  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center text-center">
      <p className="text-sm font-medium text-indigo-brand">Sequencing your Business Genome…</p>

      <ul className="mt-6 space-y-3">
        {STEPS.map((label, i) => {
          const checked = i < tick || (i === LAST_INDEX && finished)
          const active = i === tick && !checked
          return (
            <li key={label} className="flex items-center gap-3 text-left">
              <span
                className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-medium ${
                  checked
                    ? 'bg-emerald-50 text-emerald-brand'
                    : active
                      ? 'animate-pulse bg-indigo-50 text-indigo-brand'
                      : 'bg-slate-100 text-slate-300'
                }`}
              >
                {checked ? '✓' : i + 1}
              </span>
              <span className={checked || active ? 'text-navy' : 'text-slate-400'}>{label}</span>
            </li>
          )
        })}
      </ul>

      {finished ? (
        <p className="mt-6 font-medium text-emerald-brand">Business Genome Complete</p>
      ) : (
        tick >= LAST_INDEX && <p className="mt-4 text-sm text-slate-400">Still crunching the numbers…</p>
      )}

      <button
        type="button"
        onClick={onSkip}
        className="mt-8 text-sm text-slate-400 underline hover:text-slate-600"
      >
        Skip
      </button>
    </div>
  )
}
