# BusinessDNA — Implementation Plan

Author: Lead engineer pass, based on PRD v1.0 and SDD v1.0.
Date: 2026-07-13

## 1. Milestones

Following the SDD's own roadmap (section 11), refined with the decisions below.

| Phase | Scope | Exit criteria |
|---|---|---|
| 1. Project Setup | Repo skeleton, frontend (Vite+React+Tailwind), backend (FastAPI+SQLAlchemy+SQLite), routing shells, CORS, env config, sample datasets | Frontend dev server and backend `/health` both boot with no errors; routes navigate between empty pages |
| 2. Upload Module | CSV upload endpoint, validation, schema/type detection, preview, `session_id`/`dataset_id` issuance | User can upload 1–4 CSVs and see a parsed preview; bad files are rejected with a clear error |
| 3. Dashboard | Health score formulas, KPI aggregation endpoint, dashboard UI (widgets + charts) | Dashboard renders real numbers from an uploaded dataset, not mocked data |
| 4. BusinessDNA Engine (Diagnosis) | Anomaly/degradation detection, root-cause reasoning (deterministic first pass), diagnosis UI | Diagnosis page shows problem → evidence → cause → impact → suggested action for at least one detected issue |
| 5. Simulation | Scenario input, heuristic impact model, confidence scoring, simulation UI | Selecting a scenario returns predicted revenue/CSAT/risk deltas with a stated confidence and assumptions |
| 6. Executive Report | Report assembly (deterministic + optional LLM polish), PDF/summary export | Report page renders summary/KPIs/risks/actions and exports client-side to PDF |
| 7. Deployment | Frontend → Vercel, backend → Render, env wiring, CORS in prod | Public URL demo works end-to-end in under 5 minutes, matching the PRD success metric |
| 8. Polish | Loading/empty/error states, animations, accessibility pass | Every screen handles the loading/empty/error triad |

Each phase is built and smoke-tested before the next starts, per the SDD's "Implementation Notes for Claude."

## 2. Inconsistencies and gaps found between PRD and SDD

1. **Authentication is undefined.** PRD Step 1 says "user signs in"; Out-of-Scope excludes only "authentication with *complex roles*"; the SDD has no user table, no auth endpoint, no session concept at all. Decision: skip real auth for the MVP — a single-user, no-login demo — and treat "sign in" as a no-op landing screen. This matches "Out of Scope" and avoids unscoped work. Flagging in case you want a trivial mock-login screen for demo polish instead.

2. **No session/dataset scoping on API endpoints.** All read endpoints (`/api/dashboard`, `/api/health`, `/api/diagnosis`, `/api/report`) are parameterless in the SDD. With a public Vercel/Render deployment, two people using the demo at once would clobber each other's "current" dataset if state is global. Decision: every upload issues a `dataset_id`, and downstream endpoints take it as a query param (`?dataset_id=...`), stored client-side. Low cost now, prevents a real demo-day bug later.

3. **No storage location for parsed row-level data.** The DB schema only has `Upload` (metadata), `KPI`, `Diagnosis`, `Simulation` — nothing holds the actual sales/customer rows. The architecture diagram does show "CSV File Storage" as a sibling of the DB, so: raw CSVs are kept on disk (or object storage in prod), re-parsed with pandas per request, and only computed KPI/diagnosis/simulation results are persisted. This keeps the schema as specified and avoids inventing a generic-rows table.

4. **Health-score formulas are unspecified.** Neither doc defines how Revenue/Customer/Operations/Marketing/Inventory Health or the Overall Health Score are computed. This is a real engineering decision, not just plumbing — proposed defaults (open to revision once real sample data is in hand):
   - Each category scored 0–100 from normalized trend + threshold signals (e.g., revenue growth rate, churn rate, ticket backlog age, stockout frequency, CAC/marketing ROI).
   - Overall score = weighted average (weights configurable, default equal) rather than a black-box formula, so the "why" is always inspectable — important since the product's whole pitch is explainability.

