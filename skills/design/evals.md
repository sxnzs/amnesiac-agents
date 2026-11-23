# Evals

Must trigger:
- "grill me on this notification pipeline idea before we build anything" (via `references/grill.md`)
- "this auth wrapper feels shallow and leaks internal state, propose two deeper interface shapes"
- "turn our settled caching decisions into tracer-bullet specs and vertical TDD tickets" (via `references/spec-build.md`)

Must not trigger:
- "our caching layer is returning stale entries in prod, fix it" (debug)
- "design the hover and drawer slide transition for the settings panel" (ui-design)

Edge:
- "we want to add multi-tenant billing, should we update CONTEXT.md and write an ADR?" (trigger design, check for existing `CONTEXT.md` and `docs/adr/`, apply the three-part ADR test from `references/formats.md`).
