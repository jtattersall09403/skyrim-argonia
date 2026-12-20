"""One layout placed in one room, whole: the scene gathered, the room surveyed, every thing's real shape
measured, the layout solved, and what became of each thing written. Run in the kit's interpreter.

    <kit python> -m tools.places.placing.run <place> <room> <layout.json> <out dir>
"""
from __future__ import annotations

import json
import resource
import sys
import time
from pathlib import Path

import numpy as np

from . import scene, solver
from .body import Body
from .space import Space


def bodies_of(things: list) -> tuple[dict, dict, dict]:
    """Each thing's real shape ({id: Body}), its measure ({id: layout.measure's row}) and what could not be read
    ({id: words}). A thing with no piece chosen yet is the box of the size it gives."""
    from tools.places import interiors, layout
    bodies, meas, wrong = {}, {}, {}
    shapes: dict = {}
    for t in things:
        tid = t.get("id")
        try:
            if t.get("base"):
                if t["base"] not in shapes:
                    m = layout.measure(t["base"])
                    shapes[t["base"]] = (m, layout.shape_of(m))
                m, tri = shapes[t["base"]]
                meas[tid] = m
                bodies[tid] = Body.measure(str(m.get("edid") or t["base"]), tri, front=t.get("front"))
                row = {"m": 1, "kind": m.get("kind"), "edid": m.get("edid"), "model": m.get("model")}
                bodies[tid].furniture = bool(interiors.furniture_like(row))
                bodies[tid].soft = bool(interiors.soft(row))
            elif t.get("extent"):
                bodies[tid] = Body.box(str(tid), *[float(v) for v in t["extent"]], front=t.get("front"))
                bodies[tid].furniture = t.get("kind") in ("furniture", "container")
            else:
                wrong[tid] = "it needs a base (or an extent [w, d, h] while no piece is chosen)"
        except SystemExit as e:
            wrong[tid] = str(e).removeprefix("layout: ")
    return bodies, meas, wrong


def place_layout(place: str, room: str, lay: dict, out: Path | None = None) -> dict:
    from tools.places import layout
    from .result import Why
    t0 = time.time()
    things, left_out = layout.expand(lay.get("things") or [])
    tag = room if not lay.get("name") else f"{room}#{lay['name']}"
    own = {layout.ref_id(tag, t["id"]) for t in things}
    sc = scene.gather(place, room, layout.session_ops(place), without=own | set(lay.get("replaces") or ()))
    t1 = time.time()
    sp = Space(sc)
    lost = sp.name_faces(lay.get("faces"))
    t2 = time.time()
    bodies, meas, wrong = bodies_of(things)
    t3 = time.time()
    res = solver.solve(sp, [t for t in things if t.get("id") in bodies], bodies)
    rows = []
    by = {r["id"]: r for r in res["things"]}
    for t in things:
        tid = t.get("id")
        r = by.get(tid) or dict(id=tid, result="INVALID_INPUT", reasons=[Why("NO_SHAPE", wrong.get(tid, ""), "input")],
                                pose=None, on=None, notes=[])
        row = dict(id=tid, role=t.get("role"), base=t.get("base"), result=r["result"],
                   reasons=[w.to_json() for w in r["reasons"]])
        if r["pose"] is not None:
            p = r["pose"]
            lo, hi = p.box()
            row.update(position=[round(float(v), 4) for v in p.at] + [round(float(np.radians(p.yaw)), 5)],
                       box=[[round(float(v), 3) for v in lo], [round(float(v), 3) for v in hi]], on=r["on"],
                       face=next((v for k, v in r["notes"] if k == "face"), None),
                       notes={k: v for k, v in r["notes"] if k in ("moved", "at_datum", "run")})
        rows.append(row)
    counts: dict = {}
    for r in rows:
        counts[r["result"]] = counts.get(r["result"], 0) + 1
    full = dict(place=place, room=room, things=rows, counts=counts, left_out=left_out, search=res["search"],
                walls=res["walls"],
                faces_lost=lost, scene=dict(said=sc.said, unread=sc.unread, standing=len(sc.pieces), fingerprint=sc.fingerprint()),
                seconds=dict(gather=round(t1 - t0, 1), survey=round(t2 - t1, 1), shapes=round(t3 - t2, 1),
                             solve=res["search"]["seconds"]),
                peak_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2))
    if out is not None:
        out.mkdir(parents=True, exist_ok=True)
        (out / "solved.json").write_text(json.dumps(full, indent=1))
    return full


def main(argv: list[str]) -> int:
    place, room, path, out = argv[:4]
    full = place_layout(place, room, json.loads(Path(path).read_text()), Path(out))
    for r in full["things"]:
        if r["result"] != "PLACED":
            print(f"  {r['id']:<22} {r['result']:<17} " + "; ".join(w["text"] for w in r["reasons"])[:400])
    print(room, full["counts"], full["search"], full["seconds"], f"peak {full['peak_gb']} GB", sep="\n ")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
