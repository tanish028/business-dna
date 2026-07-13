"""
Business Pulse API (SDD "Dashboard API" + "Health Score" endpoints; PRD
Module 2). Loads the session's ready datasets, runs engine/health.py's
deterministic scoring, and engine/narrative.py's executive-language
summaries, and returns a status-first payload — never raw numbers alone,
per the Constitution's design principles.
"""
import pandas as pd
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps import get_session_id
from database.db import get_db
from engine.health import CATEGORY_LABELS, CATEGORY_ORDER, COMPUTE_FUNCS, CategoryHealth, compose_pulse_report
from engine.narrative import category_summary, overall_summary
from models.upload import Upload
from schemas.kpi import CategoryOut, DashboardOut, HealthScoreOut, PulseOverallOut

router = APIRouter(prefix="/api", tags=["dashboard"])

EMPTY_MESSAGE = (
    "Your Business Pulse will appear here once your Business Genome is ready — "
    "upload at least one dataset to get started."
)


def _compute(session_id: str | None, db: Session):
    """Returns (categories: list[CategoryHealth], report: PulseReport | None)."""
    if not session_id:
        return [], None

    ready_uploads = (
        db.query(Upload)
        .filter(Upload.session_id == session_id, Upload.status == "ready")
        .all()
    )
    storage_by_type: dict[str, str] = {}
    for u in ready_uploads:
        # If a type was uploaded twice, the most recent (last in insertion
        # order from the query) wins — good enough for the MVP's single
        # active Business Genome per session.
        storage_by_type[u.dataset_type] = u.storage_path

    categories: list[CategoryHealth] = []
    for key in CATEGORY_ORDER:
        path = storage_by_type.get(key)
        if not path:
            categories.append(CategoryHealth(key=key, label=CATEGORY_LABELS[key], present=False))
            continue
        try:
            df = pd.read_csv(path)
            categories.append(COMPUTE_FUNCS[key](df))
        except Exception as exc:  # a previously-valid file went missing/corrupt on disk
            categories.append(
                CategoryHealth(key=key, label=CATEGORY_LABELS[key], present=True, note=f"Could not re-read this dataset: {exc}")
            )

    report = compose_pulse_report(categories)
    return categories, report


@router.get("/dashboard", response_model=DashboardOut)
def get_dashboard(session_id: str | None = Depends(get_session_id), db: Session = Depends(get_db)):
    categories, report = _compute(session_id, db)

    categories_out = [
        CategoryOut(
            key=c.key, label=c.label, present=c.present, score=c.score, status=c.status,
            trend=c.trend, summary=category_summary(c), trend_series=c.trend_series, note=c.note,
        )
        for c in categories
    ] or [CategoryOut(key=k, label=CATEGORY_LABELS[k], present=False) for k in CATEGORY_ORDER]

    if report is None:
        return DashboardOut(status="empty", overall=None, categories=categories_out, message=EMPTY_MESSAGE)

    overall_out = PulseOverallOut(
        score=report.overall_score, status=report.overall_status, risk_level=report.risk_level,
        growth_potential=report.growth_potential, confidence=report.confidence,
        summary=overall_summary(report),
    )
    return DashboardOut(status="ready", overall=overall_out, categories=categories_out, message=None)


@router.get("/health", response_model=HealthScoreOut)
def get_health_score(session_id: str | None = Depends(get_session_id), db: Session = Depends(get_db)):
    """The overall Pulse card alone — SDD's dedicated Health Score endpoint."""
    _, report = _compute(session_id, db)
    if report is None:
        return HealthScoreOut(status="empty", overall=None, message=EMPTY_MESSAGE)
    overall_out = PulseOverallOut(
        score=report.overall_score, status=report.overall_status, risk_level=report.risk_level,
        growth_potential=report.growth_potential, confidence=report.confidence,
        summary=overall_summary(report),
    )
    return HealthScoreOut(status="ready", overall=overall_out, message=None)
