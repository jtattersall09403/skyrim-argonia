#!/usr/bin/env bash
# tooling/main_check.sh [--start]: check main after landing (tooling/main_check.py); --start runs it as the one
# background job `main-check` unless one runs already (a commit landed meanwhile is covered by the next run), and
# starts tooling/ready_build.sh, which makes main's game files ready for the play machine.
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ "${1:-}" = --start ]; then
  # and the background job that keeps main ready for the play machine (tooling/ready_build.sh)
  "$here/ready_build.sh" --start >/dev/null 2>&1 || true
  # one at a time, coalesced: a landing during a run asks for one more run of the newest main when it ends
  again=${ARGONIA_STATE:-$HOME/.argonia/state}/main-check.again
  if [ -f "$HOME/.argonia/jobs/main-check.pid" ] && kill -0 "$(cat "$HOME/.argonia/jobs/main-check.pid")" 2>/dev/null; then
    mkdir -p "$(dirname "$again")"; touch "$again"; exit 0
  fi
  exec "$here/job_guard.sh" run main-check -- bash -c "while :; do rm -f '$again'; python3 '$here/main_check.py'; [ -f '$again' ] || break; done"
fi
exec python3 "$here/main_check.py"
