---
name: skill-hygiene
description: Create, audit, deduplicate or prune agent skills, tool descriptions and system prompts so they trigger correctly and stay lean across Claude Code, Codex, OpenCode and Pi. Use when writing a new SKILL.md, when a skill fires at the wrong time or never fires, when the skill library feels bloated, or when prompts may hold rules written for older models.
---

# Skill hygiene

Skills are Layer 4 prose in the Inverse Trust Pyramid. Keep them lean, prune stale workarounds (Codebase as a Garden), and **whenever an agent gets corrected twice for the same mistake, promote the fix downward into a lint rule, test, or hook instead of adding prose to a skill or `AGENTS.md`.**

## Writing a new skill

1. Folder name equals `name`: lowercase letters, digits, single hyphens, at most 64 chars.
2. Frontmatter: only `name` and `description` for portability. Host-specific keys go in a host-only copy, never the shared one.
3. Description (at most 1024 chars, key use case first): what it does in one sentence, `"Use when ..."` with words a user actually types, and `"Not for ..."` if it overlaps a neighbor.
4. Body: procedure, decisions, and pitfalls in imperative voice, under 500 lines. Move long detail to `references/` and state when to read each file.
5. Put deterministic or repeated work in `scripts/` and say when to run it.
6. Ship 3 to 5 Layer 3 eval prompts: 2 that must trigger, 1 that must not, 1 edge case.

## Auditing a library

For every skill record: name, owner, description length, body lines, last edit, overlap, and evidence of use.

Flag and fix:
1. Repeated-correction prose: if a skill or `AGENTS.md` rule exists because an agent erred twice, replace it with a linter, type check, test, or hook (`guard/policy.json`).
2. Hard rules (`"never"`, `"must"`) that the model could skip: move to a hook, rule, or tool check.
3. Vague descriptions (`"helps with documents"`): rewrite with concrete triggers.
4. Overlapping skills matching the same request: merge or add exclusions.
5. Unused skills, dead workarounds, or volatile facts inside a body: delete, prune, or move to `references/` or a lookup tool.
6. Old-model scaffolding (forced numbered thinking, `"think step by step"`, repeated reminders, ALL CAPS warnings, over-constraining examples): remove and re-test.
7. Host-specific frontmatter in a shared skill.

## Auditing tool descriptions and system prompts

1. Over 30 to 50 tools loaded at once: group by intent or defer loading; merge near-duplicate tools.
2. Ambiguous tool descriptions: state clearly when to use each tool versus its neighbors.
3. System prompt lines that are procedures, facts, or hard enforcement: move to skill, knowledge, or hook.
4. Conflicting rules from multiple authors: pick one voice, one owner.

## Output

A table of findings (item, issue, fix, risk), then the edits as a diff. Change one thing, re-run the evals, keep what holds up.
