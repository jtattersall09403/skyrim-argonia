#!/usr/bin/env bash
# A place's people through the hours, read in the running game the way a player passes time: the clock set once, two
# hours before the first reading, then only the game's own Wait menu, one hour at a time, the player standing still
# at one spot away from every walk the whole run. Each hour's reading names every loaded person's package, its
# procedure (sleep, sandbox, dialogue ...), the scene holding them and whether their AI runs (tools/ingame/state.py),
# so a package the engine made (an FF id) says what it is, and people going in and out of bed in step show as such.
#   routines.sh <place> <x,y,z> [--from 17] [--hours 16] [--face 180]
# Run on a game already in the world with the hand plugin (walk_ready.sh, or the driver's session) and as the last
# step of a session: it moves the clock. A bench game proves no routine (a bench plugin holds no walking mesh).
# The readings are printed and kept in ~/.argonia/state/routines-<place>-<time>.log.
set -euo pipefail
here=$(cd "$(dirname "$0")/../.." && pwd); cd "$here"
place=${1:?place}; at=${2:?x,y,z}; shift 2
from=17; hours=16; face=180
while [ $# -gt 0 ]; do case $1 in --from) from=$2; shift 2;; --hours) hours=$2; shift 2;; --face) face=$2; shift 2;;
  *) echo "routines.sh: unknown $1" >&2; exit 2;; esac; done
hand=tools/ingame/hand.sh; py=$HOME/.argonia/venv/bin/python
log=$HOME/.argonia/state/routines-$place-$(date -u +%Y%m%dT%H%M%S).log
hour_of() { "$py" -c 'import json,sys; print((json.load(open(sys.argv[1])).get("state") or {}).get("hour"))' "${1%.jpg}.json"; }
reading() {   # one still and its people, labelled; "$2" seconds of play first
  local s; s=$("$hand" "routines-$place-$1" -Settle "$2" | tail -1)
  { echo "== $1 hour $(hour_of "$s") $s"; "$py" -m tools.ingame.people "$s" | tail -n +2; } | tee -a "$log"
}
"$hand" "routines-$place-stand" -Cmd "pos=$at|drop=1|angle=0,$face|view=first|hour=$from" -Wait >/dev/null
reading start 30
last=$from
for step in $(seq 1 "$hours"); do
  "$hand" "routines-$place-waitmenu-$step" -Keys T -Settle 1.5 >/dev/null
  s=$("$hand" "routines-$place-wait-$step" -Keys ENTER -Settle 12 | tail -1)   # the menu's one hour, accepted
  now=$(hour_of "$s")
  if "$py" -c 'import sys; a, b = float(sys.argv[1]), float(sys.argv[2]); sys.exit(0 if (b - a) % 24 > 0.5 else 1)' "$last" "$now"; then
    last=$now
  else
    echo "routines.sh: the Wait menu did not pass the hour (still $now): see $s" | tee -a "$log" >&2; exit 1
  fi
  reading "wait-$step" 20
done
echo "log: $log"
