#!/usr/bin/env bash
# Claude Code Stop hook: after a Ghostty edit this session, block one stop unless term-check.sh has
# passed since the edit. The mark goes when the block has fired, so the next stop passes and it cannot loop.
input=$(cat)
sid=$(jq -r '.session_id // empty' <<<"$input")
state=${XDG_STATE_HOME:-$HOME/.local/state}/agent-kit
mark=$state/ghostty-unverified-$sid
[ -n "$sid" ] && [ -f "$mark" ] || exit 0
if [ "$state/ghostty-verified" -nt "$mark" ] || [ "$(jq -r '.stop_hook_active // false' <<<"$input")" = true ]; then
  rm -f "$mark"; exit 0
fi
jq -n '{decision: "block", reason: "Ghostty config changed this session and term-check has not passed since. Run ~/agent-kit/bin/term-check.sh, read its screenshot and compare it with the request. If it cannot be verified, say so in the report."}'
