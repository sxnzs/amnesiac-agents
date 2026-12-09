---
name: simplify
description: Simplify code by deleting unnecessary concepts, state, indirection, and work while keeping real features and public contracts. Use when cleaning up a PR, subsystem, or over-engineered module without changing behavior.
---

# Simplify

Reduce concepts, state, indirection, and work, not just line count. Preserve real capabilities, public interfaces, error behavior, and lifecycle guarantees (removing a feature is a human product call, never a cleanup).

## Tactics

- **Compose parallel lenses on big scopes:** For PRs, subsystems, or whole-codebase passes, fan out disjoint review lenses. Check dead code, single-use wrappers, duplicate state and flags, reimplemented framework primitives, leaky APIs, and hot-path wasted work. Add an inversion lens (*"how do we delete 40 to 50% of this while keeping the exact same behavior?"*). Judge every finding in one lossless skeptic pass on a strong model against real callers and tests.
- **Inspect fresh, not just the last diff:** On repeat passes, read current files and callers fresh so fixes that exposed new redundancy get caught.
- **Reject complexity-shifting churn:** Skip cosmetic rewrites and edits that just push complexity into a neighboring file. A clean pass with zero edits is a great result.
- **Verify behavior stayed intact:** Run affected tests and typechecks after each batch; report anything you couldn't verify.
