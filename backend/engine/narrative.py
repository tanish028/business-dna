"""
Turns engine/health.py's deterministic numbers into executive-language
sentences — the "LLM explains, Python calculates" half of the Constitution's
engineering rule. Every call has a deterministic fallback template, so the
product works identically with no ANTHROPIC_API_KEY configured (services/llm.py
handles that gracefully); the LLM only ever improves the *phrasing*, never
the substance — it's given the numbers and told not to invent new ones.
"""
from engine.health import CategoryHealth, PulseReport
from services.llm import generate_text

_CONSULTANT_STYLE = (
    "You are a senior operations consultant in the style of McKinsey or BCG, writing for a "
    "CEO. Tone: professional, confident, evidence-based, never overconfident. Explain the "
    "driver behind a number rather than just restating it (e.g. prefer 'Revenue growth has "
    "slowed, primarily due to declining repeat purchases' over 'Revenue decreased'). "
    "Do not invent any number not given below. Reply with ONLY the sentence, no preamble."
)


def overall_summary(report: PulseReport) -> str:
    fallback = (
        f"Overall business health is {report.overall_status.lower()} at "
        f"{report.overall_score:.0f}/100, with {report.risk_level.lower()} risk and "
        f"{report.growth_potential.lower()} growth potential."
    )
    present = [c for c in report.categories if c.present and c.score is not None]
    detail = "; ".join(
        f"{c.label} status={c.status} score={c.score} trend={c.trend} facts={c.facts}"
        for c in present
    )
    prompt = (
        f"{_CONSULTANT_STYLE}\n\nWrite one sentence summarizing overall business health.\n"
        f"Overall: status={report.overall_status}, score={report.overall_score}, "
        f"risk={report.risk_level}, growth_potential={report.growth_potential}.\n"
        f"Category detail: {detail}"
    )
    return generate_text(prompt, fallback_text=fallback, max_tokens=120)


def category_summary(category: CategoryHealth) -> str:
    if not category.present:
        return f"No {category.label.lower()} data uploaded yet."
    if category.score is None:
        return category.note or f"{category.label} data was uploaded but couldn't be scored yet."

    fallback = f"{category.label} is {category.status.lower()} at {category.score:.0f}/100."
    prompt = (
        f"{_CONSULTANT_STYLE}\n\nWrite one sentence on {category.label} health.\n"
        f"status={category.status}, score={category.score}, trend={category.trend}, "
        f"facts={category.facts}"
    )
    return generate_text(prompt, fallback_text=fallback, max_tokens=80)
