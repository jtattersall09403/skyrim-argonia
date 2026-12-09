#!/usr/bin/env bash
# The agents' hand plugin (skse/ArgoniaHandState) onto the play machine: built for Windows by skse_build.sh (its own
# target alone, so another plugin's state never holds a walk up) when the staged copy is not of this tree's
# skse/ArgoniaHandState, then staged as C:\argonia\ours\derived-hand\argonia-hand\, the folder `stack.ps1 on -Hand`
# lays over the profile. Without -Hand (the owner's cards) `on` takes it off again, so his game never holds it.
# Beside it the recorded argonia-skse pack's plugins (ArgoniaDoorNames.dll, ArgoniaDodgeBuffer.dll and its ini):
# the pack is the one mods/dependencies.json records (its sha256 proved), and every staged file is proved on the
# machine by its own hash against the pack, so a bench game holds exactly what the deploy will lay and
# `--restore` (`on` without -Hand) takes them off with the hand plugin.
# Run by deploy.sh and by tools/ingame/walk_ready.sh; the machine must be up.
#   hand_plugin.sh            prints "hand plugin: staged (<tree>)" or "hand plugin: current (<tree>)"; exit 1 on a failed build
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../.." && pwd)
run="${HAND_RUN:-$here/run.sh}"
to='C:\argonia\ours\derived-hand'
py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
pack_sha=${ARGONIA_SKSE_PACK_SHA:-$("$py" -c 'import json,sys; print(next(m["sha256"] for m in json.load(open(sys.argv[1]))["mods"] if m["id"] == "argonia-skse"))' "$repo/mods/dependencies.json")}
want="$(cd "$repo" && git rev-parse HEAD:skse/ArgoniaHandState)+pack:$pack_sha"
have=$("$run" ps "Get-Content $to\\stamp -EA SilentlyContinue" 2>/dev/null | tr -d '\r\n ' || true)
if [ "$have" = "$want" ]; then echo "hand plugin: current ($want)"; exit 0; fi
# a walk session open (its record has a step not judged): nothing is built or sent to the play machine while it lasts;
# a restart inside it starts the game with what the update put there (HAND_ALLOW_BUILD=1 overrides, for the update)
if [ -n "$have" ] && [ -z "${HAND_ALLOW_BUILD:-}" ] && (cd "$repo" && "$py" -c 'import sys; sys.path.insert(0, "tooling"); import projection as P; sys.exit(0 if P.live_record(P.walk_record()) else 1)') 2>/dev/null; then
  echo "hand plugin: a walk is live: the staged copy kept ($have), nothing built or sent"; exit 0
fi
echo "hand plugin: staged copy is ${have:-none}, this tree's $want: building"
SKSE_ALLOW_LIVE=${HAND_ALLOW_BUILD:-} SKSE_TARGET=ArgoniaHandState "${HAND_BUILD:-$here/skse_build.sh}" build >/dev/null \
  || { echo "hand plugin: skse_build.sh failed (C:\\argonia\\logs\\skse-build.log)" >&2; exit 1; }
dll='C:\argonia\skse\build\windows-dev\ArgoniaHandState\ArgoniaHandState.dll'
p="$to\\argonia-hand\\SKSE\\Plugins"  # paths unquoted: they hold no spaces
# the recorded pack, proved by its row's sha256, its files' own hashes kept for the proof on the machine
tar="${ARGONIA_SKSE_PACK:-$HOME/.argonia/mods/built-argonia-skse-${pack_sha:0:12}.tar}"
[ -f "$tar" ] || "$py" "$here/stack.py" fetch --only argonia-skse >/dev/null
[ "$(sha256sum "$tar" | cut -d' ' -f1)" = "$pack_sha" ] \
  || { echo "hand plugin: $tar is not the recorded argonia-skse pack ($pack_sha)" >&2; exit 1; }
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
tar -xf "$tar" -C "$work"
files=(); proof=""
for f in "$work"/SKSE/Plugins/*; do
  n=$(basename "$f"); files+=("$f")
  proof+="if ((Get-FileHash -Algorithm SHA256 $p\\$n).Hash -ne '$(sha256sum "$f" | cut -d' ' -f1 | tr a-f A-F)') { exit 2 }; "
done
"$run" ps "if (-not (Test-Path $dll)) { exit 1 }; New-Item -ItemType Directory -Force -Path $p | Out-Null; Copy-Item -Path $dll -Destination $p -Force -EA Stop" >/dev/null \
  || { echo "hand plugin: $dll not copied (a running game holds the staged copy?)" >&2; exit 1; }
"$run" put "${files[@]}" "C:/argonia/ours/derived-hand/argonia-hand/SKSE/Plugins/" >/dev/null \
  || { echo "hand plugin: the argonia-skse pack's plugins not sent (a running game holds them?)" >&2; exit 1; }
"$run" ps "${proof}Set-Content -NoNewline -Path $to\\stamp -Value '$want'" >/dev/null \
  || { echo "hand plugin: a staged pack plugin does not match the recorded pack by hash" >&2; exit 1; }
echo "hand plugin: staged ($want)"
