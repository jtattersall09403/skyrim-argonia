#!/usr/bin/env bash
# The agents' hand plugin (skse/ArgoniaHandState) onto the play machine: built for Windows by skse_build.sh when the
# machine's last build is not of this tree's skse/, then staged as C:\argonia\ours\derived-hand\argonia-hand\, the
# folder `stack.ps1 on -Hand` lays over the profile. Without -Hand (the owner's cards) `on` takes it off again, so his
# game never holds it. Run by deploy.sh and by tools/ingame/walk_ready.sh; the machine must be up.
#   hand_plugin.sh            prints "hand plugin: staged (<tree>)"; exit 1 when the build fails
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../.." && pwd)
run="${HAND_RUN:-$here/run.sh}"
want="$(cd "$repo" && git rev-parse HEAD:skse):windows-dev"
have=$("$run" ps 'Get-Content C:\argonia\skse\out\windows-dev\skse.stamp -EA SilentlyContinue' 2>/dev/null | tr -d '\r\n ' || true)
dll='C:\argonia\skse\out\windows-dev\hand\SKSE\Plugins\ArgoniaHandState.dll'
if [ "$have" != "$want" ]; then
  echo "hand plugin: the machine's build is ${have:-none}, this tree's $want: building"
  "${HAND_BUILD:-$here/skse_build.sh}" build >/dev/null || { echo "hand plugin: skse_build.sh build failed" >&2; exit 1; }
fi
"$run" ps "\$to='C:\\argonia\\ours\\derived-hand\\argonia-hand\\SKSE\\Plugins'; if (-not (Test-Path '$dll')) { 'no built DLL'; exit 1 }; New-Item -ItemType Directory -Force \$to | Out-Null; Copy-Item '$dll' \$to -Force" >/dev/null \
  || { echo "hand plugin: no $dll after the build" >&2; exit 1; }
echo "hand plugin: staged (${want%%:*})"
