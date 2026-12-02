#!/usr/bin/env bash
# The proof of a deploy: the SHA-256 of each plugin in the game's Data folder equals the build's. Sourced, never run
# (lod.sh deploy, places_deploy.sh, deploy.sh). A send copies a file to C:\argonia\ours\; only stack.ps1 on lays it in
# Data, which the game loads, so only the Data copy proves anything.
#   readback_verdict <name> <build sha256> <machine's answer>   pure: prints "readback: <name> ok" and returns 0 when the
#                          machine's last non-empty line equals the build's hash (any case, spaces and CR ignored);
#                          otherwise prints one FAULT line saying what the machine said and returns 1
#   readback_data <file>   asks the machine for the Data copy of the file's name and gives its verdict
#   readback_all <file>... every file; returns 1 when any differs (all are read, none stops the rest)
#   stack_on_world <world> lays the profile (stack.ps1 -World <world> on); fails when the machine's script fails
_rb_here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
DATA_DIR='C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data'

readback_verdict() {
  local name=$1 want have
  want=$(printf '%s' "$2" | tr -d '[:space:]' | tr 'A-F' 'a-f')
  have=$(printf '%s\n' "$3" | tr -d '\r' | sed '/^[[:space:]]*$/d' | tail -1 | tr -d '[:space:]' | tr 'A-F' 'a-f')
  if [ -n "$want" ] && [ "$have" = "$want" ]; then echo "readback: $name ok (${want:0:12})"; return 0; fi
  echo "readback FAULT: $name in the game's Data folder is ${have:-missing} (the build's is ${want:-unreadable})" >&2
  return 1
}

readback_data() {
  local f=$1 name raw
  name=$(basename "$f")
  raw=$("${run:-$_rb_here/run.sh}" ps "(Get-FileHash '$DATA_DIR\\$name' -Algorithm SHA256 -EA SilentlyContinue).Hash" 2>/dev/null || true)
  readback_verdict "$name" "$(sha256sum "$f" | cut -c1-64)" "$raw"
}

readback_all() {
  local f rc=0
  for f in "$@"; do readback_data "$f" || rc=1; done
  return $rc
}

stack_on_world() {
  "${run:-$_rb_here/run.sh}" ps "powershell -ExecutionPolicy Bypass -File C:\\argonia\\infra\\stack.ps1 -World $1 on; if (\$LASTEXITCODE) { exit \$LASTEXITCODE }"
}
