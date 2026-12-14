#!/usr/bin/env bash
# The named places' game files for a fast update (update_play_machine.sh --fast --places a,b), only on the owner's ask
# (owner, #126, 2026-12-14: "skip most checks apart from those that you intentionally decide are necessary for this
# work specifically"). From main's newest commit, in the main tree:
#   1. the named places built by the existing place build (python -m tools.places refresh <places>: only their stale
#      plans, one write of the places plugin; the world file is never written),
#   2. only these checks, each red stops it: the door check, the plugin's links and the studio-to-game read-back
#      (refresh --checks doors,plugin,parity) and each place's draft check,
#   3. the form ids the build gave committed by path,
#   4. a new set of game files: the last checked set with the places plugin, its build record and its start list
#      replaced; every other file (quests, scenes, faces, made textures) exactly the last checked one's.
# Nothing else is checked: no other place, no quests, no shared test. The new set is never marked ready, and each
# place's full check is left of its earlier plugin, so the next full update checks and proves everything.
#   tooling/fast_places.sh <tip> <place,place> [--dry-run]   prints "fast set: <key>" last when made
set -uo pipefail
tip=$1; places=${2//,/ }; dry=0; [ "${3:-}" = --dry-run ] && dry=1
repo=${ARGONIA_MAIN:-/home/ubuntu/skyrim-argonia}; cd "$repo" || exit 1
state=${ARGONIA_STATE:-$HOME/.argonia/state}
export ARGONIA_STATE=$state
. infra/gpu-box/deploy_keys.sh
py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
CHECKS=${FAST_PLACE_CHECKS:-doors,plugin,parity}
T=$SECONDS; tick() { echo "fast places: $1: $(( SECONDS - T )) s"; T=$SECONDS; }
stop() { echo "fast places STOPPED: $1" >&2; exit 1; }
[ -n "${places// }" ] || stop "no place named"
for p in $places; do [ -d "newworld/places/$p" ] || stop "no place $p (newworld/places/$p)"; done
mark=$state/copyable.json; [ -f "$mark" ] || mark=$state/ready.json
base=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["build"])' "$mark" 2>/dev/null)
[ -n "$base" ] && [ -f "$SEAL_DIR/$base/manifest.json" ] || stop "no last checked set of game files to start from ($mark)"
here=$(git rev-parse HEAD)
[ "$here" = "$tip" ] || stop "the main tree stands at ${here:0:9}, not main's newest ${tip:0:9}: level it (tooling/level_main.sh) and run again"
foreign=$(tree_foreign); [ -z "$foreign" ] || stop "the main tree holds files not committed: $(tr '\n' ' ' <<<"$foreign")"
tick "plan"
if [ $dry = 1 ]; then
  "$py" -m tools.places refresh --dry-run $places | sed 's/^/fast places: /'
  echo "fast places: would build $places, run only checks $CHECKS and each draft check, then make a new set from $base"
  tick "refresh plan read"; exit 0
fi
"$py" -m tools.places refresh $places --checks "$CHECKS" || stop "a chosen check of $places is red, or the build failed (above)"
tick "build and checks $CHECKS"
for p in $places; do "$py" -m tools.places draft check "$p" || stop "the draft check of $p is red (above)"; done
tick "draft checks"
gen=$(tree_generated)
if [ -n "$gen" ]; then
  tooling/lane_commit.sh -m "fast update: the form ids the build of $places gave" -- $gen || stop "the form ids could not be committed"
  tip=$(git rev-parse HEAD)
fi
esp=out/places/plugin/ArgoniaNWPlaces.esp; seq=out/places/plugin/SEQ/ArgoniaNWPlaces.seq
dotnet=("$HOME/.dotnet/dotnet"); [ -x "${dotnet[0]}" ] || dotnet=(dotnet)
if ! DOTNET_ROOT="$HOME/.dotnet" "${dotnet[@]}" out/tools/ArgoniaPlugin/ArgoniaPlugin.dll seq "$esp" "$seq" >/dev/null; then rm -f "$seq"; fi
key=fast-$(sha256sum < "$esp" | cut -c1-16)
d=$SEAL_DIR/$key
rm -rf "$d.part"; cp -a "$SEAL_DIR/$base" "$d.part" || stop "the last checked set could not be copied"
cp "$esp" out/places/plugin/build.json "$d.part/places/plugin/" || stop "the places plugin could not be copied"
if [ -f "$seq" ]; then mkdir -p "$d.part/places/plugin/SEQ"; cp "$seq" "$d.part/places/plugin/SEQ/"; else rm -f "$d.part/places/plugin/SEQ/ArgoniaNWPlaces.seq"; fi
python3 - "$d.part" "$key" "$tip" "$base" "$places" "$CHECKS" <<'PY' || stop "the new set's list could not be written"
import hashlib, json, sys, time
from pathlib import Path
d, key, tip, base, places, checks = Path(sys.argv[1]), *sys.argv[2:]
m = json.loads((d / "manifest.json").read_text())
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
m["files"] = {str(p.relative_to(d)): h(p) for p in sorted(d.rglob("*")) if p.is_file() and p.name != "manifest.json"}
m.update(key=key, commit=tip, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), fast=True, base=base,
         checks=[f"fast update: {places} checked by {checks} and the draft check alone; everything else is the set {base}"])
(d / "manifest.json").write_text(json.dumps(m, indent=1))
PY
rm -rf "$d"; mv "$d.part" "$d"
seal_verify "$d" >/dev/null || stop "the new set does not read back whole"
tick "new set of game files"
echo "fast set: $key"
