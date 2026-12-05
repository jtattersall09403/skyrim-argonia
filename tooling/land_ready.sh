#!/usr/bin/env bash
# Is a lane ready to land? Everything a landing would refuse for, short of the gate, in seconds; what is mechanical it
# cures itself (committed by path in the lane), the rest it names with the one thing to run.
#   tooling/land_ready.sh <worktree>
# Agents run it before they say "ready"; tooling/lane_land.sh and tooling/place_land.sh run it first.
#   1. a clean tree (uncommitted or untracked files refuse: the lane commits or deletes them)
#   2. merge commits on the branch: squashed into one commit on the newest main it merged (the tree kept exactly), so
#      the rebase replays only the lane's own change
#   3. a trial merge with origin/main (git merge-tree: nothing checked out, nothing moved): a conflict names its files
#   4. the branch rebased on origin/main (so what follows runs main's tools); ruff on its changed Python files
#   5. each changed place's files in canonical order (tools.places.canonical), committed; the world tables never built here (tools.newworld.refresh --landing: a lane that changed their sources lands the tables it made, else is refused); files rewritten by the steps are
#      committed in the lane
#   6. each place the branch changes has its built check current (tools.places.landing stale): a stale one is built
#      and checked here (python -m tools.places refresh <places>)
# LAND_READY_SKIP_BUILD=1 skips 5 and 6; LAND_READY_REFRESH, LAND_READY_STALE and LAND_READY_BUILD stand in for them (tests).
set -euo pipefail
die() { echo "land_ready: $*" >&2; exit 1; }
[ $# -eq 1 ] || die "usage: land_ready.sh <worktree>"
here=$(cd "$(dirname "$0")" && pwd)
wt=$(cd "$1" 2>/dev/null && pwd) || die "no such worktree: $1"
branch=$(git -C "$wt" symbolic-ref -q --short HEAD) || die "$wt is on no branch"
PY=$(ls "$HOME/.argonia/venv/bin/python" 2>/dev/null || command -v python3)
RUFF=$(ls "$HOME/.argonia/venv/bin/ruff" 2>/dev/null || command -v ruff || true)
commit() {  # commit the named paths in the lane, by path
  git -C "$wt" add -- "$@" && git -C "$wt" commit -q -m "Regenerated for landing: $*" -- "$@"
}

# a place's time log (append-only rows jobs and passes write, this script's own builds among them) never refuses a
# landing: its rows are committed as they stand
mapfile -t tl < <(git -C "$wt" status --porcelain -- 'newworld/places/*/timelog.jsonl' | cut -c4-)
if [ ${#tl[@]} -gt 0 ]; then
  commit "${tl[@]}"
  echo "land_ready: time log rows committed (${tl[*]})"
fi
[ -z "$(git -C "$wt" status --porcelain)" ] || { git -C "$wt" status --short | head -10 >&2
  die "refused: uncommitted or untracked files in $wt (above); commit them by path or delete them, then run again"; }
git -C "$wt" fetch -q origin 2>/dev/null || die "fetch failed"

if [ -n "$(git -C "$wt" rev-list --merges -n1 origin/main..HEAD)" ]; then
  base=$(git -C "$wt" merge-base origin/main HEAD)
  msg=$(git -C "$wt" log --no-merges --format='%s' "$base..HEAD" -- | head -20)
  tree=$(git -C "$wt" rev-parse 'HEAD^{tree}')
  new=$(printf '%s\n\n(squashed for landing: the branch held merge commits)\n' "${msg:-$branch}" \
        | git -C "$wt" commit-tree "$tree" -p "$base")
  git -C "$wt" update-ref -m "land_ready: squash merges" "refs/heads/$branch" "$new"
  echo "land_ready: $branch held merge commits: squashed into $(git -C "$wt" rev-parse --short HEAD) on $(git -C "$wt" rev-parse --short "$base")"
fi

if ! out=$(git -C "$wt" merge-tree --write-tree --name-only origin/main HEAD 2>&1); then
  files=$(printf '%s\n' "$out" | sed -n '2,/^$/p' | grep -v '^$' | grep -vx 'tools/newworld/atlas.json' || true)
  if [ -n "$files" ]; then
    die "refused: $branch conflicts with origin/main in: $(echo $files); in the lane: git rebase origin/main, resolve those files, run again"
  fi
fi

# the merge is clean: rebase now, so the checks and builds below run main's tools on the lane's files
git -C "$wt" -c merge.atlas-record.driver="python3 $here/atlas_merge.py %O %A %B" rebase -q origin/main >/dev/null 2>&1 \
  || { git -C "$wt" rebase --abort >/dev/null 2>&1 || true
       die "refused: $branch does not rebase on origin/main; in the lane: git rebase origin/main, resolve, run again"; }

mapfile -t pyc < <(git -C "$wt" diff --name-only --diff-filter=d origin/main...HEAD -- '*.py')
if [ -n "$RUFF" ] && [ ${#pyc[@]} -gt 0 ]; then
  (cd "$wt" && "$RUFF" check -q "${pyc[@]}") \
    || die "refused: ruff faults above; in the lane: $RUFF check --fix ${pyc[*]}, commit, run again"
fi

if [ "${LAND_READY_SKIP_BUILD:-0}" != 1 ]; then
  # each changed place's files in the canonical order the draft check's round trip demands (committed below)
  mapfile -t cplaces < <(git -C "$wt" diff --name-only origin/main...HEAD -- newworld/places \
    | awk -F/ 'NF>3 && $3 !~ /@/ {print $3}' | sort -u)
  for pid in "${cplaces[@]}"; do
    [ -f "$wt/newworld/places/$pid/place.json" ] || continue
    (cd "$wt" && bash -c "${LAND_READY_CANON:-$PY -m tools.places.canonical} $pid") >/dev/null \
      || die "refused: python -m tools.places.canonical $pid failed in $wt"
  done
  mapfile -t canon < <(git -C "$wt" status --porcelain | cut -c4-)
  if [ ${#canon[@]} -gt 0 ]; then
    commit "${canon[@]}"
    echo "land_ready: place files put in canonical order and committed (${canon[*]})"
  fi
  (cd "$wt" && bash -c "${LAND_READY_REFRESH:-$PY -m tools.newworld.refresh --landing origin/main}") || die "refused: the world tables (the line above says what to run)"
  mapfile -t gen < <(git -C "$wt" status --porcelain | cut -c4-)
  if [ ${#gen[@]} -gt 0 ]; then
    commit "${gen[@]}"
    echo "land_ready: generated files were behind: refreshed and committed (${gen[*]})"
  fi
  todo=$(cd "$wt" && bash -c "${LAND_READY_STALE:-$PY -m tools.places.landing stale origin/main}") || die "refused: python -m tools.places.landing stale failed"
  todo=$(echo $todo)   # one line: the stale tool names a place a line, and bash -c runs each line as a command
  if [ -n "$todo" ]; then
    echo "land_ready: built checks stale for:" $todo "- building and checking them"
    (cd "$wt" && bash -c "${LAND_READY_BUILD:-$PY -m tools.places refresh} $todo") \
      || die "refused: the build or check of $todo failed; its report: python -m tools.places check <place>"
    mapfile -t built < <(git -C "$wt" status --porcelain | cut -c4-)
    if [ ${#built[@]} -gt 0 ]; then   # what the build regenerates (form ids and the like) lands with the place
      commit "${built[@]}"
      echo "land_ready: the build regenerated tracked files: committed (${built[*]})"
    fi
  fi
fi
echo "land_ready: $branch is ready to land"
