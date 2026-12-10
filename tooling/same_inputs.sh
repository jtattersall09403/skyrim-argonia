#!/usr/bin/env bash
# Sourced at the top of an agent's check command (check_my_place.sh, check_my_quests.sh): a run on inputs already
# judged prints that run's result and exits with its code, never runs again. The inputs are the command and its
# arguments, the committed files a check can read (by content), every change not committed (tracked and untracked files, by content), and the ready
# version the check builds over (state/ready.json). A run stopped by a signal is not kept. `--again` runs it anyway.
#   source tooling/same_inputs.sh "$0" "$@"     (in the command, before its work)
if [ -z "${SAME_INPUTS_RUN:-}" ]; then
  _si_script=$1; shift
  _si_again=; _si_args=(); for _a in "$@"; do [ "$_a" = --again ] && _si_again=1 || _si_args+=("$_a"); done
  _si_key=$( {
    echo "$(basename "$_si_script") ${_si_args[*]}"
    # the committed files a check can read, by content: never the docs' prose, the skills, or tooling the checks do not
    # run, so a rebase over only those keeps the kept result (tooling/gate_files.txt lists the tooling the checks run)
    git ls-tree -r HEAD | grep -vE $'\t(\.claude/|docs/.*\.md$|tooling/)' || true
    git ls-tree -r HEAD -- $(grep -vE '^(#|$)' "$(git rev-parse --show-toplevel)/tooling/gate_files.txt" 2>/dev/null)
    git diff HEAD --binary
    git ls-files --others --exclude-standard -z | xargs -0 -r sha256sum
    cat "${ARGONIA_STATE:-$HOME/.argonia/state}/ready.json" 2>/dev/null | head -3
  } | sha256sum | cut -c1-16)
  _si_dir=${SAME_INPUTS_DIR:-$HOME/.argonia/state/check-results}; mkdir -p "$_si_dir"
  echo "inputs $_si_key"
  if [ -z "$_si_again" ] && [ -f "$_si_dir/$_si_key.rc" ]; then
    echo "these inputs were checked already ($(date -r "$_si_dir/$_si_key.rc" -u +%H:%M) UTC); its result again (--again to run anyway):"
    cat "$_si_dir/$_si_key.out"
    exit "$(cat "$_si_dir/$_si_key.rc")"
  fi
  SAME_INPUTS_RUN=1 bash "$_si_script" "${_si_args[@]}" 2>&1 | tee "$_si_dir/$_si_key.part"; _si_rc=${PIPESTATUS[0]}
  if [ "$_si_rc" -lt 128 ]; then mv "$_si_dir/$_si_key.part" "$_si_dir/$_si_key.out"; echo "$_si_rc" > "$_si_dir/$_si_key.rc"
  else rm -f "$_si_dir/$_si_key.part"; fi
  ls -1t "$_si_dir"/*.rc 2>/dev/null | tail -n +200 | sed 's/\.rc$//' | xargs -r -I{} rm -f {}.rc {}.out
  exit "$_si_rc"
fi
