"""Nothing a place sets to stay put falls when its cell loads.

The rule, from what the game showed (stills 584, 630, 631, 634 of 2026-12-03) and Bethesda's own placing: a moving
body (tools/newart/still.py reads them) is simulated once its cell loads, whatever record places it, and so falls
unless something holds it: a surface under it (King of the Murkmire's eggs, laid inside one another in their nests,
stayed; a scroll on a table) or a body on a node the model's own animation drives (`driven`). An animated model's
other bodies are free: King of the Murkmire's torchbug lantern flies its bugs while its jar's body sits on the root, and
the jars hung from ropes in Helstrom's trees lay on their sides on the ground. The woven disc is neither: hung alone on
a hut's wall (Jal-Veesa's spell seller) or back to back on a beam, it lay on the floor.
A body hinged to a fixed one (Bethesda's swinging shop boards) or on a layer of fixed things is held (still.falls).

A place's fault: a ref of a kind set to stay (STAYS) whose model carries a free moving body, not animated, with no
piece and no ground within reach under its lowest point. Loose things a player picks up are not judged; whether they
rest on something is the floater check's (`obvious`). `draft check` judges each space; `python -m
tools.places.draft.falls` counts every place.

The cure is the still copy (tools/newart/still.py): a static of ours over the held model with every body fixed
(newworld/sources/own/still_models.json, tools/places/own_bases.py `still_model`); another plugin's base so placed is
listed under the file's `replaces`, and the build sets a pack static of ours over its still copy in every ref of it
(own_bases `STILL_REPLACES`).
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

STAYS = {"STAT", "MSTT", "FURN", "CONT", "DOOR", "LIGH", "FLOR", "TREE"}
FALLS = "carries a moving body with nothing under it, which the game drops at cell load"
REACH = 8.0          # game units between a body's lowest point and what it rests on
ANIMATED = 0x1       # BSXFlags: the model's own controllers move it
_memo: dict[str, list] = {}
_anim: dict[str, bool] = {}


def _reader():
    from tools.places.assets.resolve import default, norm
    r = default()
    return lambda model: r.read(norm(model, "meshes"))


def moving(model: str, read=None) -> list:
    """The model's free moving bodies that nothing in the model holds ([] when every body is held, the model is
    animated, unread, or not of the SE layout)."""
    if model not in _memo:
        from tools.newart import still
        data = (read or _reader())(model)
        try:
            _memo[model] = [b for b in still.falls(data) if b.block not in driven(data)] if data else []
        except (ValueError, IndexError, KeyError, AttributeError):
            _memo[model] = []
    return _memo[model]


def animated(data: bytes) -> bool:
    """BSXFlags says Animated and the model carries a controller."""
    from tools.newart import still
    import struct
    n = still._nif(data)
    bsx = [struct.unpack_from("<I", data, n.offsets[i] + 4)[0] for i, t in enumerate(n.types) if t == "BSXFlags"]
    return bool(bsx and bsx[0] & ANIMATED) and any(t.endswith("Controller") for t in n.types)


def driven(data: bytes) -> set[int]:
    """The bodies the model's own animation carries: on a node a transform controller drives, in an animated model.
    A body on any other node is free, animated model or not: King of the Murkmire's torchbug lantern animates its two
    bugs (nodes 17 and 21) while its jar's body sits on the root, and the jars hung in Helstrom's trees lay on their
    sides under them (owner, #131 item 16, 2026-12-19)."""
    from tools.newart import still
    if not animated(data):
        return set()
    n = still._nif(data)
    moved = {n.i32(n.offsets[i] + 22) for i, t in enumerate(n.types) if t.endswith("TransformController")}
    return {n.i32(n.offsets[i] + 6) for i, t in enumerate(n.types)
            if t == "bhkCollisionObject" and n.i32(n.offsets[i]) in moved}


def _rests(pieces: list[dict], x: float, y: float, z: float, skip: str) -> bool:
    """A surface of another piece within reach of z, at (x, y): a mesh top, a floor or any upward-facing board of its
    real triangles (each shelf of a shelf) at the body's foot, not a wall
    rising past it (a disc hung on a hut's wall has the wall's top far above it and nothing under it)."""
    from tools.places import shape
    from tools.places.look import geom as lg
    for q in pieces:
        if q["id"] == skip:
            continue
        lo, hi = lg.aabb(q)
        if not (lo[0] - 1 <= x <= hi[0] + 1 and lo[1] - 1 <= y <= hi[1] + 1 and lo[2] - REACH <= z <= hi[2] + REACH):
            continue
        # its top, or a floor it walks under its own roof (a hut's shell carries both), within reach of the foot
        s = shape.posed(q)
        if s.surface_near(x, y, z, shape.CELL, REACH) is not None:
            return True
        if s.shelf_near(x, y, z, shape.CELL, REACH) is not None:   # a lower board of a shelf, under its top
            return True
    return False


def faults(refs: list[dict], bases: dict, read=None, ground=None, support: list[dict] | None = None) -> list[str]:
    """Each ref set to stay whose free moving body has nothing under it. `ground`: the place's Ground (None indoors);
    `support`: the other pieces of the space that can hold one (a copied room's carried table under our scroll),
    never judged themselves."""
    return [msg for _i, msg in falling(refs, bases, read, ground, support)]


def falling(refs: list[dict], bases: dict, read=None, ground=None,
            support: list[dict] | None = None) -> list[tuple[str, str]]:
    """(id, finding) of each ref set to stay whose free moving body has nothing under it: the one test of whether a
    thing is held up, shared by `draft check` and the interiors check's floaters."""
    from tools.places.draft import obvious
    from tools.places.look import geom as lg
    from tools.places.own_bases import STILL_REPLACES

    def live(rs):
        return [(r, bases.get(STILL_REPLACES.get(r.get("base"), r.get("base"))) or {}) for r in rs
                if not r.get("removed") and "pos" in r]
    rows = live(refs)
    ours = {r["id"] for r, _ in rows}
    held_by = rows + [rb for rb in live(support or []) if rb[0]["id"] not in ours]
    pieces: list | None = None       # what could hold one, posed when the first is found with no ground close under it
    out = []
    for r, b in rows:
        if b.get("type") not in STAYS or not b.get("model") or not moving(b["model"], read):
            continue
        p = obvious.piece({**r, "base": "_"}, {"_": b})
        lo, hi = lg.aabb(p)
        x, y, z = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]
        h = ground.height(x, y) if ground is not None else None
        if h is not None and h >= z - REACH:
            continue
        if pieces is None:
            pieces = [p for p in (obvious.piece({**q, "base": "_"}, {"_": qb}) for q, qb in held_by if qb.get("model")) if p.get("resolved")]
        if _rests(pieces, x, y, z, r["id"]):
            continue
        out.append((r["id"], f"{r['id']} ({b.get('edid')}, {b['type']}, {b['model']}) {FALLS}"))
    return out


