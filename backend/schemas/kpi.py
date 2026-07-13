from pydantic import BaseModel


class CategoryOut(BaseModel):
    key: str
    label: str
    present: bool
    score: float | None = None
    status: str | None = None       # Healthy / Stable / Risky / Critical
    trend: str | None = None        # Improving / Declining / Flat
    summary: str | None = None      # one-line executive sentence
    trend_series: list[dict] = []
    note: str | None = None


class PulseOverallOut(BaseModel):
    score: float
    status: str          # Healthy / Stable / Risky / Critical
    risk_level: str       # Low / Medium / High
    growth_potential: str  # Low / Medium / High
    confidence: float     # 0-100
    summary: str


class DashboardOut(BaseModel):
    status: str  # "empty" | "ready"
    overall: PulseOverallOut | None = None
    categories: list[CategoryOut] = []
    message: str | None = None


class HealthScoreOut(BaseModel):
    """SDD section 8's dedicated Health Score endpoint (GET /api/health) —
    the overall Pulse card alone, without the per-category breakdown."""
    status: str
    overall: PulseOverallOut | None = None
    message: str | None = None
