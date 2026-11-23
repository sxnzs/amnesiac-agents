# Evals

Must trigger:
- "audit our agent harness and tell me which of these 5 subagents we should fold into one loop"
- "audit our SKILL.md library for overlapping descriptions and stale workarounds" (via `references/skill-hygiene.md`)
- "fold the billing specialist subagent into a skill and tool set with an eval" (via `references/fold-subagent.md`)

Must not trigger:
- "refactor this TypeScript service module to have a cleaner interface" (design)
- "review this PR diff against our coding standards" (diff-review)

Edge:
- "should we add a separate verifier subagent for black-box checks?" (trigger, evaluate against the three keep conditions, and cite the context boundary rationale).
