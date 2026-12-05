#!/usr/bin/env bash
# Retired: a lane lands itself. In the lane: make land GATE_BASE=origin/main (the lane check), then tooling/land.sh <worktree>.
echo "retired: there is no landing queue. In the lane: (cd <worktree> && make land GATE_BASE=origin/main), then tooling/land.sh <worktree> (seconds; docs/design/gate.md)" >&2
exit 2
