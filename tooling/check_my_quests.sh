#!/usr/bin/env bash
# Make the quest files for your change in your own tree and run the checks the game files are judged on: each quest
# read back from the built plugin and compared with its design, then the checks of the whole set (seed, talk, quest
# records, placements, every quest starts, core holds, speaks first, hostiles at switch-on, reach). Prints one row a quest and one for the set, the
# same rows as the table of the game files.
#
#   tooling/job_guard.sh run <name> -- tooling/check_my_quests.sh
#
# Run it in your own worktree after any change to a quest, a quest form, a line, a proving-ground station or the
# quest builder. The quests are built over this commit's places and scenes game files, made here (the places your
# change does not touch from the shared test's own plans where they are of this tree's files), so the quests never read
# a places or scenes file of other files than yours; the run says which files of what hour it judged on.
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
git fetch -q origin 2>/dev/null || true
# Argonia.esp made from this tree's plugin/ when it has none or an older one: without it the load order falls back to the
# main tree's out/Argonia.esp, which may predate plugin/ (four vanilla quests read as starting with the game, 2026-12-08)
if [ -d plugin/Argonia ] && { [ ! -f out/Argonia.esp ] || [ -n "$(find plugin/Argonia -newer out/Argonia.esp -print -quit 2>/dev/null)" ]; }; then
  bash tools/ArgoniaPlugin/plugin.sh build >/dev/null || { echo "check_my_quests: Argonia.esp could not be made from plugin/ (plugin.sh build)"; exit 1; }
fi
mine=$( { git diff --name-only origin/main...HEAD; git status --porcelain | cut -c4-; } 2>/dev/null | sort -u)
# a check never writes a tracked file: refresh --no-level says a place behind the world is main's to level and builds it
# as committed, never brings it level here (2026-12-20: a lane's quest check rewrote 78 of Helstrom's rows)
# only the places the quest change itself touches (tooling/quest_places.py): a place changed in other ways is another
# lane's place work, taken here from the shared test's plans
changed=$(python3 tooling/quest_places.py <<<"$mine")
# the places game file is always this commit's: every place this change does not touch is taken from the shared test's
# own plans of main's newest commit (its tree, READY_TREE), each kept only where its plan is of this tree's files (the
# build's key: a place whose files differ here is planned again), then the plugin is written here; never another
# tree's plugin of another hour (2026-12-08: a quest check fell back to the main tree's places of 05:45 and judged a walk
# on a walking mesh nine hours old)
rshards=${READY_TREE:-$HOME/.argonia/wt/ready}/out/places/shards
if [ -d "$rshards" ]; then
  mkdir -p out/places/shards
  for sh in "$rshards"/*/; do
    pid=$(basename "$sh"); case " $changed " in *" $pid "*) continue ;; esac
    rm -rf "out/places/shards/$pid"; cp -a "${sh%/}" "out/places/shards/$pid"
  done
fi
if [ -n "${changed// }" ]; then
  "${HEAVY:-$HOME/.argonia/bin/heavy}" "$py" -m tools.places refresh --no-level $changed || { echo "check_my_quests: the places your change touches could not be made (above)"; exit 1; }
else
  # no place touched: the plugin is written over main's built plans, planning again only a place with no current plan
  # (refresh: a standing plan returns at once), through the admission like every build (2026-12-20: a plain build of
  # every place planned four at once outside it)
  # shellcheck disable=SC2046
  "${HEAVY:-$HOME/.argonia/bin/heavy}" "$py" -m tools.places refresh --no-level $("$py" -c 'from pathlib import Path; from tools.places import variant; print(" ".join(variant.game_places(Path("newworld/places"))))') \
    >/dev/null || { echo "check_my_quests: the places game file could not be written for this commit (python -m tools.places refresh)"; exit 1; }
fi
places=out/places/plugin
if grep -qE '^newworld/story/(scenes|talk)/' <<<"$mine"; then
  ARGONIA_PLACES_DIR="$places" bash tools/ArgoniaPlugin/plugin.sh scenes || exit 1
  scenes=out/ArgoniaScenes.esp
else   # the scenes over this commit's places, made here: never another tree's of another hour
  ARGONIA_PLACES_DIR="$places" bash tools/ArgoniaPlugin/plugin.sh scenes || exit 1
  scenes=out/ArgoniaScenes.esp
fi
# which game files the quests are judged on, and of what hour
for f in "$places/ArgoniaNWPlaces.esp" "$scenes"; do
  echo "check_my_quests: judged on $f ($(sha256sum < "$f" | cut -c1-8), made $(date -r "$f" '+%Y-%m-%d %H:%M'))"
done
# the builder is this tree's own build, kept by the content of its sources (tools/ArgoniaPlugin/bin.sh)
ARGONIA_PLACES_DIR="$places" ARGONIA_SCENES="$scenes" bash tools/ArgoniaPlugin/plugin.sh quests "$@"
echo "What your change was checked on:"
"$py" -m tools.places.verdicts --out "$places/.." --commit "$(git rev-parse HEAD)" --quests-only; rc=$?
# ids this build gave that the tree has not committed: the shared test never gives them, so they go with the change
if [ -n "$(git status --porcelain -- newworld/story/quests/formids.json newworld/story/scenes/formids.json)" ]; then
  echo "  NO  form ids given here and not committed: commit newworld/story/quests/formids.json with your change"
  rc=1
fi
exit $rc
