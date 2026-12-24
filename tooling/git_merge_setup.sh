#!/usr/bin/env bash
# Register our merge drivers in the repository's shared config, so every worktree's rebase, pull or cherry-pick merges
# the ledgers and the Atlas record by their rows (.gitattributes), whoever runs it: never only land.sh's own rebase.
# A driver named in .gitattributes but not registered falls back to a merge by lines, which doubles a row both sides
# wrote. Idempotent; run by tooling/land.sh and by the lane check (make land).
#   tooling/git_merge_setup.sh [--check] [<repo>]   --check: exit 1 when a driver is missing or differs; <repo>: the
#                                                  checkout whose config (default: this script's)
set -euo pipefail
check=""; [ "${1:-}" = "--check" ] && { check=1; shift; }
cd "$(git -C "${1:-$(dirname "$0")}" rev-parse --show-toplevel)"
# git runs a merge driver in the worktree's top folder: each worktree uses its own copy of the driver
want=(
  "merge.jsonl-id.name|ledger rows by key (tooling/ledgers.py)"
  "merge.jsonl-id.driver|python3 tooling/jsonl_id_merge.py %O %A %B %P"
  "merge.json-keys.name|form ids by key"
  "merge.json-keys.driver|python3 tooling/jsonl_id_merge.py %O %A %B %P"
  "merge.remade.name|made files, remade after the rebase"
  "merge.remade.driver|true"
  "merge.atlas-record.name|the Atlas record by place"
  "merge.atlas-record.driver|python3 tooling/atlas_merge.py %O %A %B"
)
bad=0
for kv in "${want[@]}"; do
  k=${kv%%|*}; v=${kv#*|}
  [ "$(git config --get "$k" 2>/dev/null || true)" = "$v" ] && continue
  if [ -n "$check" ]; then echo "git merge driver not registered: $k (run tooling/git_merge_setup.sh)"; bad=1
  else git config "$k" "$v"; fi
done
exit $bad
