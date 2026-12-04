#!/usr/bin/env bash
# The two-hourly projection (docs/design/projection.md), run from origin/main as it is, whether or not the main tree
# has levelled: a detached checkout of its own (~/.argonia/state/projection-tree) is moved to origin/main and its
# tooling/projection.py run there. Arguments go to projection.py (--out DIR, --dry-run). Its
# docs/projection-history.jsonl row is written in that checkout; copy it into a tree and commit it as before.
#   tooling/projection_run.sh --out ~/.argonia/projection
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
main=$(dirname "$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)")
t="${PROJECTION_TREE:-$HOME/.argonia/state/projection-tree}"
git -C "$main" fetch -q origin
if [ ! -e "$t/.git" ]; then git -C "$main" worktree add -q --detach "$t" origin/main; fi
git -C "$t" checkout -q --detach --force origin/main
cd "$t" && exec "${PY:-python3}" tooling/projection.py "$@"
