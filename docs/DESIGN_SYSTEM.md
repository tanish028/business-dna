# BusinessDNA — Design System

The BusinessDNA design language, consolidated from the Constitution and how it's actually
been implemented through Phase 3. This is the reference for Phase 4+ so Diagnosis (and later
Strategy Lab, Executive Report) look and read like they belong to the same product as
Business Genome and Business Pulse.

## Brand philosophy

BusinessDNA is **"a digital doctor for businesses."** Not a dashboard, not a chatbot, not
another analytics tool. It understands a company, diagnoses problems, explains why they
happen, predicts what happens next, and recommends treatments. Every screen should reduce
uncertainty, never add to it — the emotional arc a user should move through is Curiosity →
Confidence → Trust → Insight → Empowerment.

## Visual identity

**Apple, not Excel.** Modern, minimal, professional. Lots of whitespace. Rounded cards. Soft
shadows. Glass effects used sparingly, not as a default. The interface should feel alive —
not flashy, alive: animation communicates progress, never decoration.

Implemented palette (`frontend/src/index.css` theme tokens):

| Token | Hex | Use |
|---|---|---|
| `--color-navy` | `#0f1729` | Primary text, headings |
| `--color-indigo-brand` | `#4f46e5` | Primary brand accent, links, CTAs, "Stable" status |
| `--color-emerald-brand` | `#10b981` | Success, "Healthy" status, positive trend |
| `--color-warning` | `#f97316` | "Risky" status |
| `--color-critical` | `#ef4444` | "Critical" status, errors |

Base surface: `slate-50` background, white cards, `slate-200` borders — this is the "soft
shadow, rounded card, generous whitespace" language applied consistently across
`AppLayout`/`Navbar`/`Sidebar` and every page built so far.

## BusinessDNA terminology (frozen glossary)

See `docs/MEMORY.md` section 8 for the authoritative do-not-say table. Summary:

- **Business Genome** — the upload/ingestion experience (`/genome`).
- **Business Pulse** — the health overview (`/pulse`).
- **Diagnosis** — the root-cause report (`/diagnosis`), fields Symptoms → Evidence →
  Diagnosis → Severity → Treatment Plan, each with a Confidence.
- **Strategy Lab** — the scenario simulator (`/strategy-lab`).
- **Executive Report** — the final downloadable summary (`/report`).

## Page naming & one-question rule

Every page answers exactly one question (Constitution Principle 1). As currently scoped:

| Page | Question it answers |
|---|---|
| Home | "What is BusinessDNA?" |
| Business Genome | "Tell me about your company" |
| Business Pulse | "How healthy is this company?" |
| Diagnosis | "Why is it unhealthy?" |
| Strategy Lab | "What happens if I do X?" |
| Executive Report | "What should I do?" |

If a page starts accumulating a second question, split it rather than growing it — see
`docs/RULES.md` rule 8.

## Status naming (never show numbers first)

Numbers are secondary; the qualitative read comes first (Constitution Principle 2). Two
separate vocabularies, used consistently:

- **Health status** (4-band, `engine/health.py:status_from_score`): **Healthy** (≥85),
  **Stable** (65–84), **Risky** (40–64), **Critical** (<40). Applies to the overall Pulse and
  every category.
- **Trend** (`engine/health.py:trend_from_delta`): **Improving**, **Declining**, **Flat**
  (±3% threshold). Reported alongside, not instead of, status.
- **Risk level** (overall Pulse only): **Low / Medium / High**, derived from how many present
  categories are Risky or Critical.
- **Growth potential** (overall Pulse only): **Low / Medium / High**, derived from the
  balance of Improving vs. Declining categories.

Note: the Constitution's own worked example lists "Healthy / Growing / Stable / Critical /
Risky" as illustrative status words without defining exact bands. The implementation chose a
clean 4-band ordinal scale (Healthy/Stable/Risky/Critical) for status and moved "Growing" out
to the separate Trend axis — this interpretation is logged as a decision, not silently
assumed; see `docs/PROJECT_HEALTH.md` conflicts section if it needs revisiting.

## Color semantics

Status color is the single source of truth for "is this good or bad" at a glance — used
identically on the overall Pulse card and every category card (`frontend/src/utils/
pulseStatus.js`):

| Status | Text/accent | Background |
|---|---|---|
| Healthy | emerald | `emerald-50` |
| Stable | indigo | `indigo-50` |
| Risky | orange (`warning`) | `orange-50` |
| Critical | red (`critical`) | `red-50` |

