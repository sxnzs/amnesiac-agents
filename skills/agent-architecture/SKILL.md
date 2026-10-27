---
name: agent-architecture
description: Design, review or simplify an AI agent or agent harness (Claude Code, Codex, OpenCode, Pi, Claude Agent SDK, Claude Platform, or a custom loop). Use when deciding whether to add or keep subagents, routers, planners or pipelines, where a rule or procedure should live (prompt, skill, tool, hook, knowledge file), or why an agent is slow, inconsistent or bloated.
---

# Agent architecture

Default design: one model, one context window, an open tool loop, and context that loads only when needed.
Every extra agent, router or pipeline stage has to earn its place with an eval result.

## The loop

1. Each turn the model emits a batch of tool calls. The harness runs them in parallel and returns raw results to the same model.
2. The model decides the next step: another batch, a question to the user, or an answer.
3. The loop stops on an answer or a budget (turns, cost, time). A goal or verifier check may run after the answer.
4. The model writes its plan in context on turn one and revises it mid run. The planner is the executor.

## The seven primitives

| Primitive | Holds | Loads |
|---|---|---|
| System prompt | Identity, voice, a few universal rules | Always. Keep it short, one owner |
| Skill | How work is done here: steps, ordering, judgment calls | Description always, body on demand |
| Tool | Actions, live data, fixed shape results, hard preconditions, permissions | Definition on demand via tool search when there are many |
| Hook / rule | Non negotiable gates: deny, ask, validate, audit | Always, enforced by the harness, invisible to the model until it fires |
| Knowledge | Reference facts: policies, specs, definitions | Through a lookup tool or a skill's reference file |
| Budget | Turn, cost and time limits, write gates | Harness |
| Subagent | Isolated work with its own context | Only under the three conditions below |

Details and examples: `references/primitives.md`. Where each kind of content goes: `references/placement.md`. File paths per host: `references/hosts.md`.

## Keep or add a subagent only when

1. The single loop shows measurable degradation from context bloat, or
2. Several tasks must run in parallel with fresh context that is thrown away afterward, or
3. Tool selection fails or instructions conflict and the prompt cannot be fixed.

If one is justified, split by context, not by problem type or team. Good boundaries: independent research paths, components with clean interfaces, black box verification. Call it as a tool so the main agent keeps the conversation. Full handoff only if it must talk to the user directly. Define one shared response schema for all subagents.

## Smells to flag

1. Architecture mirrors the org chart (one agent per team or product).
2. Intent classifier, fixed reasoning pipeline, user segment buckets, or an orchestrator on top of specialists.
3. Frankenprompt: many authors, conflicting rules, no single voice.
4. Code that retrieves facts and pastes them into the prompt.
5. One tool per API endpoint, or more than 30 to 50 tool definitions loaded at once.
6. Rules written for older, weaker models (forced step lists, "think step by step", repeated reminders).
7. Local evals per subtask with no shared end to end set.
8. Lossy handoffs: summaries passed between agents instead of raw results.

## How to run a review

1. Inventory every prompt, agent, skill, tool, hook and eval. Note owner and traffic for each.
2. Map each item to a primitive in the table. Anything that does not fit is a candidate to delete or move.
3. For each subagent, test the three conditions. If none holds, mark it "fold" and use the `fold-subagent` skill.
4. Check tool count, grouping by user intent, and whether hard rules live inside tools or hooks.
5. Check the system prompt for conflicting or outdated rules.
6. Report as a table: item, current primitive, recommended primitive, reason, risk. Then the first single change to make and the eval that will judge it.

## Principle

Measure, change one thing at a time, keep what holds up. Each new model can take more decisions out of the harness.
