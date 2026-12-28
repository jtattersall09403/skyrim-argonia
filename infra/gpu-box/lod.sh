#!/usr/bin/env bash
# The new world's far landscape (distant land, far trees and buildings, far grass) and the world map. It is made once
# and then used as made; from then on only an edit changes it, and an edit makes again only the files over its own cells
# (tools/newworld/world/farland.py). lod.ps1 is the machine's half; the skill world-lod is the recipe, docs/design/lod.md
# the reference.
#   lod.sh map                 off-game: tools/newworld/world/mapdata.py build (markers.json, map.json, the .lod), then
#                              `ArgoniaPlugin nwmap apply` on out/newworld/plugin/ArgoniaNewWorld.esm and `nwmap check`
#   lod.sh tools               the tool rows of infra/gpu-box/lod-tools.json fetched, hash-checked, laid under
#                              C:\argonia\tools\<id> (never Data; sent again only when the archive changed)
#   lod.sh models              the far-off models of the heavy bases never made yet (tools/newworld/world/lodmodels.py)
#                              into out/newworld/lodmodels/
#   (send, preflight, run, survey, selftest, trial, edit, made, restore, check-made and stage with NW_LOD=1 write game files on
#   the machine or start a program there: each first asks the one stream guard (stream_guard.sh) and refuses at once,
#   exit 4, while the owner is streaming (exit 5 when the state cannot be read), never waiting; map, tools, models, keys,
#   moved, check and read-machine do neither. `run.sh streaming` prints streaming | idle | stopped.)
#   lod.sh send                the ESM to C:\argonia\ours\newworld\, the .lod, the plan files and the LOD models to
#                              C:\argonia\lod\ (each when changed)
#   lod.sh deploy              the one command of a world-file-only deploy: send, then the NewWorld profile laid
#                              (stack.ps1 -World NewWorld on, which copies the world file into the game's Data folder),
#                              then the SHA-256 of the world file read back from Data and compared with the build's
#                              (readback.sh); exit 1 when it differs. Guarded like send (exit 4 / 5).
#   lod.sh preflight           every check that needs no long step, one "FAULT ..." line each (exit 1 on any): the
#                              world file settled (edit.sh settled), the plan against the world file and the profile,
#                              tools, send and the machine's own checks (scripts parsed, tools at their hashes, disk,
#                              memory, inputs as sent, DynDOLOD's preset holding our world alone), and each step's code
#                              proven on the small world
#   lod.sh keys                what the one make is called, what of it the machine holds, and the code proven
#   THE ONE MAKE
#   lod.sh stage [step ...]    NW_LOD=1: preflight, run [steps], check, made (recorded and stored): the far landscape made,
#                              once. A stopped make is carried on by the same command, over the game files it was begun
#                              over (LOD_PLUGIN, LOD_PLACES hold them when the build has moved on). Once it is recorded,
#                              stage and run refuse. Without NW_LOD: map
#   lod.sh run [step ...]      prepare terrain roads texgen dyndolod collect (default: all, in that order) of that make;
#                              what the machine finished of it already is used
#   AN EDIT
#   lod.sh moved               the cells whose ground, paint or far things are not as the far landscape was made (reads
#                              files here only)
#   lod.sh catch-up            the far landscape and the map brought level with the game files: the plan and the far models of
#                              what is new, then edit --moved where a cell differs, and the map check. Every update of the
#                              play machine runs it, so each place built since is on the map with it
#   lod.sh edit --why "<what for>" (--moved | --cells World:x,y ... --kind ground|paint|things|road | --model <mesh> |
#              --redo <base>)  their files made again, and no other: ordered, made, laid, every other file of the far
#                              landscape proven as it was, recorded and stored. lod.sh edit resume carries a stopped one
#                              on; lod.sh edit drop gives one up that has laid nothing
#   lod.sh made                the record of a finished make written, or its writing finished (part of stage)
#   lod.sh check-made          every far file on the machine is as made or as its edit left it; exit 1 with each that is not
#   lod.sh restore             each file that is not, put back from the store, and check-made again
#   lod.sh check               the derived folder listed on the machine, then every expected terrain LOD file per level
#                              checked (mapdata.py check): out/newworld/lod/check.txt
#   lod.sh mapcheck            the files the world map draws, read back: its trees, buildings and roads (mapcheck.py; part of
#                              check)
#   THE SMALL WORLD
#   lod.sh selftest [step ...] the whole make on the small test world (tools/newworld/edit.sh small: one block of
#                              the real build as ArgoniaSmallWorld.esm) in minutes: preflight, run, check, coverage,
#                              under its own names on both machines (out/newworld-small/lod here; C:\argonia\lod-small
#                              there, with a Data folder of its own), so the game's Data, the real far landscape and the
#                              profile are never touched. Each step that ends green is recorded with its code
#                              (lodkeys.py "proof"); a step recorded for today's code and standing is skipped. `stage`
#                              refuses a step whose code was never run here. SELFTEST_STOP=<s> stops the terrain tool
#                              after <s> seconds (the test of carrying a stopped run on); `selftest pass` runs our pass
#                              over the terrain tool's standing output alone; SELFTEST_KEEP=1 leaves the small world's
#                              game folder after the run.
#   lod.sh trial               the edit proven on the small world: the world made, then edited twice by `edit`'s own code
#                              (a far thing moved on raised ground; a billboarded base made anew by TexGen and DynDOLOD),
#                              then the edited world made whole: every far file the same. Records the edit's code
#   lod.sh survey xlodgen|texgen|dyndolod   start one tool in the desktop session, dump its windows, kill it
#   PRESET=Low|Medium (default Medium) sets DynDOLOD's preset. LOD_FORCE=1 runs every machine step of an unfinished make
#   again; LOD_FORCE="texgen dyndolod" those steps.
# Run under the machine's lock (LOD is CPU- and RAM-heavy):
#   tooling/job_guard.sh run --gpu nw-lod -- infra/gpu-box/lod.sh stage
# Logs and metrics come back to out/newworld/lod/ (never committed). The machine is not stopped here.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../.." && pwd); cd "$repo"
run="$here/run.sh"
PY=$(ls "$HOME/.argonia/venv/bin/python" 2>/dev/null || command -v python3)
export DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
SMALL=${LOD_SMALL:-}; case "${1:-}" in selftest|trial) SMALL=1 ;; esac  # LOD_SMALL=1 with check or mapcheck: of the small world
if [ -n "$SMALL" ]; then
  # the small world: built here under the stage tools' own names (src), sent under the play machine's (plug)
  root=out/newworld-small; src=$root/plugin; plug=$root/play/plugin; WORLD=ArgoniaSmallWorld; ESM=$WORLD.esm
  MWORK='C:\argonia\lod-small'; MESM="$MWORK\\$ESM"; PSX="-World $WORLD -Small"; PLACES=
else
  # LOD_PLUGIN=<plugin folder>: a held copy of the world file's folder (e.g. the one the machine holds while main has
  # moved on); the file here must be the one the machine's tools read (do_run and do_edit check it)
  root=out/newworld; src=${LOD_PLUGIN:-$root/plugin}; plug=$src; WORLD=ArgoniaBlackMarsh; ESM=ArgoniaNewWorld.esm
  MWORK='C:\argonia\lod'; MESM='C:\argonia\ours\newworld\ArgoniaNewWorld.esm'; PSX=
  # the places plugin, loaded after the world file in the real run: its statics are planned
  # LOD_PLACES: the copy the play machine holds (a checked game files' seal, ~/.argonia/state/seals/<key>/places/plugin/),
  # when the build's own has moved on and is not yet checked: the LOD is made over the places the player has
  PLACES=${LOD_PLACES:-out/places/plugin/ArgoniaNWPlaces.esp}; [ -f "$PLACES" ] || PLACES=
