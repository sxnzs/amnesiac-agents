---
name: skill-hygiene
description: Create, audit, deduplicate or prune agent skills, tool descriptions and system prompts so they trigger correctly and stay lean across Claude Code, Codex, OpenCode and Pi. Use when writing a new SKILL.md, when a skill fires at the wrong time or never fires, when the skill library feels bloated, or when prompts may hold rules written for older models.
---

# Skill hygiene

## Writing a new skill

1. Folder name equals `name`: lowercase letters, digits, single hyphens, at most 64 chars.
2. Frontmatter: only `name` and `description` for portability. Host specific keys go in a host only copy, never in the shared one.
3. Description, at most 1024 chars, key use case first:
   * what it does, in one sentence,
   * "Use when ..." with the words a user would actually type,
   * an exclusion if it overlaps a neighbor ("Not for ...").
4. Body: the procedure, decisions and pitfalls. Imperative voice. Under about 500 lines. Move long detail to `references/` and say when to read each file.
5. Deterministic or repeated work goes in `scripts/`. The skill says when to run it.
6. Ship 3 to 5 eval prompts: 2 that must trigger, 1 that must not, 1 edge case.

## Auditing a library

For every skill record: name, owner, description length, body lines, last edit, overlap with others, evidence of use.

Flag and fix:
1. Vague descriptions ("helps with documents"). Rewrite with triggers.
2. Two skills that would both match the same request. Merge, or add exclusions.
3. Skills never used. Delete or merge.
4. Facts that change often inside a skill body. Move to a reference file or lookup tool.
5. Hard rules ("never", "must") that the model could skip. Move to a hook, rule or tool check.
6. Old model scaffolding: forced numbered thinking, "think step by step", repeated reminders, ALL CAPS warnings, examples that over constrain. Remove and re test.
7. Host specific frontmatter in a shared skill.

## Auditing tool descriptions and system prompts

1. Tool count loaded at once above 30 to 50: group by intent or defer loading.
2. Two tools that do nearly the same thing: merge.
3. Descriptions that do not say when to use the tool versus its neighbors: rewrite.
4. System prompt lines that are procedures, facts or enforcement: move to skill, knowledge, or hook.
5. Conflicting rules from different authors: pick one voice, one owner.

## Output

A table of findings (item, issue, fix, risk), then the edits as a diff. Change one thing, re run the evals, keep what holds up.
