"""A room as the placing tool reads it: its fabric and every piece standing in it, each with its identity, its real
triangles and where it came from, in metres about the room's own origin.

One reading for every kind of room:
    a room the owner's city kit built   its fabric from the kit's own bake (drawn and solid triangles, each with the
                                        kit piece it belongs to), its programme (stations, routes, reserves) from
                                        the kit; what we have stood in it since from our scene
    any other room                      its pieces from our scene; the pieces known as architecture are its fabric
    a place's outdoors                  the land and what stands in and about the box (outdoors.py)

The kit's files are read, never written.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

UNITS = 70.0
SCENE_VERSION = 1
CLOTH = ("madder", "cloth", "linen", "carpet", "rush", "straw", "thatch")
PANES = ("quarry", "glass")   # the kit's own words for a window's panes among a room's materials


@dataclass
class Piece:
    id: str                    # its ref id in our scene
    name: str                  # what a person calls it: its editor id or base
    base: str | None
    model: str | None
    m: np.ndarray              # 4 x 4, its model's frame to the room's metres
    render: np.ndarray         # (n, 3, 3) its drawn triangles in the room's metres
    collision: np.ndarray | None = None
    source: str = "ref"        # "ref", "world", "land"
    layout: str | None = None  # the layout that wrote it, where one did

    def short(self) -> str:
        return self.id.split(".")[-1]


@dataclass
class Scene:
    place: str
    room: str
    fabric: np.ndarray                         # the room itself, drawn
    fabric_solid: np.ndarray | None            # the room itself, solid (None where the fabric has no solid apart)
    owner: np.ndarray                          # for each drawn fabric triangle, which of `owners` it is part of
    owners: list                               # the fabric's pieces by name
    pieces: list                               # what stands in it
    marks: dict                                # where its people stand: {name: [x, y, z]}
    lines: dict = field(default_factory=dict)  # the ways they walk: {name: [[x, y, z], ...]}
    programme: dict = field(default_factory=dict)   # the kit's room record, or a room's own reserves
    city: dict | None = None                   # the kit's bake record of the room
    work: Path | None = None                   # the kit's work folder
    origin: np.ndarray = field(default_factory=lambda: np.zeros(3))   # the room's metres in the world's units
    unread: list = field(default_factory=list)
    said: list = field(default_factory=list)
    ways: list = field(default_factory=list)   # where a walker must go, as the room's judge reads it
    #                                            (interiors.ways): [(label, [x, y], [x, y], z)]
    doors: list = field(default_factory=list)  # [{id, at: [x, y, z], step: [x, y] its walk-through point, width}]
    cloth: np.ndarray | None = None            # and which are cloth, matting or thatch: what a fire would catch
    panes: np.ndarray | None = None            # which of the fabric's drawn triangles are a window's panes
    features: dict = field(default_factory=dict)    # what its reader found in it: {word: [[x, y, z of its floor], ...]}
    kept: list = field(default_factory=list)        # more ground its reader keeps free (space.Kept)
    look: list = field(default_factory=list)   # the look scene's own pieces still standing, as the judge reads them

    def piece(self, name: str) -> Piece | None:
        """A standing piece by its ref id, whole or its last part, or by its name."""
        return next((p for p in self.pieces if name in (p.id, p.short(), p.name)), None)

    def standing(self) -> np.ndarray:
        return np.concatenate([p.render for p in self.pieces]) if self.pieces else np.zeros((0, 3, 3), "f")

    def fingerprint(self) -> dict:
        """What the survey and every result rest on: a change to any of it is a new snapshot."""
        def h(*parts):
            d = hashlib.sha1()
            for p in parts:
                d.update(p if isinstance(p, bytes) else str(p).encode())
            return d.hexdigest()[:16]
        fab = h(np.ascontiguousarray(self.fabric, "f").tobytes(),
                b"" if self.fabric_solid is None else np.ascontiguousarray(self.fabric_solid, "f").tobytes(),
                json.dumps(self.marks, sort_keys=True), SCENE_VERSION)
        standing = h(*[f"{p.id}|{p.base}|{np.round(p.m, 4).tolist()}" for p in sorted(self.pieces, key=lambda p: p.id)])
        return dict(fabric=fab, standing=standing, scene_version=SCENE_VERSION)


def synthetic(fabric, pieces=None, marks=None, programme=None, solid=None, ways=(), doors=()) -> Scene:
    """A made-up room (tests): fabric triangles, {name: triangles} standing in it, its stations."""
    fabric = np.asarray(fabric, "f").reshape(-1, 3, 3)
    ps = [Piece(k, k, None, None, np.eye(4), np.asarray(v, "f").reshape(-1, 3, 3)) for k, v in (pieces or {}).items()]
    return Scene("test", "room", fabric, None if solid is None else np.asarray(solid, "f").reshape(-1, 3, 3),
                 np.zeros(len(fabric), np.int32), ["the room"], ps, dict(marks or {"arrival": [0.0, 0.0, 0.0]}),
                 programme=dict(programme or {}), ways=list(ways), doors=list(doors))


# ---- the owner's city kit, read only ----
def kit(work: Path):
    """The kit's own modules from a staged work folder (its src), with the folder as the working directory the
    kit's code expects. Returns (clearance, roomcheck)."""
    src = work / "src"
    if not (src / "clearance.py").exists():     # rooms taken in with no staged build of their own: the kit's room
        from tools.places.kit_intake import KIT_REPO
        home = Path.home() / "codex-city-kit-builder"          # an export's own folder may hold its models alone
        src = next((p.parent for root in (work.parent, KIT_REPO / "work", KIT_REPO, home / "work", home)       # code is one for every place
                    for p in sorted([*root.glob("*/src/clearance.py"), *root.glob("review/clearance.py")])), KIT_REPO / "review")
    src = str(src)
    if src not in sys.path:
        sys.path.insert(0, src)
    os.chdir(work)
    import clearance  # noqa: PLC0415 - the kit's own
    import roomcheck  # noqa: PLC0415
    return clearance, roomcheck


