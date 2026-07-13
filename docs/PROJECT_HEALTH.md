# BusinessDNA — Project Health Report

Audit performed as part of the pre-Phase-4 stabilization pass. Update this file — don't just
append to it — before marking any future phase complete, per the user's standing instruction.

Snapshot date: 2026-07-13, after Phase 3 (Business Pulse).

---

## 1. Conflicts & open questions (documented, not silently resolved)

Per Step 2 of the stabilization pass: cross-referencing the PRD, SDD, Constitution, and the
newly written docs surfaced the following. None of these have been silently decided — each
either has a proposed resolution flagged as *unconfirmed*, or is left fully open for the
user.

### A. What does "Confidence" mean on the Business Pulse overall card?

The Constitution's worked example shows `Confidence 91%` without defining the metric. The
Phase 3 implementation (`engine/health.py:compose_pulse_report`) defined it as **data-source
coverage** — how many of the five expected datasets are present (40 + 12×count, capped at
100) — not statistical or predictive confidence. This is a reasonable reading but not the
only one (a judge could just as easily assume it means "confidence in this diagnosis" or "a
statistical confidence interval on the trend"). *Unconfirmed assumption, currently shipped.*
Recommend either keeping it and being precise about the label ("Data Confidence" or "Coverage
Confidence") or redefining it — see recommendation in section 4.

### B. Is "Severity" the same thing as the PRD's "Business Impact"?

The PRD's Root Cause Engine (Module 3) specifies five outputs: Problem → Evidence → Likely
Cause → **Business Impact** → Suggested Action. The Constitution's Diagnosis fields are
Symptoms → Evidence → Diagnosis → **Severity** → Treatment Plan — five fields, but the fourth
one is named differently and isn't obviously the same concept: "Business Impact" suggests a
magnitude (e.g., "$12K/month at risk"), while "Severity" more naturally suggests urgency
(Low/Medium/High/Critical). The Diagnosis DB schema now has only one field (`severity`,
`String(16)`) for this slot — meaning Phase 3's schema-expansion pass implicitly chose to
treat Severity as encompassing business impact, without that being explicitly asked for.
*This is the most substantive open conflict* — see the proposed resolution in
`docs/PHASE4_DIAGNOSIS_ENGINE_DESIGN.md` (Severity is proposed as a composite of urgency *and*
impact magnitude, surfaced together), which needs explicit approval, not just adoption by
default.

### C. Was "Growing" supposed to be a status band or a trend?

The Constitution lists "Healthy / Growing / Stable / Critical / Risky" together as example
status words, without defining bands. The implementation split these into two separate
axes — a 4-band ordinal **status** (Healthy/Stable/Risky/Critical) and a separate **trend**
(Improving/Declining/Flat), dropping "Growing" from status entirely. This reads more
correctly against real data (a category can be Stable *and* Growing simultaneously) but is an
interpretive choice, not a literal reading of the Constitution. *Unconfirmed assumption,
currently shipped* — flagging in case the user wants "Growing" reinstated as a literal status
word somewhere.

### D. `kpis` table: keep, use, or drop?

The SDD's DB schema (section 7) defines a `KPI` table. Phase 1 planned to persist "computed
KPI/diagnosis/simulation results." Phase 3 shipped without ever writing a `KPI` row — the
dashboard recomputes from CSVs on every request instead. Nobody explicitly decided to abandon
the table; it just didn't get used. Not a functional problem today, but it's dead schema, and
Executive Report (Phase 6) may want historical KPI snapshots to summarize trends over time,
which would require reviving it. *Needs an explicit decision before Phase 6 at the latest* —
see recommendation in section 4.

### E. Genome Sequencing ceremony names 4 steps, but there are 5 dataset categories

"Reading Sales / Reading Customers / Finding Relationships / Learning Patterns" doesn't
literally name Support, Inventory, or Marketing — they're folded into the two generic closing
steps. Cosmetic only; not a functional or data-integrity issue, but worth a conscious choice
rather than an oversight. Low priority.

## 2. Architecture score: 7.5 / 10

**Strong:** consistent session-scoping pattern used everywhere; deterministic-engine/
LLM-narrator split is real and enforced (verified: fallback path works with zero API keys);
every phase so far has been independently verified against real data, not just "it compiles."
Documentation-to-code ratio is unusually high for a hackathon project, which pays off in
exactly this kind of stabilization pass.

**Holding it back from higher:** zero automated tests (section 3); one dead table (`kpis`,
conflict D); the core differentiator (Diagnosis reasoning) doesn't exist yet, so the
architecture's most interesting claims — explainable root-cause reasoning, hallucination
control — are still unproven in code, only in design.

## 3. Hackathon readiness

**What's demo-ready right now:** the Constitution's specified "first minute" — Upload →
Business Genome → Business Pulse — is fully real, not mocked, and includes the signature
Genome Sequencing moment. This is the single most judged part of most hackathon demos and
it's solid.

**What isn't:** three of six pages (Diagnosis, Strategy Lab, Executive Report) are still
placeholder text. If a demo goes off-script and a judge clicks into Diagnosis expecting the
"why," they'll see a "coming soon" message, not a report. This is the biggest readiness gap
and exactly what Phase 4 addresses — see `docs/PHASE4_DIAGNOSIS_ENGINE_DESIGN.md`.

**Not yet deployed** — Phase 7 hasn't started, so there is no public URL yet. Fine at this
stage (SDD's own instruction is to finish functional phases before stretch features, and
deployment is scheduled after Diagnosis/Strategy Lab/Executive Report), but worth tracking
against the hackathon deadline explicitly rather than assuming there's always time later.

## 4. Code quality

Consistent patterns across the codebase: every backend module has a docstring stating which
SDD/PRD/Constitution section it implements and what phase owns it; every engine function is
named after what it computes; every API stub clearly states its phase and points at the plan
doc. Frontend mirrors this — hooks/services/pages follow the same shape every time.

**Gaps:**
- No unit tests anywhere. `engine/health.py`'s formulas in particular are exactly the kind of
  pure functions that are cheap to test and would catch a regression instantly — recommend
  this becomes the first thing added once Diagnosis logic exists too (test both engines
  together rather than twice).
- No CI. Verification so far has been manual (curl scripts, `npm run build`) run once per
  phase in-session, not a repeatable pipeline.

## 5. Brand consistency

High, after this stabilization pass. Terminology is now frozen and indexed
(`docs/MEMORY.md` section 8, `docs/DESIGN_SYSTEM.md`), route slugs carry the brand, status
color/word pairing is applied identically everywhere it appears. The one live inconsistency
worth naming: `Simulation.jsx`, `engine/simulator.py`, and `/api/simulate` keep the internal
name "Simulation" while every user-facing surface says "Strategy Lab" — this is intentional
(internal names vs. brand surface, logged in `docs/MEMORY.md` section 8) but worth restating
here so it doesn't get "fixed" into an unnecessary rename later.

## 6. Technical debt

See `docs/MEMORY.md` section 11 for the full itemized list (7 items: dead `kpis` table, no
tests, ambiguous Confidence metric, silent duplicate-upload overwrite, untested LLM path,
bundle size, ceremony step-naming mismatch). Nothing on that list is urgent; two items (dead
table, ambiguous Confidence) intersect directly with Phase 4 decisions and should be resolved
as part of approving the Diagnosis Engine design, not left for later.

## 7. Biggest risks

1. **The differentiator is still unbuilt.** Everything that makes BusinessDNA "a digital
   doctor" rather than "a CSV dashboard" lives in Diagnosis, Strategy Lab, and Executive
   Report — all three are Phase 4+. Until Phase 4 ships, the live product doesn't yet
   demonstrate the core pitch.
2. **Confidence and Severity semantics are unconfirmed** (conflicts A and B) — if Phase 4
   codifies Severity's definition before the user weighs in, that's exactly the "silent
   architectural drift" the stabilization pass exists to prevent.
3. **No regression safety net.** As Diagnosis adds real branching logic (multiple possible
   symptoms, evidence selection, treatment prioritization), manual curl-testing stops being
   sufficient to catch regressions across phases.
4. **Timeline risk on deployment.** Phase 7 hasn't started and three functional phases remain
   ahead of it.

## 8. Things to improve before Phase 4

- Resolve conflicts A–D above (or explicitly accept the current interpretation) — this is
  what Step 5 (STOP, wait for approval) is for.
- No code changes needed before Phase 4 starts — Phases 1–3 are stable and verified. The
  "improvement" needed right now is a decision, not a refactor.

## 9. Anything missing from the documentation

- No test plan / QA checklist yet beyond the SDD's own section 12 testing checklist (which is
  a list of areas to cover, not actual test cases). Worth drafting once Diagnosis exists to
  test against.
- No explicit accessibility checklist results — `docs/DESIGN_SYSTEM.md` states the philosophy
  and current baseline but there's no completed audit (correctly scheduled for Phase 8, not
  missing by oversight).
- No demo script tied to the *current* build (the PRD has a draft demo script from before any
  code existed — section 13 — worth revisiting once Phase 4–6 ship so it matches what's
  actually clickable).

## 10. Anything that may cause future problems

- The `kpis` table decision (conflict D) should be made before Phase 6 (Executive Report),
  which is the most likely consumer of historical KPI data.
- If a real `ANTHROPIC_API_KEY` gets configured before a live demo, the LLM narrative path
  should be smoke-tested first (known issue #5) — untested code paths are exactly what fail
  live on stage.
- The single-active-session model (no genome history, no session switcher) will become
  noticeable the moment someone wants to demo "before vs. after" a simulated decision in
  Strategy Lab — worth keeping in mind during Phase 5 design, not a Phase 4 blocker.
