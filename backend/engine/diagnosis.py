"""
Stage 3 — Diagnosis, read like a doctor's report (SDD section 6 / 10;
BusinessDNA Constitution). Phase 4 responsibility: detect KPI degradation,
correlations, and risk signals from the Business Pulse categories, and turn
each into a Symptoms -> Evidence -> Diagnosis -> Severity -> Treatment Plan
chain (canonical fields — see docs/IMPLEMENTATION_PLAN.md, section 5a).
Implemented as a list of these chains, not a literal graph structure — see
gap #5.
"""


def diagnose(session_id: str):
    raise NotImplementedError("Implemented in Phase 4 — BusinessDNA Engine")
