from pydantic import BaseModel


class DiagnosisOut(BaseModel):
    symptoms: str
    evidence: str
    diagnosis: str
    severity: str
    treatment_plan: str
    confidence: float

    model_config = {"from_attributes": True}
