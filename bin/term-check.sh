#!/usr/bin/env bash
# term-check.sh [out-dir]: prove a Ghostty change on screen. Opens a throwaway Ghostty
# instance on the live config, prints a test card, captures the window region (desktop
# behind it included, so glass shows), downscales to 1280 px and rejects a black capture.
# The running Ghostty is never touched.
set -euo pipefail

out=${1:-${TMPDIR:-/tmp}/term-check-$(date +%Y%m%d-%H%M%S)}
mkdir -p "$out"
ghostty=/Applications/Ghostty.app/Contents/MacOS/ghostty
cfg=$HOME/.config/ghostty/config

if ! "$ghostty" +validate-config --config-file="$cfg" >"$out/validate.txt" 2>&1; then
  cat "$out/validate.txt" >&2; echo "term-check: config does not validate" >&2; exit 1
fi

card=$out/card.sh
cat >"$card" <<'EOF'
#!/bin/bash
printf '\e[1mBerkeley Mono\e[0m  regular  \e[1mbold\e[0m  \e[3mitalic\e[0m  \e[1;3mbold italic\e[0m\n'
printf 'italic letters: \e[3md g f a e y  0O 1lI  {}[]()<>=>!=\e[0m\n'
printf 'upright letters: d g f a e y  0O 1lI  {}[]()<>=>!=\n'
printf 'box  ┌─┬─┐ │ ├─┼─┤ └─┴─┘  ╭──╮ ╰──╯  ━━━ ┃\n'
printf 'powerline      branch   clock \n'
printf 'spinner ⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏  ✓ ✗ … → ●\n'
for i in $(seq 0 15); do printf '\e[48;5;%dm  %2d  \e[0m' "$i" "$i"; [ "$i" = 7 ] && printf '\e[0m\e[K\n'; done; printf '\e[0m\e[K\n'
printf '\e[38;2;220;200;160mtrue colour sample\e[0m\n'
sleep 60
EOF
chmod +x "$card"

before=$(pgrep -x ghostty | sort || true)
# CLI flags load after the config files, so they win over the live `command =`.
open -na Ghostty.app --args --command="$card" --window-width=100 --window-height=16 \
  --quit-after-last-window-closed=true
pid=
for _ in $(seq 1 40); do
  pid=$(comm -13 <(printf '%s\n' "$before") <(pgrep -x ghostty | sort) | tail -1)
  [ -n "$pid" ] && break; sleep 0.25
done
[ -n "$pid" ] || { echo "term-check: throwaway Ghostty did not start" >&2; exit 1; }
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 3

# Window bounds of the throwaway instance, in points, via the CoreGraphics window list.
bounds=$(osascript -l JavaScript -e "
ObjC.import('CoreGraphics');
const l = ObjC.deepUnwrap(ObjC.castRefToObject(\$.CGWindowListCopyWindowInfo(\$.kCGWindowListOptionOnScreenOnly, 0)));
const w = l.filter(x => x.kCGWindowOwnerPID == $pid && x.kCGWindowLayer == 0)
           .sort((a, b) => b.kCGWindowBounds.Width * b.kCGWindowBounds.Height - a.kCGWindowBounds.Width * a.kCGWindowBounds.Height)[0];
w ? [w.kCGWindowBounds.X, w.kCGWindowBounds.Y, w.kCGWindowBounds.Width, w.kCGWindowBounds.Height].map(Math.round).join(',') : ''")

if [ -n "$bounds" ]; then screencapture -x -R"$bounds" "$out/raw.png"
else echo "term-check: window not found, capturing the full screen" >&2; screencapture -x "$out/raw.png"; fi

magick "$out/raw.png" -resize '1280x>' "$out/shot.png"
# Brightest pixel, alpha off: a mean counts the alpha channel, and a black theme has a low mean anyway.
peak=$(magick "$out/shot.png" -alpha off -colorspace Gray -format '%[fx:maxima]' info:)
echo "screenshot: $out/shot.png (window $bounds, peak $peak)"
if awk -v m="$peak" 'BEGIN{exit !(m < 0.1)}'; then
  echo "term-check: capture is near black (locked screen or no Screen Recording grant)" >&2; exit 2
fi

# Clears ghostty-stop-gate.sh for edits made before this pass.
state=${XDG_STATE_HOME:-$HOME/.local/state}/agent-kit
mkdir -p "$state" && touch "$state/ghostty-verified"
