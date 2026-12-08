#!/usr/bin/env bash
# Make the quest files for your change in your own tree and run the checks the game files are judged on: each quest
# read back from the built plugin and compared with its design, then the checks of the whole set (seed, talk, quest
# records, placements, every quest starts, core holds, speaks first, hostiles at switch-on, reach). Prints one row a quest and one for the set, the
# same rows as the table of the game files.
#
#   tooling/job_guard.sh run <name> -- tooling/check_my_quests.sh
#
# Run it in your own worktree after any change to a quest, a quest form, a line, a proving-ground station or the
# quest builder. The quests are built over the checked game files of main's newest ready version (state/ready.json);
# where your change touches a place or a scene, over that place and those scenes made here from your files first, so
# the quests never read a places or scenes file of other files than yours.
set -uo pipefail
case "${1:-}" in -h|--help) sed -n 2,10p "$0"; exit 0 ;; esac
# a run on inputs already judged gives that result again (tooling/same_inputs.sh)
source "$(dirname "$0")/same_inputs.sh" "$0" "$@"
main=${ARGONIA_MAIN:-/home/ubuntu/skyrim-argonia}
# at its first second, never after minutes of work: what it reads must be its own tree's
[ "$(git rev-parse --show-toplevel)" != "$(cd "$main" && pwd -P)" ] \
  || { echo "check_my_quests: refused at once: run it in your own worktree (tooling/worktree.sh <path>), not the main tree"; exit 2; }
state=${ARGONIA_STATE:-$HOME/.argonia/state}
py=$HOME/.argonia/venv/bin/python; [ -x "$py" ] || py=python3
ready=$state/seals/$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["build"])' "$state/ready.json" 2>/dev/null)
git fetch -q origin 2>/dev/null || true
# Argonia.esp made from this tree's plugin/ when it has none or an older one: without it the load order falls back to the
# main tree's out/Argonia.esp, which may predate plugin/ (four vanilla quests read as starting with the game, 2026-12-08)
if [ -d plugin/Argonia ] && { [ ! -f out/Argonia.esp ] || [ -n "$(find plugin/Argonia -newer out/Argonia.esp -print -quit 2>/dev/null)" ]; }; then
  bash tools/ArgoniaPlugin/plugin.sh build >/dev/null || { echo "check_my_quests: Argonia.esp could not be made from plugin/ (plugin.sh build)"; exit 1; }
fi
mine=$( { git diff --name-only origin/main...HEAD; git status --porcelain | cut -c4-; } 2>/dev/null | sort -u)
changed=$(grep -oE '^newworld/places/[^/]+/' <<<"$mine" | cut -d/ -f3 | sort -u | tr '\n' ' ')
if [ -n "${changed// }" ]; then
  # the places plugin must hold every place (the talk and the quests name people of all of them): every place this
  # change does not touch is the shared test's own plan of main's newest commit (its tree, READY_TREE), then the
  # touched ones are made over them
  rshards=${READY_TREE:-$HOME/.argonia/wt/ready}/out/places/shards
  if [ -d "$rshards" ]; then
    mkdir -p out/places/shards
    for sh in "$rshards"/*/; do
      pid=$(basename "$sh"); case " $changed " in *" $pid "*) continue ;; esac
      rm -rf "out/places/shards/$pid"; cp -a "${sh%/}" "out/places/shards/$pid"
    done
  fi
  "$py" -m tools.places refresh $changed || { echo "check_my_quests: the places your change touches could not be made (above)"; exit 1; }
  places=out/places/plugin
# the ready version's places when its seal holds what the reach check reads (each place's built shard), else main's
elif [ -f "$ready/places/plugin/ArgoniaNWPlaces.esp" ] && [ -d "$ready/places/shards" ]; then places=$ready/places/plugin
else places=$main/out/places/plugin; fi
if grep -qE '^newworld/story/(scenes|talk)/' <<<"$mine"; then
  ARGONIA_PLACES_DIR="$places" bash tools/ArgoniaPlugin/plugin.sh scenes || exit 1
  scenes=out/ArgoniaScenes.esp
elif [ -f "$ready/ArgoniaScenes.esp" ]; then scenes=$ready/ArgoniaScenes.esp
else scenes=$main/out/ArgoniaScenes.esp; fi
# the builder this tree builds, in a folder of its own: out/tools is shared by every worktree, and another lane's
# build there between this build and its run would check this change with that lane's builder
export ARGONIA_PLUGIN_BIN="${ARGONIA_PLUGIN_BIN:-$HOME/.argonia/plugin-bin/$(basename "$(git rev-parse --show-toplevel)")}"
ARGONIA_PLACES_DIR="$places" ARGONIA_SCENES="$scenes" bash tools/ArgoniaPlugin/plugin.sh quests "$@"
echo "What your change was checked on:"
"$py" -m tools.places.verdicts --out "$places/.." --commit "$(git rev-parse HEAD)" --quests-only; rc=$?
# ids this build gave that the tree has not committed: the shared test never gives them, so they go with the change
if [ -n "$(git status --porcelain -- newworld/story/quests/formids.json newworld/story/scenes/formids.json)" ]; then
  echo "  NO  form ids given here and not committed: commit newworld/story/quests/formids.json with your change"
  rc=1
fi
exit $rc