fi
# the worldspaces the file holds (docs/design/worldspaces.md: the mainland, then each isle, from the plan beside it),
# made in one run of each tool; WORLD stays the first, which names the small world's file (its mainland renamed, its
# test isle kept, so the small proof makes and checks an isle's distant land as the real run does)
WORLDS=$WORLD
if [ -f "$src/worldspaces.json" ]; then
  WORLDS=$("$PY" -c 'import json,sys; p=json.load(open(sys.argv[1])); print(",".join([sys.argv[2]] + ([s["edid"] for s in p["isles"]] if p.get("split", True) else [])))' "$src/worldspaces.json" "$WORLD")
  if [ -n "$SMALL" ]; then PSX="-World $WORLDS -Small"; else PSX="-World $WORLDS"; fi
fi
MW=${MWORK//\\//}   # the machine's work folder with forward slashes, for scp
esm=$plug/$ESM; lod=$plug/map/LODSettings/$WORLD.lod
out=$root/lod; mkdir -p "$out"
data="${ARGONIA_GAME_ROOT:-$HOME/games/skyrimse}/Data"
bin=out/tools/ArgoniaPlugin
PRESET=${PRESET:-Medium}
MOD='C:\argonia\ours\derived-NewWorld\argonia-newworld-lod'; [ -z "$SMALL" ] || MOD="$MWORK\\mod"

lm=$root/lodmodels   # the derived far-off models: manifest.json and a Data-shaped meshes\ tree (never committed)
plan_files() { ls "$plug"/map/DynDOLOD_SSE_* 2>/dev/null; }  # nwmap apply's TexGen billboard and DynDOLOD rule files
FAR="$out/made"      # the made far landscape's record (farland.py): made.json, look.json.gz, export/
EDIT="$out/edit"     # the edit being made: edit.json, in/ (the tools' inputs), progress
LODS=$(for w in ${WORLDS//,/ }; do printf '%s,' "$plug/map/LODSettings/$w.lod"; done); LODS=${LODS%,}
farland() { local c=$1; shift; "$PY" -m tools.newworld.world.farland "$c" --home "$FAR" "$@"; }
over() { echo --esm "$esm" ${PLACES:+--places "$PLACES"}; }      # the game files the far landscape is made over
KEYS=
keys() {  # the code's proof, and the small world's throw-away marks (lodkeys.py), computed once a call of this script
  [ -n "$KEYS" ] || KEYS=$("$PY" -m tools.newworld.world.lodkeys ${SMALL:+--esm "$esm" --preset "$PRESET"})
}
proof() { keys; "$PY" -c 'import json,sys; print(json.loads(sys.argv[1])["proof"][sys.argv[2]])' "$KEYS" "$1"; }
# the code the small world's selftest and trial recorded on the machine, one "<step>=<proof>" a line
proved() { "$run" ps 'Get-Content C:\argonia\lod-small\proved.txt -EA SilentlyContinue' | tr -d '\r' | grep -oE '(terrain|texgen|dyndolod|edit)=[0-9a-f]+' || true; }
want() {  # what a step's output on the machine is marked with: the one make's id; on the small world its code and file
  if [ -n "$SMALL" ]; then keys; "$PY" -c 'import json,sys; print(json.loads(sys.argv[1])["small"][{"grass": "dyndolod"}.get(sys.argv[2], sys.argv[2].removesuffix("-tool"))])' "$KEYS" "$1"
  else "$PY" -c 'import json,sys,pathlib; p=pathlib.Path(sys.argv[1]); print(json.loads(p.read_text())["id"] if p.exists() else "not-begun")' "$FAR/begun.json"; fi
}
key() { if [ -n "$SMALL" ]; then echo "$(want terrain) $(want texgen) $(want dyndolod)" | sha256sum | cut -c1-16; else want terrain; fi; }
refuse_made() {  # the far landscape is made once
  [ -z "$SMALL" ] || return 0
  farland fetch >/dev/null
  [ ! -f "$FAR/made.json" ] || { echo "lod.sh: the far landscape is made and is used as made; it is changed by an edit (lod.sh edit); lod.sh made finishes a recording that was stopped" >&2; exit 1; }
}
machine_keys() { "$run" ps "powershell -ExecutionPolicy Bypass -File C:\\argonia\\infra\\lod.ps1 -Step keys $PSX ${1:-}" | tr -d '\r' | grep -oE '(objects|lay|terrain-tool|terrain-running|terrain|texgen-tool|texgen|dyndolod)=[0-9a-z-]+' || true; }
ps1() {  # one lod.ps1 step; the GUI steps in the desktop session, the rest over SSH
  local step=$1; shift; local tag=$step; case " $* " in *" -Edit "*) tag="edit $step" ;; esac
  local line="powershell -ExecutionPolicy Bypass -File C:\\argonia\\infra\\lod.ps1 -Step $step -Preset $PRESET $PSX $*"
  local t0=$SECONDS o
  case "$step" in
    terrain|texgen|dyndolod|survey) o=$(DESKTOP_JOB=lod DESKTOP_WAIT=${DESKTOP_WAIT:-14400} "$run" desktop "$line") || true ;;
    *) o=$("$run" ps "$line") ;;
  esac
  echo "$o"
  echo "== $tag: $(( SECONDS - t0 )) s" | tee -a "$out/timings.txt"
  grep -q "$step OK" <<<"$o" || { "$run" ps 'Stop-Process -Name DynDOLODx64, TexGenx64, xLODGenx64, LODGenx64 -Force -EA SilentlyContinue' >/dev/null || true; fetch_back; echo "lod.sh: $step failed" >&2; exit 1; }
}
fetch_back() {
  "$run" get "$MW/logs" "$out/" >/dev/null 2>&1 || true
  "$run" get "$MW/metrics" "$out/" >/dev/null 2>&1 || true
  # what this run gave the object tiles (lodplan.py coverage): its own copy, never the tool's shared folder, where a list
  # of an earlier run can lie. The billboards are read out of it (lodplan.py drawn): with Ultra on the tool lists none
  local w; for w in ${WORLDS//,/ }; do
    rm -f "$out/logs/DynDOLOD_SSE_BillboardsUsed_$w.txt" "$out/logs/LODGen_SSE_Export_$w.txt" "$out/logs/LODGen_SSE_ObjectAtlasMap_$w.txt"
    "$run" get "$MW/out/export/LODGen_SSE_Export_$w.txt" "$out/logs/" >/dev/null 2>&1 || true
    "$run" get "$MW/out/export/LODGen_SSE_ObjectAtlasMap_$w.txt" "$out/logs/" >/dev/null 2>&1 || true
  done
}
put_ps1() {
  "$run" ps 'New-Item -ItemType Directory -Force C:\argonia\infra, C:\argonia\tools, C:\argonia\lod, C:\argonia\lod-small, C:\argonia\ours\newworld | Out-Null' >/dev/null
  "$run" put "$here/lod.ps1" "$here/stack.ps1" "$here/pscheck.ps1" "$here/tidy.ps1" "$here/lod-settings.json" C:/argonia/infra/ >/dev/null
}

do_models() {  # the far-off models, then the plan that names them
  "$PY" -m tools.newworld.world.lodmodels build --plugin "$plug" --out "$lm"
}
do_map() {
  mkdir -p "$HOME/.argonia"; flock -o "$HOME/.argonia/dotnet-build.lock" dotnet build -c Release -o "$bin" tools/ArgoniaPlugin >/dev/null
  "$PY" -m tools.newworld.world.mapdata build --plugin "$plug"
  do_models
  "$PY" -m tools.newworld.world.lodplan build --plugin "$plug" --lodmodels "$lm/manifest.json" --places "$PLACES" >/dev/null
  dotnet "$bin/ArgoniaPlugin.dll" nwmap apply "$esm" "$plug/map" "$data"
  dotnet "$bin/ArgoniaPlugin.dll" nwmap check "$esm" "$plug/map" | tee "$out/map-check.txt"
  if [ "${NW_UPLOAD:-1}" = 1 ]; then
    id=$("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["build_id"])' "$plug/land/manifest.json")
    aws s3 cp --only-show-errors "$esm" "s3://argonia-private-050977237313/nw/plugin/$id/"
  fi
}

do_map_only() {  # the world map alone (map data, applied and checked), no far-off models and no LOD plan: the far
  # landscape is made once and then edited, and the play machine's update must never remake its inputs
  mkdir -p "$HOME/.argonia"; flock -o "$HOME/.argonia/dotnet-build.lock" dotnet build -c Release -o "$bin" tools/ArgoniaPlugin >/dev/null
  "$PY" -m tools.newworld.world.mapdata build --plugin "$plug"
  dotnet "$bin/ArgoniaPlugin.dll" nwmap apply "$esm" "$plug/map" "$data"
  dotnet "$bin/ArgoniaPlugin.dll" nwmap check "$esm" "$plug/map" | tee "$out/map-check.txt"
}

do_catch_up() {  # the far landscape and the map brought level with the game files: what is new or changed since, and nothing else
  local t rc
  farland fetch >/dev/null
  [ -f "$FAR/made.json" ] || { echo "lod.sh catch-up: no far landscape is made yet" >&2; return 1; }
  if [ -d "$EDIT" ]; then do_edit resume; fi
  plan_again() { "$PY" -m tools.newworld.world.lodplan build --plugin "$plug" --lodmodels "$lm/manifest.json" --places "$PLACES" >/dev/null; }
  plan_again; do_models; plan_again      # the far models of a new place's buildings, and the plan that names them
  mkdir -p "$HOME/.argonia"; flock -o "$HOME/.argonia/dotnet-build.lock" dotnet build -c Release -o "$bin" tools/ArgoniaPlugin >/dev/null
  t=$(mktemp -d); cp "$esm" "$t/$ESM"     # the tools' rules for them, written beside the plan; the world file itself never changes for it
  dotnet "$bin/ArgoniaPlugin.dll" nwmap apply "$t/$ESM" "$plug/map" "$data" >/dev/null && cmp -s "$esm" "$t/$ESM" && rc=0 || rc=1
  rm -rf "$t"
  [ $rc = 0 ] || { echo "lod.sh catch-up: today's LOD plan would change the world file: the world is written again first (tools/newworld/edit.sh)" >&2; return 1; }
  rc=0; farland moved $(over) --plan "$plug/map/lodplan.json" || rc=$?
  case $rc in
    0) echo "CAUGHT UP: nothing to edit" ;;
    3) do_edit --moved --why "${1:-what was built or changed since the last edit}"; echo "CAUGHT UP" ;;
    *) return $rc ;;
  esac
}

