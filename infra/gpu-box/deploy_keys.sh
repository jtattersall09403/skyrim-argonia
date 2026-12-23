#!/usr/bin/env bash
# A deploy step runs only when its inputs changed. Sourced, never run (places_deploy.sh).
#   input_key [@<step>] <file>... [-- <dir>...]  one 16-hex key over the step's declared output version
#                       (tools/output_versions.json), each file's bytes (a missing file counts as missing) and the
#                       tracked content of each dir as git holds it, with any uncommitted change to it; a tool's
#                       source never enters a key (KEY_CODE): its output version stands for it. A file outside the
#                       repository (a staged copy in a temporary folder) is listed by its name alone, never its path
#   key_fresh <name> <key>  0 when the step <name> last finished green with this key
#   key_mark <name> <key>   records that it did (called only after the step's own check passed)
#   tree_manifest <dir> [subdir...]  "sha256  ./rel" per file, sorted: what a folder holds
#   sync_plan <old manifest> <new manifest>  pure: "put <rel>" for each file new or changed, "del <rel>" for each gone
#   sync_dir <local dir> <machine dir> <name> [subdir...]  copies (only the named subdirs, when given) the folder on the machine sending only what changed since the last
#                       send, read against the key the folder holds (<machine dir>\.sent, so a folder another tool
#                       rewrote or removed has none); when it is not the last one sent the folder is sent whole
# a tree's stage keys go with the outputs they stand for: the shared test's own tree keeps its own (DEPLOY_KEY_DIR)
KEY_DIR="${DEPLOY_KEY_DIR:-${ARGONIA_STATE:-$HOME/.argonia/state}/deploy-keys}"

# files no build reads, kept out of every key: a place's time log and state note, and the proving ground's proof ledger
KEY_NOISE=(':(exclude,glob)**/timelog.jsonl' ':(exclude,glob)**/STATE.md' ':(exclude,glob)**/walk-faults.jsonl'
  ':(exclude)tools/questform/provingground/proven.json')

# what only the proving ground's proof reads, kept out of the scenes' and quests' build keys: the stations, their place
# and the proof ledger decide whether a quest is "from proven blocks" (a check, its own step), never a byte of either
# plugin (2026-12-06: a station-only change left every compiled scene and quest form byte for byte the same, yet
# rebuilt both, 547 s); the load order's reader (loadorder.py) is the one file there both builds run, keyed as a file
PG_CHECK_ONLY=(':(exclude)tools/questform/provingground' ':(exclude)newworld/places/proving-ground')

# and, for the game files part's keys, what no build step reads or whose change cannot change an output: tests, docs, the heap
# bounds (a memory limit never changes what a run writes)
KEY_BUILD_NOISE=(':(exclude,glob)**/tests/**' ':(exclude,glob)**/test_*.py' ':(exclude,glob)**/conftest.py'
  ':(exclude,glob)**/*.md' ':(exclude)tools/ArgoniaPlugin/heap_bound.sh' ':(exclude)tools/ArgoniaPlugin/heap_floor.json')

# the tools' source, kept out of every key: a step's code is keyed by its declared output version alone (owner, chat,
# 2026-12-14: a change to the place builder's code remade all seven places, 53 min: "this should never have happened,
# or anything that shape")
KEY_CODE=(':(exclude,glob)tools/**/*.py' ':(exclude,glob)tools/**/*.cs' ':(exclude,glob)tools/**/*.sh'
  ':(exclude,glob)tools/**/*.csproj' ':(exclude,glob)tools/*.py')

# a file's sha256 as `sha256sum < file` prints it; a file over a megabyte is read once and its sum kept by its path,
# size, time and inode (2026-12-15: the world file, 472 MB, was read whole for every key that holds it, eight times a
# pass, each a read from the disk while the machine was short of memory)
file_sum() {
  local f=$1 st c
  st=$(stat -Lc '%s %y %i' "$f" 2>/dev/null) || { echo "missing $f"; return; }
  if [ "${st%% *}" -lt 1048576 ]; then sha256sum < "$f"; return; fi
  mkdir -p "$KEY_DIR/.sums"; c="$KEY_DIR/.sums/$(realpath "$f" | sha1sum | cut -c1-20)"
  if [ "$(sed -n 1p "$c" 2>/dev/null)" = "$st" ]; then sed -n 2p "$c"; return; fi
  local sum; sum=$(sha256sum < "$f"); printf '%s\n%s\n' "$st" "$sum" > "$c.$$" && mv "$c.$$" "$c"; echo "$sum"
}

