---
name: diff-review
description: Verification-artifact-first code review, concise PR summaries, session retrospectives, shipping/committing finished work, cross-session handoffs, and recommending one next step. Use when reviewing diffs or PRs, shipping/committing changes, writing a handoff or retro, or asking what is next. Not for fixing bugs (use debug) or planning new features (use design).
---

# Code Review & Session Lifecycle

Verify with artifacts first, review diffs along independent axes, and promote repeated corrections downward into deterministic checks before adding prose.

## Companion Workflows

- **Commit and push finished work across touched repos**: read [ship.md](references/ship.md) when the user asks to commit, push, or ship.
- **Cross-session handoffs, primary-source research capture, or human setup wizards**: read [handoff.md](references/handoff.md) when delegating external research, writing a handoff doc, or scripting manual credential/dashboard steps.
- **Recommend one next step**: read [next.md](references/next.md) when asked what is next, which skill to run, or where work stands.

## 1. Verification-Artifact-First Code Review

1. **Inspect evidence before opinions**: require passing output from the repo's static checks/linters and tests. For behavioral or UI changes, Call the Skill tool with "verify-artifacts". Require Layer 3 runtime evidence (screenshots, recordings, CLI traces, or property-test outputs).
2. **Pin the diff**: resolve `git diff <base>...HEAD` and locate any originating spec, ADR, or ticket under `.scratch/`, `plans/`, or `docs/adr/`.
3. **Run two independent review axes** (in parallel subagents for non-trivial diffs; never merge or rerank axes):
   - **Standards**: check repo `AGENTS.md`, `docs/adr/`, and Fowler smell baseline (Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man). Repo rules override the baseline; skip anything static checks/linters already enforce.
   - **Spec**: report missing requirements, unrequested scope creep, and wrong behavior, quoting the spec line for each.
4. Report `## Standards` and `## Spec` separately with total findings and worst issue per axis.

## 2. Concise PR Summary

Skip preambles; use domain terms from `CONTEXT.md` or the repo's feature map:
- **Summary**: smallest view that clarifies the change (shallow file tree, call tree, diff-sketch, or Mermaid).
- **Evidence**: before/after artifacts (`artifacts/`) or failing->passing check output.
- **Merge Danger**: `Door: one-way | two-way` and `Blast Radius: <scope>`.

## 3. Retrospectives & Steering Hygiene

When running a retro or editing `AGENTS.md` / skills:
- **Inverse Trust Pyramid**: promote every repeated correction downward into a deterministic lint rule, type check, test, hook, or cleaner module boundary *before* adding prose to `AGENTS.md` or skills.
- **Keep steering crisp**: delete no-ops and stale caches of repo layout/scripts; use positive targets over negative bans; keep each rule in a single source of truth; disclose rare branches behind pointers.