do_tools() {
  "$PY" - "$here" <<'EOF'
import sys, json, subprocess
sys.path.insert(0, sys.argv[1]); import stack
rows = json.load(open(f"{sys.argv[1]}/lod-tools.json"))["mods"]
key = stack.secret("NEXUS_API_KEY")
for m in rows:
    rid = m["id"]
    path, how = stack.fetch_one(m, key)
    h = stack.sha256(path)
    if h != m["sha256"]:
        sys.exit(f"{rid}: sha256 {h[:12]} != lod-tools.json {m['sha256'][:12]}")
    stack.cache(path, h)
    have = subprocess.run([stack.RUN, "ps", rf"Get-Content C:\argonia\tools\{rid}\.sha256 -EA SilentlyContinue"],
                          capture_output=True, text=True).stdout.strip()
    if have == h:
        print(f"{rid}: laid ({h[:12]})"); continue
    work = stack.STACK / "_lod" / rid
    subprocess.run(["rm", "-rf", str(work)], check=True)
    stack.unpack(path, work)
    (work / ".sha256").write_text(h)
    tar = stack.STACK / "_lod" / f"{rid}.tar"
    subprocess.run(["tar", "-cf", str(tar), "-C", str(work), "."], check=True)
    stack.run("ps", rf"Remove-Item -Recurse -Force C:\argonia\tools\{rid} -EA SilentlyContinue; New-Item -ItemType Directory -Force C:\argonia\tools\{rid}, C:\argonia\MO2\push | Out-Null")
    stack.run("put", str(tar), f"C:/argonia/MO2/push/{rid}.tar")
    stack.run("ps", rf"tar -xf C:\argonia\MO2\push\{rid}.tar -C C:\argonia\tools\{rid}; Remove-Item C:\argonia\MO2\push\{rid}.tar")
    tar.unlink(); subprocess.run(["rm", "-rf", str(work)], check=True)
    print(f"{rid}: {how}, laid under C:\\argonia\\tools\\{rid} ({h[:12]})")
EOF
}

