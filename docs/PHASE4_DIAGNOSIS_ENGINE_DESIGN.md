# Phase 4 — Diagnosis Engine Design Proposal

**Status: proposal only. No Phase 4 code has been written.** This is Step 4 of the
pre-Phase-4 stabilization pass — presented for review alongside `docs/MEMORY.md`,
`docs/RULES.md`, `docs/CONSTRAINTS.md`, `docs/DESIGN_SYSTEM.md`, and
`docs/PROJECT_HEALTH.md`. Waiting for explicit approval before implementation begins, per
the user's Step 5 instruction.

This proposal explicitly resolves conflict B from `docs/PROJECT_HEALTH.md` (Severity vs. the
PRD's Business Impact) as a *recommendation*, not a fait accompli — see section 5. Approving
this document is what settles it.

---

## 1. How should BusinessDNA reason?

The same two-layer split that already works for Business Pulse (`docs/DESIGN_SYSTEM.md`,
"AI personality"; `docs/RULES.md` rule 10): **Python detects and structures, the LLM narrates.**
Concretely, a three-stage pipeline:

1. **Signal detection** (pure Python) — scan the session's already-computed
   `CategoryHealth` objects (the same objects `engine/health.py` produces for Business Pulse
   — no new data access, this reuses Phase 3's output directly) for categories crossing a
   concern threshold (status Risky/Critical, or trend Declining).
2. **Correlation** (pure Python, rule table) — check detected signals against a small,
   named set of cross-category patterns (e.g., "Revenue declining + Marketing spend flat or
   declining in the same window" → one rule). This is BusinessDNA's version of "finding
   relationships," which the Genome Sequencing ceremony already promises the user is
   happening.
3. **Narration** (LLM with deterministic fallback) — turn each matched signal/pattern into
   Symptoms/Diagnosis/Treatment Plan sentences in the established executive/consultant voice.
   The LLM never decides *which* symptoms exist or *what* the root cause is — that's fully
   decided in steps 1–2 before the LLM is ever called. Same contract as
   `engine/narrative.py`: given facts, produce a sentence; never invent a fact.

This means Diagnosis is not a new reasoning paradigm bolted onto the project — it's the
Business Pulse pattern extended one layer deeper (from "score this category" to "explain why
these scores look this way together").

## 2. How should Symptoms be generated?

A Symptom is generated whenever a category's status is Risky/Critical, or its trend is
Declining — using the exact same `CategoryHealth` records Business Pulse already computes, so
Diagnosis is guaranteed to agree with Business Pulse (no risk of the two pages telling
different stories, which would break trust immediately). Each Symptom carries:

- The category it comes from (Revenue, Operations, etc.)
- A deterministic template sentence built from that category's `facts` (e.g., "Revenue fell
  18% month-over-month, down to $42,300") — this is the fallback text and also what's shown
  to the LLM as ground truth to phrase from.

If two or more Symptoms are linked by a correlation rule (section 1, stage 2), they're
grouped under one Diagnosis card instead of shown as unrelated findings — this is what makes
the output read like a *diagnosis* rather than a list of red flags.

## 3. How should Evidence be selected?

Evidence is not new data — it's the `facts` dict `engine/health.py` already computes for the
category/categories involved (e.g., `growth_rate_pct`, `last_month_revenue`,
`avg_resolution_hours`, `stockout_rate_pct`). Selecting evidence is a lookup, not a
computation: whatever facts belong to the categories that produced the matched Symptoms *are*
the Evidence. This is a deliberate constraint, not a simplification shortcut — it's what
makes "never invent a number" enforceable: the LLM is only ever shown numbers that already
exist in a `CategoryHealth.facts` dict, the same dict already displayed on Business Pulse.

This also directly satisfies the SDD's Prompt B instruction ("avoid unsupported claims and
clearly distinguish observations from inferences") for free: Evidence *is* the observation,
Diagnosis *is* the inference, and the schema keeps them in separate fields so the UI can never
blur them together.

## 4. How should Diagnosis (root cause) be inferred?

A small, named, deterministic rule table — not a model, not free-form LLM reasoning. Each
rule is a pattern over which categories are flagged and in what direction, paired with a
candidate root-cause template and a candidate Treatment Plan. Sketch (illustrative, not
final — the exact rule set is an implementation detail for the approved build, not something
that needs sign-off line by line):

| Pattern | Candidate diagnosis | Candidate treatment plan |
|---|---|---|
| Revenue declining + Marketing spend flat/declining | Reduced marketing investment is under-fueling demand | "Increase marketing budget" (mirrors the PRD's own Decision Simulator example) |
| Revenue declining + Customer churn rising | A retention problem is suppressing repeat revenue | "Improve customer retention program" |
| Revenue declining + Operations declining (rising tickets / slower resolution) | Service quality issues may be driving attrition and depressing repeat purchases | "Hire support staff" / "Improve delivery time" |
| Inventory stockouts on active SKUs + flat/declining revenue in that category | Stockouts are capping sellable revenue on key products | "Improve inventory replenishment" |
| A single category flagged with no corroborating pattern | Generic single-category finding, lower confidence (section 7) | Category-specific default action |

Rules are checked in a fixed order; the first (or highest-confidence — see section 7) match
wins per Symptom cluster. If nothing matches, the category still gets a Diagnosis card, just
a lower-confidence, single-category one rather than a cross-category story — this avoids ever
hiding a real problem just because it doesn't fit a named pattern, which matters more than
having a tidy narrative every time.

**This rule table is deliberately small and explicit** (`docs/RULES.md` rule 6, "simplicity
beats cleverness"; `docs/CONSTRAINTS.md`, "no unnecessary abstractions") — no generic rule
engine, no configuration DSL, just a Python list of pattern → template mappings that's easy to
read top to bottom and easy to extend by adding one more row.

## 5. How should Severity be calculated? (resolves conflict B)

**Proposal:** Severity is a single Low/Medium/High/Critical field (as the schema already
has), computed as a composite of two inputs that are both already available and don't require
a new data source:

- **Urgency**, from the worst category status involved in the diagnosis (Critical status →
  starts at Critical severity; Risky → starts at High; and so on) — reuses the exact 4-band
  scale already established for Business Pulse, so Severity's color-coding can reuse
  `docs/DESIGN_SYSTEM.md`'s existing status-color table with zero new design work.
- **Impact magnitude**, from the category's `facts` (e.g., dollar amount of revenue at risk,
  percentage of customers affected, number of SKUs stocked out) — allowed to adjust the
  urgency-derived severity by at most one band in either direction (e.g., a Risky-status
  finding with an unusually large dollar impact can be promoted to Critical severity; a
  Critical-status finding on a tiny, low-impact metric could be held at High instead).

This keeps Severity as the one field the Constitution asks for, while not losing the PRD's
"Business Impact" concept — the impact numbers that would have populated a separate field
are instead surfaced as part of Evidence (section 3), and Severity's computation is required
to cite which impact figure justified any band adjustment, so "why is this Critical and not
just High?" always has a one-line, evidence-backed answer.

**This needs explicit approval** — the alternative is adding a sixth content field
("Business Impact") back in alongside Severity, which is a real option if the user would
rather keep them fully separate. Flagged, not assumed.

## 6. How should Treatment Plans be prioritized?

Each rule-table entry (section 4) carries a candidate Treatment Plan. When a session has
multiple Diagnosis cards, they're ordered Severity first (Critical → Low), then Confidence
(section 7) within the same severity band — so the demo and the real user both see the most
urgent, most defensible finding first. Cap the report at a small number of surfaced
diagnoses (proposed: top 3–5) rather than exhaustively listing every minor deviation —
consistent with the Constitution's "reduce uncertainty, don't add to it" and "every screen
teaches something" without overwhelming.

Forward-looking hook (not required for Phase 4, just worth designing toward): each Treatment
Plan is phrased using the same vocabulary as Strategy Lab's scenario options ("Increase
marketing budget," "Improve delivery time," "Hire support staff," "Reduce prices"), so Phase
5 can eventually let a user jump straight from a Diagnosis's Treatment Plan into a pre-filled
Strategy Lab scenario. Worth keeping the wording aligned now so that thread isn't foreclosed.

## 7. How should Confidence be computed?

**This must be visibly different from Business Pulse's Confidence** (which measures data
*coverage* — see `docs/PROJECT_HEALTH.md` conflict A) to avoid the exact same word meaning
two different things on two adjacent pages, which would undermine the "reduce uncertainty"
principle rather than serve it. Diagnosis Confidence measures **how well-supported this
specific finding is**, from three deterministic inputs:

- **History depth** — more months of data behind the flagged category(ies) → higher
  confidence (a decline seen over 4 months is more trustworthy than one seen over 2).
- **Signal strength** — how far past the concern threshold the trigger is (a 40%
  month-over-month revenue drop is more confidence-inspiring evidence of a real problem than
  a 4% dip that barely crossed the line).
- **Corroboration** — a cross-category rule match (section 4) is inherently more confident
  than a single-category finding with no supporting pattern, because independent signals
  agreeing is stronger evidence than one signal alone.

Simple weighted formula in the same spirit as `engine/health.py`'s scoring (named, auditable,
capped below 100 because — per the Constitution — BusinessDNA should "never pretend
certainty"): base score plus bonuses for each factor above, capped at 95. Displayed with the
same one-line "this is a heuristic estimate" caveat already used for Simulation (SDD Stage 4)
and required by the Constitution for Strategy Lab — extending that same honesty to Diagnosis
is a small, worthwhile consistency win.

**Recommendation:** rename Business Pulse's `confidence` field's *label* (not necessarily its
underlying computation) to make the distinction unmistakable in the UI — e.g., "Data
Confidence" on Business Pulse vs. "Diagnostic Confidence" on Diagnosis. Flagged for approval
alongside this proposal since it touches an already-shipped Phase 3 label.

## 8. How can recommendations remain explainable?

By construction, every field traces to something inspectable:

- Symptoms → a specific `CategoryHealth` record already visible on Business Pulse.
- Evidence → the exact `facts` dict behind that record, no transformation.
- Diagnosis → a named rule-table row, not a black-box inference — "why this diagnosis" always
  reduces to "which rule matched and why."
- Severity → urgency (category status) + at most one adjustment, cited against a specific
  impact figure from Evidence.
- Treatment Plan → attached to the same matched rule as the Diagnosis.
- Confidence → the three named inputs in section 7, each independently checkable.

Nothing in this pipeline is a step a technical judge couldn't be walked through live, which
is itself a demo/resume-quality asset (`docs/RULES.md` rules 13–14).

## 9. How can hallucinations be minimized?

- The LLM is only ever shown pre-computed facts and the matched rule's structured output —
  never raw uploaded rows, never asked to "figure out" what's wrong on its own.
- Every prompt explicitly forbids introducing a number not present in what it was given (same
  instruction already proven out in `engine/narrative.py`).
- **New safety net proposed for Phase 4:** a lightweight post-generation check — extract
  numbers from the LLM's output text and confirm each one appears in the source facts handed
  to the prompt; if the LLM introduces an unrecognized number, discard that output and use the
  deterministic fallback template instead. Cheap to implement (a regex plus a set
  membership check), and it converts "LLM might hallucinate a number" from a hoped-for
  prompt-following behavior into an enforced guarantee.
- Every call retains the existing deterministic fallback template, so a hallucination-check
  failure (or a missing API key, or a network error) never breaks the page — same contract as
  Business Pulse today.

## 10. How can deterministic logic and LLM reasoning work together?

Exactly as they already do for Business Pulse, extended one layer: Python fully decides *what*
is true (which symptoms, which correlations, which severity, which confidence number) before
the LLM is ever invoked; the LLM's only job is turning already-decided structured facts into
well-phrased sentences in the established consultant voice
(`docs/DESIGN_SYSTEM.md`, "AI personality"). This is not a new integration pattern to design —
it's `engine/narrative.py`'s existing contract, reused for a second, richer set of inputs.

## 11. How should this feel during the demo?

A Diagnosis card per finding, ordered most-severe-first (section 6), styled with the same
status-color language as Business Pulse (`docs/DESIGN_SYSTEM.md` — Critical red, High/Risky
orange, etc. — Severity reuses this palette rather than inventing a new one, per the
consistency rule). Reading order within a card: a Severity badge first (status-first,
Constitution Principle 2, same as Business Pulse), then Symptoms (what we observed), then
Evidence (the receipts, small inline stats — same "explain before visualizing" pattern),
then Diagnosis (one confident sentence naming the root cause), then Treatment Plan (phrased
as something actionable, ideally in Strategy Lab's own vocabulary), then Confidence with its
one-line assumption caveat.

Because the sample data's seeded story (declining Revenue, worsening Operations) is designed
to trigger exactly the "Revenue declining + Operations declining" correlation rule, the demo
should naturally open on a *cross-category* diagnosis — the single most impressive thing this
engine can show, because it's the one a plain BI dashboard couldn't produce. That's worth
protecting during implementation: don't let the single-category fallback path be what a judge
sees first by accident.

---

## Summary of what needs a decision before implementation

1. **Approve or amend** the Severity-as-composite proposal (section 5) — or request a
   separate Business Impact field instead.
2. **Approve or amend** relabeling Business Pulse's Confidence to disambiguate it from
   Diagnosis's Confidence (section 7).
3. **Approve** the rule-table approach to root-cause inference (section 4) as "simple enough"
   for this phase, versus wanting something more sophisticated.
4. Anything else that reads wrong before this becomes Phase 4 code.
