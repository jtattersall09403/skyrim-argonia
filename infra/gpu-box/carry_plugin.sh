#!/usr/bin/env bash
# The owner's playthrough carried onto a new game (docs/design/save-carry.md), on the play machine, in a walk session
# he has asked for. ArgoniaCarry (skse/ArgoniaCarry) is compiled alone (its target is never in the default build, so
# it never holds an update up) and staged in the agents' hand overlay (C:\argonia\ours\derived-hand\argonia-hand),
# which `stack.ps1 on -Hand` lays and his own cards take off again: his game never holds it. His saves are never
# written: the copy the update made (~/.argonia/carry/saves) goes into the machine's own save folder.
#   carry_plugin.sh capture   build and stage the plugin with its capture trigger; his newest save's copy put into
#                             ArgoniaMachineSaves; the walker then loads that copy and the plugin writes the state
#   carry_plugin.sh fetch     the newest state file back to ~/.argonia/carry/state.json, checked by carry.py
#   carry_plugin.sh apply     the apply file made from ~/.argonia/carry/state.json staged beside the plugin; the
#                             walker starts a new game and the plugin runs it, then saves as ArgoniaCarry-replayed
#   carry_plugin.sh log       the newest apply log back to ~/.argonia/carry/apply.log, its PASS and FAIL counted
# The machine must be up (run.sh up); CARRY_RUN and CARRY_BUILD stand in for run.sh and skse_build.sh in tests.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../.." && pwd)
run="${CARRY_RUN:-$here/run.sh}"
build="${CARRY_BUILD:-$here/skse_build.sh}"
carry="${CARRY_HOME:-$HOME/.argonia/carry}"
py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
plug='C:\argonia\ours\derived-hand\argonia-hand\SKSE\Plugins'
docs='C:\Users\Administrator\Documents\My Games\Skyrim Special Edition'
dll='C:\argonia\skse\build\windows-dev\ArgoniaCarry\ArgoniaCarry.dll'
mkdir -p "$carry"

stage_plugin() {
  SKSE_ALLOW_LIVE=1 SKSE_TARGET=ArgoniaCarry "$build" build >/dev/null \
    || { echo "carry: ArgoniaCarry did not compile (C:\\argonia\\logs\\skse-build.log); nothing staged" >&2; exit 1; }
  "$run" ps "if (-not (Test-Path '$dll')) { exit 1 }; New-Item -ItemType Directory -Force -Path '$plug\\ArgoniaCarry' | Out-Null; Copy-Item -Path '$dll' -Destination '$plug' -Force -EA Stop" >/dev/null \
    || { echo "carry: the plugin was not staged (a running game holds it?)" >&2; exit 1; }
}

case "${1:-}" in
  capture)
    save=$(ls -t "$carry"/saves/*.ess 2>/dev/null | head -1 || true)
    [ -n "$save" ] || { echo "carry: no copy of his save in $carry/saves (the update makes it: tools.savecarry.update_check)" >&2; exit 1; }
    stage_plugin
    "$run" ps "New-Item -ItemType Directory -Force -Path '$docs\\ArgoniaMachineSaves' | Out-Null; Set-Content -Path '$plug\\ArgoniaCarry\\capture' -Value ''; Remove-Item '$plug\\ArgoniaCarry\\apply.txt' -EA SilentlyContinue" >/dev/null
    "$run" put "$save" "${save%.ess}.skse" "C:/Users/Administrator/Documents/My Games/Skyrim Special Edition/ArgoniaMachineSaves/" >/dev/null
    echo "carry: staged; load $(basename "$save") from the machine's own saves (a -Hand -MachineSaves start)" ;;
  fetch)
    name=$("$run" ps "(Get-ChildItem '$docs\\ArgoniaCarry\\ArgoniaCarry-2*.json' | Sort-Object LastWriteTime | Select-Object -Last 1).Name" | tr -d '\r\n')
    [ -n "$name" ] || { echo "carry: no state file written yet" >&2; exit 1; }
    "$run" get "C:/Users/Administrator/Documents/My Games/Skyrim Special Edition/ArgoniaCarry/$name" "$carry/state.json" >/dev/null
    (cd "$repo" && "$py" -m tools.savecarry.carry check "$carry/state.json") ;;
  apply)
    (cd "$repo" && "$py" -m tools.savecarry.carry replay "$carry/state.json" --out "$carry/apply.txt")
    stage_plugin
    "$run" ps "Remove-Item '$plug\\ArgoniaCarry\\capture' -EA SilentlyContinue" >/dev/null
    "$run" put "$carry/apply.txt" "C:/argonia/ours/derived-hand/argonia-hand/SKSE/Plugins/ArgoniaCarry/" >/dev/null
    echo "carry: apply file staged ($(grep -c . "$carry/apply.txt") lines); start a new game (-Hand -MachineSaves)" ;;
  log)
    name=$("$run" ps "(Get-ChildItem '$docs\\ArgoniaCarry\\ArgoniaCarry-apply-*.log' | Sort-Object LastWriteTime | Select-Object -Last 1).Name" | tr -d '\r\n')
    [ -n "$name" ] || { echo "carry: no apply log yet" >&2; exit 1; }
    "$run" get "C:/Users/Administrator/Documents/My Games/Skyrim Special Edition/ArgoniaCarry/$name" "$carry/apply.log" >/dev/null
    echo "carry: $(grep -c '^PASS' "$carry/apply.log") read back as captured, $(grep -c '^FAIL' "$carry/apply.log") not (apply.log)" ;;
  *) sed -n '2,15p' "$0"; exit 2 ;;
esac
