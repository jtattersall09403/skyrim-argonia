#!/usr/bin/env bash
# One hand action on the play machine's running game and one still back: an agent's check worked by hand.
#   hand.sh aerial <place>... [--from se]: each place seen whole from the air, in the game (tools/ingame/aerial.py)
#   hand.sh <label> [hand.ps1 args...]    e.g. hand.sh menu -Keys ENTER ; hand.sh gate -Console 'player.getpos x'
# The rule of every in-game move: go by console to beside the thing (player.setpos, coc), walk only its last few steps and
# do the act (E, talk, pick; a fight only by console) by play. Never judge in the game whether a way exists on foot: that is settled outside
# it by `python -m tools.places reach <place> --from A --to B` (or probe --mesh, playwalk); a fault "cannot reach / blocked"
# is recorded only with that measurement (`faults add --route-evidence`), and a place changed for it only with it attached.
# Refuses while the owner is streaming. The still lands at ~/.argonia/state/ingame-check/<NNN>-<label>.jpg with the
# game's state line beside it (<NNN>-<label>.json) and burnt into a caption strip under it (tools/ingame/state.py) (never
# in the repo: decision 0003). HAND_PUT=1 sends hand.ps1 to the machine first (once per session).
# While a walk is filmed, a still not in true first person is refused (its sidecar's view_refused), unless the walker's
# last view command was view=third; `hand.sh first` puts the game into true first person.
set -euo pipefail
case "${1:-}" in -h|--help|help) sed -n '2,13p' "$0"; exit 0 ;; esac
# hand.sh first: true first person, sent again until the game shows it (tools/ingame/first.py)
[ "${1:-}" = first ] && [ $# -eq 1 ] && { cd "$(dirname "$0")/../.." && exec "${HAND_PY:-$HOME/.argonia/venv/bin/python}" -m tools.ingame.first; }
# hand.sh inv <label> <ref>: the console's inventory of a reference as a still, the console closed again after it
if [ "${1:-}" = inv ] && [ $# -eq 3 ]; then
  p=$("$0" "$2" -Console "prid $3|inv" -KeepConsole | tail -1); "$0" "$2-closed" -Keys TILDE >/dev/null
  rm -f "${p%/*}"/*-"$2-closed".*; echo "$p"; exit 0
fi
# hand.sh wait <hours>: the game's own Wait, the hours really passed reported (tools/ingame/wait.py)
[ "${1:-}" = wait ] && [ $# -ge 2 ] && { shift; cd "$(dirname "$0")/../.." && exec "${HAND_PY:-$HOME/.argonia/venv/bin/python}" -m tools.ingame.wait "$@"; }
# hand.sh aerial <place>...: each place seen whole from the air (tools/ingame/aerial.py)
[ "${1:-}" = aerial ] && [ $# -ge 2 ] && { shift; cd "$(dirname "$0")/../.." && exec "${HAND_PY:-$HOME/.argonia/venv/bin/python}" -m tools.ingame.aerial "$@"; }
# hand.sh topics <label> [--steps N] [--opened]: a person's whole topic list, top to bottom, a still a step (tools/ingame/topics.py)
[ "${1:-}" = topics ] && [ $# -ge 2 ] && { shift; cd "$(dirname "$0")/../.." && exec "${HAND_PY:-$HOME/.argonia/venv/bin/python}" -m tools.ingame.topics "$@"; }
# hand.sh stand <label> --at '<console line to one spot>' --face <deg>[,<deg>...]: the mechanics of ONE stand in one
# call (move there, settle, face each planned heading, a still at each), since no judgement falls between them. One
# stand only: a second coc or player.setpos group, or more than four headings, is refused. The walker reads the
# stills and reasons before its next call (place-walk, "One call, one stand").
if [ "${1:-}" = stand ]; then
  [ $# -eq 6 ] && [ "$3" = --at ] && [ "$5" = --face ] || { echo "usage: hand.sh stand <label> --at '<console line>' --face <deg>[,<deg>...]" >&2; exit 2; }
  lab=$2; at=$4; IFS=, read -ra hd <<<"$6"
  nc=$(grep -oiE '(^|\|)[[:space:]]*coc[[:space:]]' <<<"$at" | wc -l || true); nx=$(grep -oiE 'setpos[[:space:]]+x' <<<"$at" | wc -l || true)
  if [ $((nc + nx)) -gt 1 ] || [ "${#hd[@]}" -gt 4 ] || [ "${#hd[@]}" -lt 1 ]; then
    echo "hand.sh stand: one stand a call (got $nc coc, $nx setpos x, ${#hd[@]} headings; at most 4 headings): refused" >&2; exit 2
  fi
  for h in "${hd[@]}"; do [[ $h =~ ^-?[0-9]+(\.[0-9]+)?$ ]] || { echo "hand.sh stand: heading '$h' is not a number" >&2; exit 2; }; done
  "$0" "$lab-h${hd[0]}" -Console "$at|player.setangle z ${hd[0]}" | tail -1
  for h in "${hd[@]:1}"; do "$0" "$lab-h$h" -Console "player.setangle z $h" | tail -1; done
  exit 0
fi
[ "${1:-}" = door ] && [ $# -ge 3 ] && { [ "$2" = --by-play ] || [ "${2#-}" = "$2" ]; } && { shift; exec "$(dirname "$0")/door.sh" "$@"; }   # hand.sh door: a door used as a player does
# a still whose state shows a game menu open and the console closed
park_needed() { grep -q '"menu": true' "$1" 2>/dev/null && ! grep -q '"console": true' "$1" 2>/dev/null; }
# a still whose state shows the console or any game menu open: nothing is sent to the game behind it (a view=first in
# a dialogue closes it and swallows the topic picked)
menu_open() { grep -qE '"(menu|console)": true' "$1" 2>/dev/null; }
# a still whose state shows the dialogue or the map open, where the mouse turns the camera (pitch 90 onto the player's
# own body) or drags the map: no mouse move is made after the call. A plugin too old to say which menu is open
# (no "dialogue" field) counts as one, since a talk is the likeliest menu a walk leaves open
mouse_steers() { grep -qE '"(dialogue|map)": true' "$1" 2>/dev/null || ! grep -q '"dialogue":' "$1" 2>/dev/null; }
here=$(cd "$(dirname "$0")/../.." && pwd); run="${HAND_RUN:-$here/infra/gpu-box/run.sh}"
label=$1; shift
# a walk being filmed (tools/ingame/walkfilm.py) gets this move in its log, so the cut keeps it
wf=${ARGONIA_STILLS:-$HOME/.argonia/state/ingame-check}/walkfilm
# a move that opens the console says so, and every move logs its end: the cut leaves each console use out by itself,
# to a settle after its end (walkfilm console_spans), with no mark of the walker's
con=false; case " $* " in *" -Console "*|*" -KeepConsole "*|*TILDE*) con=true ;; esac
if [ -s "$wf/current" ]; then
  wlog="$wf/$(cat "$wf/current")/log.jsonl"
  trap 'printf '"'"'{"t": %s, "kind": "move-end", "label": "%s"}\n'"'"' "$(date +%s.%3N)" "${label//\"/}" >> "$wlog" 2>/dev/null || true' EXIT
fi
[ -s "$wf/current" ] && printf '{"t": %s, "kind": "move", "label": "%s", "console": %s}\n' "$(date +%s.%3N)" "${label//\"/}" "$con" \
  >> "$wf/$(cat "$wf/current")/log.jsonl" || true
# One remote call a move (infra/gpu-box/hand_move.ps1): the stream check (a person connected, Sunshine or DCV client,
# not the traffic test: this tool's own stills trip that), the desktop job running hand.ps1, the still and its side
# file, and the build the game holds (the places plugin's, the world file's and the proof plugin's sha256 as the running game's Data has
# them, read once per game session on the machine and written in the sidecar as `stamp`: the only source of a build
# hash for the fault ledger, tools/ingame/faults.py). A machine without hand_move.ps1 is sent it once.
[ "${HAND_PUT:-0}" = 1 ] && "$run" put "$here/infra/gpu-box/hand.ps1" "$here/infra/gpu-box/hand_move.ps1" C:/argonia/infra/ >/dev/null
dir=${HAND_DIR:-$HOME/.argonia/state/ingame-check}; mkdir -p "$dir"
# a jump (coc, cow, moveto) made while the player's collision is off crashes the game as the new area's bodies settle
# (three of three, 2026-12-28; ten of ten clean with it on), so it is refused until the walker sends tcl again
tcl=0; [ -e "$dir/.tcl-off" ] && tcl=1
prev=; for a in "$@"; do
  if [ "$prev" = -Console ]; then
    while IFS= read -r cl; do
      case "$(tr 'A-Z' 'a-z' <<<"$cl" | xargs 2>/dev/null)" in
        tcl) tcl=$((1 - tcl)) ;;
        coc\ *|cow\ *|centeroncell\ *|centeronworld\ *|player.moveto\ *)
          [ $tcl = 0 ] || { echo "hand.sh: collision is off (tcl): a jump now crashes the game; send tcl first: refused" >&2; exit 2; } ;;
      esac
    done < <(tr '|' '\n' <<<"$a")
  fi
  prev=$a
done
if [ $tcl = 1 ]; then : > "$dir/.tcl-off"; else rm -f "$dir/.tcl-off"; fi
q=""; for a in "$@"; do case "$a" in -[A-Z]*) q+=" $a" ;; *) q+=" '${a//\'/\'\'}'" ;; esac; done
b64=$(printf '%s' "$q" | base64 -w0)
move() { "$run" ps "& C:\\argonia\\infra\\hand_move.ps1 -A '$b64' -WaitS ${DESKTOP_WAIT:-240}" | tr -d '\r'; }
out=$(move || true)
if ! grep -q '^HANDMOVE$' <<<"$out"; then
  "$run" put "$here/infra/gpu-box/hand.ps1" "$here/infra/gpu-box/hand_move.ps1" C:/argonia/infra/ >/dev/null; out=$(move || true)
fi
c=$(sed -n 's/^STREAMING //p' <<<"$out")
[ -n "$c" ] && { echo "owner is streaming ($c): refused" >&2; exit 3; }
sed -n 's/^LOG //p' <<<"$out"
# hand.ps1 stopped before its still (an unknown key, a terminating error): its log says why; nothing empty is kept
if ! grep -q '^JPG ' <<<"$out"; then
  { echo "hand.sh: no still came back from the machine; its log:"; sed -n 's/^LOG /  /p' <<<"$out"; } >&2; exit 1
fi
# one past the highest number held, so a still deleted for a retake never has its number reused
last=$(ls "$dir" 2>/dev/null | sed -n 's/^\([0-9][0-9]*\)-.*\.[pj][np]g$/\1/p' | sort -n | tail -1)
# a number no other still holds, claimed with noclobber (walk 128: 17718 was held by two stills of two writers)
for k in $(seq $(( 10#${last:-0} + 1 )) $(( 10#${last:-0} + 200 ))); do
  n=$(printf '%03d' "$k"); compgen -G "$dir/$n-*" >/dev/null && continue
  (set -C; : > "$dir/$n-$label.jpg") 2>/dev/null && break
done
sed -n 's/^JPG //p' <<<"$out" | base64 -d > "$dir/$n-$label.jpg"
sed -n 's/^JSON //p' <<<"$out" | base64 -d > "$dir/$n-$label.answer"
hs=$(sed -n 's/^STAMP //p' <<<"$out" | tr 'A-Z' 'a-z')
hp=$(printf '%s\n' "$hs" | sed -n 's/^argonianwplaces\.esp \([0-9a-f]\{64\}\)$/\1/p' | tail -1)
hw=$(printf '%s\n' "$hs" | sed -n 's/^argonianewworld\.esm \([0-9a-f]\{64\}\)$/\1/p' | tail -1)
hg=$(printf '%s\n' "$hs" | sed -n 's/^argoniaprovingground\.esp \([0-9a-f]\{64\}\)$/\1/p' | tail -1)
# the view the walker last asked for (view=third / view=first in a -Cmd), so a third-person still it asked for stands
case "$q" in *view=third*) echo third > "$dir/.view" ;; *view=first*) echo first > "$dir/.view" ;; esac
vw=(); [ -s "$wf/current" ] && vw+=(--walk); [ "$(cat "$dir/.view" 2>/dev/null)" = third ] && vw+=(--third-asked)
(cd "$here" && "${HAND_PY:-$HOME/.argonia/venv/bin/python}" -m tools.ingame.state "$dir/$n-$label.jpg" "$dir/$n-$label.answer" --plugin "$hp" --world "$hw" --proof "$hg" "${vw[@]}" >&2)
rm -f "$dir/$n-$label.answer"
# a scene still changing after its wait (things fading in, or rain and leaves past the match): the last frame is kept
# under an -unsettled name, never lost, and said loudly
if grep -q '"refused": "[^"]*still changing' "$dir/$n-$label.json" 2>/dev/null; then
  mv "$dir/$n-$label.jpg" "$dir/$n-$label-unsettled.jpg"; mv "$dir/$n-$label.json" "$dir/$n-$label-unsettled.json"
  echo "UNSETTLED STILL: the scene was still changing after the wait; the last frame is kept as $dir/$n-$label-unsettled.jpg: look at it, and take it again if things are see-through" >&2
  echo "$dir/$n-$label-unsettled.jpg"; exit 0
fi
# the camera inside the player's own head (a dialogue or a barter menu closed leaves it there: still 13845, camera
# to head 1.6, true first person 4.8): true first person put back and the still taken again once, where it stands
if [ -z "${HAND_HEAD_RETRY:-}" ] && menu_open "$dir/$n-$label.json" \
   && grep -q "camera sits inside the player's own head" "$dir/$n-$label.json" 2>/dev/null; then
  echo "HEAD IN VIEW after $label with a menu open: no retry (hand.sh first would close the menu); close it, then hand.sh first" >&2
elif [ -z "${HAND_HEAD_RETRY:-}" ] && grep -q "camera sits inside the player's own head" "$dir/$n-$label.json" 2>/dev/null; then
  echo "HEAD IN VIEW after $label: true first person put back (hand.sh first), the still taken again" >&2
  # the first-person step's own stills never call it again (2026-12-10 22:19: with the game down it nested itself five
  # deep for 13 minutes): it runs with the retry already spent
  HAND_HEAD_RETRY=1 "$0" first >&2 && exec env HAND_HEAD_RETRY=1 "$0" "$label-again"
fi
# a filmed walk with a game menu left open (talk, trade, a book): the menu's own pointer is pushed into the corner, so
# the film never shows it over what the menu says (the recorder never draws the Windows cursor: ddagrab draw_mouse=0)
# the dialogue and the map are left alone: there the mouse turns the camera or drags the map
if [ -s "$wf/current" ] && [ "${label%-park}" = "$label" ] && park_needed "$dir/$n-$label.json" \
   && ! mouse_steers "$dir/$n-$label.json"; then
  "$0" "$label-park" -Mouse park >/dev/null 2>&1 || echo "hand.sh: the menu pointer could not be parked" >&2
fi
echo "$dir/$n-$label.jpg"
