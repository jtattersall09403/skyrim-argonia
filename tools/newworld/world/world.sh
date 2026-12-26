#!/usr/bin/env bash
# The world file's own steps: ArgoniaNewWorld.esm from the shards under out/newworld/plugin, its map data, its check
# and its upload. tools/newworld/edit.sh write runs them as its `esm` and `upload` stages, after the stages that write
# the shards; the order of the steps, their keys and its checks are tools/newworld/worldfile.py's, and the recipe
# is the skill world-build.
#   world.sh write    the ESM from land/ (a ground patch's row of patch/land/ over the base's), tex/ (a road paint patch's row of patch/tex/ over the base's), cells.json, atmosphere.json, refs/<producer>/, ecology/ and navmesh/
#                     (ArgoniaPlugin `newworld write`); skipped when the stamp ArgoniaNewWorld.json holds this key.
#                     Every record's form id that is not placed by formula is its name's in the registry
#                     newworld/sources/world_formids.json: a new name is added there, and the file is then committed
#                     A reference no layer numbers (mist, road pieces, verges, waves, the isles' far copies) has the number it was
#                     first given (ref-ids.json beside the file, StableIds.cs): one taken out or put in renumbers no other
#                     The key ends with NW_STAGE_KEY when the writing sets it (the digest of everything its stage
#                     reads): the file is then written anew unless it was written for that very key
#   world.sh map      the map data of map/ applied when the ESM lacks it (`nwmap apply`), then read back -> map-check.txt
#   world.sh isles    the three worldspaces (docs/design/worldspaces.md): `tools.newworld.worldspaces plan`, then
#                     `newworld worldspaces apply` on the mapped file and its proof -> worldspaces-check.txt
#   world.sh check    the file read back (`newworld check`: cells, height error, seams, overflow, water, the start
#                     marker) -> check.txt (the same bytes for the same file: the time it took is left out)
#   world.sh upload   the ESM, its stamp, check.txt, the land manifest and the numbers its references were given (ref-ids.json) -> s3://argonia-private-050977237313/nw/plugin/<build id>/
# Masters: Skyrim.esm, Update.esm, Black Marsh.esm; records of asset-only mods are copied as ours (ForeignCopy.cs).
# Out: out/newworld/plugin/ (never git). Env: ARGONIA_GAME_ROOT (default ~/games/skyrimse) for Data;
# NW_REF_PRODUCERS (default all) limits the refs written; NW_UPLOAD=0 skips the upload.
set -euo pipefail
repo=$(cd "$(dirname "$0")/../../.." && pwd); cd "$repo"
[ $# -gt 0 ] || { echo "usage: world.sh write|map|isles|check|upload" >&2; exit 2; }
export DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
py=$(ls "$HOME/.argonia/venv/bin/python" 2>/dev/null || command -v python3)
data="${ARGONIA_GAME_ROOT:-$HOME/games/skyrimse}/Data"
out=out/newworld/plugin; esm=$out/ArgoniaNewWorld.esm; man=$out/land/manifest.json; stamp=$out/ArgoniaNewWorld.json
formids=newworld/sources/world_formids.json
bin=out/tools/ArgoniaPlugin
plugin() { dotnet "$bin/ArgoniaPlugin.dll" "$@"; }
# one writer of the ESM at a time: a pid file checked with kill -0 (no flock); a second writer refuses
writer() {
  mkdir -p "$out"; pidf="$out/world.sh.pid"
  if [ -f "$pidf" ] && kill -0 "$(cat "$pidf")" 2>/dev/null; then
    echo "world.sh: another run (pid $(cat "$pidf")) is writing $out; wait for it (tooling/job_guard.sh status)" >&2; exit 2
  fi
  echo $$ > "$pidf"; trap 'rm -f "$pidf"' EXIT
}
# the ESM's key: the land's key, the producers written, the shards' and specs' bytes, the writer's code, the navmesh
esm_key() {
  key=$("$py" -c 'import json,sys; print(json.load(open(sys.argv[1]))["key"])' "$man")
  key="$key:${NW_REF_PRODUCERS:-all}:$(cat "$out/tex/manifest.json" "$out/cells.json" "$out/atmosphere.json" $(find "$out/refs" "$out/ecology" "$out/dressing" -name '*.jsonl' 2>/dev/null | sort) $(ls "$out"/ecology/actors.json "$out"/smithing/records.json "$out"/patch/land/* "$out"/patch/tex/* 2>/dev/null) | sha256sum | cut -c1-16)"
  codekey=$(cat tools/ArgoniaPlugin/NewWorld.cs tools/ArgoniaPlugin/WaterBlend.cs tools/ArgoniaPlugin/ForeignCopy.cs tools/ArgoniaPlugin/ItemLadder.cs tools/ArgoniaPlugin/FormIds.cs tools/ArgoniaPlugin/StableIds.cs tools/ArgoniaPlugin/NewWorldNavmesh.cs tools/ArgoniaPlugin/NewWorldAtmosphere.cs tools/ArgoniaPlugin/NewWorldTravel.cs tools/ArgoniaPlugin/NewWorldMusic.cs tools/ArgoniaPlugin/NewWorldWorldspaces.cs tools/newworld/world/world.sh $(ls tools/ArgoniaPlugin/NewWorldMap.cs "$out"/map/*.json 2>/dev/null) tools/newworld/worldspaces.py newworld/sources/worldspaces.json newworld/sources/travel/menu.json newworld/sources/music/records.json newworld/sources/music/pieces.json newworld/sources/atmosphere/regions.json tools/newworld/idspace.py $(ls "$out"/navmesh/navi.json "$out"/navmesh/navm/cy*.jsonl.gz 2>/dev/null) | sha256sum | cut -c1-16)
  [ -z "${NW_STAGE_KEY:-}" ] || codekey="$codekey:$NW_STAGE_KEY"
}
esm_current() { [ -f "$esm" ] && [ -f "$stamp" ] && grep -q "\"key\": \"$key:$codekey\"" "$stamp"; }
case "$1" in
  write)
    writer
    mkdir -p "$HOME/.argonia"; flock -o "$HOME/.argonia/dotnet-build.lock" dotnet build -c Release -o "$bin" tools/ArgoniaPlugin -v q -nologo >/dev/null  # the one lock every ArgoniaPlugin build takes (verify.py dump)
    esm_key
    if esm_current; then
      echo "esm current ($key)"
    else
      # one write: the map step and the worldspaces split are applied in memory before it (the map and isles steps
      # below then find the file applied and only prove it); the mapped file before the split goes to .before-worldspaces
      # for the split's proof
      "$py" -m tools.newworld.worldspaces plan
      fold=(--map="$out/map")
      if [ -f "$out/worldspaces.json" ] && "$py" -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1])).get("split", True) else 1)' "$out/worldspaces.json"; then
        boxes=$("$py" -c 'import sys; from pathlib import Path; from tools.newworld.border import write_boxes; print(write_boxes(Path(sys.argv[1])))' "$out")
        fold+=(--isles="$out/worldspaces.json" --before="$out/.before-worldspaces/ArgoniaNewWorld.esm" --boxes="$boxes")
      fi
      t0=$(date +%s.%N)
      plugin newworld write "$man" "$data" "$esm" "$formids" "${fold[@]}"
      t1=$(date +%s.%N)
      "$py" -c 'import json,sys,os; k,e,t=sys.argv[1:4]; json.dump({"key":k,"esm":e,"bytes":os.path.getsize(e),"write_s":round(float(t),1)},open(sys.argv[4],"w"),indent=1)' \
        "$key:$codekey" "$esm" "$(echo "$t1 - $t0" | bc)" "$stamp.tmp"
      mv "$stamp.tmp" "$stamp"
    fi ;;
  map)
    writer
    # a file the worldspaces step has split was mapped and checked before it: its markers now stand in three worlds
    # (a plan left from the build before, made while the origin was the map's own, is unsplit: nothing to test)
    if [ -f "$out/worldspaces.json" ] && "$py" -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1])).get("split", True) else 1)' "$out/worldspaces.json" \
       && plugin newworld worldspaces applied "$esm" "$out/worldspaces.json"; then
      b="$out/.before-worldspaces/ArgoniaNewWorld.esm"   # the write's mapped file before its split: the map's proof
      if [ -f "$b" ]; then plugin nwmap check "$b" "$out/map" | tee "$out/map-check.txt"; exit "${PIPESTATUS[0]}"; fi
      echo "map: applied before the worldspaces step (map-check.txt is that read-back)"; exit 0; fi
    plugin nwmap check "$esm" "$out/map" >/dev/null || plugin nwmap apply "$esm" "$out/map" "$data"
    plugin nwmap check "$esm" "$out/map" | tee "$out/map-check.txt" ;;
  isles)
    # the three worldspaces (docs/design/worldspaces.md): the plan from newworld/sources/worldspaces.json, then the
    # relabel step on the mapped file, proved against the file before it; a split file is left as it is
    writer
    "$py" -m tools.newworld.worldspaces plan
    if ! "$py" -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1])).get("split", True) else 1)' "$out/worldspaces.json"; then
      echo "isles: one worldspace while the origin is the map's own; the file is left as it is" | tee "$out/worldspaces-check.txt"
    elif plugin newworld worldspaces applied "$esm" "$out/worldspaces.json"; then
      b="$out/.before-worldspaces/ArgoniaNewWorld.esm"
      if [ -f "$b" ]; then     # split in the write: proved here against the write's mapped file before the split
        if plugin newworld worldspaces check "$esm" "$out/worldspaces.json" "$b" > "$out/worldspaces-check.txt" &&
           "$py" -m tools.newworld.worldspaces others "$b" "$esm" >> "$out/worldspaces-check.txt"; then
          cat "$out/worldspaces-check.txt"; rm -rf "$out/.before-worldspaces"
        else
          cat "$out/worldspaces-check.txt" 2>/dev/null || true; rm -f "$stamp"; echo "isles: FAIL (the write's split; its stamp dropped, so the write runs again)" >&2; exit 1
        fi
      else
        echo "isles: applied"
      fi
    else
      mkdir -p "$out/.before-worldspaces"; cp "$esm" "$out/.before-worldspaces/ArgoniaNewWorld.esm"
      b="$out/.before-worldspaces/ArgoniaNewWorld.esm"
      # a step that fails or does not prove puts the file back as it was, so a rerun applies it again
      # the writer lists each border in its cells too, as it holds the world (the border stage then finds nothing to do)
      boxes=$("$py" -c 'import sys; from pathlib import Path; from tools.newworld.border import write_boxes; print(write_boxes(Path(sys.argv[1])))' "$out")
      if plugin newworld worldspaces apply "$esm" "$out/worldspaces.json" "$out/map" "$data" "$formids" "--boxes=$boxes" &&
         plugin newworld worldspaces check "$esm" "$out/worldspaces.json" "$b" > "$out/worldspaces-check.txt" &&
         "$py" -m tools.newworld.worldspaces others "$b" "$esm" >> "$out/worldspaces-check.txt"; then
        cat "$out/worldspaces-check.txt"; rm -rf "$out/.before-worldspaces"
      else
        cat "$out/worldspaces-check.txt" 2>/dev/null || true; mv "$b" "$esm"; echo "isles: FAIL, the file is put back" >&2; exit 1
      fi
    fi ;;
  check)
    plugin newworld check "$esm" "$man" "$data" | sed -E 's/^( *(PASS|FAIL)) in [0-9.]+ s$/\1/' | tee "$out/check.txt" ;;
  upload)
    [ "${NW_UPLOAD:-1}" = 1 ] || { echo "upload skipped (NW_UPLOAD=0)"; exit 0; }
    id=$("$py" -c 'import json,sys; print(json.load(open(sys.argv[1]))["build_id"])' "$man")
    for f in "$esm" "$stamp" "$out/check.txt" "$man" "$out/ref-ids.json"; do aws s3 cp --only-show-errors "$f" "s3://argonia-private-050977237313/nw/plugin/$id/"; done
    echo "uploaded to s3://argonia-private-050977237313/nw/plugin/$id/" ;;
  *) echo "usage: world.sh [write|map|isles|check|upload]" >&2; exit 2 ;;
esac
