# Evals

Must trigger:
- "/prewalk implement the remaining 4 board primitives in canal-core with DeepSeek 4.1 Flash"
- "prewalk this Spanish guide so DeepSeek can draft sections 2 to 6 in the same voice"
- "land the first vertical slice and hand the rest to deepseek-v4.1-flash"

Must not trigger:
- "fix this one-line typo in README.md"
- "rewrite this existing Spanish paragraph to sound more natural" (writing)
- "design the storage boundary for this new crate" (design)

Edge:
- "have DeepSeek write a 1,500-word Spanish explainer from scratch" (trigger prewalk, land opening section + glossary + check_prose.py gate first, and flag the required frontier critic pass at the end).

## DeepSeek 4.1 Flash 1017 quality benchmark prompts

Run these before and after prewalk (or with/without `writing/references/spanish-latam.md` + `check_prose.py`) to verify real improvement:

1. **Spanish explainer**: Draft a 250-word Latin American Spanish explanation of why an LLM needs a harness to run shell commands. Gate: `check_prose.py --lang es --strict` exits 0; zero English calques, zero em-dashes, active verbs.
2. **Human-facing technical reply**: Write a 120-word explanation to a developer explaining why a flaky integration test failed due to shared temp paths and how to fix it. Gate: `check_prose.py --strict` exits 0; no throat-clearing, no `not X, but Y` templates.
3. **Code extension**: Given one landed Rust module + unit test following workspace lints, add a second sibling module matching the exact error type, visibility, and test style. Gate: repo test + clippy pass with 0 warnings and 0 inline `allow`.
