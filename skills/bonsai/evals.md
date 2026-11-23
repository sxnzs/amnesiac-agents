# Evals

Must trigger:
- "/bonsai"
- "bonsai this repo so the linter enforces what AGENTS.md says"
- "agent sessions keep stumbling in this repo, fix our setup and verification loop" (bonsai via `references/agent-setup.md`)

Must not trigger:
- "refactor this one module because its interface is awkward" (design)
- "prove the login flow works in a real browser" (debug via `references/verify-artifacts.md`)

Edge:
- "harden this" with cwd `~` (trigger bonsai, stop at preflight, and ask which repo).
