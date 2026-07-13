from fastapi import APIRouter

from schemas.common import StubResponse

router = APIRouter(prefix="/api", tags=["diagnosis"])


@router.get("/diagnosis", response_model=StubResponse, status_code=501)
def get_diagnosis():
    """Symptoms, Evidence, Diagnosis, Severity, Treatment Plan, Confidence — read
    like a doctor's report. See engine/diagnosis.py."""
    return StubResponse(
        detail="Diagnosis report not implemented yet — see Phase 4 (BusinessDNA Engine) in docs/IMPLEMENTATION_PLAN.md",
        phase="4",
    )