do_send() {  # each file only when the machine's copy differs
  local f dst have
  local w sends=("$esm:$MESM")
  for w in ${WORLDS//,/ }; do sends+=("$plug/map/LODSettings/$w.lod:$MWORK\\$w.lod"); done
  for f in "${sends[@]}"; do
    dst=${f#*:}; f=${f%%:*}
    have=$("$run" ps "(Get-FileHash '$dst' -Algorithm SHA256 -EA SilentlyContinue).Hash" | tr -d '\r' | tr 'A-F' 'a-f' | tail -1)
    if [ "$have" = "$(sha256sum "$f" | cut -c1-64)" ]; then echo "send: $(basename "$f") current"
    else
      "$run" put "$f" "$(sed 's|\\|/|g' <<<"$dst")" >/dev/null; echo "send: $(basename "$f") sent"
      have=$("$run" ps "(Get-FileHash '$dst' -Algorithm SHA256 -EA SilentlyContinue).Hash" | tr -d '\r' | tr 'A-F' 'a-f' | tail -1)
    fi
    # the machine's copy, read back after the send: the verifier's deploy row compares it with the build
    [ -n "$SMALL" ] || case "$f" in *.esm) mkdir -p "$repo/out/newworld/verify"; echo "$have" > "$repo/out/newworld/verify/play-esm.sha256" ;; esac
  done
  # the places plugin is laid by places_deploy.sh alone (with its SEQ and scripts); the LOD is made over the one laid.
  # PLACES_NEXT=1: the caller lays the places straight after this send (update_play_machine.sh), so they are not asked for
  if [ -n "$PLACES" ] && [ -z "${PLACES_NEXT:-}" ]; then
    have=$("$run" ps "(Get-FileHash 'C:\\argonia\\ours\\newworld\\ArgoniaNWPlaces.esp' -Algorithm SHA256 -EA SilentlyContinue).Hash" | tr -d '\r' | tr 'A-F' 'a-f' | tail -1)
    [ "$have" = "$(sha256sum "$PLACES" | cut -c1-64)" ] || { echo "send: the machine's ArgoniaNWPlaces.esp is not the build's: infra/gpu-box/places_deploy.sh first" >&2; exit 1; }
    echo "send: ArgoniaNWPlaces.esp current"
  fi
  # the LOD plan files (small): sent whole each time, old ones removed first
  [ -n "$(plan_files)" ] || { echo "send: no $plug/map/DynDOLOD_SSE_* (lod.sh map)" >&2; exit 1; }
  "$run" ps "Remove-Item $MWORK\\DynDOLOD_SSE_* -EA SilentlyContinue" >/dev/null
  "$run" put $(plan_files) "$MW/" >/dev/null; echo "send: $(plan_files | wc -l) LOD plan files"
  # the derived LOD models: sent whole when their key differs from the machine's copy
  local k; k=$("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["key"])' "$lm/manifest.json" 2>/dev/null || true)
  have=$("$run" ps "Get-Content $MWORK\\lodmodels\\.key -EA SilentlyContinue" | tr -d '\r' | tail -1)
  if [ -z "$k" ]; then "$run" ps "Remove-Item $MWORK\\lodmodels -Recurse -Force -EA SilentlyContinue" >/dev/null; echo "send: no LOD models"
  elif [ "$k" = "$have" ]; then echo "send: LOD models current ($k)"
  else
    local tmp; tmp=$(mktemp -d); trap 'rm -rf "${tmp:-}"' RETURN; tar -cf "$tmp/lodmodels.tar" -C "$lm" meshes; echo "$k" > "$tmp/.key"
    "$run" ps "Remove-Item $MWORK\\lodmodels -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory -Force $MWORK\\lodmodels | Out-Null" >/dev/null
    "$run" put "$tmp/lodmodels.tar" "$MW/lodmodels/lodmodels.tar" >/dev/null
    "$run" ps "tar -xf $MWORK\\lodmodels\\lodmodels.tar -C $MWORK\\lodmodels; Remove-Item $MWORK\\lodmodels\\lodmodels.tar" >/dev/null
    "$run" put "$tmp/.key" "$MW/lodmodels/.key" >/dev/null   # last: the key vouches for a whole copy
    echo "send: $(find "$lm/meshes" -name '*.nif' | wc -l) LOD models sent ($k)"; rm -r "$tmp"
  fi
}

# The machine's preflight output (lod.ps1 -Step preflight) read against what it must say: its report lines, then one
# FAULT line for each thing that cannot be read from it, with what the machine said instead. $1 the output; the rest
# the lines wanted of it: "have <file> <sha256>", "tool <id> <sha256>", "have lodmodels <count>". Exit 1 on any fault.
read_machine() {
  local o w k got bad=0
  o=$(tr -d '\r' <<<"$1" | sed 's/^\[[0-9:]*\] //'); shift
  said() { awk -v k="$1" '$0 == k || index($0, k " ") == 1' <<<"$o" | head -1; }
  if ! grep -q '[^[:space:]]' <<<"$o"; then
    echo "FAULT the machine's preflight printed nothing: no answer over SSH, or lod.ps1 never started (infra/gpu-box/run.sh ps hostname)"; return 1
  fi
  grep -E '^(FAULT|disk free|ram free|preset worlds|have lodmodels) ' <<<"$o" || true
  if ! grep -qE '^(FAULT|tool|have|disk free|ram free|preset worlds) ' <<<"$o"; then
    echo "FAULT the machine's preflight ran none of its checks: it printed no tool, have, disk, memory or preset line, only \"$(grep '[^[:space:]]' <<<"$o" | tail -3 | paste -sd'|')\" (lod.ps1's preflight step)"; return 1
  fi
  for k in 'disk free' 'ram free' 'preset worlds at 1:'; do
    [ -n "$(said "$k")" ] || { echo "FAULT the machine's preflight printed no \"$k\" line"; bad=1; }
  done
  for w in "$@"; do
    grep -qxF "$w" <<<"$o" && continue
    k=${w% *}; got=$(said "$k"); got=${got:-no \"$k\" line}; bad=1
    case "$w" in
      tool\ *) k=${k#tool }; echo "FAULT tool $k on the machine is not at its pinned hash $(cut -c1-12 <<<"${w##* }") (the machine printed: $got)" ;;
      have\ lodmodels\ *) echo "FAULT the machine does not hold the ${w##* } LOD models built here (the machine printed: $got)" ;;
      *) echo "FAULT the machine's ${k#have } is not the one built here, ${w##* } (the machine printed: $got)" ;;
    esac
  done
  if ! grep -qx 'preflight OK' <<<"$o"; then
    bad=1; grep -q '^FAULT ' <<<"$o" || echo "FAULT the machine's preflight did not finish: $(grep '[^[:space:]]' <<<"$o" | tail -2 | paste -sd'|')"
  fi
  return $bad
}

EDITING=
do_preflight() {  # every check that needs no long step; one FAULT line per fault
  local f="$out/preflight.txt" o bad=0; : > "$f"
  [ -f "$esm" ] && keys
  fault() { echo "FAULT $*" | tee -a "$f"; bad=1; }
  [ -f "$esm" ] || { fault "no $esm (world.sh)"; return 1; }
  # the world file is settled before a long step reads it: the main tree level with origin/main, no rebuild owed or
  # running, no lane holding a change to its sources (tools/newworld/edit.sh settled)
  # LOD_PINNED_WORLD=<sha256, 16 hex or more>: a far landscape made over the world file the machine holds while main
  # has moved on; settled is then proven directly: the local world file and the machine's both are that file
  if [ -z "$SMALL" ] && [ -n "${LOD_PINNED_WORLD:-}" ]; then
    local msha; msha=$("$run" ps "(Get-FileHash '$MESM' -Algorithm SHA256 -EA SilentlyContinue).Hash" | tr -d '\r' | tail -1)
    "$PY" -m tools.newworld.world.lodpin --want "$LOD_PINNED_WORLD" --local "$esm" --machine "$msha" | tee -a "$f" | grep -q '^settled:' || fault "the world file is not the pinned one: $(tail -1 "$f")"
  elif [ -z "$SMALL" ]; then
    local why
    while IFS= read -r why; do [ -z "$why" ] || fault "the world file is not settled: $why"; done < <(tools/newworld/edit.sh settled | grep -v '^settled:' || true)
  fi
  [ -f "$bin/ArgoniaPlugin.dll" ] || flock -o "$HOME/.argonia/dotnet-build.lock" dotnet build -c Release -o "$bin" tools/ArgoniaPlugin >/dev/null
  # a file the worldspaces step has split was mapped and checked before it: its map box is the split's (small/__init__.py, map)
  { [ -f "$src/worldspaces.json" ] && dotnet "$bin/ArgoniaPlugin.dll" newworld worldspaces applied "$src/ArgoniaNewWorld.esm" "$src/worldspaces.json" >/dev/null 2>&1 && echo "map: applied before the worldspaces step" > "$out/map-check.txt"; } ||
  dotnet "$bin/ArgoniaPlugin.dll" nwmap check "$src/ArgoniaNewWorld.esm" "$src/map" > "$out/map-check.txt" 2>&1 || fault "the map and plan against the world file: $(tail -3 "$out/map-check.txt" | tr '\n' ' ') (lod.sh map)"
  "$PY" -m tools.newworld.world.lodplan preflight --plugin "$src" --lodmodels "$lm/manifest.json" --places "$PLACES" | tee -a "$f" || bad=1
  keys || fault "the code's proof cannot be computed"
  do_tools | tee -a "$f" || fault "the tools are not at their pinned hashes"
  do_send | tee -a "$f" || fault "the inputs could not be sent"
  o=$("$run" ps "powershell -ExecutionPolicy Bypass -File C:\\argonia\\infra\\lod.ps1 -Step preflight $PSX" 2>&1) || true
  # the machine holds exactly what was built here: the ESM, the .lod, each plan file, each tool, the LOD models
  local x h need=()
  for x in "$esm" $(for w in ${WORLDS//,/ }; do echo "$plug/map/LODSettings/$w.lod"; done) $(plan_files); do need+=("have $(basename "$x") $(sha256sum "$x" | cut -c1-64)"); done
  while read -r x h; do need+=("tool $x $h"); done < <("$PY" -c 'import json,sys; [print(m["id"], m["sha256"]) for m in json.load(open(sys.argv[1]))["mods"]]' "$here/lod-tools.json")
  need+=("have lodmodels $(find "$lm/meshes" -name '*_lod_*.nif' 2>/dev/null | wc -l)")
  x=$(read_machine "$o" "${need[@]}") || bad=1
  tee -a "$f" <<<"$x"
  # the leaf textures laid corrected (recolour.json) are the machine's too: TexGen draws the billboards from them
  local lf="$HOME/.argonia/stack/MO2/mods/argonia-recolours" lh
  while IFS= read -r x; do
    lh=$("$run" ps "(Get-FileHash 'C:\\argonia\\MO2\\mods\\argonia-recolours\\${x//\//\\}' -Algorithm SHA256 -EA SilentlyContinue).Hash" </dev/null | tr -d '\r' | tail -1)
    [ "${lh,,}" = "$(sha256sum "$lf/$x" | cut -c1-64)" ] || fault "the machine's leaf texture $x is not the one laid here (stack.py push)"
  done < <(cd "$lf" 2>/dev/null && find . -type f -printf '%P\n' | sort)
  # the small world first: the make asks for the make's code (scripts, settings, tools, plan writer) run green on it, an
  # edit for the edit's own (the trial)
  if [ -z "$SMALL" ]; then
    local pv s steps="terrain texgen dyndolod"; pv=$(proved); [ -z "$EDITING" ] || steps=edit
    for s in $steps; do
      grep -qx "$s=$(proof $s)" <<<"$pv" || fault "the $s code (its scripts, settings, tools or plan writer) has not run green on the small world as it is now: infra/gpu-box/lod.sh $([ $s = edit ] && echo trial || echo selftest)"
    done
  fi
  [ $bad = 0 ] && echo "preflight OK" | tee -a "$f" || { echo "preflight FAILED (see $f)" >&2; return 1; }
}

roads_on() { "$PY" -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1]))["roads"]["on"] else 1)' "$here/lod-settings.json"; }
do_roads() {  # our road emphasis over the LOD32 ground textures (tools/newworld/maproads.py): its own save point
  local k have name io="$out/roads-io" forced=${1:-}
  if [ -n "$SMALL" ]; then echo "== roads: the small world has no road field; skipped"; return; fi
  k=$(want roads)
  if ! roads_on; then echo "== roads: off in lod-settings.json; skipped"; return; fi
  have=$("$run" ps "Get-Content '$MWORK\\out\\roads.key' -EA SilentlyContinue" | tr -d '\r' | tail -1)
  if [ -z "$forced" ] && [ "$have" = "$k" ]; then echo "== roads: its output stands for $k; skipped"; return; fi
  local t0=$SECONDS
  "$run" ps "Remove-Item '$MWORK\\out\\roads.key' -Force -EA SilentlyContinue" >/dev/null
  # only the LOD32 ground textures (about 33 MB), staged on the machine under the layout the pass reads
  name=$("$run" ps "\$t='$MWORK\\out\\terrain\\textures\\terrain'; \$d=(Get-ChildItem \$t -Directory | ? { \$_.Name -ieq '${WORLD}' }).Name; if (-not \$d) { throw 'roads: no LOD32 textures of ${WORLD} under ' + \$t }; \$io='$MWORK\\roads-io'; Remove-Item \$io -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory -Force \"\$io\\textures\\terrain\\\$d\" | Out-Null; Get-ChildItem \"\$t\\\$d\" -File | ? { \$_.Name -match '\\.32\\.-?\\d+\\.-?\\d+\\.dds\$' } | Copy-Item -Destination \"\$io\\textures\\terrain\\\$d\"; \$d" | tr -d '\r' | tail -1)
  [ -n "$name" ] || { echo "lod.sh: roads: the machine's terrain output holds no ${WORLD} folder" >&2; exit 1; }
  rm -rf "$io"; mkdir -p "$out"
  "$run" get "$MW/roads-io" "$out/" >/dev/null
  "$PY" -m tools.newworld.maproads apply "$io" --world "$name" --settings infra/gpu-box/lod-settings.json
  "$PY" -m tools.newworld.maproads check "$io" --world "$name" || { echo "lod.sh: roads failed (its check)" >&2; exit 1; }
  "$run" put "$io/textures" "$MW/out/terrain/" >/dev/null
  "$run" ps "Set-Content '$MWORK\\out\\roads.key' '$k' -Encoding ASCII; Remove-Item '$MWORK\\roads-io' -Recurse -Force" >/dev/null
  rm -rf "$io"
  echo "== roads: $(( SECONDS - t0 )) s" | tee -a "$out/timings.txt"
}

