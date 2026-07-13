# BusinessDNA

AI-powered Business Intelligence & Decision Engine — FlowZint AI Hackathon 2026.

See `docs/IMPLEMENTATION_PLAN.md` for the full milestone plan, the inconsistencies/risks
found while reading the PRD and SDD, and the decisions made to resolve them. This is
**Phase 1 (Project Setup)** only — routing, layout, and a running skeleton on both ends.
Real CSV parsing, health scoring, diagnosis, simulation, and reporting land in Phases 2–6.

## Structure

```
businessdna/
├── frontend/     React (Vite) + Tailwind + React Router + React Query
├── backend/      FastAPI + SQLAlchemy (SQLite dev / Postgres prod)
├── docs/         Implementation plan
└── sample_data/  Synthetic sales/customers/support/inventory/marketing CSVs
```

## Running locally

### Backend

```
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

API docs at http://localhost:8000/docs, liveness check at http://localhost:8000/health.

### Frontend

```
cd frontend
npm install
cp .env.example .env
npm run dev
```

App at http://localhost:5173. It calls the backend at `VITE_API_BASE_URL` (default
`http://localhost:8000`).

`node_modules/` and `.venv/` are intentionally not included — install them with the
commands above.

## Sample data

`sample_data/*.csv` is synthetic data for a fictional SMB over Jan–Jun 2026, with a
deliberate story built in for later phases to diagnose: marketing spend pulls back from
April, order growth stalls in May/June, support ticket volume and resolution time worsen
from April, and two SKUs (P003, P006) go into repeated stockouts in Q2.
