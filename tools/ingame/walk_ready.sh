#!/usr/bin/env bash
# The play machine from stopped (or idle) to a loaded game ready for an agent's walk by hand (docs/design/agent-walks.md).
#   walk_ready.sh [--coc ANWHelstrom]     into the world by the console from the main menu, as the deploy's start proof
#   walk_ready.sh --new-game              stop at the main menu, no coc; the walker navigates every menu by hand
#   walk_ready.sh --new-game --proof      the proving ground's block proof: the stations plugin and the recorder copied
#                                         too (proof_plugin.sh), then stops at the main menu as --new-game does
#   walk_ready.sh --keep ...              opt in: when the game is already running on the very build this tree asks for
#                                         (tools/ingame/keep_check.py: the game's stamped plugin sha against out/places/plugin),
#                                         skip the kill and the new game and only refresh the state read, printing "kept: ...".
#                                         Refused with --new-game --proof, or when the build differs or no game runs: it then
#                                         starts as usual and says why. A kept game has been loaded: never use it for a walk
#                                         that needs an engine save (ArgoniaCore blocks saves after a load).
# Refuses unless `run.sh streaming` says idle or stopped. It chains existing hand actions only: start the machine, stage
# the hand plugin (hand_plugin.sh), start the New World card with the hand plugin copied (stack.py menu --hand, the game
# kept running), into the world, then one still whose caption (tools/ingame/state.py) is printed. It drives no route
# and judges nothing. The machine stops itself when idle; stop it yourself when the walk is done (run.sh stop).
set -euo pipefail
here=$(cd "$(dirname "$0")/../.." && pwd); gpu="$here/infra/gpu-box"; run="${HAND_RUN:-$gpu/run.sh}"
coc=ANWHelstrom; new=0; name=Walker; proof=; keep=0
while [ $# -gt 0 ]; do case "$1" in
  --coc) coc=$2; shift 2 ;; --new-game) new=1; shift ;; --name) name=$2; shift 2 ;; --proof) proof=--proof; shift ;; --keep) keep=1; shift ;;
  *) sed -n '2,4p' "$0"; exit 2 ;; esac; done
s=$("$run" streaming)
if [ $keep = 1 ]; then
  case "$s" in idle) ;; *) keep=0; echo "walk_ready: --keep not used: the machine is $s, not idle with a game" >&2 ;; esac
fi
if [ $keep = 1 ]; then
  running=0; [ -n "$("$run" ps 'if (Get-Process SkyrimSE -EA SilentlyContinue) { "yes" }' | tr -d '\r')" ] && running=1
  # a still only of a running game: with the game down there is nothing to read, and the start below follows
  side=; [ $running = 1 ] && { side=$("$here/tools/ingame/hand.sh" clear -Settle 1 2>/dev/null | tail -1 | sed 's/jpg$/json/') || side=; }
  if why=$(python3 "$here/tools/ingame/keep_check.py" $running "${side:-/nonexistent}" "$here/out/places/plugin/ArgoniaNWPlaces.esp" $new $([ -n "$proof" ] && echo 1 || echo 0)); then
    echo "kept: the running game on build $why (no new game)"
    "$here/tools/ingame/hand.sh" first
    exit 0
  fi
  echo "walk_ready: --keep not used: ${why#NO: }; starting as usual" >&2
fi
case "$s" in idle|stopped) ;; *) echo "walk_ready: the play machine is $s: refused (only idle or stopped)" >&2; exit 3 ;; esac
"$run" up >/dev/null
# a running game holds the staged plugin (copied by hard link): it is closed first; the start below restarts it anyway
"$run" ps 'Get-Process SkyrimSE, skse64_loader -EA SilentlyContinue | Stop-Process -Force; Start-Sleep 3' >/dev/null
rm -f "${HAND_DIR:-$HOME/.argonia/state/ingame-check}/.tcl-off"   # a game just started has collision on (hand.sh)
"$gpu/hand_plugin.sh"
[ -z "$proof" ] || "$gpu/proof_plugin.sh"
# the machine-side scripts as this tree has them (the -Hand switch, the hand actions), and no command left from a past
# walk for the plugin to apply at the start
"$run" put "$gpu/stack.ps1" "$gpu/hand.ps1" C:/argonia/infra/ >/dev/null
"$run" ps 'Remove-Item C:\argonia\logs\hand-cmd.txt, C:\argonia\logs\hand-state.json -EA SilentlyContinue; New-Item -ItemType Directory -Force C:\argonia\logs | Out-Null' >/dev/null
hand() { "$here/tools/ingame/hand.sh" "$@" >/dev/null; }
if [ $new = 0 ]; then
  ARGONIA_KEEP=1 python3 "$gpu/stack.py" menu --world NewWorld --hand $proof --coc "$coc" | grep -E "OK|FAILED|STANDING|IN-WORLD|POPUP|CRASH" || true
else
  # a new game: the tool brings the game up to its main menu and stops there; every menu is the walker's, by hand
  # (hand.sh, a still after each press), never a key press of this tool (owner, 2026-12-16)
  ARGONIA_KEEP=1 python3 "$gpu/stack.py" menu --world NewWorld --hand $proof | grep -E "OK|FAILED|POPUP|CRASH" || true
  for i in $(seq 1 30); do
    st=$("$here/tools/ingame/hand.sh" ng-wait -Settle 1 2>/dev/null | tail -1 | sed 's/jpg$/json/')
    [ -n "$st" ] && "$HOME/.argonia/venv/bin/python" -c 'import json,sys; s=json.load(open(sys.argv[1])).get("state") or {}; sys.exit(0 if s.get("menu") is True else 1)' "$st" && break
    [ "$i" = 30 ] && { echo "walk_ready: the hand plugin never reported the main menu" >&2; exit 1; }
  done
  echo "walk_ready: AT THE MAIN MENU (name '$name' is yours to type). The walker now takes a still (hand.sh menu-look), reads the entries and presses each key by hand with a still after each: New, the confirm, the race menu, the name; never Continue or Load. A new game reads days passed under 1; a loaded save means quit to the menu and start again."
  [ -z "$proof" ] || echo "walk_ready: proof: after the name, take the player to the proving ground by hand (console: coc anwprovingground)."
  exit 0
fi
# the start leaves the console or a menu open (the start proof's typing): the console closed by its own key, a menu by
# Tab (Escape would open the pause menu), until the plugin reports neither
which_open() { "$HOME/.argonia/venv/bin/python" -c 'import json,sys; s=json.load(open(sys.argv[1])).get("state") or {}; print("TILDE" if s.get("console") else "TAB" if s.get("menu") else "")' "$1"; }
key=$(which_open "$("$here/tools/ingame/hand.sh" clear -Settle 1 2>/dev/null | tail -1 | sed 's/jpg$/json/')")
for i in 1 2 3 4 5 6; do
  [ -n "$key" ] || break
  key=$(which_open "$("$here/tools/ingame/hand.sh" clear -Keys "$key" -Settle 1 2>/dev/null | tail -1 | sed 's/jpg$/json/')")
done
# god mode: a fall or a creature never ends the walk in a reload (a reload refuses every engine save after it)
"$here/tools/ingame/hand.sh" god -Console 'tgm' >/dev/null
# true first person, sent again until the game shows it; a new game's name box (asked later by the opening's first
# speaker) holds it off: the walker runs `hand.sh first` once that box has closed
if ! "$here/tools/ingame/hand.sh" first; then
  echo "walk_ready: not yet in true first person; once the name box has closed, run tools/ingame/hand.sh first" >&2
fi
