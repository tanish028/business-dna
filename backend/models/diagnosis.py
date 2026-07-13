"""
Diagnosis table — root-cause reasoning output, styled as a doctor's report
(Phase 4). Canonical fields per the BusinessDNA Constitution (adopted before
Phase 4 — see docs/IMPLEMENTATION_PLAN.md, section 5a decision #2), which
also matches the PRD's original Root Cause Engine chain (Module 3): Problem
-> Evidence -> Likely Cause -> Business Impact -> Suggested Action.
"""
from sqlalchemy import String, Integer, Float, Text
from sqlalchemy.orm import Mapped, mapped_column

from database.db import Base

SEVERITY_LEVELS = ("Low", "Medium", "High", "Critical")


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[str] = mapped_column(String(64), index=True)

    symptoms: Mapped[str] = mapped_column(Text)        # the observable problem
    evidence: Mapped[str] = mapped_column(Text)         # supporting data points
    diagnosis: Mapped[str] = mapped_column(Text)         # root cause
    severity: Mapped[str] = mapped_column(String(16), default="Medium")  # Low/Medium/High/Critical
    treatment_plan: Mapped[str] = mapped_column(Text)    # recommended action
    confidence: Mapped[float] = mapped_column(Float)     # 0-100
