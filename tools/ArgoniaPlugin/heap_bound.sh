# The GC heap bound of a load-order reader (sourced by plugin.sh; no key reads this file: a bound changes how much memory
# a run may use, never what it writes, so editing it makes no build stale).
#   heap_bound <tool> <plugin.esp>  the bound in hex bytes: ARGONIA_SEED_HEAP when set; none for questcheck and
#       placecheck (their form checks burst to 4 GB); else the kind's measured peak and a quarter (heavy_lock bound:
#       seed-forms ArgoniaScenes 3.5 GB, ArgoniaQuests 4.3 GB, ArgoniaProvingGround 2.6 GB measured); a kind never
#       measured keeps 2.5 GB
heap_bound() {
  case "$1" in questcheck|placecheck) echo "${ARGONIA_SEED_HEAP:-}"; return ;; esac
  local b="${ARGONIA_SEED_HEAP:-$(python3 -m tools.places.heavy_lock bound --kind "$1 $(basename "$2" .esp)" 2>/dev/null)}"
  echo "${b:-0xA0000000}"
}
