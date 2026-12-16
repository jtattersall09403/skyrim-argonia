#!/usr/bin/env bash
# The proving ground's block proof onto the play machine (docs/design/block-test.md, "Building it"): the stations
# plugin out/ArgoniaProvingGround.esp (plugin.sh pg-test) staged as C:\argonia\ours\proof\ArgoniaProvingGround.esp,
# and the recorder (skse/ArgoniaRecorder, built for Windows by skse_build.sh, its own target alone) with the station
# files (tools/questform/provingground/expect/*.txt) and the plugin's SEQ file (its start-game stations, whose
# dialogue a new game offers only when a SEQ names them: Seq.cs) and the tree's generic scripts (papyrus/ARG_*.psc,
# compiled by records_jobs.sh papyrus, copied over the deployed ones) staged as C:\argonia\ours\derived-proof\argonia-proof\. Only
# `stack.ps1 on -Hand -Proof` copies them (walk_ready.sh --proof); without -Proof (the owner's cards) `on` takes them
# off again, so his game never holds them. The machine must be up and no game running (the update is by hard link).
#   proof_plugin.sh     prints "proof plugin: staged (<stamp>)" or "proof plugin: current (<stamp>)"; exit 1 on a fault
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../.." && pwd)
run="${HAND_RUN:-$here/run.sh}"
# the last green stations plugin (plugin.sh pg-test keeps each under ~/.argonia/state/proof, outside any worktree)
kept="${ARGONIA_PROOF_KEPT:-$HOME/.argonia/state/proof}"
esp="${PROOF_ESP:-$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["esp"])' "$kept/latest.json" 2>/dev/null || echo "$repo/out/ArgoniaProvingGround.esp")}"
exp="$repo/tools/questform/provingground/expect"
[ -f "$esp" ] || { echo "proof plugin: $esp is missing: bash tools/ArgoniaPlugin/plugin.sh pg-test" >&2; exit 1; }
echo "proof plugin: stations plugin $esp ($(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(len(d["forms"]), "forms")' "$kept/latest.json" 2>/dev/null || echo "no kept list"))"
to='C:\argonia\ours\derived-proof'
"${HAND_PAPYRUS:-$here/records_jobs.sh}" papyrus >/dev/null \
  || { echo "proof plugin: the generic scripts not compiled (records_jobs.sh papyrus)" >&2; exit 1; }
gen=("$repo"/out/gpu/papyrus/ARG_*.pex)
want="$(cd "$repo" && git rev-parse HEAD:skse/ArgoniaRecorder)+scripts:$(cat "${gen[@]}" | sha256sum | cut -c1-12)+stack:$(sha256sum "$here/stack.ps1" | cut -c1-12)+seq+esp:$(sha256sum "$esp" | cut -c1-12)+expect:$(cat "$exp"/*.txt | sha256sum | cut -c1-12)"
have=$("$run" ps "Get-Content $to\\stamp -EA SilentlyContinue" 2>/dev/null | tr -d '\r\n ' || true)
# what the machine holds, for `proven --hand` (latest.json is only the last green pg-test, partial runs too)
staged() { python3 -c 'import json,sys; json.dump({"esp": sys.argv[1], "stamp": sys.argv[2]}, open(sys.argv[3], "w"))' "$esp" "$want" "$kept/staged.json"; }
if [ "$have" = "$want" ]; then staged; echo "proof plugin: current ($want)"; exit 0; fi
rec="$(cd "$repo" && git rev-parse HEAD:skse/ArgoniaRecorder)"
if [ "${have%%+*}" != "$rec" ]; then
  echo "proof plugin: staged recorder is ${have%%+*}, this tree's $rec: building"
  SKSE_TARGET=ArgoniaRecorder "${HAND_BUILD:-$here/skse_build.sh}" build >/dev/null \
    || { echo "proof plugin: skse_build.sh failed (C:\\argonia\\logs\\skse-build.log)" >&2; exit 1; }
fi
dll='C:\argonia\skse\build\windows-dev\ArgoniaRecorder\ArgoniaRecorder.dll'
p="$to\\argonia-proof\\SKSE\\Plugins"
# the station files are replaced whole, so a station dropped from the table leaves no file behind
"$run" ps "if (-not (Test-Path $dll)) { exit 1 }; Remove-Item -Recurse -Force $p\\ArgoniaRecorder -EA SilentlyContinue; New-Item -ItemType Directory -Force -Path $p\\ArgoniaRecorder, C:\\argonia\\ours\\proof | Out-Null; Copy-Item -Path $dll -Destination $p -Force -EA Stop" >/dev/null \
  || { echo "proof plugin: $dll not built or not copied (a running game holds the staged copy?)" >&2; exit 1; }
"$run" put "$exp"/*.txt "C:/argonia/ours/derived-proof/argonia-proof/SKSE/Plugins/ArgoniaRecorder/" >/dev/null \
  || { echo "proof plugin: the station files not sent" >&2; exit 1; }
seqd=$(mktemp -d); trap 'rm -rf "$seqd"' EXIT; seqf=$seqd/ArgoniaProvingGround.seq
(cd "$repo" && bash tools/ArgoniaPlugin/plugin.sh seq "$esp" "$seqf") >/dev/null \
  || { echo "proof plugin: the stations plugin's SEQ file not made (plugin.sh seq)" >&2; exit 1; }
"$run" ps "New-Item -ItemType Directory -Force -Path $to\\argonia-proof\\SEQ | Out-Null" >/dev/null
"$run" put "$seqf" "C:/argonia/ours/derived-proof/argonia-proof/SEQ/" >/dev/null \
  || { echo "proof plugin: the SEQ file not sent" >&2; exit 1; }
"$run" ps "Remove-Item -Recurse -Force $to\\argonia-proof\\Scripts -EA SilentlyContinue; New-Item -ItemType Directory -Force -Path $to\\argonia-proof\\Scripts | Out-Null" >/dev/null
"$run" put "${gen[@]}" "C:/argonia/ours/derived-proof/argonia-proof/Scripts/" >/dev/null \
  || { echo "proof plugin: the generic scripts not sent" >&2; exit 1; }
# the update that takes them is this tree's stack.ps1 (as bench_deploy.sh sends it): the machine's may predate the proof's
python3 "$here/stack.py" pscheck stack.ps1 >/dev/null || { echo "proof plugin: stack.ps1 does not parse" >&2; exit 1; }
"$run" put "$here/stack.ps1" C:/argonia/infra/ >/dev/null || { echo "proof plugin: stack.ps1 not sent" >&2; exit 1; }
"$run" put "$esp" C:/argonia/ours/proof/ArgoniaProvingGround.esp >/dev/null \
  || { echo "proof plugin: the stations plugin not sent (a running game holds it?)" >&2; exit 1; }
"$run" ps "if ((Get-FileHash -Algorithm SHA256 C:\\argonia\\ours\\proof\\ArgoniaProvingGround.esp).Hash -ne '$(sha256sum "$esp" | cut -d' ' -f1 | tr a-f A-F)') { exit 2 }; Set-Content -NoNewline -Path $to\\stamp -Value '$want'" >/dev/null \
  || { echo "proof plugin: the staged stations plugin is not these game files' by hash" >&2; exit 1; }
staged
echo "proof plugin: staged ($want)"
