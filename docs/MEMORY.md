# BusinessDNA — Project Memory

This is the permanent memory of the project. Update this file after every completed phase,
before marking the phase done. If something here goes stale, fix it in the same edit that
made it stale — don't let this document drift from reality.

Last updated: 2026-07-13, after Phase 3 (Business Pulse) and the pre-Phase-4 stabilization pass.

---

## 1. Project overview

**BusinessDNA** — FlowZint AI Hackathon 2026, Open Innovation category. An AI-powered
Business Intelligence & Decision Engine for SMBs. Source documents: `BusinessDNA PRD v1.0.pdf`
and `BusinessDNA – Software Design Document.pdf` (both in the project root, referenced
throughout `docs/` as "the PRD" and "the SDD").

## 2. Product vision

Not a dashboard, not a chatbot, not another BI tool. **"A digital doctor for businesses."**
It understands a company, diagnoses problems, explains why they happen, predicts what
happens next, and recommends treatments — this framing comes from the BusinessDNA
Constitution (user-supplied, adopted before Phase 3) and is now the north star for every UX
and copy decision. The PRD's own elevator pitch: "Upload your business data. BusinessDNA
automatically understands your company, measures business health, identifies root causes
behind problems, simulates strategic decisions, and generates AI-powered executive
recommendations."

