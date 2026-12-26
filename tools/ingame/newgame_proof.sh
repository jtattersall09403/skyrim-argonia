#!/usr/bin/env bash
# The update's new-game proof (tooling/update_play_machine.sh runs it once the game files are on the play machine):
# a new game from the main menu, Argonian at the race menu the opening opens, Done by its key (R), then the proof read
# from what the game wrote (tools/ingame/newgame_proof.py): ArgoniaNaming.log shows the name box closed and the race
# menu hidden, and two of the hand plugin's states after Done show no menu open and the hour moving. The game is quit
# after by its console, and its Papyrus log read for the scripts' backlog ("Suspended stack count"). Prints two plain lines
# and always exits 0: the update reports them, never refused for them.
#   tools/ingame/newgame_proof.sh
set -uo pipefail
here=$(cd "$(dirname "$0")/../.." && pwd); gpu=$here/infra/gpu-box; run="${HAND_RUN:-$gpu/run.sh}"
py=${HAND_PY:-$HOME/.argonia/venv/bin/python}
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
# the crash logger opens its log in Notepad, which then takes the keys meant for the game: closed with the game, before every start
quit() { "$run" ps 'Get-Process SkyrimSE, skse64_loader, notepad -EA SilentlyContinue | Stop-Process -Force; Start-Sleep 3' >/dev/null 2>&1; }
hand() { "$here/tools/ingame/hand.sh" "$@" 2>/dev/null | tail -1; }
state_of() { local still; still=$(hand "$1" -Settle "$2"); echo "${still%.jpg}.json"; }

quit
"$gpu/hand_plugin.sh" >/dev/null || { echo "A new game was not tried: the hand plugin could not be laid."; exit 0; }
"$run" put "$gpu/stack.ps1" "$gpu/hand.ps1" C:/argonia/infra/ >/dev/null
"$run" ps 'Remove-Item C:\argonia\logs\hand-cmd.txt, C:\argonia\logs\hand-state.json -EA SilentlyContinue; New-Item -ItemType Directory -Force C:\argonia\logs | Out-Null' >/dev/null
# its own start of the game, with the hand plugin laid (the update's start proof before it is a separate start): kept
mlog=${NEWGAME_MENU_LOG:-$HOME/.argonia/state/newgame-proof-menu.log}
ARGONIA_KEEP=1 python3 "$gpu/stack.py" menu --world NewWorld --hand > "$mlog" 2>&1
if ! grep -q "MAIN-MENU OK" "$mlog"; then
  why=$(grep -vE '^\s*$' "$mlog" | tail -1 | cut -c1-160)
  quit; echo "A new game was not tried: its own start of the game with the hand plugin did not reach the main menu (the update's start proof, a separate start, did); last line: ${why:-none} (log $mlog)."; exit 0
fi
# the main menu takes letter keys: S from Continue to New, Enter, Enter for "Start a new game?"; the opening opens the
# race, face and body screen on Argonian (the player's race in Argonia.esp); R is Done
hand ng-new -Keys S -Settle 2 >/dev/null
hand ng-enter -Keys ENTER -Settle 2 >/dev/null
hand ng-yes -Keys ENTER -Settle 25 >/dev/null
hand ng-done -Keys R -Settle 3 >/dev/null
first=$(state_of ng-proof-1 1)
later=$(state_of ng-proof-2 10)
"$run" ps 'Get-Content "$env:USERPROFILE\Documents\My Games\Skyrim Special Edition\SKSE\ArgoniaNaming.log" -EA SilentlyContinue' > "$tmp/naming.log" 2>/dev/null
# the game quit by its console, so its Papyrus log is written out; then the scripts' backlog read from it
hand ng-quit -Console qqq -Settle 15 >/dev/null
quit
"$run" ps 'Get-Content "$env:USERPROFILE\Documents\My Games\Skyrim Special Edition\Logs\Script\Papyrus.0.log" -EA SilentlyContinue' > "$tmp/papyrus.log" 2>/dev/null
cd "$here" && "$py" -m tools.ingame.newgame_proof "$tmp/naming.log" "$first" "$later"
"$py" -m tools.ingame.newgame_proof --papyrus "$tmp/papyrus.log"