step_version() { python3 "$(dirname "${BASH_SOURCE[0]}")/../../tools/output_versions.py" "$1"; }

input_key() {
  local dirs=() files=() seen=0 a ver=""
  mkdir -p "$KEY_DIR"
  for a in "$@"; do
    if [ "$a" = -- ]; then seen=1; elif [ $seen = 0 ] && [ "${a:0:1}" = @ ]; then ver=$(step_version "${a:1}") || return 1
    elif [ $seen = 1 ]; then dirs+=("$a"); else files+=("$a"); fi
  done
  [ ${#dirs[@]} -eq 0 ] || [ -z "$ver" ] || dirs+=("${KEY_CODE[@]}")
  {
    [ -z "$ver" ] || echo "version $ver"
    for a in "${files[@]}"; do if [ -f "$a" ]; then file_sum "$a"; else echo "missing $a"; fi; done
    if [ ${#dirs[@]} -gt 0 ]; then dirs+=("${KEY_NOISE[@]}")
      git ls-files -s -- "${dirs[@]}"; git diff HEAD -- "${dirs[@]}"; git ls-files -o --exclude-standard -- "${dirs[@]}" | xargs -r sha256sum; fi
  } | sha256sum | cut -c1-16 | tee "$KEY_DIR/.last-key"
  # what the key read, one line a path, so a stale step can say which inputs moved (key_fresh)
  local k; k=$(cat "$KEY_DIR/.last-key"); mkdir -p "$KEY_DIR/inputs"
  {
    [ -z "$ver" ] || echo "version $ver"
    for a in "${files[@]}"; do local l=$a; case "$a" in /*) l=staged/$(basename "$a") ;; esac
      if [ -f "$a" ]; then echo "$(file_sum "$a" | cut -c1-16) $l"; else echo "missing $l"; fi; done
    if [ ${#dirs[@]} -gt 0 ]; then dirs+=("${KEY_NOISE[@]}")
      git ls-files -s -- "${dirs[@]}" | awk -F'\t' '{split($1, m, " "); print substr(m[2], 1, 16), $2}'
      git diff HEAD --name-only -- "${dirs[@]}" | sed 's/^/uncommitted /'
      git ls-files -o --exclude-standard -- "${dirs[@]}" | sed 's/^/untracked /'; fi
  } > "$KEY_DIR/inputs/$k.txt"
  find "$KEY_DIR/inputs" -name '*.txt' -mmin +2880 -delete 2>/dev/null || true
}

# a step keyed by the code it really runs: `trace_imports <name> VAR=val... cmd...` runs it with every Python process
# recording the repository files it imported (tooling/importlog/sitecustomize.py) and, when it succeeds, keeps that
# list as <name>.imports; `traced <name> <dir>` prints the kept files under dir, or the dir itself when none is kept
trace_imports() {
  local name=$1; shift
  local here_; here_=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
  mkdir -p "$KEY_DIR"; : > "$KEY_DIR/$name.imports.new"
  if env ARGONIA_IMPORT_LOG="$KEY_DIR/$name.imports.new" ARGONIA_IMPORT_ROOT="$here_" \
       PYTHONPATH="$here_/tooling/importlog${PYTHONPATH:+:$PYTHONPATH}" "$@"; then
    sort -u "$KEY_DIR/$name.imports.new" > "$KEY_DIR/$name.imports"; rm -f "$KEY_DIR/$name.imports.new"; return 0
  fi
  local rc=$?; rm -f "$KEY_DIR/$name.imports.new"; return $rc
}
traced() {   # <names, space-separated> <dir>: the union of their kept lists, or the dir when any is missing
  local n fs=()
  for n in $1; do [ -s "$KEY_DIR/$n.imports" ] && grep -q "^$2/" "$KEY_DIR/$n.imports" || { echo "$2"; return; }; fs+=("$KEY_DIR/$n.imports"); done
  # the admission and the time log decide when a step runs and what is logged, never a byte it writes
  cat "${fs[@]}" | grep "^$2/" | sort -u | grep -vxE 'tools/places/(heavy_lock|timelog)\.py' \
    | while read -r p; do [ -f "$p" ] && echo "$p"; done
}

# keyed <name> <inputs...> -- <command...>: the command runs only when the content of its inputs has moved since it
# last finished green (tooling/steps.py: --version, --in, --tree, --names, --dir, --reads), and leaves its row (ran or
# kept, why, wall and processor seconds) in $ARGONIA_STEPS_LOG. Every command of the game files check goes through
# it or through key_fresh below: none runs for a change that moves nothing it reads
keyed() { python3 "$(dirname "${BASH_SOURCE[0]}")/../../tooling/steps.py" run "$@"; }
# a row of the run's step log for a step keyed here: <name> <ran: true|false> [the inputs that moved, one a line]
steps_row() {
  [ -n "${ARGONIA_STEPS_LOG:-}" ] || return 0
  python3 -c 'import json,sys; print(json.dumps({"step": sys.argv[1], "ran": sys.argv[2] == "true", **({"why": sys.argv[3].split("\n")[:12]} if sys.argv[2] == "true" else {})}))' \
    "$1" "$2" "${3:-}" >> "$ARGONIA_STEPS_LOG"
}

# a stale step names the inputs that moved since it last finished green (the listing key_mark kept), at most eight
key_fresh() {
  [ "$(cat "$KEY_DIR/$1.key" 2>/dev/null)" = "$2" ] && { steps_row "$1" false; return 0; }
  local was="$KEY_DIR/$1.inputs" now="$KEY_DIR/inputs/$2.txt" moved="never finished green here"
  if [ -f "$was" ] && [ -f "$now" ]; then
    moved=$(diff <(sort "$was") <(sort "$now") | sed -n 's/^[<>] [^ ]* //p' | sort -u)   # the path whole, spaces and all
    echo "$1: stale: $(grep -c . <<<"$moved") input(s) moved: $(head -8 <<<"$moved" | tr '\n' ' ')" >&2
  fi
  steps_row "$1" true "$moved"
  return 1
}
key_mark() { mkdir -p "$KEY_DIR"; echo "$2" > "$KEY_DIR/$1.key"; [ ! -f "$KEY_DIR/inputs/$2.txt" ] || cp "$KEY_DIR/inputs/$2.txt" "$KEY_DIR/$1.inputs"; }

# each file's sum kept by its size, time and inode (tooling/sums.py): a made folder that did not change is not read
# again (2026-12-15: the made files, 450 MB, were read whole every pass)
tree_manifest() { local d=$1; shift; [ $# -gt 0 ] || set -- .
  python3 "$(dirname "${BASH_SOURCE[0]}")/../../tooling/sums.py" manifest "$KEY_DIR/.sums/manifest.json" "$d" "$@"; }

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
  mkdir -p "$KEY_DIR/sent"; man="$KEY_DIR/sent/$name.manifest"; tmp=$(mktemp -d); trap 'rm -rf "${tmp:-}"' RETURN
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
  # an update that would delete more than SYNC_MAX_DEL_SHARE percent of a folder the machine holds stops and says so
  local nold ndel; nold=$(grep -c . "$tmp/old" || true); ndel=$(grep -c . <<<"$dels" || true)
  if [ -z "$whole" ] && [ "$nold" -gt 0 ] && [ $(( ndel * 100 )) -gt $(( nold * ${SYNC_MAX_DEL_SHARE:-25} )) ]; then
    echo "sync $name refused: it would delete $ndel of the $nold files the machine holds (over ${SYNC_MAX_DEL_SHARE:-25}%)" >&2
    rm -rf "$tmp"; return 1
  fi
  "$r" ps "$ps_cmd" >/dev/null || { rm -rf "$tmp"; return 1; }
  # the deletes in batches: a long list as one command fails (264 faces did, 2026-12-06)
  if [ -n "$dels" ]; then
    local batch="" n=0 rel
    while IFS= read -r rel; do
      batch+="Remove-Item -LiteralPath '$win\\${rel#./}' -Force -EA SilentlyContinue; "; n=$((n + 1))
      if [ $n -ge "${SYNC_DEL_BATCH:-40}" ]; then "$r" ps "$batch" >/dev/null || { rm -rf "$tmp"; return 1; }; batch=""; n=0; fi
    done <<<"$dels"
    [ -z "$batch" ] || "$r" ps "$batch" >/dev/null || { rm -rf "$tmp"; return 1; }
  fi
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

# A checked game files: what a green game files check leaves for an update, copied where no later build writes, with each file's hash
#   seal_make <key> <commit> <checks file> <name>=<path>... [<name>@<path>...]  copies each <path> (file or folder) to
#                       $SEAL_DIR/<key>/<name>; a <name>@<path> is hashed in place, not copied (the world file, which lod.sh
#                       copies); writes manifest.json (key, commit, at, each file's sha256, the checks' lines) last, so a
#                       checked game files without a manifest is never shipped; keeps the newest SEAL_KEEP checked game files and deletes the rest
#   seal_pick [<key>]   prints the named checked game files' folder, or the newest whole one's; fails when there is none
#   seal_verify <seal folder>  0 when every file the manifest names still has its hash (and nothing is missing);
#                       SEAL_SKIP=<prefix> leaves out the files a machine step of this update remade (the bake's faces)
SEAL_DIR="${ARGONIA_STATE:-$HOME/.argonia/state}/seals"
# one checked game files, measured 2026-12-06 at about 400 MB (faces 157, signs 109, banners 97, hist 27 MB, the plugins 25 MB); two
# keep the one on the machine and the one about to replace it (0.8 GB of the 82 GB free); older ones are deleted
SEAL_KEEP=${SEAL_KEEP:-2}

# A set of checked game files is of a commit: the paths the game files check's keys read (SEAL_TREE) must be as committed, except the files the
# game files check itself writes (SEAL_GENERATED, committed by it at its green end). tree_foreign prints each other modified
# or untracked file under them, one a line; nothing printed: the tree is the commit.
SEAL_TREE=(newworld story tools plugin papyrus infra mods)
# the form ids the check gives as it writes the places plugin: a place's own, the quests' and scenes', and the world's
# (a sign's texture set or a road sign the places name)
SEAL_GENERATED='^(newworld/places/[^/]+/formids[^/]*\.json|newworld/places/copyids\.json|newworld/story/(quests|scenes)/formids\.json|newworld/sources/world_formids\.json)$'
tree_foreign() {
  git status --porcelain --untracked-files=all -- "${SEAL_TREE[@]}" | cut -c4- | sed 's/.* -> //' | grep -Ev "$SEAL_GENERATED" || true
}
tree_generated() {
  git status --porcelain --untracked-files=all -- "${SEAL_TREE[@]}" | cut -c4- | sed 's/.* -> //' | grep -E "$SEAL_GENERATED" || true
}

seal_make() {
  local key=$1 commit=$2 checks=$3; shift 3; local d="$SEAL_DIR/$key" a name src
  # the key is the game files' content: a whole set already under it is the same set, and an update may be shipping it
  # and baking faces into it this minute; it is kept as it is (made newest), never replaced under that update
  if [ -f "$d/manifest.json" ] && [ ! -f "$d/bad" ] && SEAL_SKIP=derived/argonia-faces/ SEAL_QUICK="$SEAL_DIR/.whole-sums.json" seal_verify "$d" >/dev/null 2>&1; then
    touch "$d"; echo "checked game files $key: already whole, kept as it is"; return 0
  fi
  rm -rf "$d.part"; mkdir -p "$d.part"
  for a in "$@"; do
    case "$a" in *=*) name=${a%%=*}; src=${a#*=}
      [ -e "$src" ] || continue; mkdir -p "$(dirname "$d.part/$name")"; cp -a "$src" "$d.part/$name" || return 1 ;; esac
  done
  python3 - "$d.part" "$key" "$commit" "$checks" "$@" <<'PY' || return 1
import hashlib, json, sys, time
from pathlib import Path
d, key, commit, checks, args = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
files = {str(p.relative_to(d)): h(p) for p in sorted(d.rglob("*")) if p.is_file()}
outside = {a.split("@", 1)[0]: {"path": str(Path(a.split("@", 1)[1]).resolve()), "sha256": h(Path(a.split("@", 1)[1]))}
           for a in args if "@" in a and "=" not in a}
lines = Path(checks).read_text().splitlines() if Path(checks).is_file() else []
(d / "manifest.json").write_text(json.dumps({"key": key, "commit": commit, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                             "files": files, "outside": outside, "checks": lines}, indent=1))
PY
  rm -rf "$d"; mv "$d.part" "$d"
  local named; named=$(seal_named)   # what the marks name is kept however old: an update starts from it
  ls -1dt "$SEAL_DIR"/*/ 2>/dev/null | grep -v '\.part/$' | tail -n +$(( SEAL_KEEP + 1 )) \
    | while IFS= read -r a; do grep -qxF "$(basename "$a")" <<<"$named" || rm -rf "$a"; done
}
# the sets a mark names: the one the play machine holds, the last checked and the ready one (tooling/update_base.py)
seal_named() {
  local f; for f in play-machine copyable ready; do
    sed -n 's/.*"build": *"\([^"]*\)".*/\1/p' "$(dirname "$SEAL_DIR")/$f.json" 2>/dev/null | head -1; done
}
# kits_list <set or staging folder> <plugin>...: "<folder> <key>" for each derived folder those plugins draw models from
# that the set does not hold itself (tooling/update_base.py kits): sent from where it is made, held to this key
kits_list() {
  local root n; root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
  for n in $(python3 "$root/tooling/update_base.py" kits "$@"); do
    echo "$n $(tree_manifest "${ARGONIA_DERIVED:-$HOME/.argonia/derived}/$n" $(kit_dirs "${ARGONIA_DERIVED:-$HOME/.argonia/derived}/$n") | sha256sum | cut -c1-16)"
  done
}
kit_dirs() { local s; for s in meshes textures; do [ ! -d "$1/$s" ] || echo "$s"; done; }
# send_kits <list> <derived folder>: each folder of the list sent by what changed; one made again since the list was
# written stops the copy, so models never go with a plugin that was not built with them
send_kits() {
  local rows r n k; [ -s "$1" ] || { echo "kits: none named"; return 0; }
  mapfile -t rows < "$1"
  for r in "${rows[@]}"; do n=${r% *}; k=${r##* }
    [ "$(tree_manifest "$2/$n" $(kit_dirs "$2/$n") | sha256sum | cut -c1-16)" = "$k" ] \
      || { echo "kits: $n was made again since these game files were: run the update again" >&2; return 1; }
    sync_dir "$2/$n" "C:/argonia/ours/derived-NewWorld/$n" "$n" $(kit_dirs "$2/$n") || return 1
  done
}

seal_pick() {
  local d
  if [ -n "${1:-}" ]; then d="$SEAL_DIR/$1"; else d=$(ls -1dt "$SEAL_DIR"/*/ 2>/dev/null | grep -v '\.part/$' | head -1); d=${d%/}; fi
  [ -n "$d" ] && [ -f "$d/manifest.json" ] || return 1
  # a set of checked game files found wrong is kept, marked bad with its reason, and never copied
  if [ -f "$d/bad" ]; then echo "checked game files $(basename "$d") is marked bad: $(cat "$d/bad")" >&2; return 1; fi
  echo "$d"
}

seal_verify() {   # the one test, shared with the shared test and the update (tooling/seal_whole.py)
  python3 "$(dirname "${BASH_SOURCE[0]}")/../../tooling/seal_whole.py" "$1"
}

# A machine step of a deploy, resumable and loud (places_deploy.sh):
#   lay_step <name> <key> <command...>  skipped when <name> last finished green with <key>; otherwise prints its name,
#                       runs the command with its output shown, prints its return code, and on a failure stops the deploy
#                       with that code after naming the step; green, it is stamped with <key>, so a rerun of the same
#                       build starts at the first step not done. DEPLOY_FAIL_AT=<name> fails that step once, for tests.
lay_step() {
  local name=$1 key=$2; shift 2; local rc=0
  if key_fresh "lay-$name" "$key"; then echo "step $name: done for this build, skipped"; return 0; fi
  echo "step $name: start"; local t=$SECONDS
  if [ "${DEPLOY_FAIL_AT:-}" = "$name" ]; then echo "step $name: failure forced (DEPLOY_FAIL_AT)"; rc=99
  else "$@" || rc=$?; fi
  echo "step $name: rc=$rc in $(( SECONDS - t )) s"
  [ $rc = 0 ] || { echo "places deploy stopped at step $name (rc=$rc); a rerun starts here" >&2; exit $rc; }
  key_mark "lay-$name" "$key"
}
