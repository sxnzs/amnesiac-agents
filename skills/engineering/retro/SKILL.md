---
name: retro
description: Run a session retrospective and promote repeated corrections downward into deterministic checks.
disable-model-invocation: true
---

# Retrospectives & Steering Hygiene

When running a retro or editing `AGENTS.md` or skills:

- **Inverse Trust Pyramid**: promote every repeated correction downward into a deterministic lint rule, type check, test, hook, or cleaner module boundary *before* adding prose to `AGENTS.md` or skills.
- **Keep steering crisp**: delete no-ops and stale caches of repo layout or scripts; use positive targets over negative bans; keep each rule in a single source of truth; disclose rare branches behind pointers.

Done when every concrete failure from the session is either fixed at a deterministic layer (lint, test, type, hook) or explicitly left out of prose.
