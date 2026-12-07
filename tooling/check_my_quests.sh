#!/usr/bin/env bash
# Make the quest files for your change in your own tree and run the checks the game files are judged on: each quest
# read back from the built plugin and compared with its design, then the checks of the whole set (seed, talk, quest
# records, placements, every quest starts, core holds, speaks first, hostiles at switch-on, reach). Prints one row a quest and one for the set, the
# same rows as the table of the game files.
#
#   tooling/job_guard.sh run <name> -- tooling/check_my_quests.sh
#
# Run it in your own worktree after any change to a quest, a quest form, a line, a proving-ground station or the
# quest builder. The quests are built over main's places and scenes files where your tree has not made its own.
set -uo pipefail
case "${1:-}" in -h|--help) sed -n 2,10p "$0"; exit 0 ;; esac
main=${ARGONIA_MAIN:-/home/ubuntu/skyrim-argonia}
places=out/places/plugin; [ -f "$places/ArgoniaNWPlaces.esp" ] || places=$main/out/places/plugin
scenes=out/ArgoniaScenes.esp; [ -f "$scenes" ] || scenes=$main/out/ArgoniaScenes.esp
# the builder this tree builds, in a folder of its own: out/tools is shared by every worktree, and another lane's
# build there between this build and its run would check this change with that lane's builder
export ARGONIA_PLUGIN_BIN="${ARGONIA_PLUGIN_BIN:-$HOME/.argonia/plugin-bin/$(basename "$(git rev-parse --show-toplevel)")}"
ARGONIA_PLACES_DIR="$places" ARGONIA_SCENES="$scenes" bash tools/ArgoniaPlugin/plugin.sh quests "$@"
py=$HOME/.argonia/venv/bin/python; [ -x "$py" ] || py=python3
echo "What your change was checked on:"
"$py" -m tools.places.verdicts --out "$places/.." --commit "$(git rev-parse HEAD)" --quests-only; rc=$?
# ids this build gave that the tree has not committed: the shared test never gives them, so they go with the change
if [ -n "$(git status --porcelain -- newworld/story/quests/formids.json newworld/story/scenes/formids.json)" ]; then
  echo "  NO  form ids given here and not committed: commit newworld/story/quests/formids.json with your change"
  rc=1
fi
exit $rc
