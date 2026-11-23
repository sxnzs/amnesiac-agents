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

Skills live in three buckets: [engineering](skills/engineering/README.md), [productivity](skills/productivity/README.md), and [in-progress](skills/in-progress/README.md) (beta, skipped by `install.sh`). Run `/ask-kit` when you only want to remember one command.

### User-invoked

* [agent-setup](skills/engineering/agent-setup/SKILL.md): onboard a repository for agents and fix recurring session failures without a full rewrite.
* [ambition-amplifier](skills/productivity/ambition-amplifier/SKILL.md): push a task higher on Altitude, Depth, and Range using real tools, raw data, and an outside judge.
* [ask-kit](skills/productivity/ask-kit/SKILL.md): map every user-invoked skill by workflow stage so you only need to remember one name.
* [bonsai](skills/engineering/bonsai/SKILL.md): refactor a whole repo in five gated phases so boundaries, bans, and checks live in tools instead of prose.
* [fold-subagent](skills/engineering/fold-subagent/SKILL.md): fold an unnecessary subagent, router, or specialist into skills and tools in the main loop.
* [handoff](skills/productivity/handoff/SKILL.md): delegate primary-source research, write cross-session handoffs, and script human-only setup wizards.
* [next](skills/productivity/next/SKILL.md): read the current state of the work and recommend one concrete next step.
* [prewalk](skills/productivity/prewalk/SKILL.md): land the first real slice or opening section and hand off the live trajectory and check gate to a fast worker.
* [retro](skills/engineering/retro/SKILL.md): run a session retrospective and promote repeated corrections downward into deterministic checks.
* [ship](skills/engineering/ship/SKILL.md): commit and push finished work cleanly across every touched repository.
* [spec-build](skills/engineering/spec-build/SKILL.md): turn settled decisions into local specs, wayfinding maps, and vertical TDD slices.
* [teach](skills/productivity/teach/SKILL.md): teach a concept and build lasting understanding through guided practice.

### Model-invoked

* [agent-architecture](skills/engineering/agent-architecture/SKILL.md): design, review, or simplify an AI agent or harness.
* [debug](skills/engineering/debug/SKILL.md): empirical root-cause diagnosis and git merge or rebase conflict resolution.
* [design](skills/engineering/design/SKILL.md): deep modules, domain models (`CONTEXT.md`, `docs/adr/`), and throwaway prototypes.
* [diff-review](skills/engineering/diff-review/SKILL.md): verification-artifact-first code review and concise PR summaries. Named so it does not shadow Claude Code's built-in `/code-review`.
* [explain-code](skills/productivity/explain-code/SKILL.md): evidence-backed code explanations anchored in files, call paths, and history.
* [grill](skills/productivity/grill/SKILL.md): decision-tree design interviews to stress-test ideas and settle requirements.
* [jev-search](skills/productivity/jev-search/SKILL.md): web search where result relevance matters, ranked by TypeSafe Jev.
* [skill-hygiene](skills/engineering/skill-hygiene/SKILL.md): create, audit, deduplicate, or prune skills, tool descriptions, and system prompts.
* [ui-design](skills/engineering/ui-design/SKILL.md): flows, states, in-place prototypes, visual tokens, and motion physics.
* [verify-artifacts](skills/engineering/verify-artifacts/SKILL.md): Layer 3 runtime, browser, CLI, and visual verification artifacts and done-checking claimed work.
* [writing](skills/productivity/writing/SKILL.md): writing workflow from raw fragments through grounded beats to shaped prose.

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
