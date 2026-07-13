from fastapi import APIRouter

from schemas.common import StubResponse
from schemas.simulation import SimulationRequest

router = APIRouter(prefix="/api", tags=["simulation"])


@router.post("/simulate", response_model=StubResponse, status_code=501)
def run_simulation(payload: SimulationRequest):
    """Strategy Lab: accept a what-if scenario, return predicted impact. See engine/simulator.py."""
    return StubResponse(
        detail="Strategy Lab not implemented yet — see Phase 5 (Simulation) in docs/IMPLEMENTATION_PLAN.md",
        phase="5",
    )
