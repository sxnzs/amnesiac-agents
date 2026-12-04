#!/usr/bin/env bash
# Agent Kit installer. One source of truth, linked into Claude Code, Codex, OpenCode, Pi and Gemini/Antigravity.
#
#   ./install.sh                 install for every host found on this machine
#   ./install.sh --all           install for all five hosts even if not found
#   ./install.sh --only=claude,pi,gemini
#   ./install.sh --dry-run       show what would change
#   ./install.sh --uninstall     remove links and merged config entries
#
# Safe by design: idempotent, existing files are moved to *.bak.<timestamp>,
# JSON configs are merged (your values win), Codex config.toml is never overwritten.
set -euo pipefail

KIT="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
STAMP="$(date +%Y%m%d%H%M%S)"
DRY=0; UNINSTALL=0; FORCE_ALL=0; ONLY=""

for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY=1 ;;
    --uninstall) UNINSTALL=1 ;;
    --all) FORCE_ALL=1 ;;
    --only=*) ONLY="${arg#--only=}" ;;
    --only) echo "use --only=claude,codex,opencode,pi,gemini"; exit 2 ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg"; exit 2 ;;
  esac
done

say()  { printf '%s\n' "$*"; }
run()  { if [ "$DRY" = 1 ]; then say "  would: $*"; else "$@"; fi; }
DRYFLAG=""; [ "$DRY" = 1 ] && DRYFLAG="--dry-run"

want() {  # want <host> <binary> <config dir>
  local host="$1" bin="$2" dir="$3"
  if [ -n "$ONLY" ]; then [[ ",$ONLY," == *",$host,"* ]]; return; fi
  [ "$FORCE_ALL" = 1 ] || command -v "$bin" >/dev/null 2>&1 || [ -d "$dir" ]
}

link() {  # link <source in kit> <destination>
  local src="$1" dst="$2"
  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then say "  ok        $dst"; return; fi
  local replace_kit=0 backup=""
  if [ -L "$dst" ] && [[ "$(readlink "$dst")" == "$KIT"* ]]; then
    replace_kit=1
  elif [ -e "$dst" ] || [ -L "$dst" ]; then
    backup="$dst.bak.$STAMP"
  fi
  if [ "$DRY" = 1 ]; then
    if [ "$replace_kit" = 1 ]; then say "  would relink $dst"; else say "  would link $dst${backup:+ (backup existing)}"; fi
    return
  fi
  mkdir -p "$(dirname "$dst")"
  if [ "$replace_kit" = 1 ]; then rm "$dst"; fi
  if [ -n "$backup" ]; then mv "$dst" "$backup"; say "  backup    $dst -> $backup"; fi
  ln -s "$src" "$dst"; say "  linked    $dst"
}

unlink_kit() {  # remove dst only if it is a symlink into the kit (or ~/.agents/skills), restore newest backup
  local dst="$1" bak
  if [ -L "$dst" ] && { [[ "$(readlink "$dst")" == "$KIT"* ]] || [ "$(readlink "$dst")" = "$HOME/.agents/skills" ]; }; then
    run rm "$dst"; say "  removed   $dst"
    bak="$(ls -1d "$dst".bak.[0-9]* 2>/dev/null | sort | tail -n 1 || true)"
    if [ -n "$bak" ]; then run mv "$bak" "$dst"; say "  restored  $dst"; fi
  fi
}

