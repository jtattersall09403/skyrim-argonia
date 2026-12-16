#!/usr/bin/env bash
# The play machine from stopped (or idle) to a loaded game ready for an agent's walk by hand (docs/design/agent-walks.md).
#   walk_ready.sh [--coc ANWHelstrom]     into the world by the console from the main menu, as the deploy's start proof
#   walk_ready.sh --new-game [--name Walker]   a real new game instead: New, yes, the race menu (Argonian), a name
#   walk_ready.sh --new-game --proof      the proving ground's block proof: the stations plugin and the recorder copied
#                                         too (proof_plugin.sh; the recorder records only on a new game), then the
#                                         new game taken to the proving ground (coc anwprovingground)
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
  # one state field of a fresh still ('' when the plugin has not yet reported)
  field() { "$HOME/.argonia/venv/bin/python" -c 'import json,sys; s=json.load(open(sys.argv[1])).get("state") or {}; v=s.get(sys.argv[2]); print("" if v is None else v)' "$("$here/tools/ingame/hand.sh" "$1" -Settle 1 2>/dev/null | tail -1 | sed 's/jpg$/json/')" "$2"; }
  for try in 1 2; do
  ARGONIA_KEEP=1 python3 "$gpu/stack.py" menu --world NewWorld --hand $proof | grep -E "OK|FAILED|POPUP|CRASH" || true
  # the menu's keys are pressed only once the plugin reports the main menu: a key sent before it is dropped, and the
  # Enter after it then lands on Continue and loads the last save (walkready2, 2026-12-10: no state at ng-new, the
  # game came up at day 4 in the Xanmeer)
  for i in $(seq 1 30); do [ "$(field ng-wait menu)" = True ] && break; done
  # the main menu takes letter keys, never the arrows or the mouse: S moves from Continue to New (Enter on Continue
  # loads the last save, and a loaded save refuses every engine save after it); Enter, then Enter for "Start a new
  # game?"; the race menu opens at once (no cart ride) on Argonian, the player's race in Argonia.esp; R is Done, Enter
  # is Ok on "Finish and name your character?"; the name box takes key codes; Enter accepts and the game starts
  # our start menu lists NEW first, with no Continue (walk 128, 17718-menu-look: S landed on LOAD and loaded a save):
  # the first try presses Enter on the top entry; a menu with Continue on top fails the days check below, and the
  # second try moves down to New with S
  [ "$try" = 2 ] && hand ng-new -Keys S -Settle 2
  hand ng-enter -Keys ENTER -Settle 2
  hand ng-yes -Keys ENTER -Settle 25
  # a new game starts at a third of a day; more is a loaded save: the game is started again and the menu walked again
  days=$(field ng-days days)
  if "$HOME/.argonia/venv/bin/python" -c 'import sys; sys.exit(0 if sys.argv[1] and float(sys.argv[1]) < 1 else 1)' "$days"; then break; fi
  echo "walk_ready: NEW GAME NOT STARTED: the game reads ${days:-no} days passed, a loaded save (try $try)" >&2
  [ "$try" = 2 ] && { echo "walk_ready: NEW GAME FAILED twice; the walk is not in a new game" >&2; exit 1; }
  "$run" ps 'Get-Process SkyrimSE, skse64_loader -EA SilentlyContinue | Stop-Process -Force; Start-Sleep 3' >/dev/null
  done
  # a new game opens the race, face and body screen itself (ANW_TravelGive) on Argonian, R is Done; with
  # the opening, Done closes it and the name is asked later by the opening's first speaker (ArgoniaNaming). A build
  # before that opened no menu: the console's showracemenu stands in for the opening's line, and the menu ends in
  # "Finish and name your character?" (Enter), the name box (key codes) and Enter
  menu_open() { "$HOME/.argonia/venv/bin/python" -c 'import json,sys; s=json.load(open(sys.argv[1])).get("state") or {}; print("yes" if s.get("menu") else "")' "$("$here/tools/ingame/hand.sh" "$1" -Settle 1 2>/dev/null | tail -1 | sed 's/jpg$/json/')"; }
  opened=$(menu_open ng-look)
  [ -n "$opened" ] || hand ng-menu -Console showracemenu -Settle 4
  hand ng-done -Keys R -Settle 3
  if [ -n "$(menu_open ng-asked)" ]; then
    hand ng-ok -Keys ENTER -Settle 2
    hand ng-name -Type "$name" -Settle 1
    hand ng-accept -Keys ENTER -Settle 10
  fi
  # the block proof walks at the proving ground: the recorder is armed by the new game, so the console takes the player
  # there (lower case: a capital letter in the console's text can open a mod's panel)
  if [ -n "$proof" ]; then
    hand ng-coc -Console 'coc anwprovingground' -Settle 15
  fi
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
