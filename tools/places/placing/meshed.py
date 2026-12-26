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


def stepped_aside(place, room, ops, musts, free, walk, least, kit):
    """(the run's strokes with the fewest of what must stand taken aside to the nearest free place that opens the way, {ref: metres}); None where none does."""
    from tools.places import rooms_rest
    from tools.places.look.scene import Scene

    from . import moved
    found = kit.in_the_way(musts, lambda gone: len(walk(free | frozenset(gone))) <= least)
    if not found:
        return None
    base, sc, went = kit.rows_of(place, room), rooms_rest.after(Scene(place, None, space=room), ops), {}
    for i in found:
        rest = frozenset(q for q in found if q != i and q not in went)
        got = moved.one(sc, i, lambda v, only=None: rooms_rest.judge(v, also=only, only=only), {rooms_rest._key(f) for f in rooms_rest.judge(sc)},
                        lambda more: len(kit.shut_off(place, room, after(after(base, ops), more), free | rest)) <= least)
        if got is None:
            return None
        to = {o["ref"]["id"]: o["ref"] for o in got[0] if o["op"] == "ref.add"}
        ops = [dict(o, ref=to[o["ref"]["id"]]) if o["op"] == "ref.add" and o["ref"]["id"] in to else o for o in ops]
        sc, went[i] = rooms_rest.after(sc, got[0]), got[1]
    return ops, went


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
        if (went := stepped_aside(place, room, ops, [i for i in ours if of.get(i) in must], frozenset(free), walk, len(least), kit)):
            f.write_text(json.dumps(went[0]))
            return dict(opened(place, room, out, must), moved={of.get(i, i): f"stands {m:.2f} m aside: it shut {', '.join(of.get(s, s) for s in now)} off" for i, m in went[1].items()})
        return dict(left={}, kept_out=now, by=sorted(of[i] for i in ours if of.get(i) in must))
    found = kit.in_the_way(free, lambda gone: len(walk(frozenset(gone))) <= len(least))
    down = carried_by(room, solved, set(found))
    f.write_text(json.dumps([o for o in ops if not (o["op"] == "ref.add" and o["ref"]["id"] in down)]))
    return dict(left={of.get(i, i): f"left out: it shut {', '.join(of.get(s, s) for s in shut)} off from the room's ways in" for i in found}, kept_out=[], by=[])
