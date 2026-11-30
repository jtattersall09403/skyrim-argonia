#!/usr/bin/env bash
# The place layer onto the game machine's NewWorld profile (docs/design/place-studio.md, Build): the plugin
# out/places/plugin/ArgoniaNWPlaces.esp (over ArgoniaNewWorld.esm, which lod.sh send lays), its SEQ file (the boatman's
# dialogue quest is Start Game Enabled: the engine starts the quests a SEQ lists before a new game's first frame, as
# Argonia.seq does for Argonia.esp) and the compiled scripts it names (TIF_ARG_BoatTravel.pex, TIF_ARG_NoSurrender.pex, compiled with the rest
# of papyrus/ by records_jobs.sh papyrus into out/gpu/papyrus), then stack.ps1 -World NewWorld on.
#   places_deploy.sh [--dry-run]   --dry-run: check and stage only (the SEQ built, every file named), nothing sent
# Refuses a place whose world records (those it stands on: tools/places/worldparts.py) are no longer
# out/newworld/plugin's world file's, or a place whose check read another
# build (PLACES_FORCE=1 overrides). Rerunnable: every file is replaced, nothing else is touched.
#   C:\argonia\ours\newworld\ArgoniaNWPlaces.esp   stack.ps1's NewWorld ours plugins (after ArgoniaNewWorld.esm)
#   C:\argonia\ours\newworld\SEQ\ArgoniaNWPlaces.seq  laid into Data\SEQ in the NewWorld profile only
#   C:\argonia\ours\scripts\TIF_ARG_*.pex  laid into Data\Scripts (deploy.sh sends all of out/gpu/papyrus too)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../.." && pwd); cd "$repo"
dry=0
for a in "$@"; do case "$a" in --dry-run) dry=1 ;; *) sed -n '2,13p' "$0"; exit 2 ;; esac; done
esp=out/places/plugin/ArgoniaNWPlaces.esp; esm=out/newworld/plugin/ArgoniaNewWorld.esm
seq=out/places/plugin/SEQ/ArgoniaNWPlaces.seq; pex=(out/gpu/papyrus/TIF_ARG_BoatTravel.pex out/gpu/papyrus/TIF_ARG_NoSurrender.pex)
[ -f "$esp" ] || { echo "no $esp: run python -m tools.places build" >&2; exit 1; }
for p in "${pex[@]}"; do [ -f "$p" ] || { echo "no $p: run infra/gpu-box/records_jobs.sh papyrus" >&2; exit 1; }; done
python3 - "$esm" "$esp" <<'PY' || [ -n "${PLACES_FORCE:-}" ]
import json, sys
sys.path.insert(0, "")
from pathlib import Path
esm, esp = Path(sys.argv[1]), Path(sys.argv[2])
b = json.loads((esp.parent / "build.json").read_text())
bad = []
from tools.places import worldparts
for pid in sorted(b.get("places") or {}):
    bad += [f"{pid}: {w}" for w in worldparts.stale(pid, esm.resolve())]
    c = Path("out/places/shards") / pid / "check.json"
    r = json.loads(c.read_text()) if c.exists() else {}
    if r.get("esp_sha256") != b.get("esp_sha256"):
        bad.append(f"{pid}: its check did not read this build: python -m tools.places check {pid}")
    else:
        red = [f"{k} {v['n']}" for k, v in sorted(r["results"].items()) if not v["ok"]]
        print(f"{pid}: {len(r['results']) - len(red)}/{len(r['results'])} checks green" + (f" (red: {', '.join(red)})" if red else ""))
if bad:
    print("\n".join(bad))