do_run() {
  local steps=("$@") s have keep="" todo="" msha
  if [ -z "$SMALL" ]; then  # a key stands for the file the tools read, never for a newer local one
    msha=$("$run" ps "(Get-FileHash '$MESM' -Algorithm SHA256 -EA SilentlyContinue).Hash" | tr -d '\r' | tail -1)
    "$PY" -m tools.newworld.world.lodpin --same --local "$esm" --machine "$msha" || { echo "lod.sh: refused, nothing run" >&2; exit 1; }
  fi
  if [ -n "$SMALL" ]; then keys   # once, here: a $(want ...) is a subshell and would compute them again each time
  else refuse_made; farland begin $(over) || exit 1; fi
  [ ${#steps[@]} -gt 0 ] || steps=(prepare terrain roads texgen dyndolod collect)
  have=$(machine_keys)
  # a step stands when the machine's output carries the key wanted now (and it is not forced)
  for s in terrain texgen dyndolod; do
    if [ "${LOD_FORCE:-}" = 1 ] || grep -qw "$s" <<<"${LOD_FORCE:-}"; then grep -qw "$s" <<<"${steps[*]}" && todo="$todo $s"; continue; fi
    if grep -qx "$s=$(want $s)" <<<"$have"; then keep="$keep,$s"; continue; fi
    # the tool's own output may stand while our pass over it is owed: kept, and the step runs only that pass
    [ $s != dyndolod ] && grep -qx "$s-tool=$(want $s-tool)" <<<"$have" && keep="$keep,$s"
    # a terrain run that was stopped part-way for this very key is carried on from the textures it wrote
    [ $s = terrain ] && ! grep -qw terrain <<<"${LOD_FORCE:-}" && [ "${LOD_FORCE:-}" != 1 ] && grep -qx "terrain-running=$(want terrain-tool)" <<<"$have" && keep="$keep,$s"
    grep -qw "$s" <<<"${steps[*]}" && todo="$todo $s"
  done
  echo "== keys: stand:${keep//,/ }; to run:${todo:- none}" | tee -a "$out/timings.txt"
  for s in "${steps[@]}"; do
    case "$s" in
      roads) do_roads "$(grep -qw terrain <<<"$todo" && echo forced)"; continue ;;   # new terrain textures are owed it again
      prepare) if [ -z "$todo" ]; then echo "== prepare: nothing to run; skipped"; continue; fi; ps1 prepare -Keep "none$keep"; continue ;;   # never an empty argument
      terrain|texgen|dyndolod)
        if ! grep -qw "$s" <<<"$todo"; then echo "== $s: its output stands for $(want $s); skipped"; continue; fi
        if [ "$s" = dyndolod ]; then ps1 "$s" -Key "$(want $s)" -GrassKey "$(want grass)"
        elif [ "$s" = terrain ] && [ -n "$SMALL" ] && [ -n "${SELFTEST_STOP:-}" ]; then ps1 "$s" -Key "$(want $s)" -ToolKey "$(want $s-tool)" -Fresh -StopAfterSec "$SELFTEST_STOP"
        elif [ "${LOD_FORCE:-}" = 1 ] || grep -qw "$s" <<<"${LOD_FORCE:-}"; then ps1 "$s" -Key "$(want $s)" -ToolKey "$(want $s-tool)" -Fresh   # the tool too
        else ps1 "$s" -Key "$(want $s)" -ToolKey "$(want $s-tool)"; fi
        continue ;;
    esac
    ps1 "$s"
  done
  fetch_back
  echo "LOD OK: ${steps[*]} ($(key))"
}

