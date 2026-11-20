# Evals

Must trigger: "/bonsai", "bonsai this repo", "harden this repo so the linter enforces what AGENTS.md says", "run the deterministic harness refactor on estante".
Must not trigger: "refactor this function", "this module is painful to change" (design), "prove the login flow works" (verify-artifacts).
Edge: "harden this" with cwd `~` (trigger, then stop at preflight and ask which repo).
