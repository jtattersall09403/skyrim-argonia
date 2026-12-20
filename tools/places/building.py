"""`python -m tools.places building <place> <room>`: the cells that make one building with this room, for the whole
place's plan before any room's (docs/design/room-programme.md, "The whole place first"): every room reached from it
through doors without going outside (a cellar, an upper storey in its own cell, a dungeon under a keep), each with
its floors (the heights its walked floor stands at, from its door rows' arrivals) and the doors between them. Read
only; prints JSON.
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _rows(place: str, space: str) -> list[dict]:
    f = ROOT / "newworld" / "places" / place / "spaces" / space / "refs.jsonl"
    return [json.loads(ln) for ln in f.read_text().splitlines() if ln.strip()] if f.exists() else []


def cells(place: str, room: str) -> dict:
    """{"rooms": [{space, floors: [z...], doors: [{id, to}]}], "outside": [door ids leading out]}."""
    seen, out, outside = {room}, [], []
    q = deque([room])
    while q:
        sp = q.popleft()
        doors, floors = [], set()
        for r in _rows(place, sp):
            d = r.get("door") or {}
            to = d.get("to_space")
            if not to:
                continue
            doors.append({"id": r["id"], "to": to})
            if to == "exterior":
                outside.append(r["id"])
            elif to not in seen:
                seen.add(to)
                q.append(to)
        for other in seen:   # where each door into this room lands: the floors it is walked on
            for r in _rows(place, other) if other != sp else []:
                d = r.get("door") or {}
                if d.get("to_space") == sp and d.get("to_pos"):
                    floors.add(round(float(d["to_pos"][2])))
        for r in _rows(place, "exterior"):
            d = r.get("door") or {}
            if d.get("to_space") == sp and d.get("to_pos"):
                floors.add(round(float(d["to_pos"][2])))
        try:   # a kit room's own levels: where its reserved spots stand (a ground floor, a loft)
            from tools.places import kit_intake
            rd = kit_intake.room_dir(place, sp)
            for s_ in kit_intake.spots(rd) if rd else []:
                z = s_["underside"][2]
                if not any(abs(z - f) < 60 for f in floors):
                    floors.add(round(z))
        except (OSError, ValueError):
            pass
        out.append({"space": sp, "floors": sorted(floors), "doors": doors})
    return {"rooms": out, "outside": outside}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        raise SystemExit("building <place> <room>")
    print(json.dumps(cells(argv[0], argv[1]), indent=1))
    return 0