5. **"Root Cause Graph" (SDD) vs. linear chain (PRD: Problem → Evidence → Cause → Impact → Action).** Building an actual graph UI (nodes/edges) is a bigger lift than the PRD's own linear description needs. Decision: implement as a list of causal chains (each issue → its evidence/cause/impact/recommendation/confidence), not a graph data structure. Consistent with "Implementation Notes for Claude": prefer deterministic, simpler implementations under time pressure. Can visually present as a simple vertical flow, which still reads as a "graph" to a demo audience.

6. **LLM provider is never named.** "AI Layer" / "AI Prompt Modules" are specified functionally but no model/provider, API key handling, or `.env` structure is given anywhere. Decision: make the LLM call provider-agnostic behind a single `services/llm.py` interface, default to Anthropic's API (key via `ANTHROPIC_API_KEY` env var), and — critically — implement a deterministic template-based fallback for diagnosis/report text when no key is configured. This directly follows the SDD's own instruction to "prefer deterministic calculations... use the LLM primarily for explanation," and means the demo still works if the key is missing or the API is flaky on stage.

7. **PDF generation has no library and no backend dependency listed.** Server-side PDF generation (wkhtmltopdf/weasyprint) adds native dependencies that are painful on Render's default build. Decision: generate the Executive Report as structured JSON/markdown on the backend, render it in the browser, and export via a client-side library (e.g. `react-to-print` or `jspdf`) for the "Download PDF" button. Simpler deploy, same user-facing result.

8. **Anomaly detection listed under scikit-learn, but the SDD's own guidance leans deterministic.** Full ML anomaly detection (e.g. IsolationForest) is overkill for the data volumes a CSV-upload demo will have. Decision: start with simple statistical methods (z-score / rolling-average deviation / threshold rules) for anomaly & degradation detection; keep scikit-learn as an optional upgrade path if time allows, not a Phase 1–4 dependency.

9. **`dataset_type` on the `Upload` table has no defined enum.** Proposing: `sales | customers | support | inventory | marketing` (matches the PRD's example files and the dashboard's five health categories), with a `general`/`unknown` fallback when auto-detection is ambiguous.

10. **No sample data exists yet**, though the folder structure reserves `sample_data/`. Will generate synthetic CSVs for all five dataset types so every phase after Upload has something real to render against instead of mocks.

## 3. Suggested improvements (beyond fixing gaps)

- **Explainability-first health scoring**: since the product's whole value prop is "why," each health sub-score should carry a `contributing_factors` list from day one (even if short), not just a number — cheap to add now, expensive to retrofit before a demo.
- **Deterministic engine, LLM as narrator**: keep every number (health scores, simulation deltas) computed by plain Python, and use the LLM only to phrase explanations/reports. This matches the SDD's explicit risk mitigation and makes the whole system testable without hitting a live API.
- **Graceful degradation on partial uploads**: PRD allows uploading a subset of the four dataset types; the health/diagnosis/simulation logic should degrade cleanly (e.g., "Marketing Health: insufficient data" rather than crashing) when a category has no data.
- **Confidence & assumptions everywhere, not just Simulation**: SDD already asks for this on Simulation and hints at it for Diagnosis ("avoid unsupported claims"); make it a shared UI pattern (small "assumptions" disclosure) across Diagnosis, Simulation, and Report for consistency and to reinforce trust.

## 4. Phase 1 scope (this pass)

- Repo skeleton matching the SDD folder structure.
- Backend: FastAPI app, SQLAlchemy models (Upload, KPI, Diagnosis, Simulation), SQLite dev DB, CORS, env-based config, stub routers for all five API groups, `/health` liveness endpoint.
- Frontend: Vite + React + Tailwind, React Router routes for all six pages (empty shells), React Query provider, Axios service client, base layout (Navbar/Sidebar).
- Sample datasets for the four core CSV types.
- Smoke test: both servers boot cleanly and the frontend can hit the backend `/health` endpoint.

Everything beyond this (real CSV parsing, health formulas, diagnosis logic, simulation, reports, deployment) is explicitly out of scope for this pass and belongs to Phases 2–7 above.

