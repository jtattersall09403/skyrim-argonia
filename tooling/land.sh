#!/usr/bin/env bash
# tooling/land.sh <worktree>: land a lane on main, in seconds, run by the lane's own agent.
#
#   1. the worktree is clean and its HEAD's tree carries the lane check's green stamp (`make land` in the lane,
#      tooling/land_gate.py), else refused: run make land, commit, land again;
#   2. fetch, rebase onto origin/main (ledgers merge by their rows' keys: .gitattributes, tooling/ledgers.py), the no-assets guard on what
#      the lane adds, nothing of another lane's undone unsaid (guards/undoes.py), push; a push race fetches, rebases and pushes again; a true conflict is the only refusal and
#      names its files;
#   3. when the rebase brought in a change to something the lane check read, the lane check again (only then);
#   4. the pages main now owes recorded (tooling/pages.py owe), the main tree levelled (level_main.sh), the worktree
#      and its branch removed (LANE_KEEP=1 keeps them).
# Nothing is built, checked or published here: main is judged after, by the shared test's table (tooling/ready_build.sh; docs/design/gate.md).
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PY:-$HOME/.argonia/venv/bin/python}"; [ -x "$PY" ] || PY=python3
die() { echo "land: $*" >&2; exit 1; }
[ $# -eq 1 ] || die "usage: tooling/land.sh <worktree>"
wt="$(cd "$1" 2>/dev/null && pwd)" || die "no worktree $1"
branch=$(git -C "$wt" rev-parse --abbrev-ref HEAD)
main="$(dirname "$(git -C "$wt" rev-parse --path-format=absolute --git-common-dir)")"
[ "$wt" != "$main" ] || die "the main tree never lands itself: land from a lane's worktree"
# one landing command at a time in a worktree: the lock `make land` takes too (tooling/land_gate.py, lock_worktree)
lock="$(git -C "$wt" rev-parse --absolute-git-dir)/land.lock"
exec 9<>"$lock" || die "the lock $lock could not be opened"
flock -n 9 || die "$(cat "$lock" 2>/dev/null) is at work in this worktree: wait for it to end, then land again"
printf 'land.sh (pid %s, since %s)' "$$" "$(date +%H:%M:%S)" > "$lock"
export LAND_LOCK_HELD="$lock"
# what a check's own runs wrote (form ids, time-log rows) is committed here, never a reason to refuse a green landing
unread() { (cd "$wt" && "$PY" "$wt/tooling/land_gate.py" --unread "$1" 2>/dev/null); }   # the file names on its input (land_gate.py, UNREAD)
dirty=$(git -C "$wt" status --porcelain --untracked-files=no | cut -c4-)
if [ -n "$dirty" ] && unread lands <<<"$dirty"; then
  # shellcheck disable=SC2086
  git -C "$wt" commit -q -m "What the lane check's own runs wrote (form ids, time log) and the places' stated figures

Cards: none - written by the check, no card of the board" -- $dirty || die "the files the check wrote could not be committed"
  echo "land: committed what the check's own runs wrote and the places' stated figures: $(tr '\n' ' ' <<<"$dirty")"
fi
[ -z "$(git -C "$wt" status --porcelain --untracked-files=no)" ] || die "the worktree has uncommitted changes ($(tr '\n' ' ' <<<"$dirty")): commit them by path and land again; a green check stands when no check reads them"
stamp="$(git -C "$wt" rev-parse --absolute-git-dir)/land-gate.json"
tree=$(git -C "$wt" rev-parse 'HEAD^{tree}')
judged=$("$PY" -c 'import json,sys;print(json.load(open(sys.argv[1])).get("tree",""))' "$stamp" 2>/dev/null)
# a tree that differs from the one the gate judged only by files no check reads is the tree it judged
if [ "$judged" != "$tree" ] && [ -n "$judged" ]; then
  moved=$(git -C "$wt" diff --name-only "$judged" "$tree" 2>/dev/null)
  [ -n "$moved" ] && unread voids <<<"$moved" && judged=$tree
fi
[ "$judged" = "$tree" ] \
  || die "no green lane check for this commit: (cd $wt && make land GATE_BASE=origin/main), then land again"
t0=$(date +%s)
"$here/git_merge_setup.sh" "$wt"   # the ledgers' merge drivers, registered for every worktree's rebase (.gitattributes)
landed=""
for try in 1 2 3 4 5; do
  git -C "$wt" fetch -q origin || die "fetch failed"
  # the marks of an earlier try name the lane's commits by the shas they had before this rebase: dropped, written again below
  while [[ "$(git -C "$wt" log -1 --format=%s)" == "Cards marked: "* ]]; do
    git -C "$wt" reset -q --hard HEAD~1 || die "the earlier try's card marks could not be dropped"
  done
  if [ -z "$(git -C "$wt" rev-list -n1 origin/main..HEAD)" ]; then landed="nothing left to land: $branch is on origin/main"; break; fi
  if ! git -C "$wt" rebase -q origin/main >/dev/null 2>&1; then
    files=$(git -C "$wt" diff --name-only --diff-filter=U | tr '\n' ' ')
    git -C "$wt" rebase --abort >/dev/null 2>&1
    die "conflict with main in: ${files:-?} (nothing landed, rebase undone): in the lane, git rebase origin/main, resolve, make land, land again"
  fi
  (cd "$wt" && python3 "$here/guards/no_assets.py" --since origin/main >/dev/null) || die "a game or mod file is in the lane: python3 tooling/guards/no_assets.py --since origin/main names it"
  undoes=$(cd "$wt" && python3 "$here/guards/undoes.py" origin/main) || die "$undoes"
  # the lane's NEW form id keys off the ids main took while it worked (two lanes on one place each take the next free
  # id), then every place's form ids one id a form: before the lane check is asked whether it holds
  fplaces=$(git -C "$wt" diff --name-only origin/main...HEAD -- 'newworld/places/*/formids*.json' | cut -d/ -f3 | sort -u | tr '\n' ' ')
  if [ -n "$fplaces" ] && [ -f "$wt/tools/places/formids.py" ]; then
    # shellcheck disable=SC2086
    moved=$(cd "$wt" && "$PY" -m tools.places.formids settle origin/main $fplaces) || die "form ids could not be settled: $moved"
    if [ -n "$moved" ]; then
      git -C "$wt" commit -q -m "Form ids: this lane's new keys given ids main had not taken

$moved

Cards: none - written by the landing, no card of the board" -- 'newworld/places/*/formids*.json' newworld/places/copyids.json || die "the settled form ids could not be committed"
      echo "land: $moved"
    fi
    # shellcheck disable=SC2086
    clash=$(cd "$wt" && "$PY" -m tools.places.formids clashes $fplaces) || die "two forms on one id: $clash"
  fi
  rerun=$(cd "$wt" && "$PY" "$wt/tooling/land_gate.py" --holds origin/main 2>&1) || { echo "$rerun" >&2; die "the lane check is red over the new main (above): fix in the lane, land again"; }
  rerun=$(echo "$rerun" | grep -E "^re-ran" | head -1)
  # the cards this change names cured (`Cures:` in its commit messages) marked in the same push: the fault rows cured,
  # the asks' fix steps done, the owner items given their commit (tooling/card_marks.py); never a card not named
  if [ -f "$wt/tooling/card_marks.py" ] && ! git -C "$wt" log --format=%s origin/main..HEAD | grep -q '^Cards marked: '; then
    got=$(cd "$wt" && "$PY" tooling/card_marks.py mark origin/main 2>&1) || { echo "land: a card could not be marked, mark it by hand: $got" >&2; got="some, one failed"; }
    printf '%s\n' "$got" | grep "NOT MARKED" >&2 || true
    got=$(printf '%s\n' "$got" | grep -v "NOT MARKED")
    if [ -n "$(git -C "$wt" status --porcelain -- docs/work-status.jsonl docs/owner-items.jsonl docs/red-lessons.jsonl 'newworld/places/*/walk-faults.jsonl')" ]; then
      git -C "$wt" commit -q -m "Cards marked: ${got#card marks: marked }" -- docs/work-status.jsonl docs/owner-items.jsonl \
        docs/red-lessons.jsonl 'newworld/places/*/walk-faults.jsonl' || die "the cards' marks could not be committed in the worktree"
      echo "land: $got"
    fi
  fi
  if git -C "$wt" push -q origin HEAD:main 2>/dev/null; then landed="pushed: origin/main is at $(git -C "$wt" rev-parse --short HEAD); $rerun"; break; fi
done
[ -n "$landed" ] || die "push refused five times (main kept moving): land again"
flock -u 9; exec 9>&-; unset LAND_LOCK_HELD   # let go before the lasting jobs below start: they would inherit it
echo "land: $landed ($(( $(date +%s) - t0 )) s)"
# every landing in one log (the audit's table of landings: when, what, how long, what ran again)
st="${ARGONIA_STATE:-$HOME/.argonia/state}"; mkdir -p "$st" && "$PY" -c 'import json,sys,time; print(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sha": sys.argv[1], "branch": sys.argv[2], "s": int(sys.argv[3]), "landed": sys.argv[4]}))' \
  "$(git -C "$wt" rev-parse --short HEAD)" "$branch" "$(( $(date +%s) - t0 ))" "$landed" >> "$st/landings.jsonl" 2>/dev/null || true
# the lane's green built checks that stand for the files it landed, kept for every tree: its out/ goes with the worktree
(cd "$wt" && "$PY" -m tools.places.handover --keep-tree 2>/dev/null | sed 's/^/land: /') || true
"$PY" "$here/pages.py" owe "$wt" >/dev/null 2>&1 || echo "land: recording the owed pages failed: python3 tooling/pages.py owe $wt" >&2
"$here/level_main.sh" --tree "$main" --auto || true   # the studio tree fast-forwards (while a job runs from it: at its end)
"$here/heavy_install.sh" "$main" || true   # the machine's one admission, as origin/main now holds it
if [ "${LANE_KEEP:-0}" != 1 ]; then
  "$PY" "$here/tidy.py" remove "$wt" >/dev/null 2>&1 || echo "land: the worktree $wt is kept for now (tidy removes it once nothing uses it)"
fi
[ -n "${LAND_NO_MAIN_CHECK:-}" ] || "$here/ready_build.sh" --start >/dev/null 2>&1 || true   # main's one judge
