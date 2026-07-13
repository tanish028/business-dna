# BusinessDNA — Constraints

Explicit limits on what this project is and isn't, so scope decisions during Phase 4+ have a
fixed reference instead of relying on memory. Where a constraint traces to a specific source
document, it's cited.

## Project scope

- Hackathon submission for the FlowZint AI Hackathon 2026, Open Innovation category (PRD
  section 1). MVP scope is fixed by PRD section 7 (Modules 1–5: Business Data Upload,
  Business Pulse Dashboard, Root Cause Engine, Decision Simulator, Executive Report). Stretch
  goals (PRD section 8 — multi-agent collaboration, forecasting, email drafting, calendar
  integration, workflow automation, voice interaction) are explicitly **only after MVP is
  complete**, and are not being worked on now.
- Target users: SMB owners, startup founders, operations managers, business analysts
  (primary); consultants, investors, product managers (secondary). Design and copy decisions
  should read well to this audience, not to a data engineer.

## Timeline / hackathon constraints

- This is hackathon-paced work, not a funded startup's multi-quarter roadmap. Depth is
  intentionally traded for breadth across the demo's full story arc (Constitution) rather
  than perfecting one module — see `docs/RULES.md` rule 9 (every phase independently
  demoable).
- PRD success metrics: end-to-end workflow completes in under 5 minutes; first meaningful
  insight appears within 30 seconds of upload. Every phase's implementation should keep this
  budget in mind — no synchronous step should be slow enough to threaten it.

## MVP requirements (PRD section 7 / SDD section 11)

Upload (CSV, validation, preview, schema detection) → Business Pulse (health widgets) →
Diagnosis (root cause chain) → Strategy Lab (scenario simulation) → Executive Report
(downloadable summary). All five must exist in some real (non-stub) form before the project
can be called MVP-complete; Phases 1–3 deliver the first two, Phase 4–6 deliver the rest.

## Explicitly out of scope (PRD section 12)

Full CRM, authentication with complex roles, real-time collaboration, mobile application,
external ERP integrations, continuous monitoring. Do not build any of these even if a
feature request seems to imply one — flag it back instead (see `docs/RULES.md` rule 1).

## Performance constraints

- Designed for hackathon-scale CSVs (hundreds to low thousands of rows per file, single
  small business per session) — not for enterprise data volumes. `engine/health.py`'s pandas
  operations run in-process, synchronously, per request; this is fine at this scale and would
  need rework (background jobs, caching) at real production scale, which is explicitly not a
  goal right now.
- 10MB per-file upload limit (`engine/parser.py`), chosen for hackathon-demo headroom, not
  derived from any document requirement.

## Deployment constraints (PRD/SDD section 9 / Tech Stack)

- Frontend → Vercel. Backend → Render. SQLite for local development, Postgres for production
  — same code path via `DATABASE_URL`, no dev/prod logic branching.
- Not yet deployed (Phase 7, not started) — see `docs/MEMORY.md` section 6.

## Cost constraints

- No paid infrastructure beyond free tiers (Vercel/Render free tiers assumed). The LLM
  integration is optional by design — every narrative-generation call has a deterministic
  fallback, so the product incurs zero required API cost and can demo entirely offline from
  any LLM provider if needed.

## Technology constraints (SDD section 2, fixed stack)

- Frontend: React (Vite), Tailwind CSS, React Router, React Query, Axios, Recharts, Framer
  Motion (imported, not yet used for a real animation as of Phase 3).
- Backend: FastAPI, SQLAlchemy, Pydantic, Pandas, NumPy, scikit-learn (imported, not yet used
  — see `docs/IMPLEMENTATION_PLAN.md` gap #8), Uvicorn.
- No new frameworks or major libraries should be introduced without a logged reason
  (`docs/RULES.md` rule 2) — the existing stack should cover Phases 4–6.

## Scalability assumptions

- Single active "Business Genome" per session — no multi-dataset history, no session
  switcher, no multi-tenant org model. This is a deliberate MVP simplification, not an
  oversight (see `docs/MEMORY.md` section 11, known issue #4).
- Not designed for concurrent heavy load; session-scoping (not auth, not per-user rate
  limiting) is the only isolation mechanism, sufficient for a live demo with a handful of
  simultaneous users, not for public production traffic.

## LLM limitations

- The LLM must never be the source of a number shown to the user — only of the sentence
  wrapped around a number Python already computed (`docs/RULES.md` rule 10).
- Every LLM-backed claim must be able to fall back to a deterministic template with zero
  behavior change to the surrounding UI.
- Confidence, assumptions, and reasoning must always be stated alongside any prediction
  (Strategy Lab, Phase 5) — never presented as certainty.
- No prompt should ask the model to invent a number, statistic, or fact not present in the
  data handed to it.

## Explicitly disallowed patterns

- **No feature creep** — see Scope above.
- **No unnecessary abstractions** — don't build a plugin system, a generic rules engine, or a
  configurable formula DSL for something that's currently one deterministic function with a
  clear docstring. Add abstraction only when a second concrete use case demands it.
- **No fake AI** — see `docs/RULES.md` rule 5.