## 5a. The BusinessDNA Constitution (adopted before Phase 3)

The user supplied a "Constitution" — a product/UX/brand charter — that from Phase 3 onward
governs UX, branding, and engineering decisions, with the PRD/SDD remaining the source of
functional requirements. Rule going forward, per the user: **whenever a new DB field or API
change is introduced, check it against the PRD/SDD first, and log the rationale here before
implementing — no silent architectural drift.** This subsection is that log.

### Decisions made on adoption

1. **Business Genome Sequencing ceremony → Phase 3, not Phase 2.** Triggered immediately
   after a successful upload, while the first Business Pulse is being computed — not an
   artificial delay. Implementation: the staged reveal (Reading Sales / Reading Customers /
   Finding Relationships / Learning Patterns) is gated on the real `GET /api/dashboard`
   request actually resolving; if real computation is slower than the staged minimum, the UI
   holds on the last step rather than faking completion. Skippable.

2. **Diagnosis schema expanded before Phase 4.** Canonical fields: `symptoms`, `evidence`,
   `diagnosis`, `severity`, `treatment_plan`, `confidence` — six fields, replacing the SDD's
   original five (`issue`, `cause`, `confidence`, `impact`, `recommendation`). Rationale: the
   PRD's own Root Cause Engine (Module 3) already specified a 5-stage chain — Problem →
   Evidence → Likely Cause → Business Impact → Suggested Action — but the SDD's DB table
   collapsed Evidence into `cause` with no dedicated column. The Constitution's identical
   5-stage framing (Symptoms → Evidence → Diagnosis → Severity → Treatment Plan) makes the
   omission worth fixing now, before Phase 4 builds on it: one additive field, no functional
   scope change, and it makes both source documents mutually consistent instead of picking
   one over the other.

3. **Canonical terminology, no synonyms.** Symptoms / Evidence / Diagnosis / Severity /
   Treatment Plan everywhere — UI, API docstrings, docs. Earlier branding-pass wording
   ("Chief Complaint," "Prognosis") is retired in favor of the Constitution's exact terms.

### Self-correction while implementing

While wiring the Diagnosis/Dashboard endpoints for this change, found that the Phase 1 stub
had drifted from the SDD's own API contract: it registered `GET /api/health-score` where the
SDD (section 8) specifies `GET /api/health` for the Health Score endpoint (distinct from the
plain `/health` liveness probe used for infra checks, which stays as-is). Fixed to match the
SDD exactly as part of this pass, flagging it here rather than leaving it silently renamed.

## 5. Branding pass — BusinessDNA identity (pre-Phase 2)

Purely presentational: naming, copy, and route slugs only. No API contracts, DB schema, or
component architecture changed — every rename below is a label over the same underlying
data described in section 2.

| Generic term | BusinessDNA term | Where it shows up |
|---|---|---|
| Upload | **Business Genome** | Nav label, page heading, route `/genome`. Framed as "sequencing" the business from its raw data. |
| Health Dashboard | **Business Pulse** | Already the PRD's own term (section 6); now consistent everywhere — nav, route `/pulse`, "Pulse Score" instead of "Health Score", "Vitals" instead of "KPIs". |
| Simulation / Decision Simulator | **Strategy Lab** | Nav label, page heading, route `/strategy-lab`. "What happens if..." framing kept — it's the strongest line in the PRD. |
| Diagnosis | **Diagnosis** (styled as a doctor's report) | Canonical fields per the Constitution (section 5a): Symptoms, Evidence, Diagnosis, Severity, Treatment Plan, Confidence — a real API field each, not just a display label. |
| Executive Report | Executive Report (unchanged name) | Kept as-is — it's already clear and matches how a founder would ask for it in a real meeting. |

Route paths change (`/dashboard` → `/pulse`, `/simulation` → `/strategy-lab`) since URLs are
part of the demo's visible surface; component file names, API paths (`/api/dashboard`,
`/api/simulate`, etc.), and DB tables are untouched.

## 6. Phase 2 scope (this pass) — implemented

