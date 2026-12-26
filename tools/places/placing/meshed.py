"""The last thing asked of a room before it is written: whether its walking mesh, cut as the build cuts it (tools/places/kit: _meshed) from the room with
the run's own strokes on it, takes a person from each way in to every bed and seat. The proof the pieces are placed by walks a body through the room
alone; the mesh is cut wider at a stair's head and a doorway, and what stood there left four sleepers with a bed nobody could walk to."""
from __future__ import annotations

import json
from pathlib import Path

from tools.places import layout


def after(rows: list, ops: list) -> list:
    """The room's rows with a run's strokes on them."""
    gone = {o.get("id") for o in ops if o["op"] == "ref.remove"}
    new = {o["ref"]["id"]: o["ref"] for o in ops if o["op"] == "ref.add"}
    return [r for r in rows if r["id"] not in gone and r["id"] not in new] + list(new.values())


def carried_by(room: str, solved: list, refs: set) -> set:
    """The refs given and all that lies on them, with the light each carries."""
    of, down = {layout.ref_id(room, t["id"]): t for t in solved}, set(refs)
    by = {t["id"]: ref for ref, t in of.items()}
    while more := {ref for ref, t in of.items() if ref not in down and by.get(t.get("on")) in down}:
        down |= more
    return down | {f"{r}L" for r in down}


def opened(place: str, room: str, out: Path, must: set, walk=None) -> dict:
    """{left: {ref: what it shut}, kept_out: [a bed or seat still shut in], by: [what must stand and shuts it]}: the fewest of the run's things that shut a bed or a
    seat off are taken out of its strokes (ops.json), with what lies on them."""
    from tools.places import kit
    f = out / "ops.json"
    ops = json.loads(f.read_text())
    rows = after(kit.rows_of(place, room), ops)
    walk = walk or (lambda gone: kit.shut_off(place, room, rows, gone))
    shut = walk(frozenset())
    ours = [r["id"] for r in rows if str(r["id"]).startswith("LAY") and r["id"] not in shut]
    if not shut or len(least := walk(frozenset(ours))) == len(shut):
        return dict(left={}, kept_out=[], by=[])            # every one is reached, or the room itself shuts it
    solved = json.loads((out / "solved.json").read_text())["things"]
    of = {layout.ref_id(room, t["id"]): t["id"] for t in solved}
    free = [i for i in ours if of.get(i) not in must]
    if len(now := walk(frozenset(free))) > len(least):
        return dict(left={}, kept_out=now, by=sorted(of[i] for i in ours if of.get(i) in must))
    found = kit.in_the_way(free, lambda gone: len(walk(frozenset(gone))) <= len(least))
    down = carried_by(room, solved, set(found))
    f.write_text(json.dumps([o for o in ops if not (o["op"] == "ref.add" and o["ref"]["id"] in down)]))
    return dict(left={of.get(i, i): f"left out: it shut {', '.join(of.get(s, s) for s in shut)} off from the room's ways in" for i in found}, kept_out=[], by=[])
