# The GC heap bound of a load-order reader (sourced by plugin.sh; no key reads this file: a bound changes how much memory
# a run may use, never what it writes, so editing it makes no build stale).
#   heap_bound <tool> <plugin.esp>  the bound in hex bytes: ARGONIA_SEED_HEAP when set; none for questcheck,
#       placecheck, queststarts and coreholds (their live data is under 1.5 GB: nothing for a bound to bite on); else the kind's measured floor and a
#       quarter (heap_floor.json: the smallest heap its run completed under, found by trying it, ARGONIA_MEMLOG=gc
#       shows the live heap; seed-forms ArgoniaQuests and ArgoniaScenes ran at 2.5 GB, not at 2.0 or 2.25), else its
#       measured peak and a quarter (heavy_lock bound); a kind never measured keeps 2.5 GB
heap_bound() {
  case "$1" in questcheck|placecheck|queststarts|coreholds|many) echo "${ARGONIA_SEED_HEAP:-}"; return ;; esac
  local b="${ARGONIA_SEED_HEAP:-$(python3 -m tools.places.heavy_lock bound --kind "$1 $(basename "$2" .esp)" 2>/dev/null)}"
  echo "${b:-0xA0000000}"
}
