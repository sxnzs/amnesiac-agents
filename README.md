# Agent Kit

One setup for Claude Code, Codex, OpenCode and Pi, built on the single loop pattern:
one model, one context, skills and tools that load on demand, hard limits in the harness, and a subagent only when it earns its place.

You edit one place (this folder). Every host reads it through links.

## Install

```bash
git clone <your repo> ~/agent-kit   # or unzip it there
cd ~/agent-kit
./install.sh --dry-run              # preview
./install.sh                        # hosts found on this machine
./install.sh --all                  # all four, even if not installed yet
./install.sh --uninstall            # remove everything it added
```

Existing files are moved to `*.bak.<timestamp>`. JSON configs are merged and your values win. Codex `config.toml` is created only if missing.

After install: open Codex once and approve the hook in `/hooks`. Restart any running agent.

## What goes where

| Primitive | Source in kit | Claude Code | Codex | OpenCode | Pi |
|---|---|---|---|---|---|
| Global instructions | `AGENTS.md` | `~/AGENTS.md` by walk up from any cwd under `~` (install adds a `~/.claude/CLAUDE.md` import only when that link is absent) | `~/.codex/AGENTS.md` | `opencode.json` `instructions`, else `~/.config/opencode/AGENTS.md` | `~/.pi/agent/AGENTS.md` |
| Skills | `skills/<bucket>/*` | `~/.claude/skills/*` | `~/.agents/skills/*` | `~/.agents/skills/*` | `~/.agents/skills/*` |
| Deny gate | `guard/policy.json` | hook runs `guard.py` | hook runs `guard.py` | plugin uses `core.mjs` | extension uses `core.mjs` |
| Ask gate | `guard/policy.json` | same hook (`ask`) | `~/.codex/rules/agent-kit.rules` | plugin permission hook (`ask`), plus `permission` in `opencode.json` | extension confirm dialog |
| Verifier subagent | `adapters/*` | `~/.claude/agents/verifier.md` | `~/.codex/agents/verifier.toml` | `~/.config/opencode/agents/verifier.md` | `/verify` runs a fresh `pi -p` |
| Code mode | harness native | `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1` (interactive terminal) | `features.code_mode = true` | MCP and plugin tools in `execute` by default | `codemode.mode = "only"` |

## Skills included

* `agent-architecture`: design, review, or simplify an agent or harness.
* `skill-hygiene`: create, audit, deduplicate, or prune skills, tool descriptions, and system prompts.
* `fold-subagent`: fold an unnecessary subagent, router, or specialist into skills and tools in the main loop.
* `ambition-amplifier`: explicit-only (`/ambition-amplifier`) lens to push a task higher on Altitude, Depth, and Range with real tools and an outside judge.
* `bonsai`: whole-repo refactor in five gated phases so boundaries, bans, and verification are enforced by tools instead of prose.
* `agent-setup`: onboard a repository for agents and fix recurring session failures without a full rewrite.
* `debug`: empirical root-cause diagnosis and git merge/rebase conflict resolution.
* `verify-artifacts`: Layer 3 runtime, browser, CLI, and visual verification artifacts and done-checking claimed work.
* `design`: deep modules, domain models (`CONTEXT.md`, `docs/adr/`), and throwaway prototypes.
* `spec-build`: turn settled decisions into local specs, wayfinding maps, and vertical TDD slices.
* `grill`: decision-tree design interviews to stress-test ideas and settle requirements.
* `diff-review`: artifact-first code review and concise PR summaries. Named so it does not shadow Claude Code's built-in `/code-review`.
* `retro`: run a session retrospective and promote repeated corrections downward into deterministic checks.
* `next`: read the current state of the work and recommend one concrete next step.
* `handoff`: delegate primary-source research, write cross-session handoffs, and script human-only setup wizards.
* `ship`: commit and push finished work cleanly across every touched repository.
* `jev-search`: web search ranked and best-picked by TypeSafe Jev (`jev_search.py`).
* `prewalk`: land the first vertical code slice or opening Spanish/prose beat, then hand the live trajectory and deterministic lint gate to a fast worker (e.g. DeepSeek V4.1 Flash 1017).
* `ui-design`: flows, states, and in-place prototypes, plus concrete visual tokens (`references/visual-design.md`) and animation/gesture physics (`references/motion-design.md`).
* `writing`: fragments to beats to shaped prose with AI-tells, agent-facing prose, and neutral Latin American Spanish checks (`scripts/check_prose.py`).
* `teach`: teach a concept and build lasting understanding through guided practice.
* `explain-code`: evidence-backed code explanations anchored in files, call paths, and history.

