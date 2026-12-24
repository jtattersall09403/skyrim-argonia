#!/usr/bin/env bash
# The build VM's disk and the private bucket stay lean, by themselves (docs/machine-moves.md, "Tidying is automatic").
#   tooling/disk.sh report              what fills the disk, by kind, and the state of each lane worktree
#   tooling/disk.sh tidy [--dry-run] [--quiet] [--disk-only] [--bucket] [--only "STEP,STEP"]
#                                       one at a time, at once above the disk floor (only week-old transcripts go), never past
#                                       TIDY_BUDGET_S (90 s), each step within its share and the largest first; --quiet prints one line;
#                                       --only runs the named steps (a wrong name lists them); TIDY_FULL=1 runs the whole pass above the floor
#                                       the one tidy: deletes, never archives; safe to interrupt and to run twice.
#       worktrees   a lane worktree goes with its branch when nothing works in it, nothing in it changed for IDLE_H
#                   hours (default 3) and all its content is on origin/main, compared by content; one with content
#                   that is not on main is kept and named, loudly once idle TIDY_LOUD_H hours (default 24); a live
#                   session's lock keeps a worktree only while it is busy or under TIDY_LOCK_IDLE_H (default 6) idle,
#                   or while it holds work not on main; a lane's own out/ goes with its worktree
#       disk        job spools ended over two days ago, scratch untouched for two days (a session's only once the session has ended), superseded LOD step markers,
#                   cached mod archives the bucket holds (stack.py evict)
#                   Claude transcripts (~/.claude/projects/**/*.jsonl) unwritten over 7 days and the folders
#                   they leave empty, never a live session's; subagent transcripts likewise; VS Code servers but the newest and
#                   any in use, Claude CLI versions but the current and the newest other, the pip cache over 200 MB
#                   place builder copies (out/tools/<tree>) of worktrees that are gone, navmesh samples' working
#                   files (their check.json and build.json stay), the studio's old compressed copies (it keeps none),
#                   the soundscape mixer's sources idle a day, base index answers unused two days, look tiles and a
#                   place lane's look stills over a day old, lane scratch (~/.argonia/scratch) untouched two days
#       bucket      under nw/terrain, nw/plugin and nw/lod only what is referenced, or the newest, stays; once a day
#                   (--bucket: now; --disk-only: never). mods/ and every other prefix are never touched.
#       --dry-run prints exactly what would go and why, and what is kept and by which reference.
#   tooling/disk.sh landed <worktree>   is everything in this worktree on origin/main? lists what is not
# `tidy` first says in one line whether the served main tree is level (tooling/level_main.sh --line).
# Runs unasked at session start (.claude/settings.json), at a deliberate stop (agent_stop.sh), when a lane lands
# (tooling/land.sh) and before a job when free disk is under the floor (job_guard.sh run). The rules: tooling/tidy.py.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export PATH="$HOME/.local/bin:$PATH"
PY=$(ls "$HOME/.argonia/venv/bin/python" 2>/dev/null || command -v python3)
gb() { du -sb "$@" 2>/dev/null | awk '{s+=$1} END {printf "%.1f GB", s/2^30}'; }

case "${1:-}" in
report)
  main=$(dirname "$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)")
  df -h / | tail -1 | awk '{print "disk: " $3 " used of " $2 " (" $5 "), " $4 " free; AWS bills the size, not the use"}'
  echo "staged mods (~/.argonia/stack; stack push reads it): $(gb "$HOME/.argonia/stack")"
  echo "owned games (~/games: Skyrim SE data read for vanilla records): $(gb "$HOME/games")"
  echo "Claude transcripts (~/.claude/projects): $(gb "$HOME/.claude/projects"), of which subagent transcripts $(gb $(find "$HOME/.claude/projects" -type d -name subagents 2>/dev/null))"
  echo "main tree out/: $(gb "$main/out")   lane worktrees: $(gb "$main/.claude/worktrees")"
  echo "mod archives (~/.argonia/mods): $(gb "$HOME/.argonia/mods")   job spool (~/.argonia/jobs): $(gb "$HOME/.argonia/jobs")"
  "$PY" "$here/tidy.py" tidy --dry-run --disk-only ;;
tidy)  # one line first: whether the tree the studio serves is level with origin/main (tooling/level_main.sh)
  case " $* " in *" --quiet "*) ;; *) "$PY" "$here/level_main.py" --line 2>/dev/null || true ;; esac
  exec "$PY" "$here/tidy.py" "$@" ;;
landed) exec "$PY" "$here/tidy.py" "$@" ;;
*) sed -n 2,18p "$0"; exit 2 ;;
esac
