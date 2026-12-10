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
# a run on inputs already judged gives that result again (tooling/same_inputs.sh)
source "$(dirname "$0")/same_inputs.sh" "$0" "$@"
py=$HOME/.argonia/venv/bin/python; [ -x "$py" ] || py=python3
# check_my_place.sh <place> --only seat,life,doors,glaze,floating: those rules alone over the place as it stands, every
# red at once, in seconds (tools/places/draft/check.py scoped): the look after each hand change; no stamp
if [ "${2:-}" = --only ]; then exec "$py" -m tools.places draft check "$1" --only "${3:?which rules}"; fi
# the draft check first, as the lane check judges it (only faults this change made; kept by what it read, so `make
# land` reuses it): its first red stops the run before minutes of building the game files
for p in "$@"; do
  "$py" -c 'import sys; sys.path.insert(0, "tooling"); import land_gate as G; sys.exit(0 if G.draft_check(sys.argv[1], "origin/main") else 1)' "$p" \
    || { echo "check_my_place: $p's draft check is red (above): fix it first; nothing built, no stamp"; exit 1; }
done
# the same refresh the shared test runs for this change (only what the change made stale is made and checked again),
# so the two can never disagree
# a refresh whose build or plugin write failed checked nothing: its results would be of older files, never these
rout=$(mktemp); "$py" -m tools.places refresh "$@" 2>&1 | tee "$rout" || true
if grep -qE "refresh: the build failed|ArgoniaPlacesBuild [a-z]+ failed" "$rout"; then
  echo "check_my_place: the places could not be built from these files (above): nothing checked, no stamp; fix the build, run again"
  rm -f "$rout"; exit 1
fi
rm -f "$rout"
echo "What your change was checked on:"
"$py" -m tools.places.verdicts --commit "$(git rev-parse HEAD)" --places "$@"; rc=$?
# the quests' world checks for every quest thing and person placed in these places, over the places as changed: a
# place change that moves or removes a ref a quest uses is red here, as the shared test would find it
placed=""; for p in "$@"; do [ -s "newworld/places/$p/quests.jsonl" ] && placed=1; done
if [ -n "$placed" ]; then
  forms=$(mktemp -d); trap 'rm -rf "$forms"' EXIT
  "$py" -m tools.questform compile --world --out "$forms" >/dev/null 2>&1
  if wc=$("$py" -m tools.questform.worldcheck --forms "$forms" --out out/places --places "$@" 2>&1); then
    echo "  ok  quest world checks (reach, hostiles at switch-on) for the quests placed here"
  else
    grep -E '^FAIL' <<<"$wc" | sed 's/^/  NO  /' | head -20; rc=1; qfail=1
  fi
fi
# green: a stamp of exactly these place files, which `make land` reads for a change to doors, units, land or people
# red: the stamp all the same when every red it shows is already on main (the shared test's last check of the
# place), each let through said; a red of this change's own refuses
if [ "$rc" = 0 ]; then "$py" tooling/place_stamp.py write "$@"
elif [ -z "${qfail:-}" ]; then "$py" tooling/place_stamp.py write-if-only-main-reds "$@" && echo "  stamped for landing: every red above is already on main"; fi
exit $rc
