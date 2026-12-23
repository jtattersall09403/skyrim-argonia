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


def owed_plans(was: dict, named: list[str]) -> list[str]:
    """Every place the write needs whose plan does not stand on its files, its form ids and the world file as they
    are: the places an earlier plugin held, and the places whose walking mesh is stitched with a named one's
    (navgroup: the write refuses without each member's plan). Reads and copies plans; builds nothing."""
    from tools.places import build as B, navgroup, refresh as R
    group = {q for p in named for q in navgroup.group(p, B.PLACES, B.NAV_RING)}
    owed = []
    for pid in sorted((set(all_places(was)) | group) - set(named)):
        if not (B.PLACES / pid / "place.json").exists():
            continue
        B.unnamed_from_elsewhere(pid, B.PLACES, B.OUT, named)
        sh = B.OUT / "shards" / pid
        if not (R.plan_stands(B.PLACES, B.OUT, pid) and B.ids_stand(B.PLACES / pid, sh)):
            owed.append(pid)
    return owed


def links_into(esp, base: str, out, plugins: list[str]) -> None:
    """Every link `plugins` hold into the places plugin `esp` leads to the record it was built to name
    (tools/ArgoniaPlaces/Build/LinksInto.cs, seconds); each that does not is said and the run fails. `base`: the set the
    plugins are carried from, whose links.json says what each id was (a set made before that file is read for it
    first), or `-` where they were built over this very plugin. `out` is the new set's links.json. 2026-12-23: a fast
    update sent a new places plugin beside the scenes of the last set; a wardrobe's id had become a keyword's and every
    new game crashed."""
    from pathlib import Path
    from tools.places import build as B
    B.build_tool()
    was = base
    if base != "-":
        was = str(Path(base) / "links.json")
        if not Path(was).is_file():
            was = f"{out}.was"
            B.tool("linksinto", str(Path(base) / "places/plugin/ArgoniaNWPlaces.esp"), "-", was, *plugins)
    B.tool("linksinto", str(esp), was, str(out), *plugins)
    Path(f"{out}.was").unlink(missing_ok=True)


def plan_owed(was: dict, named: list[str]) -> int:
    """Each of those planned again, side by side as memory admits, so the one write that follows holds every place it
    must. A plan alone: no write, no check. 2026-12-23: the world file had moved since the last update, so no unnamed
    place's plan stood and a build of one place would have written a plugin of that place alone; then the write
    stopped after nine minutes for a member of Gideon's walking mesh group that had never been planned."""
    from tools.places import build as B, refresh as R
    owed = owed_plans(was, named)
    print(f"plan-owed: {' '.join(owed) or 'every plan the write needs stands'}", flush=True)
    if not owed:
        return 0
    # what plan_all leaves (inside a job admitted for its children) is planned here; every plan it made stands
    return R.plan_all(owed, B.PLACES, B.OUT) or B.main([*owed, "--no-write"])


if __name__ == "__main__":   # python -m tools.places.plugin_places missing <was build.json> <now build.json>
    import json              # python -m tools.places.plugin_places plan-owed <was build.json> <named place>...
    import sys
    if sys.argv[1:2] == ["owed"] and len(sys.argv) > 2:   # said alone: the dry run's list
        print(" ".join(owed_plans(json.load(open(sys.argv[2])), sys.argv[3:])))
        sys.exit(0)
    if sys.argv[1:2] == ["links-into"] and len(sys.argv) > 5:   # links-into <places.esp> <base set|-> <out> <plugin>...
        links_into(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
        sys.exit(0)
    if sys.argv[1:2] == ["plan-owed"] and len(sys.argv) > 2:
        sys.exit(plan_owed(json.load(open(sys.argv[2])), sys.argv[3:]))
    if sys.argv[1:2] == ["missing"] and len(sys.argv) == 4:
        print(" ".join(missing(*(json.load(open(f)) for f in sys.argv[2:4]))))
    else:
        sys.exit("python -m tools.places.plugin_places missing <was build.json> <now build.json>")
