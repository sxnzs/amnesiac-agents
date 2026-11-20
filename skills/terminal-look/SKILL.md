---
name: terminal-look
description: Change Ghostty's appearance and prove it on a live window. Use when asked about Ghostty fonts, italics, glyphs, opacity, blur, glass, see-through, transparency, tabs, titlebar, shaders, padding or themes, or when the terminal looks wrong. Not for shell prompt or tool colours alone (`theme-sync` repaints those) or app icons.
---

# Terminal look

Done means a live window shows the requested look. A config that validates proves nothing.

## Before editing

1. With a reference screenshot, read it and say in one line what you will match. Otherwise restate the target look in one sentence.
2. List 3 to 5 visible pass or fail criteria for that look.
3. Name any macOS or native limit now (Ghostty's native tabs cannot move to the bottom, there is no truly fixed prompt).
4. `~/.config/ghostty` is a git repo with work in progress. Run `git status` and `git diff` there and keep changes you did not make.

## Rules

* Berkeley Mono stays the primary font for upright text; italics use Operator Mono (owner's licence: Light Italic, Medium Italic for bold italic; owner choice 2026-11-16 over Victor Script, Dank Mono, Maple Mono and a Nordwand Mono trial). Do not swap to another family unless asked. Simulate the look with Berkeley Mono settings or fallbacks.
* "Glass", "see-through" or "transparent" means real window transparency: low `background-opacity` plus `background-blur`, desktop visible behind. Not a tint, image or shader.
* Never quit the running Ghostty. This session may live in it.
* Font settings do not hot-reload. The live test recipe and the palette map are in memory `terminal-scene-system.md`.

## Verify

1. Make the smallest change at the source. In Claude Code the edit hook validates the config and reloads Ghostty; elsewhere run `ghostty +validate-config`.
2. Run `~/agent-kit/bin/term-check.sh`. It opens a throwaway Ghostty on the live config, prints a test card (italics, glyphs, colours) and saves a 1280 px screenshot with the desktop behind it.
3. Read that screenshot and score each criterion. Iterate until each passes or you hit a named platform limit. Stop after 5 rounds if progress stalls and report the best verified state.
4. For a large change, have the `verifier` agent inspect the screenshot and config and try to disprove the claim.
5. Report the criteria, the files changed and the screenshot path.

In Claude Code a Stop hook blocks the first stop after a Ghostty edit until term-check has passed.
