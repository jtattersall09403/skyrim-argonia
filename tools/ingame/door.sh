#!/usr/bin/env bash
# A door used as a player uses it, five stills: hand.sh door [--by-play] <place> <door id or its tail> [places dir] [label]
#   --by-play   the door must be picked by play: a locked door is never unlocked by the console, the walk stops there
#   1door       standing at the door's outside arrival, looking at the door (its prompt and the name it shows)
#   2inside     E pressed: the room on arriving, facing in
#   3turn       turned round in the room
#   4innerdoor  facing the room's door back out (its prompt)
#   5out        E pressed: outside again on arriving
# The arrival, the room and the room's door are read from the place files (this tree's newworld/places unless a
# places dir is given); nothing is written but the stills.
set -euo pipefail
# every non-zero exit says why on stderr: which step stopped it and what the exit code means
step=start
trap 'rc=$?; [ $rc -eq 0 ] || echo "door.sh: exit $rc in step $step: $(case $rc in 2) echo bad arguments;; 4) echo the door did not take the player in;; 5) echo the player was still inside after the inner door;; 6) echo a locked door that must be picked by play;; *) echo a command failed, last line $LINENO: $BASH_COMMAND;; esac)" >&2' EXIT
by_play=0; [ "${1:-}" = --by-play ] && { by_play=1; shift; }
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../.." && pwd)
place=$1; id=$2; P=${3:-$repo/newworld/places}; L=${4:-door-$place-${id: -6}}
py=$HOME/.argonia/venv/bin/python; [ -x "$py" ] || py=python3
read -r st at ip < <("$py" "$here/door_points.py" "$P/$place/spaces" "$id")
H=$here/hand.sh
shot() { "$@" 2>/dev/null | tail -1; }
at_() { "$py" "$here/door_points.py" --where "${1%.jpg}.json"; }
step=door-stand
p=$(cd "$repo" && shot "$py" -m tools.ingame.look --label "$L-1door" -- "$place" "$st" "$at"); echo "$p"
w=$(at_ "$p"); echo "  at the door: $w"
# a locked door is unlocked by the console first, never opened with E: E brings up the lockpicking screen, and leaving
# it leaves the game without its HUD or a working E for every later still
step=lock
ptr=$("$py" "$here/door_points.py" --pointed "${p%.jpg}.json")
if [ -n "$ptr" ]; then
  q=$(shot "$H" "$L-lock" -Cmd "ref=$ptr" -Wait); lk=$("$py" "$here/door_points.py" --lock "${q%.jpg}.json")
  echo "  lock: $lk ($q)"
  case $lk in locked*)
    if [ $by_play = 1 ]; then echo "DOOR $ptr IS $lk AND MUST BE PICKED BY PLAY: not unlocked" >&2; exit 6; fi
    u=$(shot "$H" "$L-unlock" -Console "prid $ptr|unlock" -Wait)
    echo "  UNLOCKED BY THE CONSOLE: door $ptr was $lk; a console stand-in for this walk (the session is not saved): $u" ;;
  esac
fi
step=enter
p=$(shot "$H" "$L-2inside" -Keys E -Wait); echo "$p"
w=$(at_ "$p")
case $w in outside*) echo "DOOR DID NOT TAKE THE PLAYER IN: $w" >&2; exit 4 ;; esac
step=turn
read -r h hd < <("$py" "$here/door_points.py" --turn "${p%.jpg}.json" "$ip")
shot "$H" "$L-3turn" -Cmd "angle=0,$h" -Wait
p=$(shot "$H" "$L-4innerdoor" -Cmd "angle=10,$hd" -Wait); echo "$p"; echo "  at the inner door: $(at_ "$p")"
step=leave
p=$(shot "$H" "$L-5out" -Keys E -Wait); echo "$p"
# left by the room's own door, as a player leaves: proven outside by the plugin's world, or said loudly
w=$(at_ "$p")
case $w in outside*) echo "  left the room: $w" ;; *) echo "STILL INSIDE AFTER THE INNER DOOR: $w" >&2; exit 5 ;; esac
