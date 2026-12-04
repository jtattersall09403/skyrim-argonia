#!/usr/bin/env bash
# One landing at a time, in order (tooling/land_queue.py): add [--place] <worktree> | status | wait <worktree>
exec python3 "$(cd "$(dirname "$0")" && pwd)/land_queue.py" "$@"
