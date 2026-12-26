"""Every thing we set in a room rests on a real surface and cuts into nothing: the rule `rooms` of `draft check`, and
the one verdict on every placing in a room.

`judge` is the one judge. The rule runs it over a room's files; the stroke (look's seat_and_clear) runs it over the room
as the stroke would leave it and refuses a stroke that adds a finding; `interiors settle` runs it over the room as
settle would leave it and refuses rather than end in a state it rejects. So what the stroke accepts the rule accepts,
by construction. Measured as `interiors check` measures it, from the meshes' real triangles:

- a floater: a thing of ours with no surface under its foot that holds it (interiors.floaters);
- a bleeder: a thing of ours cut into another piece, the room's own shell among them (a chest sunk into the bench the
  kit built into the hut), deeper than contact (interiors.bleeders);
- furniture a person cannot use: its use space taken, no way in, or its feet not held (use_space.faults).

Ours: the room's rows the hand placed, moved or swapped (interiors.hand_made), never the kit's own pieces (`kit`
rows: the owner's city kit placed them as built) and never a source room's own arrangement. The cure is the room's
`settle` (tools/places/settle.py), which seats each named thing from the same triangles.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path


SAME = 1.0     # a cut no more than this deeper than the maker's own is the maker's


def hangs(r: dict | None) -> bool:
    """A cooking spit or pot frame: the pot hangs in it, over the fire, as Skyrim sets the two on one point."""
    return bool(r) and "hangs from" in str(r.get("why") or "") and r.get("kind") != "furniture"


def on_its_frame(a: dict | None, b: dict | None) -> bool:
    """A pot and a frame it is hung from (placing/hung.json), whichever is named first."""
    from tools.places.placing.hung import frames
    return bool(a and b) and any(f["base"] == y.get("base") for x, y in ((a, b), (b, a)) for f in frames().get(x.get("base"), ()))


def judge(sc, also: set | None = None, only: set | None = None) -> list[dict]:
    """The room's findings on the things of ours: [{id, rule, into, text}]. `also`: ids a stroke or settle touched;
    `only`: judge those alone (a stroke's own things: what they cut into is still named, by the cut's other side)."""
    from tools.places import interiors, use_space
    kit = {r["id"] for r in sc.refs.values() if r.get("kit")}
    mine = interiors.hand_made(sc, also) - kit
    if only is not None:
        mine &= set(only)
    if not mine:
        return []
    place, space = getattr(sc, "place_id", "<place>"), sc.space
    fix = f"(python -m tools.places interiors {place} settle --space {space} --ids {{}})"
    out = [{"id": f["id"], "rule": "floats", "into": None,
            "text": f"{f['id']} floats in room {space} ({f.get('why') or f.get('fault')}): settle it " + fix.format(f["id"])}
           for f in interiors.floaters(sc) if f["id"] in mine]
    out += [{"id": b["id"], "rule": "cuts", "into": b["into"],
             "text": f"{b['id']} ({b.get('edid')}) cuts {b['depth']:.0f} units into {b['into']} ({b.get('into_edid')}) "
                     f"in room {space}: settle it " + fix.format(b["id"])}
            for b in _not_its_makers(sc, [b for b in interiors.bleeders(sc.pieces, of=mine, fabric=kit)
                                          if b["id"] in mine or b["into"] in mine])
            if not (hangs(sc.refs.get(b["id"])) or hangs(sc.refs.get(b["into"])) or on_its_frame(sc.refs.get(b["id"]), sc.refs.get(b["into"])))]
    out += [{"id": p["id"], "rule": "use", "into": u,
             "text": f"{p['id']} ({p.get('edid')}) in room {space} cannot be used: {u}: place it again " + fix.format(p["id"])}
            for p in sc.pieces if p["id"] in mine and p.get("kind") in ("furniture", "container")
            for u in use_space.faults(p, sc.pieces)]
    out += [{"id": b["id"], "rule": "blocks", "into": b.get("blocks"),
             "text": f"{b['id']} ({b.get('edid')}) in room {space} is in the way: "
                     f"{b.get('blocks')}: place it again " + fix.format(b["id"])}
            for b in interiors.blocking(sc.pieces, interiors._arrivals(sc), mine, hearths=interiors._hearths(sc), walked=interiors.kit_walked(sc)) if b["id"] in mine]
    return out


def _not_its_makers(sc, cuts: list[dict]) -> list[dict]:
    """The cuts the hand made: a cut between two pieces of the source room that its maker's own two pieces make as deep
    at their own poses (a crate swapped where it stood in the floor it already cut) is the maker's arrangement."""
    src, of = getattr(sc, "maker_src", None), (getattr(sc, "info", None) or {}).get("copy_of")
    if not (cuts and src and of):
        return cuts
    from tools.places import interiors
    f = Path(src) / "spaces" / of.split("/", 1)[-1] / "refs.jsonl"
    if not f.is_file():
        return cuts
    maker = {r["id"]: r for r in map(json.loads, f.open())}
    row = lambda i: maker.get((sc.refs.get(i) or {}).get("src") or i)  # noqa: E731
    out = []
    for c in cuts:
        pair = [row(c["id"]), row(c["into"])]
        if all(pair):
            pieces = [p for p in (sc.piece(r) for r in pair) if p]
            was = [b["depth"] for b in interiors.bleeders(pieces)] if len(pieces) == 2 else []
            if was and max(was) >= c["depth"] - SAME:
                continue
        out.append(c)
    return out


