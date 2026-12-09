#!/usr/bin/env bash
# The hand plugin's off switch on the play machine, read when the game starts:
#   tools/ingame/hand_off.sh on     the next game start loads it idle (no task queue, no actor scan, no state file)
#   tools/ingame/hand_off.sh off    the next game start runs it as usual
#   tools/ingame/hand_off.sh        says which
# With it on, hand.sh gets no state back: only console moves and run.sh readings are used.
set -euo pipefail
run="${HAND_RUN:-$(cd "$(dirname "$0")/../.." && pwd)/infra/gpu-box/run.sh}"
case "${1:-}" in
  on) "$run" ps 'New-Item -ItemType Directory -Force C:\argonia\logs | Out-Null; Set-Content C:\argonia\logs\hand-off "off at start"' >/dev/null; echo "hand plugin: idle from the next game start";;
  off) "$run" ps 'Remove-Item C:\argonia\logs\hand-off -EA SilentlyContinue' >/dev/null; echo "hand plugin: running from the next game start";;
  "") "$run" ps 'if (Test-Path C:\argonia\logs\hand-off) { "idle at start" } else { "running" }';;
  *) sed -n '2,6p' "$0"; exit 2;;
esac
