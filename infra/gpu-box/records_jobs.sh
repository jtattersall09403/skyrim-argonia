#!/usr/bin/env bash
# The record pipeline's game-machine jobs (0.4 §a): Papyrus compile, BSArch packing.
#   records_jobs.sh papyrus [file.psc|dir ...] | bsarch | all | facegen [--one | --dry-run]
#   facegen bakes the faces tools/places/faces.py lists (its bake.json: the people whose look is ours and whose bake
#   is missing or stale) with the Creation Kit on the places plugin the NewWorld stack has laid, takes them into
#   ~/.argonia/derived/argonia-faces and stamps each; a rerun bakes only what is still listed. --one bakes the first
#   listed person only and prints what was made (the proof of the command form); --dry-run lists, sends nothing.
#   papyrus compiles papyrus/ and papyrus/generated/ (every .psc we have, into one in-folder), or the .psc files and directories (their *.psc) given after it.
# Run under the GPU lock:  tooling/job_guard.sh run --gpu records -- infra/gpu-box/records_jobs.sh all
# Outputs come back to out/gpu/ (build outputs, never committed): papyrus/*.pex, compile.log,
# Argonia.bsa and its contents list. The machine is not stopped here; the batch that runs this stops it.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
run="$here/run.sh"
stage=${1:-all}
case "$stage" in papyrus|bsarch|all|facegen) ;; *) sed -n '2,8p' "$0"; exit 2 ;; esac
if [ "$stage" = facegen ]; then
  py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
  cd "$repo"
  [ -n "${FACES_BUILT:-}" ] || "$py" -m tools.places.faces build >/dev/null   # the copies made, bake.json written (places_deploy built them already)
  list="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-faces/bake.json"
  mapfile -t fks < <("$py" -c 'import json,sys; [print(k) for k in sorted(json.load(open(sys.argv[1])))]' "$list")
  [ "${2:-}" = --one ] && fks=("${fks[@]:0:1}")
  echo "facegen: ${#fks[@]} to bake"
  [ ${#fks[@]} = 0 ] && exit 0
  [ "${2:-}" = --dry-run ] && { printf '%s\n' "${fks[@]}"; exit 0; }
  tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
  printf '%s\n' "${fks[@]}" > "$tmp/bake.txt"
  "$run" ps 'New-Item -ItemType Directory -Force C:\argonia\infra,C:\argonia\records\in\facegen | Out-Null'
  "$run" put "$here/records_jobs.ps1" C:/argonia/infra/records_jobs.ps1 >/dev/null
  "$run" put "$tmp/bake.txt" C:/argonia/records/in/facegen/ >/dev/null
  # the kit bakes from a faces-only copy of the plugin (Faces.cs: why), sent beside the list
  "$py" -c 'import sys; from tools.places import build; build._build_tool(); build.tool("faces", *sys.argv[1:], str(build.WORLD_ESM))' \
    "${FACES_ESP:-$repo/out/places/plugin/ArgoniaNWPlaces.esp}" "$tmp/ArgoniaNWPlaces.esp"   # FACES_ESP: a sealed build's plugin
  "$run" put "$tmp/ArgoniaNWPlaces.esp" C:/argonia/records/in/facegen/ >/dev/null
  # the kit needs the desktop session; the job's exit code comes back in facegen.rc
  "$run" ps 'Remove-Item C:\argonia\records\out\facegen.rc -EA SilentlyContinue' >/dev/null
  DESKTOP_JOB=facegen DESKTOP_WAIT=6000 "$run" desktop 'powershell -ExecutionPolicy Bypass -File C:\argonia\infra\records_jobs.ps1 -Stage facegen; Set-Content C:\argonia\records\out\facegen.rc $LASTEXITCODE' || true
  rc=$("$run" ps 'Get-Content C:\argonia\records\out\facegen.rc -EA SilentlyContinue' | tr -dc 0-9); rc=${rc:-1}
  "$run" get C:/argonia/records/out/facegen "$tmp/" >/dev/null || true
  "$run" get C:/argonia/records/out/facegen.log "$repo/out/gpu/" >/dev/null || true
  "$py" -m tools.places.faces take "$tmp/facegen"   # whatever came back is stamped, even from a partial run
  # the baked faces kept in the private bucket too, keyed by the plugin they were baked from (never the repo, 0003)
  if [ "$rc" = 0 ]; then
    key=$(sha256sum "${FACES_ESP:-$repo/out/places/plugin/ArgoniaNWPlaces.esp}" | cut -c1-16)
    tar -C "$(dirname "$(dirname "$list")")" -cf "$tmp/faces.tar" argonia-faces
    aws s3 cp --only-show-errors "$tmp/faces.tar" "s3://argonia-private-050977237313/nw/faces/$key.tar" && echo "facegen: faces -> s3 nw/faces/$key.tar"
  fi
  exit $rc
fi
shift || true
srcs=()
[ $# -gt 0 ] || { set -- "$repo/papyrus"; [ -d "$repo/papyrus/generated" ] && set -- "$@" "$repo/papyrus/generated"; }
for a in "$@"; do
  if [ -d "$a" ]; then compgen -G "$a/*.psc" >/dev/null && srcs+=("$a"/*.psc) || true; else srcs+=("$a"); fi
done
for f in "${srcs[@]}"; do [ -f "$f" ] || { echo "no such .psc: $f" >&2; exit 2; }; done
# one out/gpu for every tree: a worktree without it reads and writes the main tree's (tooling/worktree.sh links it so)
main_tree=$(cd "$(git -C "$repo" rev-parse --git-common-dir)/.." && pwd)
if [ ! -e "$repo/out/gpu" ] && [ "$main_tree" != "$repo" ]; then mkdir -p "$repo/out" "$main_tree/out/gpu"; ln -s "$main_tree/out/gpu" "$repo/out/gpu"; fi
mkdir -p "$repo/out/gpu"

# Unchanged sources (and compile script) since the last good compile skip it: ~55 s a deploy (planner, 2026-10-31).
# out/gpu is shared by the worktrees (tooling/worktree.sh), so one lane's compile serves the others.
stamp=$(cat "${srcs[@]}" "$here/records_jobs.ps1" | sha256sum | cut -c1-64)
pex_fresh() { [ "$(cat "$repo/out/gpu/papyrus.stamp" 2>/dev/null)" = "$stamp" ] && ls "$repo"/out/gpu/papyrus/*.pex >/dev/null 2>&1; }
[ "$stage" = papyrus ] && pex_fresh && { echo "papyrus: unchanged (${stamp:0:12}), compile skipped"; exit 0; }
# a walk session open is never disturbed: nothing is sent to the play machine while it lasts, and the compile is owed
# until it ends. Open means a step not judged (tooling/projection.py walk_state) AND either the record written within
# WALK_IDLE_MIN (120 minutes, twice the longest measured gap between a walk's writes) or the play machine running;
# an open record older than that with the machine stopped is a walk that ended unended: not live (red-be2414),
# said, and the lead ends it (python3 -m tools.ingame.walklist end)
. "$here/stream_guard.sh"
walk_live() {
  local py st; py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
  st=$(cd "$repo" && "$py" -c 'import sys; sys.path.insert(0, "tooling"); import projection as P; print(P.walk_state(P.walk_record()))' 2>/dev/null)
  case "$st" in
    fresh) return 0 ;;
    # stale: live while the play machine runs (nothing is asked of it before the stream check; the game check below
    # refuses the compile if the game runs there)
    stale) [ "$(stream_instance_state)" = running ] && return 0
           echo "papyrus: the walk record has unjudged steps but no write for over 120 minutes and the play machine is stopped: not a live walk; end it: python3 -m tools.ingame.walklist end" >&2
           return 1 ;;
    *) return 1 ;;
  esac
}
LIVE_RC=5   # refused for a live walk: the lane check reports it and does not fail
# PAPYRUS_CHECK_ONLY=1: say whether the compiled scripts are of these sources, touching no machine (the lane check's
# rule: a change to a script lands with its compile done, tooling/land_gate.py)
if [ "${PAPYRUS_CHECK_ONLY:-}" = 1 ]; then
  walk_live && { echo "papyrus: owed: a walk is live: compile after it ends (infra/gpu-box/records_jobs.sh papyrus; ${stamp:0:12})"; exit $LIVE_RC; }
  echo "papyrus: owed: the compiled scripts are not of these sources (${stamp:0:12}): infra/gpu-box/records_jobs.sh papyrus"; exit 1
fi
walk_live && { echo "papyrus: not compiled, nothing sent: a walk is live: compile after it ends" >&2; exit $LIVE_RC; }
# the compiler is on the play machine: off, it is started here and stopped again when this compile alone started it;
# never touched while the owner streams (exit 4)
started=0
case "$(stream_state)" in
  streaming) echo "papyrus: not compiled: the owner is streaming on the play machine (nothing sent to it)" >&2; exit 4 ;;
  idle) ;;
  *) st=$(stream_instance_state)
     echo "papyrus: the play machine is ${st:-off}: starting it for the compile"; "$run" up >/dev/null || { echo "papyrus: the play machine would not start (run.sh up)" >&2; exit 3; }
     case "$st" in stopped|stopping|None|"") started=1 ;; esac
     [ "$(stream_state)" != streaming ] || { echo "papyrus: not compiled: the owner is streaming on the play machine" >&2; exit 4; } ;;
esac
[ $started = 0 ] || trap '"$run" stop || true' EXIT
# the game running there (a walk not yet recorded, a hand session): nothing is sent while it runs
if [ $started = 0 ] && "$run" ps 'if (Get-Process SkyrimSE -EA SilentlyContinue) { "game running" }' 2>/dev/null | grep -q "game running"; then
  echo "papyrus: not compiled, nothing sent: the game is running on the play machine (a walk is live): compile after it ends" >&2; exit $LIVE_RC
fi

"$run" ps 'New-Item -ItemType Directory -Force C:\argonia\infra,C:\argonia\records\in\papyrus,C:\argonia\records\in\skse | Out-Null'
# SKSE's own script sources (its Papyrus functions: a potion's effects, a reference's inventory), from the staged mod,
# compiled against before the game's; never committed, sent each compile
skse_src="$HOME/.argonia/stack/MO2/mods/skse/Scripts/Source"
# SkyUI's and MCM Helper's script headers (ARG_Settings extends MCM_ConfigBase), imported beside SKSE's, never compiled
# into out/gpu: tooling/papyrus_compile.py build fetches them
mcm_src="$HOME/.argonia/ref/mcm-sources"
"$run" put "$here/records_jobs.ps1" C:/argonia/infra/records_jobs.ps1 >/dev/null

job() {
  "$run" ps "powershell -ExecutionPolicy Bypass -File C:\\argonia\\infra\\records_jobs.ps1 -Stage $1"
}
papyrus() {
  pex_fresh && { echo "papyrus: unchanged (${stamp:0:12}), compile skipped"; return 0; }
  rm -f "$repo/out/gpu/papyrus.stamp"
  "$run" ps 'Remove-Item C:\argonia\records\in\papyrus\* -Force -EA SilentlyContinue'
  "$run" put "${srcs[@]}" C:/argonia/records/in/papyrus/ >/dev/null  # one scp, not one per file
  "$run" put "$skse_src"/*.psc "$mcm_src"/*.psc C:/argonia/records/in/skse/ >/dev/null
  job papyrus
  "$run" get C:/argonia/records/out/papyrus "$repo/out/gpu/" >/dev/null
  "$run" get C:/argonia/records/out/compile.log "$repo/out/gpu/" >/dev/null
  echo "$stamp" > "$repo/out/gpu/papyrus.stamp"
}
bsarch() {
  job bsarch
  "$run" get C:/argonia/records/out/Argonia.bsa "$repo/out/gpu/" >/dev/null
  "$run" get C:/argonia/records/out/bsa-contents.txt "$repo/out/gpu/" >/dev/null
}
case "$stage" in
  all) papyrus; bsarch ;;
  *) "$stage" ;;
esac
