#!/usr/bin/env bash
# The stream's virtual display on the play machine, by itself: put on once, proven, or taken off again (vdd-install.ps1).
#   infra/gpu-box/stream_display.sh      about a minute; the machine must be up. places_deploy.sh runs it as its last step
# Its last line says what became of it: "display: OK", "display: SKIPPED" or "display: OFF" with the reason. Exit 0 on OK only.
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd); run="$here/run.sh"
now=$(timeout 60 "$run" streaming 2>/dev/null | tail -1)
[ "$now" = idle ] || { echo "display: SKIPPED, the stream is in use or the machine is not up (${now:-no answer})"; exit 1; }
"$run" put "$here"/{vdd-install,vdd-boot,display}.ps1 C:/argonia/infra/ >/dev/null ||
  { echo "display: SKIPPED, the scripts could not be sent"; exit 1; }
out=$(timeout 900 "$run" ps 'powershell -ExecutionPolicy Bypass -File C:\argonia\infra\vdd-install.ps1' 2>&1); rc=$?
printf '%s\n' "$out"
grep -q '^display: ' <<<"$out" || { echo "display: OFF or unknown, the step did not finish (rc=$rc)"; exit 1; }
grep -q '^display: OK' <<<"$out"