The intended emotional arc (Constitution): Curiosity → Confidence → Trust → Insight →
Empowerment. The intended narrative arc (Constitution "Story"): Landing ("What is
BusinessDNA?") → Upload ("Tell me about your company") → Business Genome ("I understand
your company") → Business Pulse ("This is how healthy it is") → Diagnosis ("This is WHY") →
Strategy Lab ("What happens if...") → Executive Report ("Here's what to do"). Never break
this story.

## 3. Current architecture

```
User -> React (Vite) + Tailwind UI -> REST API (FastAPI) -> BusinessDNA Engine
        (Data / Health / Diagnosis / Simulation / Report sub-engines)
        -> SQLite (dev) / Postgres (prod) + CSV file storage on disk
```

Key architectural decisions (full rationale in `docs/IMPLEMENTATION_PLAN.md`, sections 2 and
5a):

- **No auth.** Single-user, no-login demo. "Sign in" from the PRD's user journey is treated
  as a no-op landing screen.
- **Session-scoped, not user-scoped.** Every upload issues a `session_id` (opaque uuid4 hex),
  stored client-side in `localStorage` and sent as an `X-Session-Id` header
  (`frontend/src/utils/session.js`, `backend/api/deps.py`). All reads/writes for
  uploads/dashboard/diagnosis/simulation are scoped to this session so concurrent demo users
  never collide. This is the substitute for real auth.
- **CSV files live on disk, not in the DB.** `backend/storage/uploads/{session_id}/{file}`.
  The DB only stores metadata (`Upload` rows) and, going forward, computed results. Every
  health/diagnosis computation re-reads and re-parses the CSV on demand with pandas rather
  than caching parsed rows in the database. This trades a little CPU for a much simpler
  schema and guarantees results are never stale relative to the uploaded file.
- **Deterministic engine, LLM as narrator.** Every score, status, and number is plain Python
  (`backend/engine/*.py`). The LLM (`backend/services/llm.py`, Anthropic by default) is only
  ever used to *phrase* an executive-language sentence around numbers Python already
  computed, and every such call has a deterministic fallback template so the product behaves
  identically with zero API keys configured. This is both a PRD/SDD instruction ("prefer
  deterministic calculations... use the LLM primarily for explanation") and a Constitution
  engineering rule ("LLM explains, Python calculates").
- **Route slugs carry the brand.** `/genome`, `/pulse`, `/strategy-lab`, `/diagnosis`,
  `/report` — URLs are part of what a judge sees during a demo, so they use BusinessDNA's
  vocabulary, not generic feature names.

## 4. Current folder structure

```
businessdna/
├── docs/                          IMPLEMENTATION_PLAN.md, MEMORY.md (this file), RULES.md,
│                                   CONSTRAINTS.md, DESIGN_SYSTEM.md, PROJECT_HEALTH.md,
│                                   PHASE4_DIAGNOSIS_ENGINE_DESIGN.md
├── sample_data/                   sales.csv, customers.csv, support.csv, inventory.csv,
│                                   marketing.csv — synthetic SMB data, Jan–Jun 2026, with a
│                                   deliberate story (see section 9)
├── frontend/
│   ├── package.json, vite.config.js, index.html, .env.example, .gitignore
│   └── src/
│       ├── main.jsx, App.jsx, index.css
│       ├── components/
│       │   ├── layout/    Navbar.jsx, Sidebar.jsx, AppLayout.jsx
│       │   ├── genome/    DatasetCard.jsx, GenomeSequencing.jsx
│       │   └── pulse/     CategoryCard.jsx, TrendSparkline.jsx
│       ├── pages/         Home.jsx, Upload.jsx, Dashboard.jsx, Diagnosis.jsx,
│       │                  Simulation.jsx, ExecutiveReport.jsx
│       ├── hooks/         useHealthCheck.js, useUploads.js, useDashboard.js
│       ├── services/      api.js, uploads.js, dashboard.js
│       └── utils/         session.js, datasetTypes.js, pulseStatus.js
└── backend/
    ├── main.py, config.py, requirements.txt, .env.example, .gitignore
    ├── database/   db.py (SQLAlchemy engine/session/Base, get_db, init_db)
    ├── models/     upload.py, kpi.py, diagnosis.py, simulation.py
    ├── schemas/    common.py, upload.py, kpi.py, diagnosis.py, simulation.py
    ├── api/        deps.py, upload.py, dashboard.py, diagnosis.py, simulation.py, report.py
    ├── engine/     parser.py, health.py, narrative.py, diagnosis.py (stub), simulator.py
    │               (stub), report.py (stub)
    ├── services/   llm.py
    ├── utils/      ids.py
    └── prompts/    README.md (Prompt A–D placement notes)
```

`node_modules/` and `.venv/` are intentionally not present in the delivered project — see
`businessdna/README.md` for setup commands. (Why: the dev sandbox's mount of the project
drive doesn't support the atomic renames `npm`/`pip` need mid-install — see section 10,
Lessons Learned. Not a concern on the user's actual machine.)

## 5. Completed phases

- **Phase 1 — Project Setup.** Repo skeleton, frontend/backend scaffolds, SQLite dev DB,
  stub routers for all five SDD API groups, sample data generation, CORS/env config. Verified:
  both servers boot, frontend hits backend `/health`.
- **Phase 2 — Business Genome (Upload Module).** Real `POST /api/upload` (batch, partial
  success per file), `GET /api/uploads`, `GET /api/uploads/{id}/preview`. Dataset-type
  auto-detection via column signatures. Drag-and-drop frontend with inline preview. Verified
  end-to-end against `sample_data/*.csv`, including a rejected malformed file and confirmed
  cross-session 404 isolation.
- **Phase 3 — Business Pulse.** Real `GET /api/dashboard` and `GET /api/health`. Deterministic
  per-category health scoring (Revenue/Customer/Operations/Marketing/Inventory), 4-band
  status (Healthy/Stable/Risky/Critical), trend detection, overall Pulse composition
  (score/status/risk/growth potential/confidence). LLM-phrased executive summaries with
  deterministic fallback. Business Genome Sequencing ceremony (frontend, gated on the real
  dashboard fetch resolving). Verified against the sample data's seeded story (Revenue
  correctly came back Critical/Declining, Operations Risky/Declining).
- **Pre-Phase-4 stabilization pass** (this update). Constitution formally adopted; Diagnosis
  DB schema expanded to six canonical fields ahead of Phase 4; this document and RULES.md /
  CONSTRAINTS.md / DESIGN_SYSTEM.md / PROJECT_HEALTH.md created; Phase 4 designed but
  **not implemented** — see `docs/PHASE4_DIAGNOSIS_ENGINE_DESIGN.md`, pending approval.

## 6. Remaining phases

| Phase | Scope | Status |
|---|---|---|
| 4. Diagnosis | Symptoms → Evidence → Diagnosis → Severity → Treatment Plan, `GET /api/diagnosis` | **Designed, not implemented** — awaiting approval |
| 5. Strategy Lab | Scenario input, heuristic impact model, `POST /api/simulate` | Not started |
| 6. Executive Report | Report assembly, client-side PDF export, `GET /api/report` | Not started |
| 7. Deployment | Frontend → Vercel, backend → Render | Not started |
| 8. Polish | Loading/empty/error states audit, animation pass, accessibility | Partially satisfied incrementally (every phase so far ships its own loading/empty/error states); dedicated pass not yet done |

## 7. Decision log & architecture decisions

Full rationale lives in `docs/IMPLEMENTATION_PLAN.md` (sections 2 and 5a) — this is the
index. New entries go in `IMPLEMENTATION_PLAN.md` first, then get a one-line pointer here.

1. No auth; session-scoped instead (`IMPLEMENTATION_PLAN.md` gap #1, #2).
2. CSV on disk, re-parsed on demand, not stored as DB blobs (gap #3).
3. Health-score formulas are named heuristics, not black boxes (gap #4; implemented in
   `engine/health.py`).
4. Diagnosis modeled as a list of causal chains, not a literal graph (gap #5).
5. LLM provider-agnostic, Anthropic default, deterministic fallback always available (gap #6).
6. Client-side PDF export planned for Executive Report, no server-side PDF library (gap #7).
7. Anomaly detection stays simple/statistical; scikit-learn not a Phase 1–4 dependency (gap #8).
8. `dataset_type` enum: `sales | customers | support | inventory | marketing | general` (gap #9).
9. Business Genome Sequencing ceremony lives in Phase 3, gated on the real dashboard fetch,
   not a fake timer (Constitution adoption, decision #1).
10. Diagnosis schema expanded to `symptoms, evidence, diagnosis, severity, treatment_plan,
    confidence` before Phase 4 (Constitution adoption, decision #2) — verified present in
    SQLite via `PRAGMA table_info`.
11. Canonical terminology is Symptoms/Evidence/Diagnosis/Severity/Treatment Plan everywhere,
    no synonyms (Constitution adoption, decision #3).
12. Self-correction: `GET /api/health` (SDD's Health Score endpoint) was mis-registered as
    `/api/health-score` in the Phase 1 stub; fixed in Phase 3, documented rather than silently
    renamed.

## 8. Frozen terminology

Do not introduce synonyms for these. Full glossary and rationale in `docs/DESIGN_SYSTEM.md`.

| Concept | Term | Never say |
|---|---|---|
| Data ingestion | **Business Genome** | "Upload," "Data Import" (as a page/nav name) |
| Health overview | **Business Pulse** | "Dashboard," "Health Dashboard" |
| Root-cause analysis | **Diagnosis** — fields: Symptoms, Evidence, Diagnosis, Severity, Treatment Plan, Confidence | "Chief Complaint," "Prognosis," "Root Cause Report" |
| Scenario testing | **Strategy Lab** | "Simulation," "Decision Simulator" (as a page/nav name — `Simulation.jsx` filename and `simulator.py`/`/api/simulate` stay as internal implementation names) |
| Final output | **Executive Report** | (unchanged; already correct) |
| Status band | **Healthy / Stable / Risky / Critical** | Numeric-only presentation without the word |
| Trend | **Improving / Declining / Flat** | "Up/Down," "Positive/Negative" |

## 9. API decisions (current, real vs. stub)

| Method | Path | Status | Notes |
|---|---|---|---|
| GET | `/health` | ✅ real | Infra liveness probe, not a business endpoint |
| POST | `/api/upload` | ✅ real | Batch, partial success per file |
| GET | `/api/uploads` | ✅ real | Session-scoped list (additive beyond SDD) |
| GET | `/api/uploads/{id}/preview` | ✅ real | On-demand re-parse (additive beyond SDD) |
| GET | `/api/dashboard` | ✅ real | Full Business Pulse payload |
| GET | `/api/health` | ✅ real | SDD's dedicated Health Score endpoint (overall only) |
| GET | `/api/diagnosis` | 🚧 stub (501) | Phase 4 |
| POST | `/api/simulate` | 🚧 stub (501) | Phase 5 |
| GET | `/api/report` | 🚧 stub (501) | Phase 6 |

## 10. Database decisions

SQLite for dev, Postgres for prod (`DATABASE_URL` env var, same code path either way).
Every table carries a `session_id` string column for isolation. Current tables:

- `uploads` — id, session_id, filename, uploaded_at, dataset_type, status, storage_path, row_count.
- `kpis` — id, session_id, metric, value, category, timestamp. **Defined but not yet
  populated by any code path** — see section 11, known issue #1.
- `diagnoses` — id, session_id, **symptoms, evidence, diagnosis, severity, treatment_plan,
  confidence** (expanded schema, Phase 4 target).
- `simulations` — id, session_id, scenario, predicted_revenue, predicted_customer_health,
  predicted_risk, confidence, created_at. Not yet populated (Phase 5 target).

## 11. Known issues & technical debt

1. **`kpis` table is dead code.** Defined in the original SDD schema and in
   `models/kpi.py`, but Phase 3's dashboard computation reads CSVs fresh every request and
   never writes a `KPI` row. This was an implicit drift from the Phase 1 plan text ("only
   computed KPI/diagnosis/simulation results are persisted") — flagged explicitly in
   `docs/PROJECT_HEALTH.md` rather than left silent. Needs an explicit decision: either start
   persisting KPI snapshots (useful for Executive Report history/trends) or formally drop the
   table from the schema.
2. **No automated tests.** Every phase has been verified via manual curl/build smoke tests
   in the session, not committed unit/integration tests. Fine for hackathon velocity so far,
   increasingly risky as Diagnosis/Strategy Lab add real logic worth regression-protecting.
3. **`Confidence` in the Business Pulse overall card means "how many of the five data sources
   are present," not statistical/predictive confidence.** The Constitution's worked example
   ("Confidence 91%") doesn't define the metric precisely; this is a reasonable but
   unverified interpretation — see `docs/PROJECT_HEALTH.md` conflicts section.
4. **Duplicate uploads of the same `dataset_type` silently overwrite** in the dashboard's
   `storage_by_type` lookup (last-uploaded file for a type wins, no warning shown). Acceptable
   for a single-genome-per-session demo; would confuse a user who re-uploads by mistake
   expecting an error.
5. **LLM narrative path is untested against a real API key** in this environment — only the
   deterministic fallback has actually run. Should be smoke-tested with a real
   `ANTHROPIC_API_KEY` before depending on it live.
6. **Recharts pushes the frontend bundle over Vite's 500KB chunk warning** (~650KB minified).
   Not a functional problem; worth a `dynamic import()` pass during Phase 8 polish.
7. **Business Genome Sequencing ceremony's four steps don't literally name all five dataset
   categories** (support/inventory/marketing are folded into the generic "Finding
   Relationships"/"Learning Patterns" steps). Cosmetic, not a functional issue.

## 12. Lessons learned

- **The dev sandbox's mount of the project drive doesn't support atomic renames.**
  `npm install` / `pip install` fail with `ENOTEMPTY`/rename errors if run with a working
  directory on the mounted drive. Fix: run package-manager installs in a local scratch
  directory, then write only source files (never `node_modules`/`.venv`) to the project
  folder directly via the file-editing tools. Not a concern on the user's own machine.
- **Some files on the mounted drive cannot be deleted or renamed from this environment**
  (`rm`/`mv` fail with "Operation not permitted") even though creating and overwriting files
  works fine. Plan file layouts to avoid needing deletes; if a stray file needs removing,
  it's harmless to leave it rather than force the issue.
- **Background shell processes do not survive between tool calls** — each call runs in a
  fresh process namespace. Anything long-running (a dev server for a multi-step curl test)
  must be started and used within the same tool call.
- **The sandbox's bash view of the mounted drive can lag behind writes made via the
  file-editing tools** (observed: `grep`/`wc -l` showed a stale, truncated version of a file
  seconds after a successful edit). The file-editing tools (Read/Write/Edit) are authoritative
  for this drive — verify state through them, not through bash, immediately after a write.

## 13. Current implementation status

Phase 3 complete and verified. Pre-Phase-4 stabilization pass (this document and its
siblings) in progress. **No Phase 4 code has been written.**

## 14. Next phase

**Phase 4 — Diagnosis.** Design proposal in `docs/PHASE4_DIAGNOSIS_ENGINE_DESIGN.md`,
awaiting explicit approval per the user's instruction before any implementation begins.

## 15. Judge notes

Things worth making sure come through live in a demo, or worth having a crisp answer ready
for in Q&A:

- The Business Genome Sequencing ceremony is the designed "signature moment" — make sure the
  demo doesn't rush past it or skip it by accident.
- The Business Pulse overall card leads with a word (Healthy/Stable/Risky/Critical), not a
  number — if a judge asks "why not just show the score," the answer is Constitution
  Principle 2 ("humans think in stories") plus it's a deliberate differentiator from a
  generic BI dashboard.
- Every health score is explainable on request — "why is Revenue Critical?" has a one-line,
  named-formula answer (`engine/health.py`), not a black box. Good for a technical judge's
  follow-up question.
- Be ready to explain the `Confidence` metric precisely (see known issue #3) — it currently
  means data-source coverage, not forecast certainty. Don't overclaim it live.
- The product currently only fully delivers the first half of the Constitution's Story arc
  (Landing → Upload → Genome → Pulse). Diagnosis/Strategy Lab/Executive Report are the
  differentiating "why/what next/what to do" half and are not built yet — see section 6.

## 16. Future roadmap (post-hackathon, from PRD section 13 / SDD section 13)

Live ERP/CRM integrations, continuous monitoring, scheduled business health reports, team
collaboration, multi-agent orchestration, forecasting with trained ML models, role-based
access control, industry-specific BusinessDNA models. None of these are in scope before the
hackathon deadline — see `docs/CONSTRAINTS.md`.
