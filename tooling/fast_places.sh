#!/usr/bin/env bash
# The named places' game files for a fast update (update_play_machine.sh --fast --places a,b), only on the owner's ask
# (owner, #126, 2026-12-14: "skip most checks apart from those that you intentionally decide are necessary for this
# work specifically"). From main's newest commit, in the main tree:
#   1. the named places built by the existing place build (python -m tools.places refresh <places>: only their stale
#      plans, one write of the places plugin; the world file is never written),
#   2. only these checks, each red stops it: the door check, the plugin's links and the studio-to-game read-back
#      (refresh --checks doors,plugin,parity) and each place's draft check,
#   3. the form ids the build gave committed by path,
#   4. a new set of game files: the base set (tooling/update_base.py base: the newer of the set the play machine holds
#      and the last checked one) with the places plugin, its build record and its start list replaced, the faces of the
#      people the plugin adds, the list of the kits' model folders it draws (kits.list) and the world file it was built
#      over named; every other file (quests, scenes, made textures) exactly the base's.
# A place of the base not named, whose plan no longer stands on its files and the world file, is planned again
# (tools/places/plugin_places.py plan-owed) so the plugin still holds it; it is not checked.
# --quests (owner, #126, 2026-12-14): also the quests plugin, built from main by the existing seed (plugin.sh quests,
#   QUESTS_FAST=1, FORMIDS_FROZEN=1: every form id as formids.json holds it) over the places plugin and the last checked
#   scenes, checked only by the compile and set check, the seed's round-trip and each quest read back against its
#   design; the new set takes its ArgoniaQuests.esp and start list.
# Nothing else is checked: no other place, no other quest check, no shared test. The new set is never marked ready, and each
# place's full check is left of its earlier plugin, so the next full update checks and proves everything.
#   tooling/fast_places.sh <tip> <place,place|-> [--quests] [--dry-run]   prints "fast set: <key>" last when made
set -uo pipefail
tip=$1; places=${2//,/ }; [ "$places" = - ] && places=""; dry=0; quests=0
# the blackout trial (tooling/blackout.py): built and read back only; every chosen check skipped and logged
bo=""; [ -f "${ARGONIA_STATE:-$HOME/.argonia/state}/blackout" ] && [ -z "${ARGONIA_BLACKOUT_AUDIT:-}" ] && bo=1
bolog() { python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import blackout; blackout.log("update_play_machine", sys.argv[2], sys.argv[3], ref=sys.argv[4])' "$repo/tooling" "$1" "$2" "$tip" 2>/dev/null || true; }
for a in "${@:3}"; do case "$a" in --dry-run) dry=1 ;; --quests) quests=1 ;; esac; done
repo=${ARGONIA_MAIN:-/home/ubuntu/skyrim-argonia}; cd "$repo" || exit 1
state=${ARGONIA_STATE:-$HOME/.argonia/state}
export ARGONIA_STATE=$state
. infra/gpu-box/deploy_keys.sh
py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
CHECKS=${FAST_PLACE_CHECKS:-doors,plugin,parity}
T=$SECONDS; tick() { echo "fast places: $1: $(( SECONDS - T )) s"; T=$SECONDS; }
stop() { echo "fast places STOPPED: $1" >&2; exit 1; }
# a run that ends before its form ids are committed puts back every one it gave (a place's further parts taken away), so
# the next run finds the tree as this one did; the world's own registry is the world run's record, never touched
gen0=$(tree_generated)
ids_back() {
  local f mine=()
  while IFS= read -r f; do [ -z "$f" ] || [ "$f" = newworld/sources/world_formids.json ] || grep -qxF "$f" <<<"$gen0" || mine+=("$f"); done < <(tree_generated)
  [ ${#mine[@]} = 0 ] || python3 tooling/level_main.py --ids-back "${mine[@]}" >&2
}
# the form ids go to main from a tree of their own: lane_commit.sh levels the main tree with origin/main after its push,
# and this run stands on the one commit it took at its start, whatever lands meanwhile (its quests, faces and set)
land_ids() {
  local w rc=1
  for _ in 1 2 3; do
    git fetch -q origin || return 1
    git diff --quiet "$tip" origin/main -- "$@" || { echo "another build gave form ids to these files since ${tip:0:9}: $*" >&2; return 1; }
    w=$(mktemp -d "$HOME/.argonia/wt/ids.XXXXXX") && rmdir "$w" && git worktree add -q --detach "$w" origin/main || return 1
    tar -cf - -- "$@" | tar -xf - -C "$w" && git -C "$w" add -- "$@" \
      && git -C "$w" commit -q -m "fast update: the form ids the build of $places gave" -- "$@" && git -C "$w" push -q origin HEAD:main; rc=$?
    git worktree remove --force "$w"
    [ $rc != 0 ] || { landed=1; return 0; }
  done
  return $rc
}
landed=0
trap '[ $landed = 1 ] || ids_back' EXIT; trap 'exit 143' TERM INT HUP
[ -n "${places// }" ] || [ $quests = 1 ] || stop "no place named and no --quests"
[ "$places" = all ] && places=$(python3 -c 'from tools.places import variant; print(" ".join(variant.game_places()))')
for p in $places; do [ -d "newworld/places/$p" ] || stop "no place $p (newworld/places/$p)"; done
base=$(python3 "$repo/tooling/update_base.py" base) && [ -n "$base" ] \
  || stop "no whole set of game files to start from (play-machine.json, copyable.json and ready.json name none on the disk): make one with tooling/ready_build.sh"
here=$(git rev-parse HEAD)
[ "$here" = "$tip" ] || stop "the main tree stands at ${here:0:9}, not main's newest ${tip:0:9}: level it (tooling/level_main.sh) and run again"
foreign=$(tree_foreign); [ -z "$foreign" ] || stop "the main tree holds files not committed: $(tr '\n' ' ' <<<"$foreign")"
tick "plan"
if [ $dry = 1 ]; then
  [ -z "$places" ] || "$py" -m tools.places refresh --dry-run $places | sed 's/^/fast places: /'
  [ -z "$places" ] || echo "fast places: would plan again first (what the write needs and has no standing plan): $(ARGONIA_PLACES_ANY_CODE=1 ARGONIA_PLACES_SHARDS_FROM=${READY_TREE:-$HOME/.argonia/wt/ready}/out/places "$py" -m tools.places.plugin_places owed "$SEAL_DIR/$base/places/plugin/build.json" $places | tail -1 | grep . || echo none)"
  [ -z "$places" ] || echo "fast places: would build $places, run only checks $CHECKS and each draft check"
  if [ $quests = 1 ]; then
    moved=$(git diff --name-only "$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["commit"])' "$SEAL_DIR/$base/manifest.json")" "$tip" -- newworld/story/quests | tr '\n' ' ')
    echo "fast places: would build the quests plugin (compile, set check, round-trip, read-back against design alone); quest files changed since the last checked set: ${moved:-none}"
  fi
  echo "fast places: then a new set from $base"
  tick "plan read"; exit 0
fi
if [ -n "$places" ]; then
  # every other place of the last checked set is written from the plan the shared test made of it (its tree's out),
  # where that plan is of these files and this world file; a place it would leave out stops the update
  # whatever build code made that plan (ARGONIA_PLACES_ANY_CODE): a change of the place build never makes a fast
  # update wait on the shared test to plan the unnamed places again
  export ARGONIA_PLACES_ANY_CODE=1 ARGONIA_PLACES_SHARDS_FROM=${READY_TREE:-$HOME/.argonia/wt/ready}/out/places
  "$py" -m tools.places.plugin_places plan-owed "$SEAL_DIR/$base/places/plugin/build.json" $places \
    || stop "a place carried over from the base set could not be planned again (above)"
  tick "carried places planned"
  [ -z "$bo" ] || { export ARGONIA_REFRESH_NO_CHECKS=1; bolog "place checks ($CHECKS) of $places" "python -m tools.places refresh $places --checks $CHECKS"; }
  "$py" -m tools.places refresh $places --checks "$CHECKS" || stop "a chosen check of $places is red, or the build failed (above)"
  # a kit's models made again while the places were built: the plan left those street blocks out (tools/places/kit_blocks.py)
  "$py" tooling/update_preflight.py --blocks $places || stop "a place's street blocks are not of the kit's models as they stand (above): nothing copied"
  tick "build and checks $CHECKS"
  # never skipped, whatever checks are: a plugin short of a place breaks the quests that name it
  lost=$("$py" -m tools.places.plugin_places missing "$SEAL_DIR/$base/places/plugin/build.json" out/places/plugin/build.json)
  [ -z "$lost" ] || stop "the places plugin built here leaves out places the last checked set holds: $lost (their plans stand on other files or another world file: build them with $places)"
  if [ -n "$bo" ]; then bolog "draft checks" "python -m tools.places draft check <each of $places>"
  else for p in $places; do "$py" -m tools.places draft check "$p" || stop "the draft check of $p is red (above)"; done
  fi
  tick "draft checks"
fi
gen=$(tree_generated)
if [ -n "$gen" ]; then
  land_ids $gen || stop "the form ids could not be committed"
fi
# the plugin's ids are the ones main now holds, or the next build gives its new things other ids than the game has
for p in $places; do
  "$py" -c 'import sys; from tools.places import build as B; sys.exit(not B.ids_stand(B.PLACES / sys.argv[1], B.OUT / "shards" / sys.argv[1]))' "$p" \
    || stop "the form ids of $p in the plugin just written are not the committed ones (newworld/places/$p/formids.json changed under the build)"
done
esp=out/places/plugin/ArgoniaNWPlaces.esp; seq=out/places/plugin/SEQ/ArgoniaNWPlaces.seq
if [ -n "$places" ]; then
  dotnet=("$HOME/.dotnet/dotnet"); [ -x "${dotnet[0]}" ] || dotnet=(dotnet)
  if ! DOTNET_ROOT="$HOME/.dotnet" "${dotnet[@]}" "$(bash tools/ArgoniaPlugin/bin.sh)/ArgoniaPlugin.dll" seq "$esp" "$seq" >/dev/null; then rm -f "$seq"; fi
  pdir=$repo/out/places/plugin
else pdir=$SEAL_DIR/$base/places/plugin; fi
if [ $quests = 1 ]; then
  FORMIDS_FROZEN=1 QUESTS_FAST=1 ARGONIA_PLACES_DIR="$pdir" ARGONIA_SCENES="$SEAL_DIR/$base/ArgoniaScenes.esp" \
    bash tools/ArgoniaPlugin/plugin.sh quests || stop "the quests' chosen checks are red, or their build failed (above)"
  tick "quests built, set check, round-trip, read back"
fi
d=$SEAL_DIR/fast-new
rm -rf "$d.part"; cp -a "$SEAL_DIR/$base" "$d.part" || stop "the last checked set could not be copied"
touch "$d.part"   # its own date, not its base's: a tidy takes a day-old set no mark names (tidy.py unnamed_sets)
if [ -n "$places" ]; then
  cp "$esp" out/places/plugin/build.json "$d.part/places/plugin/" || stop "the places plugin could not be copied"
  if [ -f "$seq" ]; then mkdir -p "$d.part/places/plugin/SEQ"; cp "$seq" "$d.part/places/plugin/SEQ/"; else rm -f "$d.part/places/plugin/SEQ/ArgoniaNWPlaces.seq"; fi
fi
if [ $quests = 1 ]; then
  cp out/ArgoniaQuests.esp "$d.part/ArgoniaQuests.esp" && mkdir -p "$d.part/SEQ" && cp out/SEQ/ArgoniaQuests.seq "$d.part/SEQ/" \
    || stop "the quests plugin could not be copied"
fi
esm=out/newworld/plugin/ArgoniaNewWorld.esm
# the plugins this set carries from its base name the places plugin's records by id: never sent beside one where such an
# id is gone or is another thing (2026-12-23: a wardrobe's id became a keyword's, and every new game crashed)
"$py" -m tools.places.plugin_places links-into "$d.part/places/plugin/ArgoniaNWPlaces.esp" "$SEAL_DIR/$base" "$d.part/links.json" \
  "$d.part/ArgoniaScenes.esp" "$d.part/ArgoniaQuests.esp" "$d.part/Argonia.esp" "$d.part/ArgoniaMapMarkers.esp" \
  || stop "a plugin of the last checked set names a record this places plugin does not hold as it was (above): nothing copied"
# nor with a placed thing a list of ours names that lacks the persistent flag: every new game crashed on one (2026-12-26)
"$py" -m tools.places.placed_links "$esm" "$d.part/Argonia.esp" "$d.part/ArgoniaMapMarkers.esp" \
  "$d.part/places/plugin/ArgoniaNWPlaces.esp" "$d.part/ArgoniaScenes.esp" "$d.part/ArgoniaQuests.esp" \
  || stop "a placed thing is not flagged as its group and our lists need it (above): a new game would crash; nothing copied"
tick "links between the plugins"
if [ -n "$places" ]; then
  # the faces of the people this plugin holds and the base's did not (the rest are made already: seconds)
  # built and judged whole in one reading of the plugin and the clothes' records (two readings took 114 s, 2026-12-23)
  [ -s "$d.part/derived/argonia-faces/accepted.json" ] || ARGONIA_DERIVED="$d.part/derived" "$py" -m tools.places.faces restore || stop "the made faces' record could not be put back (above)"
  FACES_FAST=1 ARGONIA_DERIVED="$d.part/derived" "${HEAVY:-$HOME/.argonia/bin/heavy}" "$py" -m tools.places.faces build --whole "$d.part/faces.json" \
    || { cut -c1-600 "$d.part/faces.json" 2>/dev/null; stop "the faces of the plugin's people could not be made whole (above)"; }
  # the bake's own copy of the plugin, dry (5 s): a fault of it shows here, not in the bake after everything is sent
  "$py" -c 'import sys; from tools.places import build; build._build_tool(); build.tool("faces", sys.argv[1], "-", str(build.WORLD_ESM))' \
    "$d.part/places/plugin/ArgoniaNWPlaces.esp" || stop "the bake's copy of the plugin failed its dry check (above): the new faces could not be baked"
  tick "faces"
fi
kits_list "$d.part" "$d.part/places/plugin/ArgoniaNWPlaces.esp" "$esm" "$d.part/ArgoniaScenes.esp" "$d.part/ArgoniaQuests.esp" "$d.part/Argonia.esp" \
  > "$d.part/kits.list" || stop "the kits' model folders could not be read"
key=fast-$( { [ -z "$places" ] || { cat "$esp"; sha256sum < "$esm"; }; [ $quests = 0 ] || cat out/ArgoniaQuests.esp; cat "$d.part/kits.list"; } | sha256sum | cut -c1-16)
echo "fast places: kits' folders: $(tr '\n' ' ' < "$d.part/kits.list")"
python3 - "$d.part" "$key" "$tip" "$base" "$places" "$CHECKS" "$esm" <<'PY' || stop "the new set's list could not be written"
import hashlib, json, sys, time
from pathlib import Path
d, key, tip, base, places, checks, esm = Path(sys.argv[1]), *sys.argv[2:]
m = json.loads((d / "manifest.json").read_text())
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
m["files"] = {str(p.relative_to(d)): h(p) for p in sorted(d.rglob("*")) if p.is_file() and p.name != "manifest.json"}
if places:   # the world file the plugin was built over, which the update sends when the machine's is another
    m["outside"] = {**m.get("outside", {}), "world": {"path": str(Path(esm).resolve()), "sha256": h(Path(esm))}}
m.update(key=key, commit=tip, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), fast=True, base=base,
         checks=[f"fast update: places '{places}' checked by {checks} and the draft check alone; quests (if carried) by set check, round-trip and read-back alone; everything else is the set {base}"])
(d / "manifest.json").write_text(json.dumps(m, indent=1))
PY
rm -rf "${SEAL_DIR:?}/$key"; mv "$d.part" "$SEAL_DIR/$key"; d=$SEAL_DIR/$key
seal_verify "$d" >/dev/null || stop "the new set does not read back whole"
tick "new set of game files"
echo "fast set: $key"