def kit_fabric(nav, atlas: Path, city: dict):
    """A kit room's baked triangles as roomcheck.geometry reads them, each with the kit piece it is part of:
    (drawn, its owners, solid, its owners, the pieces' names, which drawn ones are panes, which are cloth)."""
    from itertools import product
    v = np.memmap(atlas / "city0.bin", mode="r", dtype="<f4").reshape(-1, 8)
    cube = np.array(list(product([-.5, .5], repeat=3)))
    faces = np.array([[a, b, c] for a, b, c, d in [(0, 2, 6, 4), (1, 5, 7, 3), (2, 3, 7, 6), (0, 4, 5, 1), (0, 1, 3, 2),
                                                   (4, 6, 7, 5)] for a, b, c in [(a, b, c), (c, d, a)]])
    drawn, d_own, solid, s_own, names, panes, cloth = [], [], [], [], [], [], []
    for n, (key, x, y, z, a, _g, u, t, w) in enumerate(city["layout"]):
        m = city["pieces"][key]
        M = (np.diag([u, t, w]) @ nav.frame(a).T).astype("f")
        p = np.array([x, y, z], "f")
        names.append(f"{key}#{n}")
        for mat, i, k in m["0"]:
            tri = (v[i // 32:i // 32 + k, :3] @ M + p).reshape(-1, 3, 3)
            drawn.append(tri)
            panes.append(np.full(len(tri), any(w in mat for w in PANES)))
            cloth.append(np.full(len(tri), any(w in mat for w in CLOTH)))
            d_own.append(np.full(len(tri), n, np.int32))
        if m["hulls"]:
            boxes = [(cube * h[3:6] @ np.reshape(h[6:], (3, 3)).T + h[:3])[faces] for h in m["hulls"]]
            tri = (np.concatenate(boxes).astype("f") @ M + p).reshape(-1, 3, 3)
            solid.append(tri)
            s_own.append(np.full(len(tri), n, np.int32))

    def cat(parts, shape, kind):
        return np.concatenate(parts) if parts else np.zeros(shape, kind)
    return (cat(drawn, (0, 3, 3), "f"), cat(d_own, (0,), np.int32), cat(solid, (0, 3, 3), "f"),
            cat(s_own, (0,), np.int32), names, cat(panes, (0,), bool), cat(cloth, (0,), bool))


_LOOK: dict = {}


def look_of(place: str, room: str, ops=None):
    """The studio's own reading of the room, read once a run: whoever asks again is given the same one, and changes
    nothing in it. The place's files are read lazily: the run writes none of them."""
    import json

    from tools.places import edits
    from tools.places.look.scene import Scene as Look
    key = (place, room, json.dumps(ops or [], sort_keys=True, default=str))
    if key not in _LOOK:
        _LOOK.clear()
        lazy, edits.PEOPLE_LAZY = edits.PEOPLE_LAZY, True
        try:
            _LOOK[key] = Look(place, ops or None, space=room)
        finally:
            edits.PEOPLE_LAZY = lazy
    return _LOOK[key]


def kit_row(index: dict, room: str) -> dict:
    """The kit's own row of a room of ours: a further room of one building is `Nine.1` to the kit and `Nine_1` to us."""
    return next(r for r in index.values() if r["shell"].replace(".", "_") == room)


def stairs(rec: dict) -> dict:
    """The ways up and down of a kit's room record, by what each kit calls them (`rise0`, `0.0 stair 1`): {name: its points, foot first}."""
    return {k: v for k, v in (rec.get("routes") or {}).items() if v and re.search(r"\b(rise|stair)", k)}


COVER = 0.15      # metres: a room whose solid floor lies this far over its drawn one, by the middle of its area, has a coarse cover on rough ground


def less_cover(drawn: np.ndarray, solid: np.ndarray) -> np.ndarray:
    """The solid faces a thing is set down by. Over a cave's rough floor the solid is a coarse cover some way above the rock that is seen
    (Highwater's lake bed: 0.31 m), and what is set down on it hangs in the air: there the faces drawn are the floor, and the cover's are left out."""
    from .geom import Rays
    if not len(solid) or not len(drawn):
        return solid
    t = np.asarray(solid, float)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    size = np.linalg.norm(n, axis=1)
    up = np.flatnonzero(n[:, 2] > 0.6 * np.maximum(size, 1e-12))
    if not len(up):
        return solid
    gap = Rays(np.asarray(drawn)).cast(t[up].mean(1) + [0, 0, 0.02], np.array([0.0, 0.0, -1.0]), 1.0)[0] - 0.02
    order = np.argsort(np.where(np.isfinite(gap), gap, 0.0))
    area = np.cumsum(size[up][order])
    middle = np.where(np.isfinite(gap), gap, 0.0)[order][np.searchsorted(area, area[-1] / 2)]
    if middle < COVER:
        return solid
    return np.delete(solid, up[np.isfinite(gap) & (gap > 0.02)], axis=0)


def as_furnished(rec: dict) -> dict:
    """The record of a room its builder furnished: the stairs' ways and the reserves stand; the spots, ways and objects the shell
    was first drawn with (a desk to copy at, the way to it) give way to his things, whose own users the walk goes to."""
    return {**{k: v for k, v in rec.items() if k not in ("objects", "reserve")}, "checks": {},
            "routes": stairs(rec)}


def gather(place: str, room: str, ops=None, without=(), his: bool = False) -> Scene:
    """A room of a place of ours, as it stands (with the look session's strokes where `ops` gives them), less the
    pieces named in `without` (a layout's own earlier pieces, and what it replaces). `his`: its builder furnished it."""
    from tools.places import interiors, kit_intake, layout
    from tools.places.look import outline
    rd = kit_intake.room_dir(place, room)
    here = Path.cwd()
    sc = look_of(place, room, ops)
    refs = sc.refs if isinstance(sc.refs, dict) else {r["id"]: r for r in sc.refs}
    gone = set(without)
    pieces, unread, said = [], [], []
    for p in sc.pieces:
        if p["id"] in gone or p["id"].split(".")[-1] in gone or not p.get("model") or interiors.soft(p) \
                or str(p.get("edid") or "").lower().startswith("fx"):     # a flame or a smoke is no body
            continue
        ref = refs.get(p["id"]) or {}
        if rd is not None and (p.get("kit") or ref.get("kit")):   # the kit's own: read from its bake below
            continue
        t = outline.model_tris(p["model"])
        if t is None or not len(t):
            unread.append(f"{p['id']} ({p['model']})")
            continue
        M = np.asarray(p["m"], float).copy()
        tri = ((np.asarray(t, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / UNITS).reshape(-1, 3, 3).astype("f")
        M[:3, :] /= UNITS
        pieces.append(Piece(p["id"], str(p.get("edid") or p.get("base") or p["id"]), p.get("base"), p["model"], M, tri,
                            layout=ref.get("layout")))
    arrivals = [[float(v) / UNITS for v in pos[:3]] for pos, _ in interiors._arrivals(sc)]
    live = [p for p in sc.pieces if p["id"] not in gone and p["id"].split(".")[-1] not in gone]
    ways = [(lb, [float(v) / UNITS for v in a], [float(v) / UNITS for v in b], float(z) / UNITS)
            for lb, a, b, z in interiors.ways(live, interiors._arrivals(sc), interiors._hearths(sc), walked=rd is not None)]
    doors = []
    for p in live:
        if p.get("kind") != "door" or p.get("m") is None:
            continue
        M = np.asarray(p["m"], float)
        step = next((a for lb, a, _b, _z in ways if lb == f"the doorway of door {p['id']}"), None)
        t = outline.model_tris(p["model"]) if p.get("model") else None
        wide = float(np.ptp(np.asarray(t, float).reshape(-1, 3)[:, 0])) * float(np.linalg.norm(M[:3, 0])) / UNITS \
            if t is not None and len(t) else 1.0
        if step is not None:
            doors.append(dict(id=p["id"], at=[*(float(v) / UNITS for v in interiors.door_mid(p)), float(M[2, 3]) / UNITS], step=step, width=wide))
    if rd is not None:
        work = rd.parents[2]
        C, nav = kit(work)
        os.chdir(here)
        root = work / "atlas" / "rooms"
        rec = kit_row(nav.read(root / "index.json"), room)
        rec = as_furnished(rec) if his else rec
        atlas = root / room / "atlas"
        city = nav.read(atlas / "city.json")
        drawn, d_own, solid, _s_own, names, panes, cloth = kit_fabric(nav, atlas, city)
        solid = less_cover(drawn, solid)
        marks, lines = nav.programme(rec, city)
        marks = {k: [float(x) for x in v[:3]] for k, v in marks.items()}
        return Scene(place, room, drawn, solid if len(solid) else None, d_own, names, pieces, marks,
                     {k: [[float(x) for x in q[:3]] for q in v] for k, v in lines.items()}, rec, city, work,
                     unread=unread, said=said, ways=ways, doors=doors, look=live, panes=panes, cloth=cloth)
    built = [layout.architecture({"kind": p_.get("kind"), "edid": p_.get("edid")}, pc.render)
             for pc in pieces for p_ in [next(q for q in sc.pieces if q["id"] == pc.id)]]
    if not any(built):
        said.append("no piece of this room is known as its architecture: every piece standing in it is read as "
                    "its fabric, so a face may be a cupboard's side and no standing piece can be placed by")
        built = [True] * len(pieces)
    fab = [pc for pc, b in zip(pieces, built) if b]
    fabric = np.concatenate([pc.render for pc in fab]) if fab else np.zeros((0, 3, 3), "f")
    owner = np.concatenate([np.full(len(pc.render), n, np.int32) for n, pc in enumerate(fab)]) if fab \
        else np.zeros(0, np.int32)
    marks = {("arrival" if n == 0 else f"arrival {n + 1}"): a for n, a in enumerate(arrivals)}
    return Scene(place, room, fabric, None, owner, [pc.id for pc in fab], [pc for pc, b in zip(pieces, built) if not b],
                 marks, unread=unread, said=said, ways=ways, doors=doors, look=live)
