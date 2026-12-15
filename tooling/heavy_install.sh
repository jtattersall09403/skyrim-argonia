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
if cmp -s "$tmp" "$dst"; then rm -f "$tmp"
else mv -f "$tmp" "$dst" && echo "heavy_install: the admission of origin/main installed at $dst"; fi
# the front every lane runs for a command of its own (tooling/heavy), from origin/main, beside the admission it runs
bin="${ARGONIA_HEAVY_BIN:-$HOME/.argonia/bin}/heavy"
mkdir -p "$(dirname "$bin")"
btmp="$bin.tmp.$$"
if git -C "$repo" show origin/main:tooling/heavy > "$btmp" 2>/dev/null && ! cmp -s "$btmp" "$bin"; then
  chmod +x "$btmp" && mv -f "$btmp" "$bin" && echo "heavy_install: the heavy front of origin/main installed at $bin"
else
  rm -f "$btmp"
fi
# the scratch guard, loaded at every start of the venv's python (tooling/scratch_guard.py)
venv_site=$("${ARGONIA_VENV_PY:-$HOME/.argonia/venv/bin/python}" -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])' 2>/dev/null)
if [ -n "$venv_site" ] && [ -d "$venv_site" ]; then
  gtmp="$venv_site/.argonia_scratch_guard.py.$$"
  if git -C "$repo" show origin/main:tooling/scratch_guard.py > "$gtmp" 2>/dev/null && ! cmp -s "$gtmp" "$venv_site/argonia_scratch_guard.py"; then
    mv -f "$gtmp" "$venv_site/argonia_scratch_guard.py" && echo "import argonia_scratch_guard" > "$venv_site/argonia_scratch_guard.pth" \
      && echo "heavy_install: the scratch guard installed in $venv_site"
  else
    rm -f "$gtmp"
  fi
fi
