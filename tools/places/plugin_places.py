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


def plan_owed(was: dict, named: list[str]) -> int:
    """The places an earlier plugin held that this build does not name, each planned again when no plan of it (here or
    in ARGONIA_PLACES_SHARDS_FROM) stands on its files and the world file as they are, so the one write that follows
    holds every place. A plan alone: no write, no check. 2026-12-23: the world file had moved since the last update, so
    no unnamed place's plan stood and a build of one place would have written a plugin of that place alone."""
    from tools.places import build as B, refresh as R
    owed = []
    for pid in all_places(was):
        if pid in named or not (B.PLACES / pid / "place.json").exists():
            continue
        B.unnamed_from_elsewhere(pid, B.PLACES, B.OUT, named)
        if not ((B.OUT / "shards" / pid / "plan.json").exists() and B.world_stands(pid, B.OUT / "shards" / pid)):
            owed.append(pid)
    print(f"plan-owed: {' '.join(owed) or 'every carried plan stands'}", flush=True)
    if len(owed) == 1:
        return B.main([*owed, "--no-write"])
    return R.plan_all(owed, B.PLACES, B.OUT)


if __name__ == "__main__":   # python -m tools.places.plugin_places missing <was build.json> <now build.json>
    import json              # python -m tools.places.plugin_places plan-owed <was build.json> <named place>...
    import sys
    if sys.argv[1:2] == ["plan-owed"] and len(sys.argv) > 2:
        sys.exit(plan_owed(json.load(open(sys.argv[2])), sys.argv[3:]))
    if sys.argv[1:2] == ["missing"] and len(sys.argv) == 4:
        print(" ".join(missing(*(json.load(open(f)) for f in sys.argv[2:4]))))
    else:
        sys.exit("python -m tools.places.plugin_places missing <was build.json> <now build.json>")
