#!/usr/bin/env bash
# Claude Code PostToolUse hook (Edit|Write|MultiEdit): after an edit under ~/.config/ghostty,
# validate the config, reload the live Ghostty, mark the session for ghostty-stop-gate.sh, and
# tell the agent valid is not done.
input=$(cat)
f=$(jq -r '.tool_input.file_path // empty' <<<"$input")
case "$f" in "$HOME"/.config/ghostty/*) ;; *) exit 0 ;; esac

state=${XDG_STATE_HOME:-$HOME/.local/state}/agent-kit
sid=$(jq -r '.session_id // empty' <<<"$input")
if [ -n "$sid" ]; then mkdir -p "$state" && touch "$state/ghostty-unverified-$sid"; fi

ghostty=/Applications/Ghostty.app/Contents/MacOS/ghostty
if msg=$("$ghostty" +validate-config 2>&1); then
  # Exactly SIGUSR2: any other signal crashes Ghostty. It only lands while Ghostty is unfocused.
  # -a because pkill skips its own ancestors, and the Ghostty hosting this session is one.
  pkill -USR2 -a -x ghostty || true
  ctx="Ghostty config validates and the live Ghostty got SIGUSR2 (lands only while unfocused). Valid is not done: run ~/agent-kit/bin/term-check.sh and read its screenshot before reporting the change."
else
  ctx="ghostty +validate-config failed, so the live Ghostty was not reloaded: $msg"
fi
jq -n --arg c "$ctx" '{hookSpecificOutput: {hookEventName: "PostToolUse", additionalContext: $c}}'
