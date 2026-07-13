from pydantic import BaseModel


class StubResponse(BaseModel):
    """Shape returned by endpoints whose real logic lands in a later phase."""
    detail: str
    phase: str


class SessionInfo(BaseModel):
    session_id: str
