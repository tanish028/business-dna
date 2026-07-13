"""
Upload table — one row per CSV file a user has submitted.

`session_id` groups every Upload/KPI/Diagnosis/Simulation row that belongs to
the same analysis run, so concurrent users (or repeat uploads) never see each
other's data. See docs/IMPLEMENTATION_PLAN.md, gap #2.
"""
from datetime import datetime, timezone

from sqlalchemy import String, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from database.db import Base

# Matches the PRD's example files / the dashboard's five health categories.
DATASET_TYPES = ("sales", "customers", "support", "inventory", "marketing", "general")
UPLOAD_STATUSES = ("pending", "processing", "ready", "error")


class Upload(Base):
    __tablename__ = "uploads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[str] = mapped_column(String(64), index=True)
    filename: Mapped[str] = mapped_column(String(255))
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    dataset_type: Mapped[str] = mapped_column(String(32), default="general")
    status: Mapped[str] = mapped_column(String(16), default="pending")
    storage_path: Mapped[str] = mapped_column(String(500))
    row_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
