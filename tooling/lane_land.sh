#!/usr/bin/env bash
# Land a lane: its branch onto origin/main, then its worktree and branch gone.
#   tooling/land_queue.sh add [--place] <worktree>   the lead's one command per lane: landings run one at a time, in
#                                                    order, so main never moves under a landing's gate
#   tooling/lane_land.sh <worktree>                  one landing (what the queue runs)
# Steps, each skipped when already done, so a rerun after an interrupt carries on from where it stopped:
#   1. tooling/land_ready.sh: a dirty tree, a conflict or a ruff fault refuses before any long step, with the one
#      thing to run; merge commits are squashed, generated files and stale built checks cured in the lane
#   2. rebase the lane's branch on origin/main (a conflict stops here, the rebase undone: resolve it in the lane)
#   3. the gate in the lane's worktree (`make check GATE_BASE=origin/main`, scoped to what the
#      branch changed; LANE_GATE overrides the command); red refuses. Skipped when a green run of this very tree and
#      scope is stamped (`tooling/gate.py green`: the rebased tree's content, its base and the built outputs the
#      stages read, keyed as the gate keys a green run); anything else runs it
#   4. push to origin/main (main moved meanwhile: back to 2, up to three times); then the lane's own current built
#      place outputs move into the main tree's out/ (python -m tools.places.publish)
#   5. level the main tree (tooling/level_main.sh --auto): stale leftovers cleared, real work and the owner's edits kept,
#      fast-forwarded; while a job runs from it (a job that only waits does not count), job_guard levels it at that job's end
#   6. remove the worktree and delete its branch, once everything in it is on main (tooling/tidy.py's content rule);
#      LANE_KEEP=1 keeps both, for a lane whose agent still has work in that worktree (it is tidied when it next lands)
# The only way a lane lands; its gate is the scoped one, never a full run (`make check-all WHY=deploy|phase-close` is for a
# deploy and a phase's close only; owner, 2026-11-21).
# Never runs stash, reset --hard or a checkout of paths; never touches another lane's worktree.
set -euo pipefail
export LANE_LANDING=1   # its gate goes ahead of a lane's rehearsal for the processors (tooling/cpu_turn.py)
die() { echo "lane_land: $*" >&2; exit 1; }
[ $# -eq 1 ] || die "usage: lane_land.sh <worktree>"
here=$(cd "$(dirname "$0")" && pwd)
wt=$(cd "$1" 2>/dev/null && pwd) || die "no such worktree: $1"
main=$(dirname "$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)")
[ "$(git -C "$wt" rev-parse --path-format=absolute --git-common-dir)" = "$main/.git" ] || die "$wt is not a worktree of $main"
[ "$wt" != "$main" ] || die "that is the main tree, not a lane"
branch=$(git -C "$wt" symbolic-ref -q --short HEAD) || die "$wt is on no branch"
PY=$(ls "$HOME/.argonia/venv/bin/python" 2>/dev/null || command -v python3)

# everything a landing would refuse for short of the gate, in seconds, the mechanical part cured in the lane
# (tooling/land_ready.sh: a clean tree, merges squashed, a trial merge, ruff, generated files, stale built checks)
"$here/land_ready.sh" "$wt" || die "refused: not ready to land (the line above says what to run)"
git -C "$main" fetch -q origin || die "fetch failed"

landed=""
for try in 1 2 3; do
  git -C "$main" fetch -q origin || die "fetch failed"
  if [ -z "$(git -C "$wt" rev-list -n1 origin/main..HEAD)" ] || "$PY" "$here/tidy.py" landed "$wt" >/dev/null 2>&1; then
    landed=1; echo "nothing left to land: $branch is on origin/main"; break
  fi
  if ! git -C "$wt" -c merge.atlas-record.driver="python3 $here/atlas_merge.py %O %A %B" rebase -q origin/main >/dev/null 2>&1; then
    files=$(git -C "$wt" diff --name-only --diff-filter=U 2>/dev/null | tr '\n' ' ')
    git -C "$wt" rebase --abort >/dev/null 2>&1 || true
    die "refused: $branch conflicts with origin/main in: ${files:-?} (rebase undone); in the lane: git rebase origin/main, resolve, land again"
  fi
  # main moved since the readiness check: what it made stale (a built check, a generated file) is cured again
  [ "$try" = 1 ] || "$here/land_ready.sh" "$wt" || die "refused: not ready to land after main moved (the line above says what to run)"
  # The gate reads the lane's own out/: the main tree's shared caches linked in, and for a place the lane has
  # not built the main tree's built check, judged against the lane's files by content (tools/places/outlink.py).
  grc=0
  if [ -z "${LANE_GATE:-}" ] && (cd "$wt" && GATE_PY="$PY" "$PY" tooling/gate.py green --base origin/main); then
    :   # this very tree and scope already ran green: the gate is not paid twice
  else
    (cd "$wt" && ${LANE_GATE:-make check GATE_BASE=origin/main}) || grc=$?
  fi
  [ $grc -eq 0 ] || die "refused: the gate is red in $wt; nothing pushed; its first failure above; rerun it with: (cd $wt && make check GATE_BASE=origin/main)"
  if git -C "$wt" push -q origin HEAD:main 2>/dev/null; then
    landed=1; echo "pushed: origin/main is at $(git -C "$wt" rev-parse --short HEAD)"; break
  fi
  echo "push refused (main moved); rebasing again"
done
[ -n "$landed" ] || die "push still refused after three tries (main kept moving); $branch is rebased and kept: land it through tooling/land_queue.sh add $wt"

# A lane never publishes a page: what the new main owes (the Atlas, the story explorer) is recorded for the lead,
# who publishes from the levelled main tree (python3 tooling/pages.py owed, then mark).
"$PY" "$here/pages.py" owe "$wt" || echo "lane_land: recording the owed pages failed; run python3 tooling/pages.py owe" >&2


# The main tree (the studio serves it) follows: tooling/level_main.sh clears its provably stale leftovers and
# fast-forwards it; while a job runs from it, job_guard levels it when that job ends. It never fails the landing.
"$here/level_main.sh" --tree "$main" --auto || true

# origin/main (and, once levelled, the main tree) holds the lane's files: the lane's own built outputs of each place
# whose built check is current for them (check, plan, draft check, map, navmesh, and the places plugin) move into the
# main tree's out/, so its built checks stay current for its files. Nothing else of the lane's out/ reaches the main tree's.
(cd "$wt" && "$PY" -m tools.places.publish "$wt") || echo "lane_land: publishing the lane's built places failed; main's built checks of them are owed a refresh" >&2

if [ "${LANE_KEEP:-0}" = 1 ]; then
  echo "lane_land: kept the worktree $wt (LANE_KEEP=1): its agent still works in it"
else
  "$PY" "$here/tidy.py" remove "$wt"
fi