Upload Module per PRD Module 1 / SDD Phase 2: CSV upload (multiple files), validation,
automatic dataset-type detection, and preview — now presented as "sequencing a Business
Genome." Backend gains two additive endpoints beyond the SDD's original `POST /api/upload`
(`GET /api/uploads` and `GET /api/uploads/{id}/preview`) to support the Preview feature and
page-reload persistence without adding any new database columns — previews are re-derived
on demand from the CSV already on disk (per gap #3), not stored as blobs.

**Status: done and verified.**
- `engine/parser.py` — extension/size validation, pandas parse, column-signature dataset-type
  detection (tuned against `sample_data/*.csv`), preview + missing-value counts.
- `api/upload.py` — `POST /api/upload` (batch, partial success per file), `GET /api/uploads`
  (session-scoped list), `GET /api/uploads/{id}/preview` (on-demand re-parse, 404s on
  session mismatch).
- `frontend/src/pages/Upload.jsx` ("Business Genome") — drag-and-drop + file picker,
  per-dataset status/type badges, inline preview table, session persisted to
  `localStorage` and merged with `GET /api/uploads` on reload.
- Verified end-to-end against the real sample CSVs: all five files correctly typed
  (sales/customers/support/inventory/marketing), a malformed file rejected without failing
  the rest of the batch, and cross-session access to another session's upload correctly
  returns 404.

## 7. Phase 3 scope (this pass) — implemented

Business Pulse per PRD Module 2 / SDD Stage 2, built to the Constitution's principles:
status-first (Healthy/Stable/Risky/Critical before any number), one-line executive summary
before every chart, and the Business Genome Sequencing ceremony as a real-computation-gated
transition rather than a fake spinner.

**Status: done and verified.**
- `engine/health.py` — deterministic per-category scoring for Revenue, Customer, Operations,
  Marketing, Inventory from the session's uploaded CSVs (case-insensitive column matching,
  graceful degradation when a category is missing or a column isn't found), 4-band status
  (Healthy ≥85 / Stable ≥65 / Risky ≥40 / Critical <40), trend detection (Improving/
  Declining/Flat), and overall Pulse composition (score, status, risk level, growth
  potential, confidence — confidence scales with how many of the five data sources are
  present). All formulas are named/auditable, matching the "heuristic MVP" caveat already
  established for Simulation.
- `engine/narrative.py` — turns those numbers into McKinsey-style executive sentences via
  `services/llm.py`, with a deterministic fallback template per call so the product works
  identically without an `ANTHROPIC_API_KEY` configured. LLM never invents numbers, only
  phrases the ones Python already computed ("LLM explains, Python calculates").
- `api/dashboard.py` — real `GET /api/dashboard` (full breakdown) and `GET /api/health`
  (overall Pulse only, matching the SDD's dedicated Health Score endpoint — see the
  self-correction note in section 5a). Both return an explicit `status: "empty" | "ready"`
  discriminator so the frontend never has to guess.
- `frontend/src/pages/Dashboard.jsx` ("Business Pulse") — overall card first (status word
  largest, score/risk/growth potential/confidence secondary, per the Constitution's worked
  example), then per-category cards (status → one-line summary → small trend sparkline →
  score), instructive empty state (never a bare "No Data"), loading and error states.
- `frontend/src/components/genome/GenomeSequencing.jsx` — the signature post-upload
  ceremony (Reading Sales / Reading Customers / Finding Relationships / Learning Patterns),
  shown only on the Genome → Pulse transition, gated on the real dashboard fetch resolving,
  skippable.
- Verified against the sample data's built-in story: Revenue came back Critical/Declining
  and Operations Risky/Declining (the two problems deliberately seeded in `sample_data/`),
  with Overall Risky / High risk / Low growth potential / 100% confidence (all five sources
  present) — the engine surfaces the intended signal, not just plausible-looking numbers.
- Diagnosis DB schema (section 5a decision #2) verified via `PRAGMA table_info`: `symptoms`,
  `evidence`, `diagnosis`, `severity`, `treatment_plan`, `confidence` all present exactly as
  decided, ahead of Phase 4.
