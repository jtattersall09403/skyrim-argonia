#!/usr/bin/env bash
# One hand action on the play machine's running game and one still back: an agent's check worked by hand.
#   hand.sh aerial <place>... [--from se]: each place seen whole from the air, in the game (tools/ingame/aerial.py)
#   hand.sh <label> [hand.ps1 args...]    e.g. hand.sh menu -Keys ENTER ; hand.sh gate -Console 'player.getpos x'
# Refuses while the owner is streaming. The still lands at ~/.argonia/state/ingame-check/<NNN>-<label>.jpg with the
# game's state line beside it (<NNN>-<label>.json) and burnt into a caption strip under it (tools/ingame/state.py) (never
# in the repo: decision 0003). HAND_PUT=1 sends hand.ps1 to the machine first (once per session).
set -euo pipefail
# hand.sh inv <label> <ref>: the console's inventory of a reference as a still, the console closed again after it
if [ "${1:-}" = inv ] && [ $# -eq 3 ]; then
  p=$("$0" "$2" -Console "prid $3|inv" -KeepConsole | tail -1); "$0" "$2-closed" -Keys TILDE >/dev/null
  rm -f "${p%/*}"/*-"$2-closed".*; echo "$p"; exit 0
fi
# hand.sh aerial <place>...: each place seen whole from the air (tools/ingame/aerial.py)
[ "${1:-}" = aerial ] && [ $# -ge 2 ] && { shift; cd "$(dirname "$0")/../.." && exec "${HAND_PY:-$HOME/.argonia/venv/bin/python}" -m tools.ingame.aerial "$@"; }
[ "${1:-}" = door ] && [ $# -ge 3 ] && [ "${2#-}" = "$2" ] && { shift; exec "$(dirname "$0")/door.sh" "$@"; }   # hand.sh door: a door used as a player does
here=$(cd "$(dirname "$0")/../.." && pwd); run="${HAND_RUN:-$here/infra/gpu-box/run.sh}"
label=$1; shift
# a walk being filmed (tools/ingame/walkfilm.py) gets this move in its log, so the cut keeps it
wf=${ARGONIA_STILLS:-$HOME/.argonia/state/ingame-check}/walkfilm
[ -s "$wf/current" ] && printf '{"t": %s, "kind": "move", "label": "%s"}\n' "$(date +%s.%3N)" "${label//\"/}" \
  >> "$wf/$(cat "$wf/current")/log.jsonl" || true
# A person connected (Sunshine or DCV client), not the traffic test: this tool's own stills trip that.
c=$(ARGONIA_PEEK=1 "$run" ps '. C:\argonia\infra\stream-activity.ps1; (Get-StreamActivity -ClientsOnly).clients -join ","' | tr -d '\r')
[ -n "$c" ] && { echo "owner is streaming ($c): refused" >&2; exit 3; }
[ "${HAND_PUT:-0}" = 1 ] && "$run" put "$here/infra/gpu-box/hand.ps1" C:/argonia/infra/ >/dev/null
dir=${HAND_DIR:-$HOME/.argonia/state/ingame-check}; mkdir -p "$dir"
# one past the highest number held, so a still deleted for a retake never has its number reused
last=$(ls "$dir" 2>/dev/null | sed -n 's/^\([0-9][0-9]*\)-.*\.[pj][np]g$/\1/p' | sort -n | tail -1)
n=$(printf '%03d' $(( 10#${last:-0} + 1 )))
q=""; for a in "$@"; do case "$a" in -[A-Z]*) q+=" $a" ;; *) q+=" '${a//\'/\'\'}'" ;; esac; done
DESKTOP_JOB=hand "$run" desktop "& C:\\argonia\\infra\\hand.ps1$q"
# the still and the game's state at it (ArgoniaHandState), fetched in one copy; the state is written beside the still
# and burnt into its caption strip
t=$(mktemp -d); "$run" get 'C:/argonia/logs/hand.*' "$t" >/dev/null || true
mv "$t/hand.jpg" "$dir/$n-$label.jpg"; mv "$t/hand.json" "$dir/$n-$label.answer" 2>/dev/null || : > "$dir/$n-$label.answer"; rm -rf "$t"
# the build the game holds: the places plugin's and the world file's sha256 as the running game's Data has them, read
# now and written in the sidecar (`stamp`): the only source of a build hash for the fault ledger (tools/ingame/faults.py)
hs=$("$run" ps '$d="C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data"; foreach ($f in "ArgoniaNWPlaces.esp","ArgoniaNewWorld.esm") { "$f " + (Get-FileHash "$d\$f" -Algorithm SHA256 -EA SilentlyContinue).Hash }' 2>/dev/null | tr -d '\r' | tr 'A-Z' 'a-z' || true)
hp=$(printf '%s\n' "$hs" | sed -n 's/^argonianwplaces\.esp \([0-9a-f]\{64\}\)$/\1/p' | tail -1)
hw=$(printf '%s\n' "$hs" | sed -n 's/^argonianewworld\.esm \([0-9a-f]\{64\}\)$/\1/p' | tail -1)
(cd "$here" && "${HAND_PY:-$HOME/.argonia/venv/bin/python}" -m tools.ingame.state "$dir/$n-$label.jpg" "$dir/$n-$label.answer" --plugin "$hp" --world "$hw" >&2)
rm -f "$dir/$n-$label.answer"
# a scene still changing after its wait (things fading in, or rain and leaves past the match): the last frame is kept
# under an -unsettled name, never lost, and said loudly
if grep -q '"refused": "[^"]*still changing' "$dir/$n-$label.json" 2>/dev/null; then
  mv "$dir/$n-$label.jpg" "$dir/$n-$label-unsettled.jpg"; mv "$dir/$n-$label.json" "$dir/$n-$label-unsettled.json"
  echo "UNSETTLED STILL: the scene was still changing after the wait; the last frame is kept as $dir/$n-$label-unsettled.jpg: look at it, and take it again if things are see-through" >&2
  echo "$dir/$n-$label-unsettled.jpg"; exit 0
fi
echo "$dir/$n-$label.jpg"
