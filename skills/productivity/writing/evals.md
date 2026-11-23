# Evals

Must trigger:
- "help me turn these rough notes into a technical essay without sounding like AI"
- "polish this Spanish README into neutral Latin American Spanish and run the prose check"
- "explain how the request router works and why it has a fallback queue" (via `references/explain-code.md`)
- "teach me how Rust lifetimes work through small exercises" (via `references/teach.md`)

Must not trigger:
- "write a concise PR summary for this diff" (diff-review)
- "land the first Spanish section and hand sections 2 to 6 to DeepSeek Flash" (prewalk)

Edge:
- "tighten this SKILL.md so agents stop pausing mid-task" (trigger writing, read `references/agent-facing.md`, preserve technical facts and links, and run `scripts/check_prose.py`).
