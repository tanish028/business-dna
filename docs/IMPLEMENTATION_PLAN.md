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
