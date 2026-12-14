"""Which places a places plugin holds, read from its build.json: the one accessor for both lists.

- all_places: every place the plugin is written from, carried over or remade. Any check of "is this plugin good"
  reads this list.
- remade_this_run: only the places this run planned again ({place: how}); a place carried over from an earlier run
  is not in it. It says what the run did, never what the plugin holds.

Older build.json files name these "held" and "places"; both readers still take them.
"""
from __future__ import annotations


def all_places(b: dict) -> list[str]:
    return sorted(b.get("all_places") or b.get("held") or b.get("places") or [])


def remade_this_run(b: dict) -> dict:
    got = b.get("remade_this_run")
    if got is None and "all_places" not in b:
        got = b.get("places")
    return dict(got or {}) if isinstance(got, dict) else {p: {} for p in (got or [])}


def missing(was: dict, now: dict) -> list[str]:
    """The places an earlier plugin held that a new one leaves out (a fast update must carry every place over)."""
    return sorted(set(all_places(was)) - set(all_places(now)))


if __name__ == "__main__":   # python -m tools.places.plugin_places missing <was build.json> <now build.json>
    import json
    import sys
    if sys.argv[1:2] == ["missing"] and len(sys.argv) == 4:
        print(" ".join(missing(*(json.load(open(f)) for f in sys.argv[2:4]))))
    else:
        sys.exit("python -m tools.places.plugin_places missing <was build.json> <now build.json>")
