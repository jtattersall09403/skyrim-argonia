#!/usr/bin/env bash
# The agents' hand plugin (skse/ArgoniaHandState) onto the play machine: built for Windows by skse_build.sh (its own
# target alone, so another plugin's state never holds a walk up) when the staged copy is not of this tree's
# skse/ArgoniaHandState, then staged as C:\argonia\ours\derived-hand\argonia-hand\, the folder `stack.ps1 on -Hand`
# lays over the profile. Without -Hand (the owner's cards) `on` takes it off again, so his game never holds it.
# Run by deploy.sh and by tools/ingame/walk_ready.sh; the machine must be up.
#   hand_plugin.sh            prints "hand plugin: staged (<tree>)" or "hand plugin: current (<tree>)"; exit 1 on a failed build
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../.." && pwd)
run="${HAND_RUN:-$here/run.sh}"
to='C:\argonia\ours\derived-hand'
want=$(cd "$repo" && git rev-parse HEAD:skse/ArgoniaHandState)
have=$("$run" ps "Get-Content $to\\stamp -EA SilentlyContinue" 2>/dev/null | tr -d '\r\n ' || true)
if [ "$have" = "$want" ]; then echo "hand plugin: current ($want)"; exit 0; fi
echo "hand plugin: staged copy is ${have:-none}, this tree's $want: building"
SKSE_TARGET=ArgoniaHandState "${HAND_BUILD:-$here/skse_build.sh}" build >/dev/null \
  || { echo "hand plugin: skse_build.sh failed (C:\\argonia\\logs\\skse-build.log)" >&2; exit 1; }
dll='C:\argonia\skse\build\windows-dev\ArgoniaHandState\ArgoniaHandState.dll'
"$run" ps "if (-not (Test-Path '$dll')) { exit 1 }; New-Item -ItemType Directory -Force '$to\\argonia-hand\\SKSE\\Plugins' | Out-Null; Copy-Item '$dll' '$to\\argonia-hand\\SKSE\\Plugins\\' -Force; Set-Content -NoNewline '$to\\stamp' '$want'" >/dev/null \
  || { echo "hand plugin: no $dll after the build" >&2; exit 1; }
echo "hand plugin: staged ($want)"