place_copy() {  # Codex ignores symlinked rules files, so copy them; uninstall removes an identical copy
  local src="$1" dst="$2"
  if [ "$UNINSTALL" = 1 ]; then
    if [ -f "$dst" ] && cmp -s "$src" "$dst"; then run rm "$dst"; say "  removed   $dst"; fi
    return
  fi
  if [ -f "$dst" ] && [ ! -L "$dst" ] && cmp -s "$src" "$dst"; then say "  ok        $dst"; return; fi
  if [ "$DRY" = 1 ]; then say "  would copy $dst"; return; fi
  mkdir -p "$(dirname "$dst")"
  { [ -e "$dst" ] || [ -L "$dst" ]; } && { mv "$dst" "$dst.bak.$STAMP"; say "  backup    $dst -> $dst.bak.$STAMP"; }
  cp "$src" "$dst"; say "  copied    $dst"
}
place() { if [ "$UNINSTALL" = 1 ]; then unlink_kit "$2"; else link "$1" "$2"; fi; }
jmerge() { python3 "$KIT/scripts/jsonmerge.py" "$([ "$UNINSTALL" = 1 ] && echo unmerge || echo merge)" "$1" "$2" $DRYFLAG; }

link_skills() {  # link_skills <skills dir>
  local bucket s
  for bucket in "$KIT"/skills/*/; do
    [ -d "$bucket" ] || continue
    [ "$(basename "$bucket")" = "in-progress" ] && continue
    for s in "$bucket"*/; do
      [ -d "$s" ] || continue
      s="${s%/}"
      place "$s" "$1/$(basename "$s")"
    done
  done
}

# ---------------------------------------------------------------- shared
say "Shared (~/.agents)"
place "$KIT"           "$HOME/.agents/agent-kit"
place "$KIT/AGENTS.md" "$HOME/.agents/AGENTS.md"
link_skills "$HOME/.agents/skills"          # read by Codex, OpenCode and Pi
place "$KIT/bin/cm"       "$HOME/.local/bin/cm"       # per session code mode, see CODEMODE.md
place "$KIT/bin/pi-async"         "$HOME/.local/bin/pi-async"         # async log-tailed runner for >120s jobs
place "$KIT/bin/pi-models-doctor" "$HOME/.local/bin/pi-models-doctor" # provider and JEV health preflight
place "$KIT/bin/pi-preflight"     "$HOME/.local/bin/pi-preflight"     # machine, provider, and DXPP readiness check
[ "$UNINSTALL" = 1 ] || run chmod +x "$KIT/guard/guard.py" "$KIT/scripts/jsonmerge.py" "$KIT/scripts/check_skills.py" "$KIT/scripts/verify" "$KIT/bin/cm" "$KIT/bin/pi-async" "$KIT/bin/pi-models-doctor" "$KIT/bin/pi-preflight"

# ---------------------------------------------------------------- Claude Code
if want claude claude "$HOME/.claude"; then
  say "Claude Code"
  C="$HOME/.claude"
  link_skills "$C/skills"
  place "$KIT/adapters/claude/agents/verifier.md" "$C/agents/verifier.md"
  place "$KIT/adapters/claude/agents/reverse-engineer.md" "$C/agents/reverse-engineer.md"
  place "$KIT/adapters/claude/CLAUDE.md" "$C/CLAUDE.md"   # Claude-only rules; AGENTS.md still loads by walk up
  jmerge "$C/settings.json" "$KIT/adapters/claude/settings.fragment.json"
  IMPORT='@~/.agents/AGENTS.md'
  if [ "$UNINSTALL" = 1 ]; then
    if [ -f "$C/CLAUDE.md" ] && grep -qxF "$IMPORT" "$C/CLAUDE.md"; then
      # Drop the import and the blank line install added after it.
      run sed -i.bak.agent-kit -e '1{\#^@~/.agents/AGENTS.md$#{N;s#^[^\n]*\n##;/^$/d}}' \
        -e '\#^@~/.agents/AGENTS.md$#d' "$C/CLAUDE.md"; say "  unimport  $C/CLAUDE.md"
    fi
  elif [ -f "$C/CLAUDE.md" ] && grep -qxF "$IMPORT" "$C/CLAUDE.md"; then
    say "  ok        $C/CLAUDE.md imports AGENTS.md"
  elif [ "$(readlink -f "$HOME/AGENTS.md" 2>/dev/null)" = "$KIT/AGENTS.md" ]; then
    # Claude Code walks up to ~/AGENTS.md from any cwd under ~; an import would load it twice.
    say "  ok        ~/AGENTS.md loads by walk up, no import needed"
  else
    run mkdir -p "$C"
    if [ "$DRY" = 1 ]; then say "  would: add $IMPORT to $C/CLAUDE.md"
    else printf '%s\n\n%s\n' "$IMPORT" "$( [ -f "$C/CLAUDE.md" ] && cat "$C/CLAUDE.md" )" > "$C/CLAUDE.md.tmp" && mv "$C/CLAUDE.md.tmp" "$C/CLAUDE.md"
         say "  import    $C/CLAUDE.md"; fi
  fi
