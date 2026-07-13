from pydantic import BaseModel


class SimulationRequest(BaseModel):
    scenario: str
    parameters: dict[str, float] = {}


class SimulationOut(BaseModel):
    scenario: str
    predicted_revenue: float | None = None
    predicted_customer_health: float | None = None
    predicted_risk: str | None = None
    confidence: float | None = None
    assumptions: list[str] = []
