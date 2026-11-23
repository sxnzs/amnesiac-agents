# Next

Read when asked what is next, which skill to run now, or where work stands. Recommends only.

Read the current conversation, decisions, plans, diff and check results needed
to establish where the work stands. Reuse what is already known; do not restart
discovery or interview the user for facts available in the project.

Recommend the smallest useful step that resolves the most consequential gap.
A missing acceptance check can matter more than adding features; an approved
direction calls for execution rather than another options exercise. If the user
explicitly reserved a decision, that decision remains next. If nothing remains,
say the work is complete. When two rows below fit, take the one that retires the
riskiest unknown.

Name a skill only when it is available and fits that step; otherwise describe
the step. Give one recommendation, the concrete artifact or gap that makes it
next, and the observable result that would complete it. Keep the explanation
proportional to the decision. Recommend only; do not execute the step when asked
"what's next?"

## Handoffs

**run** continues into that skill with this context unless the request stops
short of it, then it is only suggested. **suggest** names it in one closing line
once the deliverable is final and never continues unasked. A missing skill never
blocks; do the work inline.

- A hunch, goal or unsettled outcome with no shared picture yet -> suggest **design** (`design/references/grill.md`)
- A decision waits on a fact outside the project -> suggest **diff-review** (`diff-review/references/handoff.md`)
- The open question is how it looks, works on screen, or animates -> suggest **ui-design** (`visual-design.md` or `motion-design.md` as needed)
- An agreed plan fits one session and is ready for TDD slices -> suggest **design** (`design/references/spec-build.md`)
- Repetitive multi-file code or multi-section Spanish/prose can be handed to a fast model -> suggest **prewalk**
- Something is broken, slow or failing -> suggest **debug**
- Existing code is painful to change and no direction is agreed -> suggest **design**
- The code to change is not understood -> suggest **writing** (`writing/references/explain-code.md`)
- Code changed and has not been read against intent and standards -> suggest **diff-review**
- Work is reported done and its live evidence is unchecked -> suggest **debug** (`debug/references/verify-artifacts.md`)
- Verified work is waiting to be committed and pushed -> suggest **diff-review** (`diff-review/references/ship.md`)
- Verified work needs a PR summary or a retro -> suggest **diff-review**
- Work must pass to another session or agent -> suggest **diff-review** (`diff-review/references/handoff.md`)
- The text itself is the work -> suggest **writing**
- The user wants to understand a concept through practice -> suggest **writing** (`writing/references/teach.md`)
- Agent sessions keep stumbling in this repo or prose rules need tool enforcement -> suggest **bonsai** (`bonsai/references/agent-setup.md` for lightweight onboarding)
- An AI agent, harness, or skill library needs auditing or simplification -> suggest **agent-architecture**
