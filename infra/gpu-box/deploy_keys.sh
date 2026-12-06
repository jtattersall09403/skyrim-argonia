#!/usr/bin/env bash
# A deploy step runs only when its inputs changed. Sourced, never run (places_deploy.sh).
#   input_key <file>... [-- <dir>...]  one 16-hex key over each file's bytes (a missing file counts as missing) and the
#                       tracked content of each dir as git holds it, with any uncommitted change to it
#   key_fresh <name> <key>  0 when the step <name> last finished green with this key
#   key_mark <name> <key>   records that it did (called only after the step's own check passed)
#   tree_manifest <dir> [subdir...]  "sha256  ./rel" per file, sorted: what a folder holds
#   sync_plan <old manifest> <new manifest>  pure: "put <rel>" for each file new or changed, "del <rel>" for each gone
#   sync_dir <local dir> <machine dir> <name> [subdir...]  lays (only the named subdirs, when given) the folder on the machine sending only what changed since the last
#                       send, read against the key the folder holds (<machine dir>\.sent, so a folder another tool
#                       rewrote or removed has none); when it is not the last one sent the folder is sent whole
KEY_DIR="${ARGONIA_STATE:-$HOME/.argonia/state}/deploy-keys"

# files no build reads, kept out of every key: a place's time log and state note, and the proving ground's proof ledger
KEY_NOISE=(':(exclude,glob)**/timelog.jsonl' ':(exclude,glob)**/STATE.md' ':(exclude,glob)**/walk-faults.jsonl'
  ':(exclude)tools/questform/provingground/proven.json')

# and, for the build part's keys, what no build step reads or whose change cannot change an output: tests, docs, the heap
# bounds (a memory limit never changes what a run writes)
KEY_BUILD_NOISE=(':(exclude,glob)**/tests/**' ':(exclude,glob)**/test_*.py' ':(exclude,glob)**/conftest.py'
  ':(exclude,glob)**/*.md' ':(exclude)tools/ArgoniaPlugin/heap_bound.sh')

