"""
Stage 2 — Health Analysis / Business Pulse (SDD section 6 / 10; PRD Module 2;
BusinessDNA Constitution). Every score here is plain deterministic Python —
the Constitution's engineering rule is "LLM explains, Python calculates"
(see engine/narrative.py for the explaining half).

Status-first, per Constitution Principle 2 ("never show numbers first"):
each category and the overall Pulse get a qualitative status
(Healthy/Stable/Risky/Critical) computed from the score, not the other way
around — the score is secondary, kept for the small print.

Formulas are intentionally simple and named so they're auditable in a demo
Q&A ("why is Marketing Risky?" should have a one-line answer). They're
heuristics for the MVP, same as Simulation (SDD Stage 4's own caveat) — see
docs/IMPLEMENTATION_PLAN.md, gap #4, for the original design note.
"""
from dataclasses import dataclass, field

import pandas as pd

CATEGORY_ORDER = ["sales", "customers", "support", "marketing", "inventory"]
CATEGORY_LABELS = {
    "sales": "Revenue",
    "customers": "Customer",
    "support": "Operations",
    "marketing": "Marketing",
    "inventory": "Inventory",
}


@dataclass
class CategoryHealth:
    key: str
    label: str
    present: bool
    score: float | None = None
    status: str | None = None
    trend: str | None = None  # Improving / Declining / Flat
    trend_series: list[dict] = field(default_factory=list)
    facts: dict = field(default_factory=dict)
    note: str | None = None  # e.g. "expected columns missing"


@dataclass
class PulseReport:
    overall_score: float
    overall_status: str
    risk_level: str
    growth_potential: str
    confidence: float
    categories: list[CategoryHealth]


def _clamp(value: float, lo: float = 0, hi: float = 100) -> float:
    return max(lo, min(hi, value))


def _col(df: pd.DataFrame, *candidates: str) -> str | None:
    """Case-insensitive column lookup so minor header variations don't break detection."""
    lower_map = {c.lower(): c for c in df.columns}
    for name in candidates:
        if name in lower_map:
            return lower_map[name]
    return None


