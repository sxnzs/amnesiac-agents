---
name: ask-kit
description: Map every user-invoked skill by workflow stage so you only need to remember one name.
disable-model-invocation: true
---

# Ask Kit

Pick the right user-invoked skill for the user's request. Name the matching skill with a short reason and let the user run it. Never invoke any skill from here.

If the user is asking what concrete step comes next in ongoing work rather than which skill fits, tell the user to run /next.

## Plan

- `/spec-build`: turn settled decisions into local specs, wayfinding maps, and vertical TDD slices.
- `/next`: read the current state of the work and recommend one concrete next step.
- `/ambition-amplifier`: push a task higher on Altitude, Depth, and Range using real tools, raw data, and an outside judge.
- `/ask-kit`: list all user-invoked skills grouped by workflow stage.

## Build

- `/prewalk`: land the first real slice or opening section and hand off the live trajectory and check gate to a fast worker.

## Review and ship

- `/ship`: commit and push finished work cleanly across every touched repository.
- `/retro`: run a session retrospective and promote repeated corrections downward into deterministic checks.
- `/handoff`: delegate primary-source research, write cross-session handoffs, and script human-only setup wizards.

## Write

- `/teach`: teach a concept and build lasting understanding through guided practice.

## Harness

- `/bonsai`: refactor a whole repo in five gated phases so boundaries, bans, and checks live in tools instead of prose.
- `/agent-setup`: onboard a repository for agents and fix recurring session failures without a full rewrite.
- `/fold-subagent`: fold an unnecessary subagent, router, or specialist into skills and tools in the main loop.

Done when you have named the single best matching `/skill` (or `/next` if they want the next work step) and stopped without running it.