fi

# ---------------------------------------------------------------- Codex
if want codex codex "$HOME/.codex"; then
  say "Codex"
  X="$HOME/.codex"
  place "$KIT/AGENTS.md"                         "$X/AGENTS.md"
  place_copy "$KIT/adapters/codex/rules/agent-kit.rules" "$X/rules/agent-kit.rules"
  place "$KIT/adapters/codex/agents/verifier.toml"  "$X/agents/verifier.toml"
  jmerge "$X/hooks.json" "$KIT/adapters/codex/hooks.json"
  if [ "$UNINSTALL" = 0 ]; then
    if [ -f "$X/config.toml" ]; then
      say "  kept      $X/config.toml (merge keys from adapters/codex/config.toml by hand if wanted)"
    else
      run mkdir -p "$X"; run cp "$KIT/adapters/codex/config.toml" "$X/config.toml"; say "  created   $X/config.toml"
    fi
    say "  note      open Codex and approve the hook once in /hooks"
  fi
fi

# ---------------------------------------------------------------- OpenCode
if want opencode opencode "$HOME/.config/opencode"; then
  say "OpenCode"
  O="$HOME/.config/opencode"
  if grep -q '\.agents/AGENTS\.md' "$O/opencode.json" 2>/dev/null; then
    say "  kept      $O/AGENTS.md (opencode.json instructions loads the kit)"
  else
    place "$KIT/AGENTS.md"                                "$O/AGENTS.md"
  fi
  place "$KIT/adapters/opencode/agents/verifier.md"       "$O/agents/verifier.md"
  place "$KIT/adapters/opencode/plugins/agent-kit-guard"    "$O/plugins/agent-kit-guard"
  if [ -f "$O/opencode.jsonc" ] && [ ! -f "$O/opencode.json" ]; then
    say "  skipped   $O/opencode.jsonc (JSONC). Merge adapters/opencode/opencode.fragment.json by hand"
  else
    jmerge "$O/opencode.json" "$KIT/adapters/opencode/opencode.fragment.json"
  fi
fi

# ---------------------------------------------------------------- Pi
if want pi pi "$HOME/.pi"; then
  say "Pi"
  P="$HOME/.pi/agent"
  place "$KIT/AGENTS.md"                                "$P/AGENTS.md"
  place "$KIT/adapters/pi/extensions/agent-kit-guard.ts" "$P/extensions/agent-kit-guard.ts"
  place "$KIT/adapters/pi/extensions/preflight-hints.ts" "$P/extensions/preflight-hints.ts"
  place "$KIT/adapters/pi/prompts/verify.md"            "$P/prompts/verify.md"
  place "$KIT/adapters/pi/prompts/phase.md"             "$P/prompts/phase.md"
fi

# ---------------------------------------------------------------- Gemini / Antigravity
if want gemini agy "$HOME/.gemini"; then
  say "Gemini / Antigravity"
  G="$HOME/.gemini/config"
  place "$HOME/.agents/skills" "$G/skills"
fi

# ---------------------------------------------------------------- check
if [ "$UNINSTALL" = 0 ] && [ "$DRY" = 0 ]; then
  say "Guard self test"
  python3 "$KIT/guard/guard.py" --test | tail -n 1
  say "Skills check"
  python3 "$KIT/scripts/check_skills.py" --check-links "$HOME/.agents/skills"
fi
say "Done."