def _to_bool_series(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().isin(["true", "1", "yes"])


def status_from_score(score: float) -> str:
    if score >= 85:
        return "Healthy"
    if score >= 65:
        return "Stable"
    if score >= 40:
        return "Risky"
    return "Critical"


def trend_from_delta(delta_pct: float | None, flat_threshold: float = 0.03) -> str | None:
    if delta_pct is None:
        return None
    if delta_pct > flat_threshold:
        return "Improving"
    if delta_pct < -flat_threshold:
        return "Declining"
    return "Flat"


def compute_revenue_health(df: pd.DataFrame) -> CategoryHealth:
    date_col = _col(df, "order_date", "date")
    amount_col = _col(df, "total_amount", "amount", "revenue")
    if not date_col or not amount_col:
        return CategoryHealth(key="sales", label=CATEGORY_LABELS["sales"], present=True, note="Expected order_date/total_amount columns not found.")

    d = df.copy()
    d[date_col] = pd.to_datetime(d[date_col], errors="coerce")
    d = d.dropna(subset=[date_col])
    monthly = d.groupby(d[date_col].dt.to_period("M"))[amount_col].sum().sort_index()
    series = [{"period": str(p), "value": round(float(v), 2)} for p, v in monthly.items()]

    growth = 0.0
    if len(monthly) >= 2 and monthly.iloc[-2]:
        growth = float((monthly.iloc[-1] - monthly.iloc[-2]) / monthly.iloc[-2])

    score = _clamp(60 + growth * 300)
    facts = {
        "growth_rate_pct": round(growth * 100, 1),
        "last_month_revenue": round(float(monthly.iloc[-1]), 2) if len(monthly) else 0,
        "months_of_data": len(monthly),
    }
    return CategoryHealth(
        key="sales", label=CATEGORY_LABELS["sales"], present=True,
        score=round(score, 1), status=status_from_score(score),
        trend=trend_from_delta(growth), trend_series=series, facts=facts,
    )


def compute_customer_health(df: pd.DataFrame) -> CategoryHealth:
    churn_col = _col(df, "churned")
    signup_col = _col(df, "signup_date")
    if not churn_col:
        return CategoryHealth(key="customers", label=CATEGORY_LABELS["customers"], present=True, note="Expected churned column not found.")

    d = df.copy()
    churn_rate = float(_to_bool_series(d[churn_col]).mean())
    score = _clamp(100 - churn_rate * 400)

    series, trend = [], None
    if signup_col:
        d[signup_col] = pd.to_datetime(d[signup_col], errors="coerce")
        monthly = d.dropna(subset=[signup_col]).groupby(d[signup_col].dt.to_period("M")).size().sort_index()
        series = [{"period": str(p), "value": int(v)} for p, v in monthly.items()]
        if len(monthly) >= 2 and monthly.iloc[-2]:
            growth = float((monthly.iloc[-1] - monthly.iloc[-2]) / monthly.iloc[-2])
            trend = trend_from_delta(growth)

    facts = {"churn_rate_pct": round(churn_rate * 100, 1), "total_customers": int(len(d))}
    return CategoryHealth(
        key="customers", label=CATEGORY_LABELS["customers"], present=True,
        score=round(score, 1), status=status_from_score(score),
        trend=trend, trend_series=series, facts=facts,
    )


def compute_operations_health(df: pd.DataFrame) -> CategoryHealth:
    created_col = _col(df, "created_at")
    resolved_col = _col(df, "resolved_at")
    csat_col = _col(df, "satisfaction_score")
    if not created_col:
        return CategoryHealth(key="support", label=CATEGORY_LABELS["support"], present=True, note="Expected created_at column not found.")

    d = df.copy()
    d[created_col] = pd.to_datetime(d[created_col], errors="coerce")

    avg_csat = float(d[csat_col].mean()) if csat_col and d[csat_col].notna().any() else None
    avg_resolution_hours = None
    if resolved_col:
        d[resolved_col] = pd.to_datetime(d[resolved_col], errors="coerce")
        hours = (d[resolved_col] - d[created_col]).dt.total_seconds() / 3600
        if hours.notna().any():
            avg_resolution_hours = float(hours.mean())

    csat_component = (avg_csat / 5 * 100) if avg_csat is not None else 70.0
    resolution_penalty = min(40.0, (avg_resolution_hours or 0) / 2)
    score = _clamp(csat_component - resolution_penalty)

    monthly = d.dropna(subset=[created_col]).groupby(d[created_col].dt.to_period("M")).size().sort_index()
    series = [{"period": str(p), "value": int(v)} for p, v in monthly.items()]
    trend = None
    if len(monthly) >= 2 and monthly.iloc[-2]:
        volume_growth = float((monthly.iloc[-1] - monthly.iloc[-2]) / monthly.iloc[-2])
        # Rising ticket volume is a bad sign, so invert: fewer/slower-growing
        # tickets reads as "Improving" operations, not the raw growth sign.
        trend = trend_from_delta(-volume_growth)

    facts = {
        "avg_satisfaction": round(avg_csat, 2) if avg_csat is not None else None,
        "avg_resolution_hours": round(avg_resolution_hours, 1) if avg_resolution_hours is not None else None,
        "ticket_count": int(len(d)),
    }
    return CategoryHealth(
        key="support", label=CATEGORY_LABELS["support"], present=True,
        score=round(score, 1), status=status_from_score(score),
        trend=trend, trend_series=series, facts=facts,
    )


def compute_marketing_health(df: pd.DataFrame) -> CategoryHealth:
    spend_col = _col(df, "spend")
    clicks_col = _col(df, "clicks")
    conv_col = _col(df, "conversions")
    date_col = _col(df, "date")
    if not spend_col or not conv_col:
        return CategoryHealth(key="marketing", label=CATEGORY_LABELS["marketing"], present=True, note="Expected spend/conversions columns not found.")

    d = df.copy()
    total_spend = float(d[spend_col].sum())
    total_conversions = float(d[conv_col].sum())
    total_clicks = float(d[clicks_col].sum()) if clicks_col else 0.0
    conv_rate = (total_conversions / total_clicks) if total_clicks else None
    cac = (total_spend / total_conversions) if total_conversions else None

    score = _clamp((conv_rate or 0) * 2000) if conv_rate is not None else 50.0

    series, trend = [], None
    if date_col:
        d[date_col] = pd.to_datetime(d[date_col], errors="coerce")
        monthly = d.dropna(subset=[date_col]).groupby(d[date_col].dt.to_period("M"))[spend_col].sum().sort_index()
        series = [{"period": str(p), "value": round(float(v), 2)} for p, v in monthly.items()]
        if len(monthly) >= 2 and monthly.iloc[-2]:
            growth = float((monthly.iloc[-1] - monthly.iloc[-2]) / monthly.iloc[-2])
            trend = trend_from_delta(growth)

    facts = {
        "conversion_rate_pct": round((conv_rate or 0) * 100, 2),
        "cost_per_conversion": round(cac, 2) if cac is not None else None,
        "total_spend": round(total_spend, 2),
    }
    return CategoryHealth(
        key="marketing", label=CATEGORY_LABELS["marketing"], present=True,
        score=round(score, 1), status=status_from_score(score),
        trend=trend, trend_series=series, facts=facts,
    )


def compute_inventory_health(df: pd.DataFrame) -> CategoryHealth:
    stockout_col = _col(df, "stockout_flag")
    month_col = _col(df, "month")
    if not stockout_col:
        return CategoryHealth(key="inventory", label=CATEGORY_LABELS["inventory"], present=True, note="Expected stockout_flag column not found.")

    d = df.copy()
    stockout_rate = float(_to_bool_series(d[stockout_col]).mean())
    score = _clamp(100 - stockout_rate * 300)

    series, trend = [], None
    if month_col:
        d[month_col] = pd.to_datetime(d[month_col], errors="coerce")
        monthly = (
            d.dropna(subset=[month_col])
            .groupby(d[month_col].dt.to_period("M"))[stockout_col]
            .apply(lambda s: float(_to_bool_series(s).mean()) * 100)
            .sort_index()
        )
        series = [{"period": str(p), "value": round(float(v), 1)} for p, v in monthly.items()]
        if len(monthly) >= 2:
            # Falling stockout rate is an improvement.
            delta = float(monthly.iloc[-2] - monthly.iloc[-1]) / 100
            trend = trend_from_delta(delta)

    facts = {"stockout_rate_pct": round(stockout_rate * 100, 1), "sku_months_tracked": int(len(d))}
    return CategoryHealth(
        key="inventory", label=CATEGORY_LABELS["inventory"], present=True,
        score=round(score, 1), status=status_from_score(score),
        trend=trend, trend_series=series, facts=facts,
    )


COMPUTE_FUNCS = {
    "sales": compute_revenue_health,
    "customers": compute_customer_health,
    "support": compute_operations_health,
    "marketing": compute_marketing_health,
    "inventory": compute_inventory_health,
}


def compose_pulse_report(categories: list[CategoryHealth]) -> PulseReport | None:
    """Overall Pulse per the Constitution's worked example: status, score,
    risk level, growth potential, confidence — computed only from categories
    that actually have data (graceful degradation on partial uploads)."""
    present = [c for c in categories if c.present and c.score is not None]
    if not present:
        return None

    overall_score = sum(c.score for c in present) / len(present)
    overall_status = status_from_score(overall_score)

    risky_count = sum(1 for c in present if c.status in ("Risky", "Critical"))
    risk_level = "Low" if risky_count == 0 else ("Medium" if risky_count == 1 else "High")

    improving = sum(1 for c in present if c.trend == "Improving")
    declining = sum(1 for c in present if c.trend == "Declining")
    if improving > declining and improving > 0:
        growth_potential = "High"
    elif improving == declining:
        growth_potential = "Medium"
    else:
        growth_potential = "Low"

    # More data sources present -> more confidence in the overall read.
    confidence = _clamp(40 + 12 * len(present))

    return PulseReport(
        overall_score=round(overall_score, 1),
        overall_status=overall_status,
        risk_level=risk_level,
        growth_potential=growth_potential,
        confidence=round(confidence, 1),
        categories=categories,
    )
