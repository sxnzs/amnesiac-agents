---
name: prewalk
description: Seed a fast commodity worker (such as DeepSeek V4.1 Flash 1017 or GLM Flash) by having a stronger model land the first real vertical slice or opening section and hand off the live trajectory plus a deterministic check gate. Use when running /prewalk, delegating multi-file code implementation or multi-section Spanish and human-facing writing to a fast model, or improving output quality on Flash-tier models without bloating prompts. Not for single-file quick edits, pure architecture with no repetitive tail (use design), or standalone prose editing without handoff (use writing).
---

# Prewalk

Prime a fast model with one landed example and one deterministic check instead of a wall of instructions. Reading is the bill: hand off a trajectory (landed exemplar, remaining items, exact gate), never a plan document that forces the worker to re-read the repo.

## 1. Pick the mode

- **Code prewalk**: repetitive modules, endpoints, components, migrations, or tests that share one architectural pattern.
- **Prose or Spanish prewalk**: multi-section docs, explainers, scripts, or user-facing technical writing where voice and register must stay natural.
- **Skip prewalk** when the whole job fits in one small edit or when every remaining step is a new architectural decision.

## 2. Lead step (frontier model)

### For code

1. Read the relevant files once and settle types, module boundaries, error handling, and test style.
2. Land the **first complete vertical slice** (implementation + test) cleanly, with no comment slop or lint bypasses.
3. Run the repo's real verification command (`./scripts/verify`, `cargo test`, `tsc`, `eslint`, or equivalent) until it passes with 0 errors.
4. Hand off a compact trajectory packet:
   - **Exemplar**: exact path(s) of the landed slice to mirror.
   - **Remaining items**: ordered checklist of the parallel units to build.
   - **Gate**: exact shell command that must exit 0 after each unit.
   - **Stop conditions**: anything that requires handing back instead of guessing.

### For prose or Spanish

1. Load the `writing` skill references needed for the target language:
   - `writing/references/tells.md` for human-facing prose without AI templates.
   - `writing/references/spanish-latam.md` for neutral Latin American Spanish (*tú*, no English calques or Spain-only lexicon).
2. Write and lock the **first section or opening beat** so the exact cadence, clause length, vocabulary, and term names are visible on disk.
3. Run the deterministic prose check on the exemplar so the baseline is clean:
   - Repo linter when present (for example `canal lint-narration` in `canal-ia`), or
   - `python3 ~/.agents/skills/writing/scripts/check_prose.py <file>`.
4. Hand off the exemplar path, fixed glossary of technical terms, remaining section outline, and exact lint command.

## 3. Walker step (fast model, e.g. DeepSeek V4.1 Flash 1017)

1. Read the landed exemplar first. Match its exact structure, imports, error handling, naming, and tone. Do not invent parallel helpers, swap synonyms for defined terms, or shift register.
2. Never add comments to explain obvious code or excuse shortcuts. Fix the root cause.
3. Work one item at a time. After each item, run the gate command and fix every reported error or warning before moving on. Inspection alone is not proof.
4. For Spanish or human-facing prose, run `check_prose.py` (or the repo linter) on every drafted section and eliminate dashes, calques, filler openings, and contrast templates before returning.
5. **Stop and hand back** instead of improvising when you hit:
   - a new structural seam not covered by the exemplar,
   - an ambiguous requirement or missing source fact, or
   - two consecutive failures on the same error.

## 4. Critic seam (required for long prose and Spanish)

The producer never grades its own prose.

- **Code**: if the gate covers types, lint, boundaries, and tests, only run a frontier diff review when the diff crosses a tricky boundary or changes public behavior.
- **Spanish and human prose over ~500 words**: flash models drift back toward stiff syntax and English calques across long runs. Once the walker finishes drafting and passes the deterministic lint check, run one short frontier pass for voice, cadence, and factual alignment against sources.

## Re-arming

One prewalk per structural pattern. Re-arm the lead step only when the pattern changes.