do_check() {
  ps1 list >/dev/null
  "$run" get "$MW/logs/files.txt" "$out/files.txt" >/dev/null
  fetch_back; "$PY" -m tools.newworld.world.lodplan drawn "$out/logs" --plugin "$src"
  local logs="$out/logs" files="$out/files.txt"
  if [ -n "$SMALL" ]; then  # the machine's listing and logs under the names the stage tools read them by
    cp "$out/files.txt" "$out/logs/files.txt"; rm -rf "$out/real"
    "$PY" -m tools.newworld.small real-names "$out/logs" "$out/real" >/dev/null; logs="$out/real"; files="$out/real/files.txt"
  fi
  "$PY" -m tools.newworld.world.mapdata check "$files" --plugin "$src" | tee "$out/check.txt"
  # every large base planned for LOD got it (DynDOLOD's own lists, fetched back by the run)
  "$PY" -m tools.newworld.world.lodplan coverage "$logs" --plugin "$src" | tee -a "$out/check.txt"
  # the far trees stand where their full models stand: a sample of blocks of the laid LOD, fetched and measured
  local fh="$out/farheight" x; rm -rf "$fh"; mkdir -p "$fh"
  while IFS= read -r x; do "$run" get "${MOD//\\//}/$x" "$fh/" >/dev/null </dev/null; done < <("$PY" -m tools.newworld.world.farheight blocks "$out/files.txt" --plugin "$src" --world "$WORLD")
  "$PY" -m tools.newworld.world.farheight check "$fh" --plugin "$src" --logs "$logs" | tee -a "$out/check.txt"
  do_mapcheck
}
do_mapcheck() {  # what the world map draws (objects at LOD16, ground at LOD32), read back: its trees, buildings and roads
  local mf="$out/map-files" t=$MWORK\\map-files logs=${1:-$out/logs} roads=
  [ -n "$SMALL" ] || ! roads_on || roads=--roads
  rm -rf "$mf"; mkdir -p "$mf"
  "$run" ps "Set-Location '$MOD'; \$l=@(Get-ChildItem 'meshes\\terrain\\$WORLD\\objects' -File -Filter '*.16.*.bto' -EA SilentlyContinue; Get-ChildItem 'textures\\terrain\\$WORLD' -File -EA SilentlyContinue | ? { \$_.Name -match '\\.32\\.-?\\d+\\.-?\\d+\\.dds\$' }) | % { \$_.FullName.Substring('$MOD'.Length + 1).Replace('\\','/') }; if (-not \$l) { throw 'the laid far folder holds no LOD16 objects and no LOD32 ground' }; [IO.File]::WriteAllText('$t.txt', (\$l -join \"\`n\") + \"\`n\"); tar -cf '$t.tar' -T '$t.txt'; if (\$LASTEXITCODE) { throw 'tar failed' }" >/dev/null
  "$run" get "$MW/map-files.tar" "$mf/" >/dev/null; tar -xf "$mf/map-files.tar" -C "$mf"; rm "$mf/map-files.tar"
  "$run" ps "Remove-Item '$t.tar', '$t.txt'" >/dev/null
  "$PY" -m tools.newworld.world.mapcheck "$mf" --logs "$logs" --plugin "$src" --places "$PLACES" --world "$WORLD" --made "$FAR" $roads | tee -a "$out/check.txt"
}

made_hashes() {  # the laid far folder on the machine, every file's digest: $out/made-hashes.txt
  ps1 made >/dev/null; "$run" get "$MW/logs/made-hashes.txt" "$out/made-hashes.txt" >/dev/null
}
store_tar() {  # $1 the id: the laid far folder, or with $2 (a list on the machine) those files, into the store
  [ -z "$SMALL" ] || return 0
  local obj="s3://${ARGONIA_PRIVATE_BUCKET:-argonia-private-050977237313}/nw/farland/files/$1.tar"
  if aws s3 ls "$obj" >/dev/null 2>&1; then echo "store: $1 is there"; return; fi
  # the archive is as large as the far folder (14 GB and more): it is written on the machine's own spare disk where it has
  # one, and streamed from there into the store, so that neither machine's working disk ever holds it
  local tar n got
  tar=$("$run" ps "\$d=if ([IO.Directory]::Exists('G:\\')) { 'G:\\argonia-lod' } else { '$MWORK' }; New-Item -ItemType Directory -Force \$d | Out-Null; \"\$d\\far.tar\"" | tr -d '\r' | tail -1)
  n=$("$run" ps "Set-Location '$MOD'; tar -cf $tar $([ -n "${2:-}" ] && echo "-T $2" || echo '*'); if (\$LASTEXITCODE) { throw 'store: tar failed' }; (Get-Item '$tar').Length" | tr -d '\r' | tail -1)
  "$run" stream "${tar//\\//}" | aws s3 cp --only-show-errors --expected-size "$n" - "$obj"
  got=$(aws s3api head-object --bucket "${ARGONIA_PRIVATE_BUCKET:-argonia-private-050977237313}" --key "nw/farland/files/$1.tar" --query ContentLength --output text)
  "$run" ps "Remove-Item '$tar'" >/dev/null
  [ "$got" = "$n" ] || { echo "lod.sh: the store holds $got bytes of $1, the machine wrote $n: not recorded" >&2; exit 1; }
  echo "store: $((n / 1048576)) MB of $1"
}
do_made() {  # the far landscape recorded as made: its files' digests, what it was made over, the tools' own exports
  [ ! -f "$FAR/made.json" ] || { finish_made; echo "made: recorded"; return; }
  local id; id=$(want terrain)
  made_hashes
  rm -rf "$out/export"; "$run" get "$MW/out/export" "$out/" >/dev/null
  store_tar "$id"      # the files first: the record vouches for them
  farland accept --hashes "$out/made-hashes.txt" --export "$out/export" $(over) --lods "$LODS"; rm -rf "$out/export"
  finish_made
}
finish_made() {  # the machine's copy of the exports every edit is made from, and the mark that stops a second make
  "$run" ps "Remove-Item $MWORK\\made -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory -Force $MWORK\\made | Out-Null" >/dev/null
  "$run" put "$FAR/export" "$MW/made/" >/dev/null
  "$run" ps "Set-Content $MWORK\\made.txt '$("$PY" -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d["id"] or "small", len(d["edits"]), "edits")' "$FAR/made.json")' -Encoding ASCII" >/dev/null
  [ -n "$SMALL" ] || farland store
}
do_check_made() { made_hashes; farland check --hashes "$out/made-hashes.txt" | tee "$out/check-made.txt"; }
do_restore() {  # every far file that is not as made, put back from the store
  [ ! -d "$EDIT" ] || { echo "lod.sh restore: an edit is under way ($EDIT): lod.sh edit resume, or edit drop" >&2; exit 1; }
  made_hashes; rm -rf "$out/restore"
  farland restore --hashes "$out/made-hashes.txt" --out "$out/restore"
  "$run" ps "Remove-Item $MWORK\\restore -Recurse -Force -EA SilentlyContinue" >/dev/null
  "$run" put "$out/restore" "$MW/" >/dev/null
  # a file is deleted before its name is written again: the game's Data holds a hard link to it
  "$run" ps "\$r='$MWORK\\restore\\files'; if (Test-Path \$r) { Get-ChildItem \$r -Recurse -File | % { \$d='$MOD'+\$_.FullName.Substring(\$r.Length); New-Item -ItemType Directory -Force (Split-Path \$d) | Out-Null; if (Test-Path -LiteralPath \$d) { [IO.File]::Delete(\$d) }; Move-Item -LiteralPath \$_.FullName \$d } }; Get-Content '$MWORK\\restore\\added.txt' -EA SilentlyContinue | ? { \$_ } | % { [IO.File]::Delete('$MOD\\'+\$_) }; Remove-Item '$MWORK\\restore' -Recurse -Force" >/dev/null
  rm -rf "$out/restore"; . "$here/readback.sh"; stack_on_world NewWorld
  do_check_made
}

