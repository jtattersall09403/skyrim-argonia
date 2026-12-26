"""A shop whose rooms are placed shows what its own seller sells: where nothing of his list lies in his room, the best top of the
room is cleared of what a run strewed on it and set out with his goods. Nothing else of the room moves.

    python -m tools.places.placing wares <place> [--rooms A,B] [--write]

The rooms run calls it over each room it has written (rooms.py). A room's list says the same by a `for sale` row on a top.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

UNITS = 70.0
FEW = 3               # things of his own on show: a shop with fewer shows nothing of what it sells
OVER = 0.6            # m over a thing's top: what stands there stands on it
DEEP = 0.25           # m: a narrower top is a ledge for cups
PLACES = Path(__file__).resolve().parents[3] / "newworld/places"


def tops_of(rows: list, room: str, shapes) -> list:
    """The pieces of ours his goods may be set out on: standing, with a flat top or boards, not a seat or a thing with a lid."""
    out = []
    for r in rows:
        if r.get("removed") or r.get("layout") != room or r.get("kind") not in ("static", "furniture") or any(abs(v) > 0.01 for v in r["rot"][:2]):
            continue
        q = shapes(r["base"])
        if q is None or not 0.3 < q["high"] < 2.6 or min(q["size"]) < DEEP or max(q["size"]) < 0.5:
            continue
        out.append(r)
    return out


def strewn(rows: list, at: dict, half: tuple, high: float, room: str, spared: set) -> list:
    """The loose things a run laid on this piece: ours, small, over its own footprint and between its foot and just over its top."""
    c, s = np.cos(at["rot"][2]), np.sin(at["rot"][2])
    out = []
    for r in rows:
        if r is at or r.get("removed") or r.get("layout") != room or r.get("kind") in ("static", "furniture", "container", "light", "door") or r["id"] in spared:
            continue
        x, y, z = (np.asarray(r["pos"], float) - np.asarray(at["pos"], float)) / UNITS
        if abs(x * c - y * s) < half[0] and abs(x * s + y * c) < half[1] and 0.05 < z < high + OVER:
            out.append(r)
    return out


def spared(place: str, rooms_rows: list) -> set:
    """Ids another file of the place speaks of by name (a promise, a quest's thing, a gift of the programme): they stay."""
    ids, out = {r["id"] for r in rooms_rows}, set()
    for f in [*(PLACES / place).glob("*.json*"), PLACES.parent / f"sources/programmes/{place}.json", PLACES.parent / f"sources/needs/{place}.json"]:
        if f.exists():
            text = f.read_text()
            out |= {i for i in ids if i in text}
    return out


def of_room(place: str, room: str, sold: list) -> tuple[list, str]:
    """(the strokes, what was done) for one shop."""
    from tools.places import layout
    from tools.places.draft import io
    from tools.places.look import outline
    from tools.places.look.scene import Scene
    from tools.places.seat import _collision_tris

    from . import stall
    from .body import Body
    from .furnish import _body, speaks_of
    from .resting import tip
    sc = Scene(place, None, space=room)
    rows = list(sc.refs.values())
    piece = {p["id"]: p for p in sc.pieces}
    kept = spared(place, rows)

    def shapes(b):
        try:
            q = _body(b, False)
        except (Exception, SystemExit):  # noqa: BLE001 - a marker or a light has no shape
            return None
        d = q.hi - q.lo
        return dict(size=d[:2].tolist(), high=float(d[2]))
    vessels = json.loads((Path(__file__).parent / "goods.json").read_text())["roles"]["show bowl"]
    best = None
    can = []
    for r in tops_of(rows, room, shapes):
        p = piece.get(r["id"])
        if p is None or _collision_tris(p["model"]) is None:
            continue
        q = shapes(r["base"])
        off = strewn(rows, r, (q["size"][0] / 2 + 0.05, q["size"][1] / 2 + 0.05), q["high"], room, kept)
        said = " ".join({str(o.get("why")) for o in off})
        if "table laid" in said or "book case" in said:
            continue
        can.append((-speaks_of(said, sold), -q["size"][0] * q["size"][1], r["id"], r, off))
    for *_k, r, off in sorted(can, key=lambda q: q[:3]):
        o = np.asarray(r["pos"], float)

        def tris(p, of=outline.model_tris, o=o):
            t, m = np.asarray(of(p["model"]), float).reshape(-1, 3), np.asarray(p["m"], float)
            return ((t @ m[:3, :3].T + m[:3, 3] - o) / UNITS).reshape(-1, 3, 3)
        gone, near = {q["id"] for q in off}, []
        for p in [*sc.pieces, *sc.world]:
            if p["id"] == r["id"] or p["id"] in gone or outline.model_tris(p.get("model")) is None:
                continue
            t = tris(p)
            near.append(t[(np.abs(t.mean(1)) < stall.NEAR).all(1)])
        got = stall.stocked(tris(piece[r["id"]]), np.concatenate(near), sold, vessels, r["id"], _body, tris(piece[r["id"]], _collision_tris))
        n = sum(b in sold for b, _p in got)
        if n and (best is None or n > best[0]):
            best = (n, r, off, got)
        if best and best[0] >= 2 * FEW:
            break
    if best is None:
        return [], "no top of it takes anything he sells: its list wants a counter or a table that does"
    n, r, off, got = best
    from tools.places.ware import key_of
    keys = [key_of(b[5:]) if b.startswith("ware:") else b for b, _p in got]
    facts, o = io.catalogue_bases(set(keys)), np.asarray(r["pos"], float) / UNITS
    ops = [dict(op="ref.remove", space=room, id=q["id"], call="fault", before=dict(q)) for q in off]
    for k, (key, (_b, (x, y, z, a))) in enumerate(zip(keys, got)):
        lean = tip(key)
        ref = layout.ref_of(dict(base=key, kind=(facts.get(key) or {}).get("kind") or "clutter", **({"tip": list(lean)} if lean else {})),
                            dict(position=[o[0] + x, o[1] + y, o[2] + z, float(np.radians(a))]), Body.of(key, lean)[0])
        ops.append(dict(op="ref.add", space=room, call="fault", ref=dict(id=layout.ref_id(room, f"{r['id']}~wares.{k}"), **ref, layer="place", flags=[], layout=room,
                                                                       seat=dict(mode="free", dz=0.0), why="what is sold here", tier="AGENT_INVENTED")))
    return ops, f"{n} of his goods on {r['id']} ({r.get('why')}), {len(off)} things off it"


def main(argv: list[str]) -> int:
    from . import gives
    place, write = argv[0], "--write" in argv
    only = argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else None
    rooms = {(p.get("work") or {}).get("space") for p in map(json.loads, filter(str.strip, (PLACES / place / "people.jsonl").read_text().splitlines()))
             if any(s["kind"].startswith("trader-") for s in p.get("services") or [])} - {None, "exterior"}
    strokes, bare = [], 0
    for room in sorted(rooms):
        f = PLACES / place / "spaces" / room / "refs.jsonl"
        if only and room not in only or not f.exists():
            continue
        from .furnish import _has_shape
        sold = [b for b in gives.sold(place, room) if _has_shape(b)]
        lying = sum(r.get("base") in sold and not r.get("removed") for r in map(json.loads, filter(str.strip, f.read_text().splitlines())))
        if not sold or lying >= FEW:
            continue
        ops, said = of_room(place, room, sold)
        print(f"{room}: {lying} of his goods lay in it; {said}", flush=True)
        bare += not ops
        if ops:
            strokes.append(ops)
    if write and strokes:
        from tools.places.look import verbs
        print(verbs.write_agent_save(place, strokes, "what a shop shows is what its own seller sells"))
    print(f"{place}: {len(strokes)} shops {'set out with' if write else 'want'} their seller's goods, {bare} with no top for them")
    return int(bool(bare or strokes and not write))


def level(place: str, only) -> int:
    """The shops among these rooms (the rooms run, after it has written them)."""
    return main([place, "--rooms", ",".join(only), "--write"]) if only and (PLACES / place / "people.jsonl").exists() else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