## Tools in `bin/`

* `term-check.sh`: open a throwaway Ghostty on the live config, print a test card and save a screenshot.
* `ghostty-config-hook.sh` (Claude PostToolUse): validate and reload after an edit under `~/.config/ghostty`, and mark the session.
* `ghostty-stop-gate.sh` (Claude Stop): block one stop when that mark is newer than the last passing term-check.
* `git-stop-warn.sh` (Claude Stop): one line when the repo is dirty or has unpushed commits. Never blocks.
* `milestone-run.sh <plan-file> --check '<cmd>'`: one headless Claude stage. Claude stages the work, the script reruns the check and commits. Needs a clean tree. Exits 3 when nothing was staged and 4 when the check failed. Headless agents cannot commit, so a person starts this; the guard asks before an agent may.

## When the guard blocks you

Every refusal names the rule: `[agent-kit guard] Force push is blocked. Use --force-with-lease, push normally, or ask the user. (rule: force-push) Do not work around it.` Read the rule name, find it in `guard/policy.json`, and take the way forward the reason states, or ask the user. Do not reword a command to slip past a rule and do not edit a rule to unblock yourself: writing anything under `guard/` asks the user first, from the file tools and from the shell.

Code mode is scanned as shell text so a nested `await tools.bash({ command: '...' })` cannot escape the rules. The string values of data keys (`content`, `oldText`, `text`, `body`, `message`, `summary`, `prompt`, `markdown`) are treated as prose and are not matched, so a script that writes a doc quoting a blocked command still runs. A template literal holding `${}` is code, so it stays scanned.

## Daily rules

1. New procedure? Add a skill folder under `skills/<bucket>/` with `SKILL.md` and `agents/openai.yaml`, validate with `./scripts/verify`, then run `./install.sh` to link it.
2. New hard rule? Add a regex to `guard/policy.json` (`bash` for commands, `paths` for files, `tools` for tool names such as MCP tools in connected apps). For an ask rule, mirror it in `adapters/codex/rules/agent-kit.rules` (the OpenCode plugin and the Claude hook read the policy directly).
3. New global instruction? Only if it is true for every task. Otherwise it is a skill.
4. Test the guard: `./guard/check.sh`. It lints the policy (every rule named, unique, valid and with a way forward), runs the self test, checks `core.mjs` agrees on every case, and probes the Codex rules. Add a case to `CASES` in `guard/guard.py` for every new rule.

## Notes

* OpenCode reads both `~/.claude/skills` and `~/.agents/skills`, and both point at the same folders. If it warns about duplicate skill names, set `OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1`.
* Pi (1.4+) has built in MCP (`pi mcp add`, `~/.pi/agent/mcp.json`) and no subagents in core (an extension such as `pi-subagent` adds them). `/verify` gives a fresh context check either way.
* Code mode: the guard scans a script body (`code`/`script`) as shell text, blanks the string values of data keys so prose that quotes a blocked command stays writable, and still checks every nested call. `~/.config/opencode/tests/codemode-canary.test.sh` proves the OpenCode MCP path end to end; Codex and Pi were canaried on 2026-11-16 with `AGENT_KIT_POLICY` pointing at a deny rule, and both blocked the nested command. Claude Code's native mode is interactive only, so it was not canaried; its binary reports inner calls to PreToolUse and fails closed.
* In Claude Code, REA is not a user MCP server. Its 207 tools load only inside the `reverse-engineer` agent (`adapters/claude/agents/`), through inline `mcpServers`. That list must be an array, a map is silently ignored, and `--strict-mcp-config` turns it off.
* Tools stay per host on purpose (MCP config formats differ). Add servers grouped by user intent, and keep each host under about 30 tool definitions loaded at once.
* Project level: copy `AGENTS.md` into a repo root, and put repo skills in `.agents/skills/` (Codex, OpenCode, Pi) plus `.claude/skills/` (Claude Code). A symlink from one to the other works.
* Host file paths were checked in October 2026. See `skills/engineering/agent-architecture/references/hosts.md`.