did() { grep -qx "$1" "$EDIT/progress" 2>/dev/null; }
now_did() { echo "$1" >> "$EDIT/progress"; }
do_edit() {  # one edit of the made far landscape, each part of it done once: a stopped edit is carried on by `edit resume`
  local id s msha field='import json,sys; e=json.load(open(sys.argv[1])); v=e[sys.argv[2]]; print(v if isinstance(v, str) else len(v))'
  [ -n "$SMALL" ] || farland fetch >/dev/null
  case "${1:-}" in
    drop) [ -d "$EDIT" ] || { echo "edit: none is under way"; return; }
          ! did laying || { echo "lod.sh edit: its files are being laid: finish it (lod.sh edit resume)" >&2; exit 1; }
          rm -rf "$EDIT"; echo "edit: given up; nothing of it was laid"; return ;;
    resume) [ -d "$EDIT" ] || { echo "lod.sh edit: none is under way" >&2; exit 1; } ;;
    *) [ ! -d "$EDIT" ] || { echo "lod.sh edit: one is under way ($(cat "$EDIT/why" 2>/dev/null)): lod.sh edit resume, or edit drop" >&2; exit 1; }
       rm -rf "$EDIT.part"
       farland order $(over) --plan "$plug/map/lodplan.json" --machine "$MWORK" --out "$EDIT.part" $(grass_on || echo --no-grass) "$@"
       "$PY" -c "$field" "$EDIT.part/edit.json" why > "$EDIT.part/why"; mv "$EDIT.part" "$EDIT" ;;
  esac
  n() { "$PY" -c "$field" "$EDIT/edit.json" "$1"; }
  id=$(n id)
  if ! did sent; then
    EDITING=1 do_preflight      # the game files, plan, models and tools sent, and proven to be what is here
    "$run" ps "Remove-Item $MWORK\\edit -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory -Force $MWORK\\edit | Out-Null" >/dev/null
    now_did sent
  fi
  # the machine's tools read the game files the edit was ordered over, a resumed one's too
  msha=$("$run" ps "(Get-FileHash '$MESM' -Algorithm SHA256 -EA SilentlyContinue).Hash" | tr -d '\r' | tail -1)
  "$PY" -m tools.newworld.world.lodpin --same --local "$esm" --machine "$msha" || { echo "lod.sh edit: refused" >&2; exit 1; }
  if [ "$(n new_bases)" != 0 ] && ! did merged; then      # a thing new to the far landscape: one run of TexGen and DynDOLOD
    if ! did texgen; then ps1 prepare -Edit -Keep none; ps1 texgen -Edit -Key "$id" -ToolKey "$id"; now_did texgen; fi
    ps1 dyndolod -Edit -Key "$id"
    rm -rf "$out/export"; "$run" get "$MW/edit/export" "$out/" >/dev/null
    farland merge --order "$EDIT" --export "$out/export" --plan "$plug/map/lodplan.json" $(over); rm -rf "$out/export"; now_did merged
  fi
  if ! did inputs; then "$run" put "$EDIT/in" "$MW/edit/" >/dev/null; now_did inputs; fi
  if [ "$(n textures)" != 0 ] && ! did terrain; then ps1 terrain -Edit -Key "$id" -ToolKey "$id"; now_did terrain; fi
  if [ "$(n roads)" != 0 ] && [ -z "$SMALL" ] && roads_on && ! did roads; then edit_roads; now_did roads; fi
  if ! did objects; then ps1 objects -Edit -Key "$id"; now_did objects; fi
  did laying || now_did laying
  if ! did laid; then ps1 lay -Edit -Key "$id"; now_did laid; fi
  if ! did stored; then store_tar "$id" "$MWORK\\edit\\laid.txt"; now_did stored; fi
  if ! did taken; then made_hashes; farland take --order "$EDIT" --hashes "$out/made-hashes.txt" $(over); now_did taken; fi
  finish_made
  "$run" ps "Remove-Item $MWORK\\edit -Recurse -Force -EA SilentlyContinue" >/dev/null
  s=$("$PY" -c 'import json,sys; print(int(any(".16." in f or f.endswith("maptrees.dds") for f in json.load(open(sys.argv[1]))["files"])))' "$EDIT/edit.json")
  fetch_back; rm -rf "$EDIT"
  if [ "$s" = 1 ] && [ -z "${TRIED:-}" ]; then local lg="$out/logs"; [ -z "$SMALL" ] || lg="$out/real"; do_mapcheck "$lg"; fi      # an edit that reaches the map: the map read back, every built place on it
  echo "EDIT OK: $id"
}
grass_on() { "$PY" -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1]))["grass"]["on"] else 1)' "$here/lod-settings.json"; }
edit_roads() {  # our road emphasis over the edit's own level-32 ground textures of the mainland
  local io="$out/roads-io" f t0=$SECONDS; rm -rf "$io"; mkdir -p "$io/textures/terrain/$WORLD"
  while IFS= read -r f; do "$run" get "$MW/edit/terrain/${f//\\//}" "$io/textures/terrain/$WORLD/" >/dev/null </dev/null
  done < <(tr -d '\r' < "$EDIT/in/files.txt" | grep -iE "\\\\$WORLD\\.32\\.-?[0-9]+\\.-?[0-9]+\\.dds\$" || true)
  [ -n "$(ls "$io/textures/terrain/$WORLD")" ] || { echo "== edit roads: none on the mainland"; rm -rf "$io"; return; }
  "$PY" -m tools.newworld.maproads apply "$io" --world "$WORLD" --settings infra/gpu-box/lod-settings.json
  "$PY" -m tools.newworld.maproads check "$io" --world "$WORLD" || { echo "lod.sh: the edit's roads failed (their check)" >&2; exit 1; }
  "$run" put "$io/textures" "$MW/edit/terrain/" >/dev/null; rm -rf "$io"
  echo "== edit roads: $(( SECONDS - t0 )) s" | tee -a "$out/timings.txt"
}

