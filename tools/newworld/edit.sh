#!/usr/bin/env bash
# The built world: what is built stays built, and a change is an edit (the skill world-build). One command:
#   tools/newworld/edit.sh state        what is built, and what the game's files written out owe
#   tools/newworld/edit.sh <kind> --why "..." --cells x,y ... | --place ID | --road ID [--trial]     one edit (tools/newworld/edit.py)
#   tools/newworld/edit.sh undo|finish  the open edit taken back whole, or written out once what was red is mended
#   tools/newworld/edit.sh write        the game's files from what is built (tools/newworld/worldfile.py)
#   tools/newworld/edit.sh check        exit 1 where a built layer is not as its record holds it (tools/newworld/built.py)
#   tools/newworld/edit.sh fetch        a built layer lost from this disk, brought back from the bucket
#   tools/newworld/edit.sh preflight    everything checkable before the files are written
#   tools/newworld/edit.sh settled      exit 0 when the world file cannot change under a long job that reads it
#   tools/newworld/edit.sh small [plan|run|play] [--from <out/newworld>]   the tools on the small test world: a test
# A long one runs under the guard: tooling/job_guard.sh run nw-edit -- tools/newworld/edit.sh ...
set -euo pipefail
repo=$(cd "$(dirname "$0")/../.." && pwd); cd "$repo"
py=$(ls "$HOME/.argonia/venv/bin/python" 2>/dev/null || command -v python3)
if [ "${1:-}" = small ]; then shift; exec "$py" -m tools.newworld.small "$@"; fi
exec "$py" -u -m tools.newworld.edit "$@"
