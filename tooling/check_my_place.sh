#!/usr/bin/env bash
# Make the game files for the places your change touched, in your own tree, and run those places' checks on them:
# the same checks, and the same table, as when the game files are made after a change reaches main.
#
#   tooling/job_guard.sh run <name> -- tooling/check_my_place.sh <place> [<place> ...]
#
# Run it in your own worktree (its out/ shares main's heavy caches by itself: tools/places/outlink.py). Helstrom takes
# about 4 minutes to make and 1.5 minutes to check; a place whose files have not changed is not made again.
# Prints one row a place: ok, or the red checks. Exit 0 only when every row is green.
set -uo pipefail
[ $# -ge 1 ] || { sed -n 2,9p "$0"; exit 2; }
py=$HOME/.argonia/venv/bin/python; [ -x "$py" ] || py=python3
# the same refresh the shared test runs for this change (only what the change made stale is made and checked again),
# so the two can never disagree
"$py" -m tools.places refresh "$@" || true
echo "What your change was checked on:"
"$py" -m tools.places.verdicts --commit "$(git rev-parse HEAD)" --places "$@"