Never use these colors for anything other than status semantics (e.g., don't use emerald as
a decorative accent elsewhere — it should always mean "healthy" to stay legible at a glance).

## Animation philosophy

Animation communicates progress, never decoration. The reference implementation is the
**Business Genome Sequencing ceremony** (`components/genome/GenomeSequencing.jsx`): a staged
reveal (Reading Sales → Reading Customers → Finding Relationships → Learning Patterns →
Business Genome Complete) that is *gated on the real `/api/dashboard` request resolving* — it
never marks the final step complete before the real computation actually finishes, and holds
on the last step rather than faking completion if the real work is slow. This is the pattern
to reuse for any future "the system is thinking" moment (e.g. Phase 4's diagnosis
generation): stage it around real async work, never a fixed fake timer alone, and always make
it skippable.

## Copywriting style & executive tone

Never state a fact without its driver. Compare:

- **Bad:** "Your revenue decreased."
- **Good:** "Revenue has begun slowing, primarily due to declining repeat purchases."

Explain before visualizing (Principle 3): every chart gets a one-line executive summary above
it, generated in `engine/narrative.py` and rendered before the corresponding
`TrendSparkline`. Write for CEOs: short, clear, actionable, no unnecessary technical jargon —
this applies most strictly to the Executive Report (Phase 6) but should already be the tone
of every Business Pulse and Diagnosis sentence.

## AI personality

The AI is not ChatGPT and not a generic assistant — it behaves like a senior operations
consultant (McKinsey/BCG/Deloitte register): professional, confident, evidence-based, never
overconfident, always naming its assumptions. Implemented as a fixed style preamble in
`engine/narrative.py` (`_CONSULTANT_STYLE`), reused for every LLM call so the voice stays
consistent across Business Pulse today and Diagnosis/Executive Report going forward.

## Medical metaphor

The through-line for Diagnosis (and the product's overall self-description as "a digital
doctor"): a health status is a **vital sign**, a category score is a **vital**, and the
Diagnosis page reads like a **medical report** — Symptoms (observable problem), Evidence
(supporting data), Diagnosis (root cause), Severity (Low/Medium/High/Critical), Treatment
Plan (recommended action), each backed by a stated Confidence. Never present raw metrics on
the Diagnosis page without this framing.

## UX principles

1. Every page answers one question (see above).
2. Never show numbers first — status word, then number.
3. Explain before visualizing — sentence above every chart.
4. Every screen should teach something — the user leaves each page knowing something new,
   even on an empty state.
5. No empty screens — see below.

## Loading philosophy

Every async boundary has an explicit loading state, and that state should say what's
happening in domain language, not a generic spinner label — e.g. "Reading your Business
Pulse…" rather than "Loading…". Where the loading period represents genuine multi-step work
(Business Genome Sequencing), stage it so the user can see what kind of work is happening,
per the animation philosophy above.

## Empty-state philosophy

Never show "No Data." If there's nothing to show yet: teach the user what will appear here,
explain what to do next, and give a direct call-to-action to get there (implemented in
`Dashboard.jsx`'s `EmptyPulse`: explains what Business Pulse will show once data exists, and
links to `/genome`). Every empty state is a teaching moment, not a dead end.

## Chart philosophy

Charts are supporting evidence for a sentence already stated above them, not the primary
communication. Minimal chrome: no gridlines, no axis labels, no legend clutter — a colored
line (`TrendSparkline.jsx`) is enough to back up "Revenue growth slowed 14% month over
month." Never lead with a chart.

## Accessibility principles

Baseline as of Phase 3: semantic HTML elements (`nav`, `header`, `main`, `button`), color is
never the *only* signal (status is always paired with a word, e.g. "Critical" text, not just
a red dot), interactive elements are real `<button>`/`<a>` tags rather than styled `<div>`s.
Not yet done: a dedicated accessibility pass (keyboard navigation audit, ARIA labeling on the
Genome Sequencing ceremony's live-updating list, color contrast check on the `warning` orange
against white) — scheduled for Phase 8 Polish, not before.

## Consistency rules

- Nav labels are always the destination screen's brand identity (e.g. "Business Genome," not
  "Upload") — see `Sidebar.jsx`.
- Status color and status word always appear together, never one without the other.
- Every new page follows the same shell: `AppLayout` (Navbar + Sidebar + content), a page
  heading, then content — no page invents its own top-level chrome.
- Any new LLM-backed copy goes through `engine/narrative.py`'s consultant-style preamble, not
  a bespoke prompt per feature.
