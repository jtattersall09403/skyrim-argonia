#!/usr/bin/env bash
# Commit exactly the given paths and land them on origin/main without touching other lanes' dirty edits.
# Usage: tooling/lane_commit.sh -m "<message>" -- <pathspec>...
# Never runs stash, checkout of paths, reset --hard, or pull. Env: LANE_COAUTHOR overrides the trailer name.
# Refused in a lane's worktree (branch worktree-*): a lane commits on its branch and tooling/land.sh lands it.
set -u
COAUTHOR="${LANE_COAUTHOR:-Claude Sonnet 5.6 <noreply@anthropic.com>}"
die() { echo "lane_commit: $*" >&2; exit 1; }

msg=""
paths=()
while [ $# -gt 0 ]; do
  case "$1" in
    -m) [ $# -ge 2 ] || die "-m needs a message"; msg="$2"; shift 2 ;;
    --) shift; paths=("$@"); break ;;
    -a|--all|-A) die "refused: $1 (name the paths after --)" ;;
    *) die "unknown argument: $1 (usage: -m msg -- paths)" ;;
  esac
done
# A lane in its own worktree commits on its branch and the lead lands it (tooling/land.sh: rebase, gate, push,
# worktree and branch removed). This command pushes to main, so it is for the main tree alone.
if [ "$(git rev-parse --path-format=absolute --git-dir)" != "$(git rev-parse --path-format=absolute --git-common-dir)" ]; then
  case "$(git symbolic-ref -q --short HEAD)" in
    worktree-*) die "refused: this is a lane's worktree. Commit on its branch (git commit -m msg -- paths) and leave it clean; the lead lands it with tooling/land.sh" ;;
  esac
fi
[ -n "$msg" ] || die "no message (-m)"
[ "${#paths[@]}" -gt 0 ] || die "no pathspec after --"
for p in "${paths[@]}"; do
  case "$p" in .|./|:/|/|'') die "refused pathspec '$p' (too broad)" ;; esac
done

# -A so a deletion is staged too. A path a staged revert deletes is in neither the tree nor the index, so git add
# refuses it ("pathspec did not match"): it is already staged, and counts when HEAD holds it. Nothing is unstaged.
for p in "${paths[@]}"; do
  git add -A -- "$p" 2>/dev/null && continue
  [ -n "$(git ls-tree -r --name-only HEAD -- "$p" 2>/dev/null)" ] || die "git add failed: $p"
done
if git diff --cached --quiet -- "${paths[@]}"; then die "nothing to commit in the given paths"; fi
# A commit made from a tree behind main must not undo other lanes' work: refuse any staged file that goes back to an
# earlier version from main's last 50 commits, or that deletes a file main added in that span (a stale tree swept
# into one commit deleted and reverted another lane's files, 2026-11-08). LANE_ALLOW_REVERT=1 for a deliberate revert.
if [ -z "${LANE_ALLOW_REVERT:-}" ]; then
  bad=()
  while IFS=$'\t' read -r st f; do
    if [ "$st" = D ]; then
      [ -n "$(git log -n1 --format=%h --diff-filter=A HEAD~50..HEAD -- "$f" 2>/dev/null)" ] && bad+=("$f (deletes a file added in main's last 50 commits)")
      continue
    fi
    staged=$(git rev-parse ":$f" 2>/dev/null) || continue
    [ "$staged" = "$(git rev-parse "HEAD:$f" 2>/dev/null)" ] && continue
    for c in $(git log -n 20 --format=%H HEAD~50..HEAD -- "$f" 2>/dev/null); do
      [ "$(git rev-parse "$c^:$f" 2>/dev/null)" = "$staged" ] && { bad+=("$f (back to its version before ${c:0:8})"); break; }
    done
  done < <(git diff --cached --name-status --no-renames -- "${paths[@]}")
  if [ "${#bad[@]}" -gt 0 ]; then
    printf '  %s\n' "${bad[@]}" >&2
    die "refused: this commit would undo recent work on main (staged, not committed). Bring your tree level with origin/main and commit only your own files; LANE_ALLOW_REVERT=1 if the revert is deliberate"
  fi
