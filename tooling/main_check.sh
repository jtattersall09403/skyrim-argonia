#!/usr/bin/env bash
# tooling/main_check.sh [--start]: check main after landing (tooling/main_check.py); --start runs it as the one
# background job `main-check` unless one runs already (a commit landed meanwhile is covered by the next run).
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ "${1:-}" = --start ]; then
  [ -f "$HOME/.argonia/jobs/main-check.pid" ] && kill -0 "$(cat "$HOME/.argonia/jobs/main-check.pid")" 2>/dev/null && exit 0
  exec "$here/job_guard.sh" run main-check -- python3 "$here/main_check.py"
fi
exec python3 "$here/main_check.py"