sys.exit(1 if bad else 0)
PY
# never under the owner's stream: the lay restarts the stack. It waits for the stream to end (up to 4 hours),
# re-reading every 5 minutes, unless DEPLOY_STREAM_WAITED=1 says the caller already waited.
if [ $dry = 0 ] && [ -z "${DEPLOY_STREAM_WAITED:-}" ]; then
  for _ in $(seq 48); do
    live=$(ARGONIA_PEEK=1 "$here/run.sh" ps '. C:\argonia\infra\stream-activity.ps1; (Get-StreamActivity).streaming' 2>/dev/null | tr -d '\r' | tail -1)
    [ "$live" = True ] || break
    echo "places deploy: a stream session is live; waiting for it to end"
    f=$(mktemp -u); mkfifo "$f"; read -r -t 300 <> "$f" || true; rm -f "$f"
  done
  [ "$live" = True ] && { echo "places deploy refused: the stream is still live after 4 hours" >&2; exit 3; }
fi
export DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
bin=out/tools/ArgoniaPlugin
mkdir -p "$HOME/.argonia"; flock -o "$HOME/.argonia/dotnet-build.lock" dotnet build -c Release -o "$bin" tools/ArgoniaPlugin >/dev/null
dotnet "$bin/ArgoniaPlugin.dll" seq "$esp" "$seq" || { echo "no start-game quest in $esp: no SEQ needed"; rm -f "$seq"; }
hs_py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
hs_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-hist-states"
# every person's face (tools/places/faces.py, decision 0014): each copied person's baked pair made here from the
# source person's own, a templated person drawing its template's; checked before anything is sent, so a person with
# no face, two people of one place with one face, or a record that is not its people row fails here by name
fc_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-faces"
"$hs_py" -m tools.places.faces build
"$hs_py" -m tools.places.faces check | grep -v -e '^#' | tail -40 || { echo "places deploy refused: the faces findings above" >&2; exit 1; }
echo "stage: $esp ($(stat -c %s "$esp") bytes), ${seq} ($( [ -f "$seq" ] && stat -c %s "$seq" || echo none)), ${pex[*]}"
[ $dry = 1 ] && { echo "dry run: nothing sent"; exit 0; }
run="$here/run.sh"
"$run" up
"$run" ps 'New-Item -ItemType Directory -Force C:\argonia\ours\newworld\SEQ, C:\argonia\ours\scripts, C:\argonia\infra | Out-Null' >/dev/null
"$run" put "$esp" C:/argonia/ours/newworld/ArgoniaNWPlaces.esp >/dev/null
"$run" ps 'Remove-Item C:\argonia\ours\newworld\SEQ\*.seq -Force -EA SilentlyContinue' >/dev/null
[ -f "$seq" ] && "$run" put "$seq" C:/argonia/ours/newworld/SEQ/ >/dev/null
"$run" put "${pex[@]}" C:/argonia/ours/scripts/ >/dev/null
# the Hist's sick and dead textures (tools/places/hist_states.py: made here from the player's own Hist textures,
# decision 0014), laid by stack.ps1 over every mod from ours\derived-NewWorld\argonia-hist-states
"$hs_py" -m tools.places.hist_states build
"$run" ps 'Remove-Item C:\argonia\ours\derived-NewWorld\argonia-hist-states -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory -Force C:\argonia\ours\derived-NewWorld\argonia-hist-states | Out-Null' >/dev/null
"$run" put "$hs_dir/textures" C:/argonia/ours/derived-NewWorld/argonia-hist-states/ >/dev/null
"$run" ps 'Remove-Item C:\argonia\ours\derived-NewWorld\argonia-faces -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory -Force C:\argonia\ours\derived-NewWorld\argonia-faces | Out-Null' >/dev/null
for d in meshes textures; do [ -d "$fc_dir/$d" ] && "$run" put "$fc_dir/$d" C:/argonia/ours/derived-NewWorld/argonia-faces/ >/dev/null; done
"$run" put "$here/stack.ps1" C:/argonia/infra/ >/dev/null
"$run" ps 'powershell -ExecutionPolicy Bypass -File C:\argonia\infra\stack.ps1 -World NewWorld on; if ($LASTEXITCODE) { exit $LASTEXITCODE }'
echo "PLACES DEPLOY OK"