fi
# A commit that touches the C# plugin tool must leave it building: build HEAD plus exactly the staged change in a
# scratch worktree (another lane's half-done .cs swept into a commit broke main's build for every lane, 2026-11-08).
if [ -z "${LANE_SKIP_CS_BUILD:-}" ] && git diff --cached --name-only -- "${paths[@]}" | grep -qE '^tools/ArgoniaPlugin/.*\.(cs|csproj)$'; then
  cs=$(mktemp -d "${TMPDIR:-/tmp}/lane_cs.XXXXXX") || die "mktemp failed"
  git worktree add -q --detach "$cs/wt" HEAD || die "worktree add failed"
  git diff --cached --binary -- "${paths[@]}" | git -C "$cs/wt" apply --index - || { git worktree remove --force "$cs/wt"; rm -rf "$cs"; die "could not apply the staged change for the build check"; }
  dn=$(command -v dotnet || echo "$HOME/.dotnet/dotnet")
  if ! out=$(cd "$cs/wt/tools/ArgoniaPlugin" && "$dn" build -nologo -v q -o "$cs/bin" 2>&1); then
    git worktree remove --force "$cs/wt"; rm -rf "$cs"; git worktree prune
    echo "$out" | grep -oE '[A-Za-z0-9_]+\.cs\([0-9]+,[0-9]+\): error [A-Z0-9]+: [^[]*' | sort -u | head -10 >&2
    die "refused: tools/ArgoniaPlugin does not build with this commit (staged, not committed; commit only your own compiling files)"
  fi
  git worktree remove --force "$cs/wt"; rm -rf "$cs"; git worktree prune
fi
# After a push the main tree (the studio serves it) is levelled with origin/main (tooling/level_main.sh); from any
# other tree this does nothing. It never fails the commit.
level_after() {
  [ "$(git rev-parse --path-format=absolute --git-dir)" = "$(git rev-parse --path-format=absolute --git-common-dir)" ] || return 0
  local lm; lm="$(git rev-parse --show-toplevel)/tooling/level_main.sh"
  if [ -x "$lm" ]; then "$lm" --auto --quiet || true; fi
}
# The landing gate on the staged paths (tooling/land_gate.py); LANE_GATE overrides it.
staged=$(git diff --cached --name-only -- "${paths[@]}" | tr '\n' ' ')
${LANE_GATE:-make -s land GATE_PATHS="$staged"} || die "refused: the gate is red (staged, not committed)"
# While a run stands on the main tree's commit (an update of the play machine: tooling/level_main.py held), neither its head nor
# its files move: the commit is made in a scratch worktree at that head and landed by the one below. lane-held/ has the files this
# command has landed so since the tree last moved: the next such commit is made over them, so it brings its own change alone.
heldby=""
if [ "$(git rev-parse --path-format=absolute --git-dir)" = "$(git rev-parse --path-format=absolute --git-common-dir)" ]; then
  heldby=$(python3 "$(dirname "$0")/level_main.py" --held 2>/dev/null) || heldby=""
fi
if [ -n "$heldby" ]; then
  had="$(git rev-parse --absolute-git-dir)/lane-held"; top=$(git rev-parse --show-toplevel)
  [ "$(cat "$had/head" 2>/dev/null)" = "$(git rev-parse HEAD)" ] || { rm -rf "$had"; mkdir -p "$had/files"; git rev-parse HEAD > "$had/head"; : > "$had/gone"; }
  mapfile -t mine < <(git -c core.quotepath=off diff --cached --name-only --no-renames -- "${paths[@]}")
  side=$(mktemp -d "${TMPDIR:-/tmp}/lane_commit.XXXXXX") || die "mktemp failed"
  trap 'git worktree remove --force "$side/wt" >/dev/null 2>&1; rm -rf "$side"; git worktree prune' EXIT
  git worktree add -q --detach "$side/wt" HEAD || die "worktree add failed"
  (cd "$side/wt" && cp -a "$had/files/." . && while IFS= read -r f; do rm -f -- "$f"; done < "$had/gone" && git add -A && git commit -q --allow-empty -m "landed already") \
    || die "the scratch worktree could not be brought to what is landed"
  for f in "${mine[@]}"; do
    if [ -e "$top/$f" ]; then mkdir -p "$(dirname "$side/wt/$f")" && cp -a "$top/$f" "$side/wt/$f"; else rm -f -- "$side/wt/$f"; fi || die "$f could not be copied"
  done
  git -C "$side/wt" add -A
  if git -C "$side/wt" diff --cached --quiet; then git reset -q -- "${paths[@]}"; die "nothing to commit: these paths are landed as they stand"; fi
  git -C "$side/wt" commit -q -m "$msg" -m "Co-Authored-By: $COAUTHOR" || die "commit failed"
  new=$(git -C "$side/wt" rev-parse HEAD)
  git worktree remove --force "$side/wt" >/dev/null 2>&1; rm -rf "$side"
  echo "committed $new beside the main tree, which stays at $(git rev-parse --short HEAD) for the run of pid $heldby"
else
  git commit -q -m "$msg" -m "Co-Authored-By: $COAUTHOR" -- "${paths[@]}" || die "commit failed"
  new=$(git rev-parse HEAD)
  echo "committed $new"
fi

if [ -z "$heldby" ] && git push -q origin HEAD:main 2>/dev/null; then
  echo "pushed; main is at $(git rev-parse --short HEAD) ($new)"
  level_after; exit 0
