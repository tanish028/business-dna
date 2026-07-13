# BusinessDNA — Engineering Rules

These rules should rarely change. If one needs to change, that's itself a decision worth a
line in `docs/MEMORY.md` section 7 explaining why. Sourced from the BusinessDNA Constitution
and reinforced by what's actually gone right or wrong building Phases 1–3.

## Scope discipline

1. **Never introduce feature creep.** If a feature isn't in the PRD/SDD's MVP scope or the
   Constitution's demo-quality goals, it doesn't get built during the hackathon window — no
   matter how easy it looks. Park it in `docs/MEMORY.md` section 16 (future roadmap) instead.
2. **Never modify architecture without documenting why.** A new DB column, a new endpoint, a
   new dependency — each gets a line in `docs/IMPLEMENTATION_PLAN.md`'s decision log *before*
   or *in the same pass as* the change, not after. No silent drift.
3. **Every architectural decision must be logged**, including small self-corrections (e.g.
   fixing a mis-named endpoint). Log it even when nobody would have noticed.
4. **Prefer deterministic implementations over unnecessary AI.** If a plain `if`/threshold/
   formula gets the job done and is explainable, use it. Reach for the LLM only where the
   task is genuinely linguistic (phrasing, summarizing) — not for anything a spreadsheet
   formula could do.
5. **No fake AI.** Never simulate an AI capability with a hardcoded response dressed up to
   look generated, and never let a "loading" state imply computation that isn't actually
   happening (see the Business Genome Sequencing ceremony's rule: it only completes when the
   real API call resolves).
6. **Simplicity beats cleverness.** If two implementations solve the same problem, ship the
   one a new contributor (or a judge reading the code) understands in one pass.

## Brand & product identity

7. **Never change BusinessDNA terminology.** Business Genome, Business Pulse, Diagnosis
   (Symptoms/Evidence/Diagnosis/Severity/Treatment Plan/Confidence), Strategy Lab, Executive
   Report — these are frozen. See `docs/DESIGN_SYSTEM.md` for the full glossary and
   `docs/MEMORY.md` section 8 for the do-not-say table.
8. **Every page answers one question.** If a page is starting to answer two, it's two pages
   (or a page plus a drill-down), not one crowded screen.
9. **Every phase should be independently usable and demoable.** A judge should be able to
   stop the demo after any completed phase and still see a coherent, non-broken product —
   not a partially-wired feature that only makes sense once the next phase lands.

## Engineering practice

10. **Python calculates. LLM explains.** Every number a user sees (a score, a percentage, a
    predicted delta) must trace back to deterministic code. The LLM's job is exclusively to
    turn already-computed facts into an executive-language sentence, with a deterministic
    fallback template for every such call so the product works with zero API keys configured.
11. **Every API endpoint has loading, error, empty, and success states** — both the backend
    response shape (an explicit `status` discriminator where relevant) and the frontend
    handling of all four. "No Data" alone is never an acceptable empty state — see
    `docs/DESIGN_SYSTEM.md`'s empty-state philosophy.
12. **Document before implementing**, not after, whenever a change touches the DB schema,
    an API contract, or a naming convention already in use elsewhere. Check it against the
    PRD/SDD first (they remain the source of functional requirements); if the Constitution or
    a new instruction conflicts with them, surface the conflict rather than silently picking
    a side.

## Hackathon optimization

13. **Always optimize for hackathon demo quality.** When two paths are otherwise equal,
    take the one that reads better in a 60-second live walkthrough.
14. **Always optimize for resume quality.** Code and docs should hold up to a technical
    reviewer reading them after the fact, not just surviving a live demo.
15. **Before calling any phase complete**, run the Constitution's Quality Check: does this
    strengthen BusinessDNA, improve the demo, improve the story, stay simple, and is it
    something judges will remember? If any answer is no, improve it before marking done.
16. **Update `docs/MEMORY.md` and `docs/PROJECT_HEALTH.md` before marking any future phase
    complete.** Not after, not "later" — part of the definition of done.