input_key() {
  local dirs=() files=() seen=0 a
  for a in "$@"; do
    if [ "$a" = -- ]; then seen=1; elif [ $seen = 1 ]; then dirs+=("$a"); else files+=("$a"); fi
  done
  {
    for a in "${files[@]}"; do if [ -f "$a" ]; then sha256sum < "$a"; else echo "missing $a"; fi; done
    if [ ${#dirs[@]} -gt 0 ]; then dirs+=("${KEY_NOISE[@]}")
      git ls-files -s -- "${dirs[@]}"; git diff HEAD -- "${dirs[@]}"; git ls-files -o --exclude-standard -- "${dirs[@]}" | xargs -r sha256sum; fi
  } | sha256sum | cut -c1-16
}

key_fresh() { [ "$(cat "$KEY_DIR/$1.key" 2>/dev/null)" = "$2" ]; }
key_mark() { mkdir -p "$KEY_DIR"; echo "$2" > "$KEY_DIR/$1.key"; }

tree_manifest() { local d=$1; shift; [ $# -gt 0 ] || set -- .
  (cd "$d" && for s in "$@"; do [ -e "$s" ] && find "./${s#./}" -type f -print0; done | sed -z 's#^\./\./#./#' | sort -z | xargs -0 -r sha256sum); }

sync_plan() {
  python3 - "$1" "$2" <<'PY'
import sys
def read(p):
    d = {}
    try:
        for line in open(p):
            h, _, rel = line.rstrip("\n").partition("  ")
            if rel:
                d[rel] = h
    except FileNotFoundError:
        pass
    return d
old, new = read(sys.argv[1]), read(sys.argv[2])
for rel in sorted(new):
    if old.get(rel) != new[rel]:
        print("put", rel)
for rel in sorted(set(old) - set(new)):
    print("del", rel)
PY
}

sync_dir() {
  local src=$1 dst=$2 name=$3; shift 3; local r="${run:-$(dirname "${BASH_SOURCE[0]}")/run.sh}" man tmp held last plan win
  win=${dst//\//\\}
  mkdir -p "$KEY_DIR/sent"; man="$KEY_DIR/sent/$name.manifest"; tmp=$(mktemp -d)
  [ -d "$src" ] && tree_manifest "$src" "$@" > "$tmp/new" || : > "$tmp/new"
  local newkey; newkey=$(sha256sum < "$tmp/new" | cut -c1-16)
  held=$("$r" ps "Get-Content '$win\\.sent' -EA SilentlyContinue" 2>/dev/null | tr -d '\r[:space:]')
  last=$( [ -f "$man" ] && sha256sum < "$man" | cut -c1-16 )
  if [ "$held" = "$newkey" ]; then rm -rf "$tmp"; echo "sync $name: unchanged"; return 0; fi
  if [ -z "$held" ] || [ "$held" != "$last" ]; then : > "$tmp/old"; whole=1; else cp "$man" "$tmp/old"; whole=; fi
  plan=$(sync_plan "$tmp/old" "$tmp/new")
  local puts dels
  puts=$(grep '^put ' <<<"$plan" | cut -c5- || true); dels=$(grep '^del ' <<<"$plan" | cut -c5- || true)
  local ps_cmd="New-Item -ItemType Directory -Force '$win', C:\\argonia\\state\\sent | Out-Null; Remove-Item '$win\\.stamp' -Force -EA SilentlyContinue"
  [ -n "$whole" ] && ps_cmd="Remove-Item '$win' -Recurse -Force -EA SilentlyContinue; $ps_cmd"
  if [ -n "$dels" ]; then
    while IFS= read -r rel; do ps_cmd+="; Remove-Item -LiteralPath '$win\\${rel#./}' -Force -EA SilentlyContinue"; done <<<"$dels"
  fi
  "$r" ps "$ps_cmd" >/dev/null || { rm -rf "$tmp"; return 1; }
  if [ -n "$puts" ]; then
    (cd "$src" && tr '\n' '\0' <<<"$puts" | tar --null -T - -cf "$tmp/send.tar")
    "$r" put "$tmp/send.tar" "C:/argonia/state/sent/$name.tar" >/dev/null || { rm -rf "$tmp"; return 1; }
    "$r" ps "tar -xf C:\\argonia\\state\\sent\\$name.tar -C '$win'; if (\$LASTEXITCODE) { exit 1 }; Remove-Item C:\\argonia\\state\\sent\\$name.tar" >/dev/null \
      || { rm -rf "$tmp"; return 1; }
  fi
  "$r" ps "Set-Content '$win\\.sent' '$newkey'" >/dev/null || { rm -rf "$tmp"; return 1; }
  cp "$tmp/new" "$man"; rm -rf "$tmp"
  echo "sync $name: $(grep -c . <<<"$puts") sent, $(grep -c . <<<"$dels") removed${whole:+ (whole)}"
}

# A machine step of a deploy, resumable and loud (places_deploy.sh):
#   lay_step <name> <key> <command...>  skipped when <name> last finished green with <key>; otherwise prints its name,
#                       runs the command with its output shown, prints its return code, and on a failure stops the deploy
#                       with that code after naming the step; green, it is stamped with <key>, so a rerun of the same
#                       build starts at the first step not done. DEPLOY_FAIL_AT=<name> fails that step once, for tests.
lay_step() {
  local name=$1 key=$2; shift 2; local rc=0
  if key_fresh "lay-$name" "$key"; then echo "step $name: done for this build, skipped"; return 0; fi
  echo "step $name: start"
  if [ "${DEPLOY_FAIL_AT:-}" = "$name" ]; then echo "step $name: failure forced (DEPLOY_FAIL_AT)"; rc=99
  else "$@" || rc=$?; fi
  echo "step $name: rc=$rc"
  [ $rc = 0 ] || { echo "places deploy stopped at step $name (rc=$rc); a rerun starts here" >&2; exit $rc; }
  key_mark "lay-$name" "$key"
}
