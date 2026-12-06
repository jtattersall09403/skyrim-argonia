#!/usr/bin/env bash
# Test tooling/lane_commit.sh against a temp bare repo with two clones.
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
script="$here/lane_commit.sh"
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
export LANE_GATE=true  # the repo under test has no gate
export ARGONIA_STATE="$t/state"   # never the machine's own state (a run's hold there)
fail() { echo "FAIL: $*" >&2; exit 1; }
git init -q --bare -b main "$t/o.git"
git clone -q "$t/o.git" "$t/a" 2>/dev/null
git clone -q "$t/o.git" "$t/b" 2>/dev/null
cd "$t/a"; git switch -q -c main 2>/dev/null || true
echo base > base.txt; echo x > other.txt; git add .; git commit -qm base; git push -q origin HEAD:main
cd "$t/b"; git fetch -q origin; git switch -q -c main --track origin/main 2>/dev/null || git switch -q main

# refusals
cd "$t/a"
"$script" -m x 2>/dev/null && fail "no pathspec accepted"
"$script" -m x -- . 2>/dev/null && fail "dot accepted"
"$script" -a -m x -- f 2>/dev/null && fail "-a accepted"

# 1: clean push
echo one > one.txt
"$script" -m "add one" -- one.txt >/dev/null || fail "clean push"
[ "$(git rev-parse HEAD)" = "$(git -C "$t/o.git" rev-parse main)" ] || fail "origin not at HEAD"
git log -1 --format=%B | grep -q '^Co-Authored-By:' || fail "no trailer"

# 2: b pushes, a is behind with a dirty unrelated file
cd "$t/b"; git merge -q --ff-only origin/main 2>/dev/null || { git fetch -q origin; git merge -q --ff-only origin/main; }
echo two > two.txt
"$script" -m "add two" -- two.txt >/dev/null || fail "b push"
cd "$t/a"
echo dirty >> other.txt; echo ours > three.txt
out=$("$script" -m "add three" -- three.txt) || fail "worktree route: $out"
echo "$out" | grep -q "scratch worktree" || fail "did not take worktree route"
o=$(git -C "$t/o.git" rev-parse main)
[ "$(git rev-parse HEAD)" = "$o" ] || fail "local main not moved"
for f in one two three; do git -C "$t/o.git" cat-file -e "main:$f.txt" || fail "origin lacks $f"; done
[ -f two.txt ] || fail "upstream file missing locally"
[ "$(tail -1 other.txt)" = dirty ] || fail "dirty file touched"
[ "$(git status --porcelain)" = " M other.txt" ] || fail "status changed: $(git status --porcelain)"
[ -z "$(git worktree list | sed -n 2p)" ] || fail "worktree left behind"

# 3: a lane's worktree is refused, with nothing committed or pushed: the lane commits on its branch
git worktree add -q -b worktree-lane "$t/lane" origin/main
cd "$t/lane"; echo lane > lane.txt
before=$(git -C "$t/o.git" rev-parse main)
out=$("$script" -m "from a lane" -- lane.txt 2>&1) && fail "a lane's worktree was let through"
echo "$out" | grep -q "land.sh" || fail "the refusal does not name land.sh: $out"
[ "$(git -C "$t/o.git" rev-parse main)" = "$before" ] || fail "a lane pushed to main"
git worktree remove --force "$t/lane"

# 4: a deliberate revert (a commit that modified two files and added one) commits in one call, deletion included
cd "$t/a"; git fetch -q origin; git merge -q --ff-only origin/main; git checkout -q -- other.txt
echo m1 > m1.txt; echo m2 > m2.txt; git add .; git commit -qm "two files"; git push -q origin HEAD:main
echo m1b > m1.txt; echo m2b > m2.txt; echo added > added.txt; git add .; git commit -qm "modify two, add one"; git push -q origin HEAD:main
git revert --no-commit HEAD >/dev/null
LANE_ALLOW_REVERT=1 "$script" -m "revert" -- m1.txt m2.txt added.txt >/dev/null || fail "revert with a deletion not committed"
[ "$(cat m1.txt)" = m1 ] && [ ! -e added.txt ] || fail "revert content wrong"
git -C "$t/o.git" cat-file -e main:added.txt 2>/dev/null && fail "origin still has the added file"
[ -z "$(git status --porcelain)" ] || fail "tree not clean: $(git status --porcelain)"
[ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] || fail "a lane's refused commit was made"

# 5: the scratch-worktree route with someone else's staged file: the local commit never stays ahead of origin
cd "$t/b"; git fetch -q origin; git merge -q --ff-only origin/main; echo five > five.txt
"$script" -m "add five" -- five.txt >/dev/null || fail "b push five"
cd "$t/a"; echo staged > st.txt; git add st.txt; echo six > six.txt
out=$("$script" -m "add six" -- six.txt) || fail "route with staged: $out"
git -C "$t/o.git" cat-file -e main:six.txt || fail "origin lacks six"
[ "$(git rev-list --count origin/main..HEAD)" = 0 ] || fail "local commit left ahead of origin: $out"
git diff --cached --name-only | grep -q st.txt || fail "the staged file of another was touched"

# 6: while a background run holds the main tree, the scratch route never moves it forward
export ARGONIA_MAIN="$t/a"; mkdir -p "$t/state"
tail -f /dev/null >/dev/null 2>&1 & p=$!; echo "$p held" > "$t/state/ready-build.hold"
cd "$t/b"; git fetch -q origin; git merge -q --ff-only origin/main; echo seven > seven.txt
"$script" -m "add seven" -- seven.txt >/dev/null || fail "b push seven"
cd "$t/a"; git reset -q -- st.txt 2>/dev/null || true; before=$(git rev-parse HEAD); echo eight > docs8.txt
out=$("$script" -m "add eight" -- docs8.txt) || fail "held route: $out"
kill "$p"
[ "$(git rev-parse HEAD)" = "$before" ] || fail "the held main tree moved: $out"
git -C "$t/o.git" cat-file -e main:docs8.txt || fail "origin lacks eight"
echo PASS
