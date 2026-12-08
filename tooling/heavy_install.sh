#!/usr/bin/env bash
# Install the machine's one admission (tools/places/heavy_lock.py) as origin/main holds it, outside every worktree
# (~/.argonia/lib/heavy_lock/, ARGONIA_HEAVY_LIB): every process, from whatever tree, runs that copy, and a waiter
# reads it again at each poll, so a change to the admission reaches the jobs already waiting. Written atomically, and
# only when it differs. Run by tooling/land.sh after every landing and by tooling/level_main.sh.
#   tooling/heavy_install.sh [repo]
set -uo pipefail
repo=${1:-$(cd "$(dirname "$0")/.." && pwd)}
dst="${ARGONIA_HEAVY_LIB:-$HOME/.argonia/lib/heavy_lock}/heavy_lock.py"
mkdir -p "$(dirname "$dst")"
tmp="$dst.tmp.$$"
git -C "$repo" show origin/main:tools/places/heavy_lock.py > "$tmp" 2>/dev/null || { rm -f "$tmp"; echo "heavy_install: origin/main holds no tools/places/heavy_lock.py" >&2; exit 1; }
if cmp -s "$tmp" "$dst"; then rm -f "$tmp"; exit 0; fi
mv -f "$tmp" "$dst" && echo "heavy_install: the admission of origin/main installed at $dst"