def after(sc, ops: list[dict]):
    """The room as a stroke's ops would leave it: a copy of the scene with its rows added, moved or removed, and its
    pieces posed from them (the scene's own piece of a moved row, its matrix from the new pose)."""
    from tools.places import xform
    v = copy.copy(sc)
    v.refs = dict(sc.refs)
    touched: dict = {}       # in the strokes' order, so two runs name the same thing first
    for op in ops:
        if op.get("op") == "ref.add" and (op.get("ref") or {}).get("pos"):
            v.refs[op["ref"]["id"]] = op["ref"]
        elif op.get("op") == "ref.move" and op.get("id") in v.refs:
            v.refs[op["id"]] = {**v.refs[op["id"]], **op["after"]}
        elif op.get("op") == "ref.remove":
            v.refs.pop(op.get("id"), None)
        else:
            continue
        touched[op.get("id") or op["ref"]["id"]] = True
    have = {p["id"]: p for p in sc.pieces}
    pieces = [p for p in sc.pieces if p["id"] not in touched]
    for i in touched:
        r = v.refs.get(i)
        if r is None:
            continue
        p = have.get(i)
        p = sc.piece(r) if p is None or not p.get("model") or (sc.refs.get(i) or {}).get("base") != r.get("base") else dict(
            p, m=xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1)), seat=r.get("seat"))
        if p:
            pieces.append(p)
    v.pieces = pieces
    v.by_id = {p["id"]: p for p in pieces}
    v._faults = None
    return v


def _key(f: dict) -> tuple:
    return f["id"], f["rule"], f["into"]


def added(sc, ops: list[dict]) -> list[dict]:
    """The findings a stroke's ops would add to the room: the judge over the room after them, less its findings
    before. Empty: the rule accepts what the stroke leaves."""
    ids = {op.get("id") or (op.get("ref") or {}).get("id") for op in ops} - {None}
    before = {_key(f) for f in judge(sc, ids & set(sc.refs), only=ids)}
    return [f for f in judge(after(sc, ops), ids, only=ids) if _key(f) not in before]


def room_faults(place_id: str, space: str, places: Path | None = None) -> list[str]:
    from tools.places.look.scene import Scene
    sc = Scene(place_id, None, space=space) if places is None else Scene(place_id, None, places=places, space=space)
    return [f["text"] for f in judge(sc)]


SHELL = 2**20      # a model's kept triangles over this are a room's own shell: no other room asks for them


def release() -> None:
    """Let go of what one room's judging kept (its shell's triangles, its pieces posed and their floors): sixty rooms of
    Gideon's stood in memory to the end of its check, 3.9 GB. The furniture's models, which the next room asks for too, stay."""
    from tools.places import interiors, shape, use_space
    from tools.places.look import geom, outline
    from tools.places.look.daemon import release_freed
    for k in [k for k, t in outline._TRIS.items() if t is not None and t.nbytes > SHELL]:
        del outline._TRIS[k]
    for kept in (use_space._FLOOR, shape._POSED, shape._SORTED, interiors._SHELLS, getattr(shape.posed, "just", {})):
        kept.clear()
    geom._in_world.cache_clear()
    release_freed()


def place_faults(place_id: str, places: Path, spaces: set[str] | None = None) -> list[str]:
    """Every room's findings, or only the rooms in `spaces` (the lane check's: the rooms a branch changed)."""
    sdir = places / place_id / "spaces"
    if not sdir.is_dir():
        return []
    out = []
    for d in sorted(sdir.iterdir()):
        if d.name == "exterior" or not (d / "refs.jsonl").exists() or (spaces is not None and d.name not in spaces):
            continue
        out += room_faults(place_id, d.name, places)
        release()
    return out
