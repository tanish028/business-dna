"""
BusinessDNA backend entrypoint.

Architecture (SDD section 1):
  React UI -> REST API (FastAPI, this app) -> BusinessDNA Engine
  (Data / Diagnosis / Simulation / Report engines) -> SQLite/Postgres + CSV storage
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from database.db import init_db
from api import upload, dashboard, diagnosis, simulation, report

settings = get_settings()

app = FastAPI(
    title="BusinessDNA API",
    version="0.1.0",
    description="AI-powered Business Intelligence & Decision Engine.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health", tags=["system"])
def health_check():
    return {"status": "ok", "service": "businessdna-backend"}


app.include_router(upload.router)
app.include_router(dashboard.router)
app.include_router(diagnosis.router)
app.include_router(simulation.router)
app.include_router(report.router)
