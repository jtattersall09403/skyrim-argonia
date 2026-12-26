"""The placing tool's command. Any python starts it; it runs itself in the owner's city kit's interpreter, under
the machine's admission tool.

    python -m tools.places.placing place <place> [--rooms A,B] [--workers N] [--fresh] [--no-sheets] [--table]
        every room of the place described, placed, proved, measured and drawn (fleet.py): the way a place is furnished
    python -m tools.places.placing furnish <place> <room> [--from FOLDER] [--out DIR]
        a room its builder furnished (furnish.json beside room.json): placed, proved and drawn in one run (furnish.py)
    python -m tools.places.placing space <place> <space> --from <his outdoors/<space> folder> --draft <ProjectDraft> [--out DIR]
        an outdoor space its builder furnished: placed and proved in one run (open_air.py)
    python -m tools.places.placing rooms <place> --from <folder of room folders> [--rooms A,B] [--again] [--write "<why>"] [--draw A,B | all]
        every room its builder handed over, placed and proved in one process, written into the place files, and then those
        a reader will look at drawn with their real pieces and put into the gallery (rooms.py)
    python -m tools.places.placing carried <place> [--rooms A,B] [--from <folder of lists>] [--again] [--write "<why>"]
        the rooms no builder handed over, each from its list in newworld/sources/furnish/<place>, placed once to Skyrim's amount (carried.py)
    python -m tools.places.placing loose <place> [--write]
        the stock row of each thing worth taking that a run laid down, which every written run gives them itself (loose.py)
    python -m tools.places.placing books <place> [--rooms A,B] [--write]
        the bare boards of the book cases that stand, filled; every written run does it for its own rooms (booked.py)
    python -m tools.places.placing cell --source <source id> <cell> | <place> <room> [--ops ops.json] [--out DIR]
        any furnished interior, the game's own among them, drawn as our rooms are and what is in it counted (measure_room.py)
    python -m tools.places.placing table <out.json>
        the shape table a room's builder furnishes with (words.json, table.py), for the kit's repository
    python -m tools.places.placing plan  <place> <room> [--out DIR]
        the room as an author needs it: faces with their lengths and free runs, floors, points, what is kept
        free, what stands; plan.json and a picture a floor
    python -m tools.places.placing sizes <base> [<base> ...]
        each thing as it will stand: metres of wall, depth, height, front, tops
    python -m tools.places.placing fit   <place> <room> <base> [--wall W ...] [--hung HEIGHT] [--takes RESERVE]
        where along which walls that real thing stands, and where it stands on none, why
    python -m tools.places.placing describe <place> <room> [--out FILE]
        the room's description written from who lives there (household.py): palette and sets, never a place; read
        it, change a set where the records say more than the table knew, then `check` it
    python -m tools.places.placing check <place> <room> <layout.json> [--out DIR]
        the layout placed whole and proved; ops.json only when every required thing stands
    python -m tools.places.placing streets <place> [<space> ...] [--jobs N] [--again] [--people] [--ground]
        the outdoor spaces of the place's outdoors.json never dressed, or those named, filled in one run (streets.py)
    python -m tools.places.placing stretches <place>
        what each stretch of the place's streets is, for whoever writes its rows: whose doors, what it passes (stretches.py)
    python -m tools.places.placing moved <place> [--rooms A,B] [--again] [--dry]
        each thing nobody could use, or in a doorway, or cutting into another, taken to the nearest free place with all that lies on it (moved.py)
    python -m tools.places.placing walled <place> [--rooms A,B] [--ease]
        each thing of ours that stands through a wall of its room; --ease moves it, with what lies on it, the least way clear (walled.py)
    python -m tools.places.placing bare <place> [--ops ops.json]
        what a walker sees standing along each street and open space, barest first, and the bar it is judged by (street_life.py)
    python -m tools.places.placing thrift <place> [--write "<why>"]
        the plants of its streets that show too little for their triangles, each street staying over Skyrim's dressed share (thrift.py)
    python -m tools.places.placing dressing <pieces.json>
        the words of the city kit's dressing pieces, from its own table of them (dressing.py)
    python -m tools.places.placing check-words <place> --from <folder of room folders> [--rooms A,B]
        every word a builder wrote for his rooms resolved in seconds, before a room is placed (check_words.py)
    python -m tools.places.placing enough <place> --from <folder of room folders> [--rooms A,B] [--told]
        what each room wants, as counts and kinds of thing, before it is written (--told); and whether what is written is enough (enough.py)
    python -m tools.places.placing why <place> <room> [<room> ...]
        why a placed room is under the mark: its figures, what to add, and each thing left out with the reason (enough.py)
    python -m tools.places.placing contents [<kind>]
        which kinds of thing Skyrim's rooms of each kind hold, how many, and beside what (contents.py)
    python -m tools.places.placing lamps <place> [--rooms A,B] [--write "<why>"]
        the lamps a run laid that put more lights on a spot than Skyrim's rooms have (lamps.py)
    python -m tools.places.placing stall <place> <ref id> --person <seller> [--write "<why>"]
        a stall its city built whole, stocked from its seller's own list on its own boards (stall.py)
    python -m tools.places.placing stills <city> <place> --kit <kit checkout> [--rooms A,B] | --hang A,B
        a kit's rooms drawn with their real pieces while the kit is still in the making, changing no place (kit_stills.py)
    python -m tools.places.placing held <kit repository>
        the loose things a kit's builder chooses from, by name and size, for the kit's repository (held.py)
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

KIT_PY = Path(os.environ.get("ARGONIA_KIT", "/home/ubuntu/codex-city-kit-builder")) / ".venv" / "bin" / "python"
HEAVY = Path.home() / ".argonia" / "bin" / "heavy"
LOCK = Path.home() / ".argonia/lib/heavy_lock/heavy_lock.py"


# the verbs that do their own work in this process: each held 0.6 to 1.3 GB at a city (its own measured charge says how much)
HERE = ("check-words", "enough", "why", "contents", "lamps", "held", "loose", "borne", "books", "hangs", "rooted", "walled", "moved", "cell", "thrift")
NO_WORLD = ("batch", "furnish")      # a room is placed from its place's own files and the kit's: it goes on while the world is written


def _opt(rest: list, name: str, many: bool = False):
    got = [rest[i + 1] for i, a in enumerate(rest[:-1]) if a == name]
    return got if many else (got[0] if got else None)


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("place", "table", "furnish", "describe", "plan", "sizes", "fit", "check", "rooms", "carried", "batch", "space", "cell", "count",
                                   "streets", "stall", "dressing", "loose", "lamps", "check-words", "enough", "why", "contents", "hangs", "rooted", "borne", "walled", "books", "stills", "held", "stretches", "bare", "moved", "thrift"):
        print(__doc__)
        return 2
    if argv[0] == "rooms":           # its placing pass (`batch`) comes through admission once for all the rooms
        from . import rooms
        return rooms.main(argv[1:])
    if argv[0] == "carried":
        from . import rooms
        return rooms.main([*argv[1:], "--carried"])
    if argv[0] == "stills":
        from . import kit_stills
        return kit_stills.main(argv[1:])
    if argv[0] == "check-words":
        from . import check_words
        return check_words.main(argv[1:])
    if argv[0] == "enough":
        from . import enough
        return enough.main(argv[1:])
    if argv[0] == "why":
        from . import enough
        return enough.main(argv)
    if argv[0] == "contents":
        from . import contents
        return contents.main(argv[1:])
    if argv[0] == "lamps":
        from . import lamps
        return lamps.main(argv[1:])
    if argv[0] == "held":
        from . import held
        return held.main(argv[1:])
    if argv[0] == "loose":
        from . import loose
        return loose.main(argv[1:])
    if argv[0] == "borne":
        from . import borne
        return borne.main(argv[1:])
    if argv[0] == "books":
        from . import booked
        return booked.main(argv[1:])
    if argv[0] == "walled":
        from . import walled
        return walled.main(argv[1:])
    if argv[0] == "moved":
        from . import moved
        return moved.main(argv[1:])
    if argv[0] == "hangs":
        from . import hung
        return hung.main(argv[1:])
    if argv[0] == "rooted":
        from . import rooted
        return rooted.main(argv[1:])
    if argv[0] == "thrift":
        from . import thrift
        return thrift.main(argv[1:])
    if argv[0] == "cell":
        from . import measure_room
        return measure_room.main(argv[1:])
    if Path(sys.prefix) != KIT_PY.parent.parent and not os.environ.get("PLACING_IN_KIT"):
        if not KIT_PY.exists():
            print(f"the kit's interpreter is not at {KIT_PY}: the placing tool runs in it (ARGONIA_KIT says where)")
            return 2
        cmd = [str(KIT_PY), "-m", "tools.places.placing", *argv]
        if HEAVY.exists() and argv[0] not in ("place", "sizes", "describe", "stretches"):   # `streets` comes through admission once for all its spaces
            cmd = [sys.executable, str(LOCK), "run", "--world", "none", "--", *cmd] if argv[0] in NO_WORLD and LOCK.exists() else [str(HEAVY), *cmd]
        os.execvpe(cmd[0], cmd, dict(os.environ, PLACING_IN_KIT="1"))
    verb, rest = argv[0], argv[1:]
    if verb == "streets":
        from . import streets
        return streets.main(rest)
    if verb == "stretches":
        from . import stretches
        return stretches.main(rest)
    if verb == "bare":
        from . import street_life
        return street_life.place_main(rest)
    if verb == "dressing":
        from . import dressing
        return dressing.main(rest)
    if verb == "stall":
        from . import stall
        return stall.main(rest)
    if verb == "sizes":
        from . import queries
        for r in queries.sizes([dict(id=b, base=b) for b in rest if not b.startswith("--")]):
            print(json.dumps(r))
        return 0
    if verb == "batch":
        from . import rooms
        return rooms.batch(rest)
    if verb == "furnish":
        from tools.places import cold

        from . import furnish
        cold.using()
        return furnish.main(rest)
    if verb == "space":
        from tools.places import cold

        from . import open_air
        cold.using()
        return open_air.main(rest)
    if verb == "table":
        from . import table
        d = table.build(Path(rest[0]))
        print(f"{len(d['pieces'])} pieces, table {d['digest']}, {Path(rest[0]).stat().st_size / 1000:.0f} KB")
        return 0
    if verb == "count":
        from . import measure_room
        ops = _opt(rest, "--ops")
        return measure_room.read(rest[0], rest[1], Path(ops) if ops else None, Path(_opt(rest, "--out")))
    if verb == "place":
        from . import fleet
        return fleet.main(rest)
    place, room = rest[0], rest[1]
    out = _opt(rest, "--out")
    if verb == "describe":
        from tools.places import kit_intake

        from . import household
        rd = kit_intake.room_dir(place, room)
        if rd is None:
            print(f"{place} {room}: not a room of the kit's, or the kit is not staged here")
            return 1
        said = json.dumps(household.describe(place, room, json.loads((rd / "room.json").read_text())), indent=1)
        if out:
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            Path(out).write_text(said)
        print(out or said)
        return 0
    if verb == "check":
        from . import run
        src = Path(rest[2])
        return run.main([place, room, str(src), out or str(src.with_suffix("")),
                         *(["--no-proof"] if "--no-proof" in rest else [])])
    from tools.places import layout

    from . import queries, scene
    from .space import Space
    sp = Space(scene.gather(place, room, layout.session_ops(place)))
    if verb == "plan":
        d = Path(out) if out else Path(tempfile.gettempdir()) / f"{place}-{room}-plan"
        d.mkdir(parents=True, exist_ok=True)
        pl = queries.plan(sp, d / "plan.png")
        queries.write(pl, d / "plan.json")
        print(queries.say_plan(pl))
        print(d / "plan.json")
        return 0
    from .run import bodies_of
    t = dict(id="it", base=rest[2], **({"takes": _opt(rest, "--takes")} if "--takes" in rest else {}))
    bodies, _, wrong = bodies_of([t])
    if "it" not in bodies:
        print(f"{rest[2]}: {wrong.get('it') or 'no shape read'}")
        return 1
    hung = _opt(rest, "--hung")
    rows = queries.fit(sp, bodies["it"], t, _opt(rest, "--wall", many=True), None if hung is None else float(hung))
    asked = bool(_opt(rest, "--wall", many=True))
    for r in rows:
        if r["runs"]:
            print(f"  {r['face']:<5} {r['side']} wall {r['length']:>5.2f} m: stands over {r['runs']}")
        elif asked or r["length"] >= 1.0:
            print(f"  {r['face']:<5} {r['side']} wall {r['length']:>5.2f} m: nowhere: {r.get('why')}")
    print(f"{bodies['it'].name}: fits on {sum(bool(r['runs']) for r in rows)} of {len(rows)} faces")
    return 0


def entry(argv: list[str]) -> int:
    """The command as it is typed: a verb that works here is admitted as `heavy` would admit it, small or large."""
    if not argv or argv[0] not in HERE:
        return over(argv)
    from tools.places.heavy_lock import command_kind, heavy_lock
    with heavy_lock(command_kind(["tools.places.placing", *argv]), world="none"):
        return over(argv)


def over(argv: list[str]) -> int:
    """The command, writing of a built place only what its call says (asked.py); the runs that place whole rooms and streets see to that themselves."""
    from .asked import guarded
    from tools.places.__main__ import unasked
    if not argv or argv[0] in ("rooms", "carried", "batch"):
        return main(argv)
    with guarded(argv):
        return main(unasked(argv))


if __name__ == "__main__":
    sys.exit(entry(sys.argv[1:]))
