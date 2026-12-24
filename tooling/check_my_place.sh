#!/usr/bin/env bash
# The check a place agent runs after each hand change, and the lane check's place step: the rows this branch changed
# since main and the rules they reach, a finding main already has printed apart as main's (tools/places/lanecheck.py).
#
#   tooling/check_my_place.sh [<place> ...]                    seconds to a minute or two; what `make land` runs
#   tooling/check_my_place.sh <place> --only seat,doors,...    those rules alone over the whole place
#   tooling/job_guard.sh run <name> -- tooling/check_my_place.sh [<place> ...] --whole [--keep "<reason>"]
#       the place's game files made in your own tree and every built check run on them, as the shared test runs them
#       after landing: never a step before landing; for a lane that wants them first.
#
# The places are chosen by the change itself (tooling/place_set.py): those whose files changed against origin/main, plus
# Helstrom and outpost m6 when shared build or check code changed; one named beyond them is dropped, said why.
#
# Run it in your own worktree (its out/ shares main's heavy caches by itself: tools/places/outlink.py). Helstrom takes
# about 4 minutes to make and 1.5 minutes to check; a place whose files have not changed is not made again.
# Prints one row a place: ok, or the red checks. Exit 0 only when every row is green.
set -uo pipefail
case "${1:-}" in -h|--help) sed -n 2,12p "$0"; exit 0 ;; esac
# first, in seconds: a lane whose check code is older than main's rebases before any long check
# (and every other refusal of the lane check that needs no build: the commits' trailers, the ledgers, the no-assets
# guard, all said at once)
python3 "$(dirname "$0")/land_gate.py" --tooling-behind origin/main || exit 1   # "rebase first", said in the first second
python3 "$(dirname "$0")/land_gate.py" --preflight origin/main || exit 1
# a run on inputs already judged gives that result again (tooling/same_inputs.sh)
source "$(dirname "$0")/same_inputs.sh" "$0" "$@"
py=$HOME/.argonia/venv/bin/python; [ -x "$py" ] || py=python3
# check_my_place.sh <place> --only seat,life,doors,glaze,floating: those rules alone over the place as it stands, every
# red at once, in seconds (tools/places/draft/check.py scoped): the look after each hand change; no stamp
if [ "${2:-}" = --only ]; then exec "$py" -m tools.places draft check "$1" --only "${3:?which rules}"; fi
# the places are the ones this change owes (tooling/place_set.py: those whose files changed, plus the proving places when
# shared build or check code changed); a place named beyond them is dropped with a line saying so, unless --keep
# "<reason>"; with none owed, nothing is built
keep=(); named=(); whole=""
while [ $# -gt 0 ]; do case "$1" in --keep) keep=(--keep "$2"); shift 2 ;; --whole) whole=1; shift ;; *) named+=("$1"); shift ;; esac; done
if [ -z "$whole" ]; then
  if [ ${#named[@]} -eq 0 ]; then
    mapfile -t named < <(git diff --name-only "$(git merge-base HEAD origin/main)" -- newworld/places/ newworld/sources/stock/places/ newworld/sources/people/ \
      | awk -F/ '$2=="places" && NF>3{print $3} $2=="sources" && /\.json$/{sub(/\.json$/,"",$NF); print $NF}' | sort -u)
  fi
  [ ${#named[@]} -gt 0 ] || { echo "check_my_place: no place's files changed on this branch: nothing to judge"; exit 0; }
  exec "$py" -m tools.places.lanecheck "${named[@]}" --base origin/main
fi
mapfile -t places < <("$py" tooling/place_set.py "${named[@]}" "${keep[@]}")
[ ${#places[@]} -gt 0 ] || { echo "check_my_place: this change owes no place's check (no place's files changed, no shared build or check code): nothing built"; exit 0; }
set -- "${places[@]}"
echo "check_my_place: checking ${places[*]}"
t_start=$(date +%s)
# the draft check first, as the lane check judges it (only faults this change made; kept by what it read, so `make
# land` reuses it): its first red stops the run before minutes of building the game files
for p in "$@"; do
  "$py" -c 'import sys; sys.path.insert(0, "tooling"); import land_gate as G; sys.exit(0 if G.draft_check(sys.argv[1], "origin/main") else 1)' "$p" \
    || { echo "check_my_place: $p's draft check is red (above): fix it first; nothing built, no stamp"; exit 1; }
done
# the same refresh the shared test runs for this change (only what the change made stale is made and checked again),
# so the two can never disagree
# a refresh whose build or plugin write failed checked nothing: its results would be of older files, never these
rout=$(mktemp); trap 'rm -f "$rout"' EXIT; "$py" -m tools.places refresh "$@" 2>&1 | tee "$rout" || true
if grep -qE "refresh: the build failed|ArgoniaPlacesBuild [a-z]+ failed" "$rout"; then
  echo "check_my_place: the places could not be built from these files (above): nothing checked, no stamp; fix the build, run again"
  rm -f "$rout"; exit 1
fi
# per place: its check's wall time and its wait for memory; the build's waits; the run's whole time
"$py" - "$rout" "$t_start" "$@" <<'TIMES'
import re, sys, time
log = open(sys.argv[1], errors="replace").read()
for p in sys.argv[3:]:
    m = re.search(rf"^check {re.escape(p)}: .* in ([0-9.]+) s", log, re.M)
    w = sum(float(x) for x in re.findall(rf"heavy: admitted place check {re.escape(p)} at \S+ after ([0-9.]+) s waiting", log))
    print(f"  time {p}: checked in {m.group(1) if m else '?'} s, waited {w:.0f} s for memory")
b = sum(float(x) for x in re.findall(r"heavy: admitted place build \w+ at \S+ after ([0-9.]+) s waiting", log))
print(f"  time build: waited {b:.0f} s for memory; whole run so far {time.time() - float(sys.argv[2]):.0f} s")
TIMES
rm -f "$rout"
echo "What your change was checked on:"
"$py" -m tools.places.verdicts --commit "$(git rev-parse HEAD)" --places "$@"; rc=$?
# the quests' world checks for every quest thing and person placed in these places, over the places as changed: a
# place change that moves or removes a ref a quest uses is red here, as the shared test would find it
placed=""; for p in "$@"; do [ -s "newworld/places/$p/quests.jsonl" ] && placed=1; done
if [ -n "$placed" ]; then
  forms=$(mktemp -d); trap 'rm -rf "$forms"; rm -f "$rout"' EXIT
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
# with it, the lane's own shared-code change as checked (every_place_stamp record), so a rebase onto others' code keeps it
if [ "$rc" = 0 ]; then "$py" tooling/place_stamp.py write "$@" && "$py" tooling/every_place_stamp.py record "$@"
elif [ -z "${qfail:-}" ]; then "$py" tooling/place_stamp.py write-if-only-main-reds "$@" && "$py" tooling/every_place_stamp.py record "$@" && echo "  stamped for landing: every red above is already on main"; fi
exit $rc
