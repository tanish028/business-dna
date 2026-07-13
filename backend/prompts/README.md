# AI Prompt Modules

Per SDD section 10. Each prompt module is added alongside the engine stage
that uses it, not before, so prompts are written against real data shapes
instead of guessed ones.

- **Prompt A — Business Understanding**: interpret uploaded datasets, summarize business context. Lands in Phase 2/3.
- **Prompt B — Diagnosis**: explain problems with evidence and root causes; avoid unsupported claims, distinguish observation from inference. Lands in Phase 4.
- **Prompt C — Simulation**: estimate likely outcomes for a scenario; state assumptions explicitly. Lands in Phase 5.
- **Prompt D — Executive Report**: concise summary with prioritized actions. Lands in Phase 6.

All four are optional narration over deterministic numbers computed in
`engine/` — see `services/llm.py` for the fallback behavior when no LLM key
is configured.