fi

[ -n "$heldby" ] || echo "push refused"
echo "landing via a scratch worktree (working tree untouched)"
git fetch -q origin || die "fetch failed"
scratch=$(mktemp -d "${TMPDIR:-/tmp}/lane_commit.XXXXXX") || die "mktemp failed"
cleanup() { git worktree remove --force "$scratch/wt" >/dev/null 2>&1; rm -rf "$scratch"; git worktree prune; }
trap cleanup EXIT

landed=""
for _ in 1 2 3; do
  git worktree add -q --detach "$scratch/wt" origin/main || die "worktree add failed"
  if ! git -C "$scratch/wt" cherry-pick "$new" >/dev/null 2>&1; then
    git -C "$scratch/wt" cherry-pick --abort >/dev/null 2>&1
    echo "lane_commit: cherry-pick of $new onto origin/main conflicts; resolve by hand. Commit $new is kept locally." >&2
    exit 2
  fi
  if git -C "$scratch/wt" push -q origin HEAD:main 2>/dev/null; then
    landed=$(git -C "$scratch/wt" rev-parse HEAD); break
  fi
  git worktree remove --force "$scratch/wt" >/dev/null 2>&1
  git fetch -q origin || die "fetch failed"
done
[ -n "$landed" ] || die "push still refused after retries; commit $new kept locally"

git fetch -q origin
if [ -n "$heldby" ]; then   # the files stay in the tree as they are: copies of landed work, cleared by the level when the run ends
  for f in "${mine[@]}"; do
    if [ -e "$top/$f" ]; then mkdir -p "$(dirname "$had/files/$f")"; cp -a "$top/$f" "$had/files/$f"; grep -vxF -- "$f" "$had/gone" > "$had/gone.n"; mv "$had/gone.n" "$had/gone"
    else rm -f -- "$had/files/$f"; echo "$f" >> "$had/gone"; fi
  done
  git reset -q -- "${paths[@]}"
  echo "main on origin is at $landed"; level_after; exit 0
fi
# the main tree's head and files move under the leveller's own lock (tooling/level_main.py), never beside it
exec 9>>"$(git rev-parse --path-format=absolute --git-common-dir)/argonia-level.lock"; flock 9
branch=$(git symbolic-ref -q HEAD || true)
if [ "$branch" = "refs/heads/main" ] && [ "$(git rev-parse HEAD)" = "$new" ] && git diff --cached --quiet; then
  # two-way merge keeps local edits; it refuses (changing nothing) if one collides with upstream changes
  if git read-tree -m -u "$new" origin/main 2>/dev/null; then
    git update-ref refs/heads/main origin/main "$new" && echo "local main moved to origin/main"
  else
    # the change is on origin under another commit: the local one goes, its files stay, and the leveller brings the
    # tree level (never left ahead of origin by a commit origin already holds)
    git update-ref refs/heads/main "$new^" "$new" && git reset -q -- "${paths[@]}" \
      && echo "local main moved back past $new (its change is on origin as $landed)"
    echo "local main NOT moved forward (a dirty file collides with upstream changes); it is behind origin/main."
    echo "do NOT run: git pull / git stash / git reset --hard / git checkout -- <paths>"
  fi
elif [ "$branch" = "refs/heads/main" ] && [ "$(git rev-parse HEAD)" = "$new" ]; then
  # staged changes of others stand in the way of moving forward: the local commit still goes (its change is on origin)
  # its own paths unstaged too: left staged, they read as someone's unlanded work and held the tree from levelling
  git update-ref refs/heads/main "$new^" "$new" && git reset -q -- "${paths[@]}" \
    && echo "local main moved back past $new (its change is on origin as $landed); others' staged changes left as they are"
else
  echo "local HEAD left as is (not main at the new commit, or staged changes exist); it is diverged from origin/main."
  echo "do NOT run: git pull / git stash / git reset --hard / git checkout -- <paths>"
fi
exec 9>&-
echo "main on origin is at $landed"
level_after
# a commit of a world rebuild's tracked outputs starts the shared test (the rebuild leaves it to this commit)
if printf '%s\n' "${paths[@]}" | python3 -c 'import sys
sys.path.insert(0, sys.argv[1])
from tools.newworld.rebuild import tracked_writes
w = tracked_writes()
sys.exit(0 if any(p.strip().rstrip("/") == t or p.strip().startswith(t + "/") for p in sys.stdin for t in w) else 1)' "$(git rev-parse --show-toplevel)" 2>/dev/null; then
  "$(git rev-parse --show-toplevel)/tooling/ready_build.sh" --start >/dev/null 2>&1 || true
  echo "a world rebuild's tracked outputs committed: the shared test started"
fi
