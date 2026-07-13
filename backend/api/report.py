from fastapi import APIRouter

from schemas.common import StubResponse

router = APIRouter(prefix="/api", tags=["report"])


@router.get("/report", response_model=StubResponse, status_code=501)
def get_report():
    """Executive summary, recommendations, report-ready content. See engine/report.py."""
    return StubResponse(
        detail="Report not implemented yet — see Phase 6 (Executive Report) in docs/IMPLEMENTATION_PLAN.md",
        phase="6",
    )
