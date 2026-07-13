"""
Provider-agnostic LLM interface for the AI Prompt Modules (SDD section 10).

The BusinessDNA engine computes every number deterministically (health
scores, simulation deltas — see engine/); the LLM is only ever used to
*phrase* explanations and reports. If no API key is configured, or the call
fails for any reason, callers get `fallback_text` back instead of an
exception, so the demo keeps working without a live API. See
docs/IMPLEMENTATION_PLAN.md, gap #6.
"""
from config import get_settings

settings = get_settings()


def is_configured() -> bool:
    return bool(settings.anthropic_api_key)


def generate_text(prompt: str, fallback_text: str, max_tokens: int = 512) -> str:
    if not is_configured():
        return fallback_text

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        response = client.messages.create(
            model="claude-sonnet-5",
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in response.content if hasattr(block, "text")) or fallback_text
    except Exception:
        # Network issues, bad key, rate limits, SDK not installed, etc. —
        # never let an LLM hiccup break the deterministic engine.
        return fallback_text