do_trial() {  # the edit's own code on the small world, against the edited world made whole
  local t="$out/trial" first="$esm" redo e w
  rm -rf "$t" "$EDIT" "$EDIT.part" "$FAR"; mkdir -p "$t"
  "$run" ps "Remove-Item $MWORK\\made.txt, $MWORK\\made, $MWORK\\edit -Recurse -Force -EA SilentlyContinue" >/dev/null
  SELFTEST_KEEP=1 do_selftest
  # an earlier trial's edits may lie in the laid folder: laid again from the tools' whole outputs
  "$run" ps "Remove-Item '$MOD\\argonia-collect.count' -Force -EA SilentlyContinue" >/dev/null; ps1 collect
  do_made
  do_edit --crowns --why "trial: the map's trees in their crowns"
  e=$(farland trial-world --esm "$first" --out "$t/$ESM"); echo "trial: $e"
  redo=$("$PY" -c 'import json,sys; print(json.loads(sys.argv[1])["redo"])' "$e")
  esm="$t/$ESM"; KEYS=
  TRIED=1               # from here the small world is not as its plan has it: its map was read above
  do_edit --moved --why "trial: a far thing moved on raised ground"
  do_edit --redo "$redo" --why "trial: a base's lines and billboard made anew by the tools"
  laid_copy "$t/edited"
  # the edited world made whole, in the small world's own throw-away outputs: from here they are not the selftest's, so
  # its data= line goes first, and a trial that fails below is run again from the small world itself
  proved > "$out/proved.txt"; "$run" put "$out/proved.txt" "$MW/proved.txt" >/dev/null
  "$run" ps "Remove-Item $MWORK\\made.txt -Force -EA SilentlyContinue" >/dev/null
  do_run; laid_copy "$t/whole"
  # its object tiles once more, a level a run as an edit's are: every level in one run cuts buried triangles unevenly
  "$run" ps "Remove-Item $MWORK\\edit -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory -Force $MWORK\\edit | Out-Null" >/dev/null
  "$run" get "$MW/out/export" "$t/" >/dev/null; farland whole --export "$t/export" --out "$t/all" --machine "$MWORK"
  "$run" put "$t/all/in" "$MW/edit/" >/dev/null; ps1 objects -Edit; "$run" get "$MW/edit/objects" "$t/" >/dev/null
  find "$t/whole" -iname '*.bto' -delete
  for e in "$t"/objects/*.bto; do w=$(basename "$e"); w=${w%%.*}; mkdir -p "$t/whole/meshes/terrain/$w/objects"; mv "$e" "$t/whole/meshes/terrain/$w/objects/"; done
  farland compare "$t/edited" "$t/whole" | tee "$out/trial.txt" || { echo "lod.sh trial: an edit does not give what the whole make gives (above; $t)" >&2; exit 1; }
  ps1 unlay
  { proved | grep -v '^edit=' || true; echo "edit=$(proof edit)"; } > "$out/proved.txt"
  "$run" put "$out/proved.txt" "$MW/proved.txt" >/dev/null
  rm -rf "$t"
  echo "trial OK: the edit gives what the whole make gives; proven: edit=$(proof edit)"
}
laid_copy() {  # the small world's laid distant tiles, fetched into $1
  local w list; list=$(for w in ${WORLDS//,/ }; do printf "'meshes/terrain/%s','textures/terrain/%s'," "$w" "$w"; done)
  "$run" ps "Set-Location '$MOD'; tar -cf $MWORK\\far.tar @(@(${list%,}) | ? { Test-Path \$_ }); if (\$LASTEXITCODE) { throw 'tar failed' }" >/dev/null
  mkdir -p "$1"; "$run" get "$MW/far.tar" "$1.tar" >/dev/null; tar -xf "$1.tar" -C "$1"; rm "$1.tar"
  "$run" ps "Remove-Item $MWORK\\far.tar" >/dev/null
}

hashes() {  # sha256 and path of every output file on the machine, fetched as $out/hashes-<tag>.txt
  "$run" ps "powershell -ExecutionPolicy Bypass -File C:\\argonia\\infra\\lod.ps1 -Step hashes -Tag $1 $PSX" >/dev/null
  "$run" get "$MW/logs/hashes-$1.txt" "$out/hashes-$1.txt" >/dev/null; echo "hashes: $(wc -l < "$out/hashes-$1.txt") files -> $out/hashes-$1.txt"
}
do_selftest() {
  local steps=("$@") s force="" pv
  tools/newworld/edit.sh small play
  put_ps1
  case "${1:-}" in
    pass) keys; ps1 terrain -Key "$(want terrain)" -ToolKey "$(want terrain-tool)"; ps1 unlay; fetch_back; hashes pass; return ;;    # our pass alone: the tool's output stands
    hashes) hashes "${2:-now}"; return ;;
    unlay) ps1 unlay; return ;;
  esac
  # every step proven for today's code on today's small world (its data key, the whole LOD's of the block): the
  # selftest has nothing to prove, so it ends here, before the machine lays or runs anything
  pv=$(proved)
  for s in terrain texgen dyndolod; do grep -qx "$s=$(proof $s)" <<<"$pv" || force="$force $s"; done
  if [ -z "$force" ] && [ ${#steps[@]} -eq 0 ] && "$run" ps 'Get-Content C:\argonia\lod-small\proved.txt -EA SilentlyContinue' | tr -d '\r' | grep -qx "data=$(key)"; then
    echo "selftest: every step is proven for today's code ($(tr '\n' ' ' <<<"$pv")): nothing to run"; return 0
  fi
  do_preflight
  # a step proven for today's code and standing is skipped; one whose code changed runs again, tool and all
  [ -z "$force" ] || echo "== selftest: code not yet proven for:$force (run again, tool and all)"
  LOD_FORCE="${LOD_FORCE:-}$force" do_run "${steps[@]}"
  do_check
  [ -n "${SELFTEST_KEEP:-}" ] || ps1 unlay      # the small world's Data folder goes when the run is done
  # each step that ran or stood is now proven for this code
  printf '%s\n' $(grep '^edit=' <<<"$pv" || true) "terrain=$(proof terrain)" "texgen=$(proof texgen)" "dyndolod=$(proof dyndolod)" "data=$(key)" > "$out/proved.txt"
  "$run" put "$out/proved.txt" "$MW/proved.txt" >/dev/null
  echo "selftest OK: the LOD stage on the small world ($WORLD); proven: $(tr '\n' ' ' < "$out/proved.txt")"
}

cmd=${1:-}; shift || true
# never under the owner's stream: these steps lay the world file and LOD in the game's folders or start the LOD tools
. "$here/stream_guard.sh"
case "$cmd:${NW_LOD:-0}" in
  send:*|deploy:*|preflight:*|run:*|survey:*|selftest:*|trial:*|edit:*|catch-up:*|made:*|restore:*|check-made:*|stage:1) stream_guard || exit $? ;;
esac
case "$cmd" in
  map) do_map ;;
  map-only) do_map_only ;;
  models) do_models ;;
  preflight) put_ps1; do_preflight ;;
  keys) put_ps1; echo "the make: $(want terrain)$([ ! -f "$FAR/made.json" ] || echo " (made)"); on the machine: $(machine_keys | tr '\n' ' ')"
        echo "code: $(for s in terrain texgen dyndolod edit; do printf '%s=%s ' $s "$(proof $s)"; done); proven on the small world: $(proved | tr '\n' ' ')" ;;
  moved) farland fetch >/dev/null; farland moved $(over) --plan "$plug/map/lodplan.json" ;;
  catch-up) put_ps1; do_catch_up "${1:-}" ;;
  made) do_made ;;
  edit) put_ps1; do_edit "$@" ;;
  check-made) put_ps1; farland fetch >/dev/null; do_check_made ;;
  restore) put_ps1; farland fetch >/dev/null; do_restore ;;
  trial) t0=$SECONDS; do_trial; echo "== trial: $(( SECONDS - t0 )) s" | tee -a "$out/timings.txt" ;;
  selftest) t0=$SECONDS; do_selftest "$@"; echo "== selftest: $(( SECONDS - t0 )) s" | tee -a "$out/timings.txt" ;;
  tools) put_ps1; do_tools ;;
  read-machine) read_machine "$(cat "$1")" "${@:2}" ;;   # a saved preflight output read as the preflight reads it
  send) put_ps1; do_send ;;
  deploy) put_ps1; do_send; . "$here/readback.sh"; stack_on_world NewWorld
          readback_all "$esm" || { echo "lod.sh deploy: the game's Data folder does not hold the build's world file (above)" >&2; exit 1; }
          echo "DEPLOY OK: $ESM in the game's Data folder is the build's" ;;
  run) refuse_made; put_ps1; do_run "$@" ;;
  check) put_ps1; do_check ;;
  mapcheck) do_mapcheck ;;
  survey) [ -n "${1:-}" ] || { sed -n '2,76p' "$0"; exit 2; }; put_ps1; DESKTOP_WAIT=400 ps1 survey -Tool "$1"; fetch_back ;;
  stage)
    # the map, the LOD plan and their apply into the world file are the rebuild's map and esm stages' outputs: the LOD
    # stage reads them and never writes them (a stage run that rewrote lodplan.json left the world file stale, 12-19)
    if [ "${NW_LOD:-0}" = 1 ]; then refuse_made; do_models; else t0=$SECONDS; do_map; echo "== map: $(( SECONDS - t0 )) s" | tee -a "$out/timings.txt"; fi
    if [ "${NW_LOD:-0}" = 1 ]; then put_ps1; do_preflight; do_run "$@"; do_check; do_made; echo "owed: the map's trees wear crossed cards until lod.sh edit --crowns --why '...'"; fi ;;
  *) sed -n '2,76p' "$0"; exit 2 ;;
esac
