"""The doors and spots of a kit-built room that its people walk to and its builder's room.json does not say: a gallery's door upstairs, a wicket behind a
counter, a second door the city gave it. The run's proof walks to every one; a list read without them put a chest in a doorway and a bench across the way
to a wicket, and only the placing told. They are read where the city's files are (`targets`), written beside the room's figures, and every reading of the
list then knows them.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STEP = 1.0          # m from a door to where whoever comes in stands
SAME = 0.6          # m: two doors nearer than this are one


def read(place: str, room: str) -> dict:
    """{spots: {name: [x, y, z]}, doors: [{id, at, turn}]} in the room's own metres."""
    from tools.places import kit_intake

    from . import scene
    rd, here, spots = kit_intake.room_dir(place, room), Path.cwd(), {}
    if rd is not None:
        try:
            _c, nav = scene.kit(rd.parents[2])
            rec = scene.as_furnished(scene.kit_row(nav.read(rd.parents[2] / "atlas/rooms/index.json"), room))
            marks, _lines = nav.programme(rec, nav.read(rd.parents[2] / "atlas/rooms" / room / "atlas/city.json"))
            spots = {k: [round(float(x), 3) for x in v[:3]] for k, v in marks.items() if not k.startswith("arrival")}
        except (OSError, StopIteration, KeyError):
            spots = {}
        finally:
            os.chdir(here)
    f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []
    return dict(spots=spots, doors=[dict(id=r["id"], at=[round(v / 70, 3) for v in r["pos"]], turn=round(-float((r.get("rot") or [0, 0, 0])[2]), 4))
                                    for r in rows if r.get("kind") == "door" and r.get("pos") and not r.get("removed")])


def of(place: str, room: str) -> dict:
    f = ROOT / "newworld/sources/furnish" / place / "targets.json"
    return (json.loads(f.read_text()).get(room) or {}).get("ways") or {} if f.exists() else {}


def record(place: str, room: str, his: dict, ways: dict | None = None) -> dict:
    """His room.json with the doors and the spots it does not say."""
    ways = of(place, room) if ways is None else ways
    if not ways:
        return his
    doors = list(his.get("doors") or ([dict(position=his["arrival"], arrival=his["arrival"])] if his.get("arrival") else []))
    for d in ways.get("doors") or []:
        if all(math.dist(d["at"], q["position"][:3]) > SAME for q in doors):
            x, y, z, a = *d["at"], d["turn"]
            doors.append(dict(kind="ours", position=[x, y, z, a], arrival=[x + math.sin(a) * STEP, y - math.cos(a) * STEP, z, a + math.pi]))
    stands = {str(n) for q in his.get("reserves") or [] for n in (q.get("id"), q.get("role"))}
    checks = {**{k: v for k, v in (ways.get("spots") or {}).items() if k not in stands}, **(his.get("checks") or {})}
    return {**his, "doors": doors, "checks": checks}


def told(place: str, room: str) -> str:
    """The same, for a brief."""
    w = of(place, room)
    say = lambda p: ", ".join(f"{v:.1f}" for v in p)  # noqa: E731
    return "; ".join([*(f"a door at {say(d['at'])}" for d in w.get("doors") or []), *(f"{k} at {say(p)}" for k, p in (w.get("spots") or {}).items())])
