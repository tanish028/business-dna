"""
Business Genome upload API (SDD "Upload API"; PRD Module 1).

Receives one or more CSVs, validates them, saves the originals to disk
(architecture diagram's "CSV File Storage"), detects each file's dataset
type, and returns a preview — all synchronously, since hackathon-scale CSVs
parse in well under a second. Every Upload row is scoped to a session_id so
concurrent users never see each other's data (docs/IMPLEMENTATION_PLAN.md,
gap #2).
"""
import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from api.deps import get_session_id
from config import get_settings
from database.db import get_db
from engine.parser import CSVValidationError, parse_csv, validate_extension, validate_size
from models.upload import Upload
from schemas.upload import UploadBatchOut, UploadListOut, UploadOut, UploadPreviewOut, UploadResult
from utils.ids import new_session_id

router = APIRouter(prefix="/api", tags=["upload"])
settings = get_settings()


@router.post("/upload", response_model=UploadBatchOut)
async def upload_datasets(
    files: list[UploadFile] = File(...),
    session_id: str | None = Depends(get_session_id),
    db: Session = Depends(get_db),
):
    """Accepts multiple CSVs in one request. Each file succeeds or fails
    independently — one bad file doesn't block the rest of the batch."""
    if not session_id:
        session_id = new_session_id()

    session_dir = os.path.join(settings.upload_dir, session_id)
    os.makedirs(session_dir, exist_ok=True)

    results: list[UploadResult] = []

    for upload_file in files:
        filename = upload_file.filename or "upload.csv"
        raw = await upload_file.read()

        try:
            validate_extension(filename)
            validate_size(len(raw))
        except CSVValidationError as exc:
            results.append(
                UploadResult(
                    id=-1,
                    filename=filename,
                    uploaded_at=_now(),
                    dataset_type="general",
                    status="error",
                    row_count=None,
                    columns=[],
                    preview=[],
                    error=str(exc),
                )
            )
            continue

        stored_name = f"{uuid.uuid4().hex[:8]}_{filename}"
        storage_path = os.path.join(session_dir, stored_name)
        with open(storage_path, "wb") as fh:
            fh.write(raw)

        record = Upload(
            session_id=session_id,
            filename=filename,
            dataset_type="general",
            status="processing",
            storage_path=storage_path,
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        try:
            parsed = parse_csv(storage_path)
        except CSVValidationError as exc:
            record.status = "error"
            db.commit()
            results.append(
                UploadResult(
                    id=record.id,
                    filename=filename,
                    uploaded_at=record.uploaded_at,
                    dataset_type="general",
                    status="error",
                    row_count=None,
                    columns=[],
                    preview=[],
                    error=str(exc),
                )
            )
            continue

        record.dataset_type = parsed.dataset_type
        record.status = "ready"
        record.row_count = parsed.row_count
        db.commit()
        db.refresh(record)

        results.append(
            UploadResult(
                id=record.id,
                filename=record.filename,
                uploaded_at=record.uploaded_at,
                dataset_type=record.dataset_type,
                status=record.status,
                row_count=record.row_count,
                columns=parsed.columns,
                preview=parsed.preview,
                error=None,
            )
        )

    return UploadBatchOut(session_id=session_id, uploads=results)


@router.get("/uploads", response_model=UploadListOut)
def list_uploads(
    session_id: str | None = Depends(get_session_id),
    db: Session = Depends(get_db),
):
    """Lists the current session's Business Genome so the Upload screen can
    restore state after a page reload. No session yet -> empty list."""
    if not session_id:
        return UploadListOut(session_id=None, uploads=[])

    records = (
        db.query(Upload)
        .filter(Upload.session_id == session_id)
        .order_by(Upload.uploaded_at.desc())
        .all()
    )
    return UploadListOut(
        session_id=session_id,
        uploads=[UploadOut.model_validate(r) for r in records],
    )


@router.get("/uploads/{upload_id}/preview", response_model=UploadPreviewOut)
def get_upload_preview(
    upload_id: int,
    session_id: str | None = Depends(get_session_id),
    db: Session = Depends(get_db),
):
    """Re-parses the stored CSV on demand rather than persisting preview
    blobs in the database (docs/IMPLEMENTATION_PLAN.md, gap #3)."""
    record = db.query(Upload).filter(Upload.id == upload_id).first()
    if record is None or record.session_id != session_id:
        raise HTTPException(status_code=404, detail="Upload not found for this session.")

    try:
        parsed = parse_csv(record.storage_path)
    except CSVValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return UploadPreviewOut(
        id=record.id,
        filename=record.filename,
        dataset_type=record.dataset_type,
        columns=parsed.columns,
        preview=parsed.preview,
        missing_values=parsed.missing_values,
    )


def _now():
    from datetime import datetime, timezone

    return datetime.now(timezone.utc)
