#!/usr/bin/env bash
# One hand action on the play machine's running game and one still back: an agent's check worked by hand.
#   hand.sh <label> [hand.ps1 args...]    e.g. hand.sh menu -Keys ENTER ; hand.sh gate -Console 'player.getpos x'
# Refuses while the owner is streaming. The still lands at ~/.argonia/state/ingame-check/<NNN>-<label>.jpg with the
# game's state line beside it (<NNN>-<label>.json) and burnt into a caption strip under it (tools/ingame/state.py) (never
# in the repo: decision 0003). HAND_PUT=1 sends hand.ps1 to the machine first (once per session).
set -euo pipefail
[ "${1:-}" = door ] && [ $# -ge 3 ] && [ "${2#-}" = "$2" ] && { shift; exec "$(dirname "$0")/door.sh" "$@"; }   # hand.sh door: a door used as a player does
here=$(cd "$(dirname "$0")/../.." && pwd); run="${HAND_RUN:-$here/infra/gpu-box/run.sh}"
label=$1; shift
# A person connected (Sunshine or DCV client), not the traffic test: this tool's own stills trip that.
c=$(ARGONIA_PEEK=1 "$run" ps '. C:\argonia\infra\stream-activity.ps1; (Get-StreamActivity -ClientsOnly).clients -join ","' | tr -d '\r')
[ -n "$c" ] && { echo "owner is streaming ($c): refused" >&2; exit 3; }
[ "${HAND_PUT:-0}" = 1 ] && "$run" put "$here/infra/gpu-box/hand.ps1" C:/argonia/infra/ >/dev/null
dir=${HAND_DIR:-$HOME/.argonia/state/ingame-check}; mkdir -p "$dir"
n=$(printf '%03d' $(( $(ls "$dir"/*.[pj][np]g 2>/dev/null | wc -l) + 1 )))
q=""; for a in "$@"; do case "$a" in -[A-Z]*) q+=" $a" ;; *) q+=" '${a//\'/\'\'}'" ;; esac; done
DESKTOP_JOB=hand "$run" desktop "& C:\\argonia\\infra\\hand.ps1$q"
# the still and the game's state at it (ArgoniaHandState), fetched in one copy; the state is written beside the still
# and burnt into its caption strip
t=$(mktemp -d); "$run" get 'C:/argonia/logs/hand.*' "$t" >/dev/null || true
mv "$t/hand.jpg" "$dir/$n-$label.jpg"; mv "$t/hand.json" "$dir/$n-$label.answer" 2>/dev/null || : > "$dir/$n-$label.answer"; rm -rf "$t"
(cd "$here" && "${HAND_PY:-$HOME/.argonia/venv/bin/python}" -m tools.ingame.state "$dir/$n-$label.jpg" "$dir/$n-$label.answer" >&2)
rm -f "$dir/$n-$label.answer"
# a scene still changing after its wait (things fading in, or rain and leaves past the match): the last frame is kept
# under an -unsettled name, never lost, and said loudly
if grep -q '"refused": "[^"]*still changing' "$dir/$n-$label.json" 2>/dev/null; then
  mv "$dir/$n-$label.jpg" "$dir/$n-$label-unsettled.jpg"; mv "$dir/$n-$label.json" "$dir/$n-$label-unsettled.json"
  echo "UNSETTLED STILL: the scene was still changing after the wait; the last frame is kept as $dir/$n-$label-unsettled.jpg: look at it, and take it again if things are see-through" >&2
  echo "$dir/$n-$label-unsettled.jpg"; exit 0
fi
echo "$dir/$n-$label.jpg"
