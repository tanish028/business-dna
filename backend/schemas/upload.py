from datetime import datetime
from pydantic import BaseModel


class UploadOut(BaseModel):
    """A single Upload row as persisted (no preview — see UploadResult)."""
    id: int
    filename: str
    uploaded_at: datetime
    dataset_type: str
    status: str
    row_count: int | None = None

    model_config = {"from_attributes": True}


class UploadResult(UploadOut):
    """Returned immediately after a file is processed by POST /api/upload."""
    columns: list[str] = []
    preview: list[dict] = []
    error: str | None = None


class UploadBatchOut(BaseModel):
    session_id: str
    uploads: list[UploadResult]


class UploadListOut(BaseModel):
    session_id: str | None = None
    uploads: list[UploadOut]


class UploadPreviewOut(BaseModel):
    id: int
    filename: str
    dataset_type: str
    columns: list[str]
    preview: list[dict]
    missing_values: dict[str, int]