def bases_of(refs: list[dict]) -> dict:
    from tools.places import own_bases
    from tools.places.draft import io
    keys = {r["base"] for r in refs if r.get("base")}
    keys |= {own_bases.STILL_REPLACES[k] for k in keys if k in own_bases.STILL_REPLACES}
    bases = io.catalogue_bases(keys)
    bases.update({b["key"]: b for b in own_bases.own_rows() if b["key"] in keys})
    return bases


def carried(pdir: Path, space: str) -> list[dict]:
    """A copied room's whole content as the draft bundle reads it (the source cell's refs with our rows over them),
    the pieces that hold what we set in it; [] for the exterior or a room grown new."""
    import json
    from tools.places import draft_bundle
    from tools.places.draft import io
    sj = pdir / "spaces" / space / "space.json"
    info = json.loads(sj.read_text()) if sj.exists() else {}
    if not info.get("copy_of"):
        return []
    place = json.loads((pdir / "place.json").read_text())
    src = io.BUNDLES / f"src.{place['source_id']}"
    try:
        return draft_bundle.copy_space(info, io.read_jsonl(pdir / "spaces" / space / "refs.jsonl"), src)
    except FileNotFoundError:   # the source bundle is not on this machine: our rows alone
        return []


def place_refs(pdir: Path) -> list[dict]:
    from tools.places.draft import io
    return [r for f in sorted((pdir / "spaces").glob("*/refs.jsonl")) for r in io.read_jsonl(f)]


def tally(places: Path | None = None) -> dict[str, Counter]:
    """{place: Counter(model -> placed refs that fall)} over every place's every space (a space's refs judged
    against that space's own)."""
    from tools.places.draft import io
    places = places or io.PLACES
    out = {}
    for pdir in sorted(p for p in places.iterdir() if (p / "place.json").exists()):
        c = Counter()
        for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
            refs = io.read_jsonl(f)
            G = None
            if f.parent.name == "exterior":
                from tools.places.seat import ground_for
                try:
                    G = ground_for(pdir.name.split("@")[0])
                except Exception:   # no ground built here: judged on the pieces alone
                    G = None
            sup = carried(pdir, f.parent.name)
            for x in faults(refs, bases_of(refs + sup), ground=G, support=sup):
                c[x.split(" (", 1)[1].split(") ", 1)[0]] += 1
        out[pdir.name] = c
    return out


def main(argv: list[str]) -> int:
    t = tally()
    for place, c in t.items():
        print(f"{place:32} {sum(c.values())}")
        for k, n in c.most_common():
            print(f"    {n:4}  {k}")
    return 1 if any(t.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
