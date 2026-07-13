"""
Shared request dependencies for the API layer.

Every route that reads or writes analysis data takes the caller's
`X-Session-Id` header (set by the frontend after the first upload) so state
never leaks between concurrent users. See
docs/IMPLEMENTATION_PLAN.md, gap #2.
"""
from fastapi import Header


def get_session_id(x_session_id: str | None = Header(default=None)) -> str | None:
    return x_session_id
