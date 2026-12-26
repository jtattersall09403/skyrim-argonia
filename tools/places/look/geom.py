"""The look tool's pure parts: pieces as oriented boxes, camera framing and projection, the section line, picking,
and probe's rules (floating, unsupported ends, a door with no ground before it). No files, no browser.

Coordinates are the game's: units (70 to the metre), X east, Y north, Z up. A piece is a dict
{id, base, kind, cluster, edid, model, resolved, m (4x4 row-major model->world), lo, hi (model-space bounds)}.
"""
from __future__ import annotations

import functools
import math
import re

import numpy as np

UNITS_PER_M = 70.0
EYE = 112.0                 # a person's eye over the ground (1.6 m)
PERSON = 126.0              # a person's height (1.8 m)
FLOAT_TOL = 24.0            # a piece's lowest point this far over the ground under it, with nothing under it: floats
END_TOL = 48.0              # a bridge or walkway end this far over the ground with nothing under it: unsupported
DOOR_TOL = 64.0             # the ground before a door within this of the door's sill: walkable
SIDES = {"n": 90.0, "ne": 45.0, "e": 0.0, "se": -45.0, "s": -90.0, "sw": -135.0, "w": 180.0, "nw": 135.0}
ELEV = {"eye": None, "oblique": 32.0, "high": 60.0, "top": 89.0}
TOUCH = 8.0                 # a wall-fixed thing's box this close to a solid's box touches it
DRAUGHT = 160.0            # a boat's hull may dip this far under the water surface and still float
FLOOR_COVER = re.compile(r"pelt|rug|carpet|fur(?!n)|bedroll|\bmat\d|hay|straw")
BURIED = 64.0              # a piece whose top is this far under the ground is lost in it
SUNK_SHARE = 0.6           # a plant is buried when more than this share of its height is under even the lowest ground under it
PART_SHARE = 0.5           # a door, window or floor is buried when more than this share of it is
from tools.places.classify import (HANG_WORDS, HULL_WORDS, PART_WORDS, WALL_WORDS,  # noqa: E402  the one classifier's lists
                                   WALKED_SPAN_WORDS as SPAN_WORDS, PLANT_KINDS as PLANTS,
                                   STRUCTURAL_KINDS as STRUCTURAL, NO_SOLID_KINDS as NO_SOLID)  # noqa: F401  STRUCTURAL: scene.py
from tools.places import shape  # noqa: E402  every geometric number comes from the piece's mesh
from tools.places.classify import effect as _effect, hanging as _hanging, kind_of as _kind_of  # noqa: E402
from tools.game_units import say
GAME_MASTERS = ("skyrim.esm:", "update.esm:", "dawnguard.esm:", "hearthfires.esm:", "dragonborn.esm:")
REACH = 160.0               # a supporter's top may rise this far past what rests on it (a post through a deck)


# ---------- pieces ----------
def corners(p: dict) -> np.ndarray:
    """The 8 world corners of a piece's box."""
    lo, hi, m = p["lo"], p["hi"], np.asarray(p["m"], float)
    pts = np.array([[x, y, z, 1.0] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    return (m @ pts.T).T[:, :3]


def aabb(p: dict) -> tuple[np.ndarray, np.ndarray]:
    c = corners(p)
    return c.min(0), c.max(0)


def bottom_points(p: dict, n: int = 3) -> np.ndarray:
    """n x n points over the bottom face of a piece's box, in the world: its feet as the box knows them."""
    lo, hi, m = p["lo"], p["hi"], np.asarray(p["m"], float)
    pts = [[lo[0] + (hi[0] - lo[0]) * i / (n - 1), lo[1] + (hi[1] - lo[1]) * j / (n - 1), lo[2], 1.0]
           for i in range(n) for j in range(n)]
    return (m @ np.array(pts).T).T[:, :3]


def end_points(p: dict) -> np.ndarray:
    """A span's two end lines' middles, from its mesh (shape.ends), at the underside there: what stands on the
    ground. Foot first. `end_lines` gives the whole end (walked height, width, outward axis)."""
    e = end_lines(p)
    return np.array([[a["at"][0], a["at"][1], a["under"] if a["under"] is not None else a["at"][2]] for a in e],
                    float).reshape(-1, 3)


def end_lines(p: dict) -> list[dict]:
    return shape.posed(p).ends() or []


def is_span(p: dict) -> bool:
    if p.get("kind") == "door":          # a plank door is hung in its frame, not laid across a gap
        return False
    words = f"{p.get('edid') or ''} {p.get('model') or ''}".lower()
    hit = [w for w in SPAN_WORDS if w in words]
    if hit == ["pier"] and p.get("lo") and p.get("hi"):   # a gate's or a wall's pier is a post: taller than it is long
        lo, hi = p["lo"], p["hi"]
        return hi[2] - lo[2] <= max(hi[0] - lo[0], hi[1] - lo[1])
    return bool(hit)


def effect(p: dict) -> bool:
    """A game effect (mist, fire, a waterfall's spray): the studio draws none and nothing need hold it up."""
    return _effect(p)


KIT_PART = re.compile(r"ArgoniaKit(?!Townware)")   # a piece of a kit's own building
FIRE_HOLDS_NOT = re.compile(r"fire|brazier|flame|embers|burning", re.I)
FIRE_CONTACT = 2.0     # a thing on a fire's logs touches them within this: anything higher hangs over the flames


def _words(p: dict) -> str:
    return f"{p.get('edid') or ''} {p.get('model') or ''}"


def wall_fixed(p: dict) -> bool:
    return _hanging(p, WALL_WORDS)


def hangs(p: dict) -> bool:
    return _hanging(p, HANG_WORDS)


def vessel(p: dict) -> bool:
    words = f"{p.get('edid') or ''} {p.get('model') or ''}".lower()
    return p.get("kind") in ("building", "static") and any(w in words for w in HULL_WORDS)


def world_rows(refs: list[dict], bases: dict) -> list[dict]:
    """The world's own solid things about a place (its trees, rocks) from the ground bundle's rows: what holds up a
    place's pieces beside its own. Probe and `draft check` both judge with these."""
    return [r for r in refs if r.get("layer") != "place"
            and (r.get("kind") or (bases.get(r["base"]) or {}).get("kind")) not in NO_SOLID]


_EDITOR_ONLY: dict[str, bool] = {}


def editor_only(model: str) -> bool:
    """A model whose every shape is an editor marker (a furniture marker such as HammerTableMarker, where a worker
    stands to hammer at a hull): the game draws nothing of it, so it can neither float nor be buried."""
    m = model.lower()
    if m not in _EDITOR_ONLY:
        try:
            from tools.places import assets
            mats = assets.mesh_info(m).get("materials") or []
        except Exception:
            mats = []
        _EDITOR_ONLY[m] = bool(mats) and all(str(x.get("shape") or "").lower().startswith("editormarker") for x in mats)
    return _EDITOR_ONLY[m]


def stage_made(p: dict) -> bool:
    """A piece the build makes whether or not the studio carries its base: a base of a master the game always loads
    (the jail's chest and mat), or a row a draft stage mints on its own (a Hist's sap pool, `<place>.sap.<tree>`)."""
    return str(p.get("base") or "").lower().startswith(GAME_MASTERS) or ".sap." in str(p.get("id"))


def is_buried(low: float, top: float, gmin: float, plant: bool = False, part: bool = False) -> bool:
    """The one buried rule, physical, shared by `look probe` and `draft check`: a plant is buried when most of it is
    under the lowest ground under it; a door, window or floor (`part`) when half of it is; any other piece when its
    top is BURIED under that ground (nothing of it shows). Stilt posts and rock feet in the ground are fine."""
    if plant or part:
        return gmin - low > (SUNK_SHARE if plant else PART_SHARE) * (top - low)
    return top - gmin < -BURIED


def is_part(p: dict) -> bool:
    """A door, window or floor of a building, by its kind, edid or model; never a soft floor cover (a pelt, a rug or a
    mat laid on the floor, `PeltFloor02`), which lies on a floor and may sink into it a little."""
    name = f"{p.get('edid') or ''} {p.get('model') or ''}".lower()
    if FLOOR_COVER.search(name):
        return False
    return p.get("kind") == "door" or any(w in name for w in PART_WORDS)


def out_of_reach(p: dict) -> bool:
    """Skyrim's stolen-goods chest: placed under the ground by design, where no one reaches it."""
    return str(p.get("edid") or "").lower().startswith("evidencechest")


def solid(p: dict) -> bool:
    return bool(p.get("resolved")) and p.get("kind") not in NO_SOLID and _kind_of(p) not in ("effect", "marker", "light")   # smoke, a critter spawn or a cloud holds nothing up


def support_under(pieces: list[dict], x: float, y: float, z: float, tol: float, skip: str | None = None,
                  boxes: dict | None = None) -> str | None:
    """A solid piece whose box holds (x, y) and reaches up to within tol of z from below: what holds z up."""
    for q in pieces:
        if q["id"] == skip:
            continue
        lo, hi = boxes[q["id"]] if boxes else aabb(q)
        if lo[0] - 1 <= x <= hi[0] + 1 and lo[1] - 1 <= y <= hi[1] + 1 and hi[2] >= z - tol and lo[2] < z - 1 \
                and solid(q):
            S = shape.posed(q)                       # the box was the first reject; the mesh's own top decides
            t = _near_top(S, x, y)
            if t is not None and t >= z - tol and S.low() < z - 1:
                return q["id"]
    return None


def _near_top(S, x: float, y: float) -> float | None:
    """The mesh's highest surface at (x, y) or in the cells next to it (an end line on a cell's edge)."""
    best = None
    for dx in (-shape.CELL, 0.0, shape.CELL):
        for dy in (-shape.CELL, 0.0, shape.CELL):
            t = S.at(x + dx, y + dy, "top")
            if t is not None and (best is None or t > best):
                best = t
    return best


FOOT_BAND = 48.0            # a mesh's feet within this of its lowest point are the feet it stands on (units.py)
SINK_LIMIT = 200.0          # `sink --until-feet-buried` refuses a larger move without --force


def legs(S) -> list[dict]:
    """The feet a mesh stands on: its lowest places (shape.feet) within FOOT_BAND of its lowest point. A deck's flat
    underside is a local low of the mesh too, high over its posts' feet: it is no foot."""
    low = S.low()
    return S.feet(up_to=low + FOOT_BAND) if low is not None else []


def feet_held(S, B: "Boxes", skip: str | None = None) -> set:
    """The pieces this mesh's own feet stand on or are set into (shape.legs_held, one foot at a time): a platform whose
    posts stand on a root mound or in a rock is held by it however far over the mud its lowest point is and however
    high the mound's box rises past the posts' feet (Boxes.under_box rejects a supporter whose box top passes REACH)."""
    out = set()
    U = S.under[~np.isnan(S.under)]
    body = float(np.median(U)) if U.size else None
    for f in legs(S):
        if body is None or f["z"] > body - shape.STEP:
            continue                 # no leg: the underside itself (a slab, a plank) stands on what is under it or not
        (x, y), z = f["at"], f["z"]
        near = np.nonzero(B._over(x, y) & (B.hi[:, 2] >= z - shape.STEP) & (B.lo[:, 2] <= z + shape.STEP) & ~B.tree)[0]
        for k in near:
            i = B.ids[k]
            if i != skip and i not in out and \
                    shape.legs_held({"reach": z, "reach_at": [x, y], "at": [x, y, z]}, [(i, shape.posed(B.by[i]))], None):
                out.add(i)
    return out


def bury_dz(pieces: list[dict], ground, depth: float = 8.0) -> float | None:
    """How far down a structure sinks until every foot of its solid pieces is `depth` in the ground: the highest
    foot over the ground of the piece standing lowest goes `depth` under. Never up (0.0 when already buried); None
    when no foot stands over known ground."""
    per = []
    held = [p for p in pieces if solid(p)] or [p for p in pieces if p.get("resolved")]   # a plant alone sinks by its own feet
    for p in held:
        over = [f["z"] - g for f in legs(shape.posed(p)) if (g := ground.height(*f["at"])) is not None]
        if over:
            per.append(max(over))
    if not per:
        return None
    return min(-(min(per) + depth), 0.0)


def _surface_at(B: "Boxes", x: float, y: float, z: float, reach: float = 64.0) -> float | None:
    """The highest walked top of another solid piece under (x, y), up to `reach` over z (shape.walk): the surface a
    thing there stands on, which in a room may stand over the floor its source's walkable mesh gives."""
    best = None
    for k in np.nonzero(B._over(x, y) & (B.lo[:, 2] <= z + reach) & ~B.tree)[0]:
        S2 = shape.posed(B.by[B.ids[k]])
        if not S2.walk.size:
            continue
        i, j = int(np.floor(x / shape.CELL)) - S2.i0, int(np.floor(y / shape.CELL)) - S2.j0
        if 0 <= i < S2.walk.shape[0] and 0 <= j < S2.walk.shape[1]:
            h = S2.walk[i, j]
            if np.isfinite(h) and h <= z + reach and (best is None or h > best):
                best = round(float(h), 1)
    return best


# ---------- probe ----------
def probe_piece(p: dict, ground, pieces: list[dict], boxes: dict | None = None) -> dict:
    """One piece's numbers, from its mesh in its pose (shape.py): its box (the mesh's extent), its feet (where the
    mesh comes lowest) each over the ground under it, its lowest point over the ground under its own footprint, what
    its underside actually rests on, a span's two end lines, a door's sill."""
    boxes = boxes or {q["id"]: aabb(q) for q in pieces}
    S = shape.posed(p)
    lo, hi = S.lo, S.hi
    feet = []
    for f in S.feet()[:12]:
        x, y = f["at"]
        g = ground.height(x, y)
        w = ground.water(x, y) if hasattr(ground, "water") else None
        feet.append({"at": [x, y], "z": f["z"], "ground": None if g is None else round(g, 1),
                     "over": None if g is None else round(f["z"] - g, 1), "water": None if w is None else round(w, 1)})
    known = [f["over"] for f in feet if f["over"] is not None]
    cl = S.clearance(ground)
    sup = None
    B = Boxes([q for q in pieces if q["id"] != p["id"]], boxes)
    for f in feet:        # the walked top of the pieces under each foot: a room's floor laid over its navmesh's
        f["surface"] = _surface_at(B, f["at"][0], f["at"][1], f["z"])
        f["over_surface"] = None if f["surface"] is None else round(f["z"] - f["surface"], 1)
    for k in sorted(B.under_box(lo, hi, float(lo[2]), FLOAT_TOL), key=lambda i: (-float(B.hi[i][2]), B.ids[i])):
        if shape.rests_on(S, shape.posed(B.by[B.ids[k]]), FLOAT_TOL, REACH):   # the box first, then the meshes
            sup = B.ids[k]
            break
    if sup is None:
        sup = next(iter(sorted(feet_held(S, B, p["id"]))), None)   # its posts on (or in) a mesh under them
    out = {"id": p["id"], "base": p.get("base"), "edid": p.get("edid"), "kind": p.get("kind"), "cluster": p.get("cluster"),
           "model": p.get("model"), "resolved": bool(p.get("resolved")), "mesh": S.mesh,
           "box": [[round(float(v), 1) for v in lo], [round(float(v), 1) for v in hi]],
           "lowest_over_ground": None if cl is None else cl["over"],
           "feet_over_ground": [min(known), max(known)] if known else None, "feet": feet, "held_by": sup}
    if is_span(p):
        out["ends"] = [end_report(e, ground, pieces, p["id"], boxes) for e in end_lines(p)]
    if p.get("kind") == "door":
        out["door_ground"] = door_report(p, ground, pieces, boxes)
    near = []
    for q in pieces:
        if q["id"] == p["id"] or not solid(q):
            continue
        qlo, qhi = boxes[q["id"]]
        gap = box_gap(lo, hi, qlo, qhi)
        if gap < 400:
            near.append((gap, q["id"]))
    out["neighbours"] = [{"id": i, "gap": round(g, 1)} for g, i in sorted(near)[:4]]
    return out


def box_gap(alo, ahi, blo, bhi) -> float:
    """The distance between two boxes; negative: how deep they overlap (the least of the axes)."""
    d = [max(blo[i] - ahi[i], alo[i] - bhi[i]) for i in range(3)]
    return max(d) if max(d) < 0 else math.sqrt(sum(max(v, 0.0) ** 2 for v in d))


def end_report(e: dict, ground, pieces, skip, boxes) -> dict:
    """A span's end line (shape.ends): its underside over the ground there, and the solid piece whose mesh has a
    surface within END_TOL of its walked height and a cell and a half in plan (a deck's lip, a post's top, a landing)."""
    x, y, z = (float(v) for v in e["at"])
    g = ground.height(x, y)
    held = end_support(pieces, x, y, z, skip, boxes)
    under = float(e["under"]) if e.get("under") is not None else z
    over = None if g is None else round(under - g, 1)
    if over is not None and over > END_TOL and e.get("reach") is not None and e["reach"] - g <= END_TOL:
        over = round(float(e["reach"]) - g, 1)    # the end stands on its own legs (a flight's post under its head)
    if held is None and over is not None and over > END_TOL and e.get("reach") is not None:
        held = legs_support(e, pieces, skip, boxes)   # its own legs on (or in) a mesh: a post on a root mound
    w =ground.water(x, y) if hasattr(ground, "water") else None
    if w is not None and under <= w + END_TOL and g is not None and g < w:
        over = min(over, round(under - w, 1))      # an end at or in the water (a dock's steps down): it meets the water
    return {"at": [round(x, 1), round(y, 1), round(z, 1)], "over_ground": over, "held_by": held,
            "supported": held is not None or (over is not None and over <= END_TOL)}


def legs_support(e: dict, pieces, skip, boxes) -> str | None:
    """The solid piece (no tree) a span end's own legs stand on or are set into (shape.legs_held), else None."""
    x, y = e.get("reach_at") or e["at"][:2]
    r = float(e["reach"])
    for q in pieces:
        if q["id"] == skip or not solid(q) or (q.get("kind") == "tree" and "root" not in str(q.get("edid") or "").lower()):
            continue
        lo, hi = boxes[q["id"]] if boxes else aabb(q)
        if not (lo[0] - shape.CELL <= x <= hi[0] + shape.CELL and lo[1] - shape.CELL <= y <= hi[1] + shape.CELL
                and lo[2] - shape.STEP <= r <= hi[2] + shape.STEP):
            continue
        if shape.legs_held(e, [(q["id"], shape.posed(q))], None):
            return q["id"]
    return None


def end_support(pieces, x: float, y: float, z: float, skip, boxes, r: float = 24.0) -> str | None:
    """The solid piece (no tree) whose mesh meets an end line at (x, y, z): the box first, then its surfaces."""
    best = None
    for q in pieces:
        if q["id"] == skip:
            continue
        lo, hi = boxes[q["id"]] if boxes else aabb(q)
        if not (lo[0] - r <= x <= hi[0] + r and lo[1] - r <= y <= hi[1] + r and lo[2] - END_TOL <= z <= hi[2] + END_TOL):
            continue
        if not solid(q) or (q.get("kind") == "tree" and "root" not in str(q.get("edid") or "").lower()):
            continue
        h = shape.posed(q).surface_near(x, y, z, r, END_TOL)
        if h is not None and (best is None or abs(h - z) < best[0]):
            best = (abs(h - z), q["id"])
    return best[1] if best else None


DOOR_BURIED = 120.0   # the deepest the makers bury a door's foot under the ground it opens onto


def door_report(p, ground, pieces, boxes) -> dict:
    """The ground where one comes out of the door: its arrival point, else 100 units each way along its model y. A door at the
    foot of a stair has its arrival at the stair's head: the floor 100 units out from it on the arrival's side is asked too."""
    sill = shape.posed(p).low()
    arr = (p.get("door") or {}).get("arrival")
    pts = [[float(v) for v in (np.asarray(p["m"], float) @ np.array([0, s, p["lo"][2], 1.0]))[:2]] for s in (-100.0, 100.0)]
    if arr:
        pts = [arr[:2], min(pts, key=lambda q: (q[0] - arr[0]) ** 2 + (q[1] - arr[1]) ** 2)]
    best = None
    for x, y in pts:
        g = ground.height(x, y)
        held = support_under(pieces, x, y, sill + DOOR_TOL, 2 * DOOR_TOL, p["id"], boxes)
        # a leaf set down into its entrance's floor (Black Marsh's dome tower and dwelling entrances bury the house
        # door's foot 50 to 115 under the ground they stand in) opens onto that ground: its sill is under it
        ok = held is not None or (g is not None and (abs(sill - g) <= DOOR_TOL or sill <= g <= sill + DOOR_BURIED))
        r = {"at": [round(x, 1), round(y, 1)], "ground": None if g is None else round(g, 1), "sill": round(sill, 1),
             "held_by": held, "walkable": ok}
        if best is None or ok:
            best = r
        if ok:
            break
    return best


class Boxes:
    """The solid pieces' world boxes as arrays, for asking what stands under a point."""
    def __init__(self, pieces: list[dict], boxes: dict):
        keep = [q for q in pieces if solid(q)]
        self.ids = [q["id"] for q in keep]
        self.by = {q["id"]: q for q in keep}
        self.lo = np.array([boxes[i][0] for i in self.ids]).reshape(-1, 3)
        self.hi = np.array([boxes[i][1] for i in self.ids]).reshape(-1, 3)
        # a tree holds nothing up from below; a Hist's great roots are walked on like ground (furniture stands on them)
        self.tree = np.array([q.get("kind") == "tree" and "root" not in str(q.get("edid") or "").lower() for q in keep], bool)
        self.hull = np.array([vessel(q) for q in keep], bool)
        # a city kit's piece is a whole house or 40 m of a terraced street in one model: what stands on its lower floors
        # is far under its box's top, so the box never rules it out and its mesh decides
        self.whole = self.hull | np.array([str(q.get("edid") or "").startswith("ArgoniaKit") for q in keep], bool)

    def _over(self, x, y):
        lo, hi = self.lo, self.hi
        return (lo[:, 0] - 1 <= x) & (x <= hi[:, 0] + 1) & (lo[:, 1] - 1 <= y) & (y <= hi[:, 1] + 1)

    def under(self, x: float, y: float, z: float, tol: float, reach: float = None) -> np.ndarray:
        """Indexes of the boxes holding (x, y) whose top is within tol under z to `reach` over it (a post or wall
        that rises a little past a deck's underside holds it; a house whose roof is far above does not, but a ship's
        hull holds what stands on its deck however high its rigging); a tree holds nothing up from below."""
        lo, hi = self.lo, self.hi
        reach = REACH if reach is None else reach
        return np.nonzero(self._over(x, y) & (hi[:, 2] >= z - tol) & ((hi[:, 2] <= z + reach) | self.hull)
                          & (lo[:, 2] < z - 1) & ~self.tree)[0]

    def under_box(self, lo, hi, z: float, tol: float, reach: float = None) -> np.ndarray:
        """Indexes of the boxes under any part of the plan box [lo, hi] (not only its sample points) whose top is
        within tol under z to `reach` over it: a post set in from a deck's corners holds the deck."""
        reach = REACH if reach is None else reach
        L, H = self.lo, self.hi
        return np.nonzero((L[:, 0] <= hi[0] - 1) & (lo[0] + 1 <= H[:, 0]) & (L[:, 1] <= hi[1] - 1) & (lo[1] + 1 <= H[:, 1])
                          & (H[:, 2] >= z - tol) & ((H[:, 2] <= z + reach) | self.whole)
                          & ((L[:, 2] < z - 1) | (self.whole & ~self.hull & (L[:, 2] <= z + tol))) & ~self.tree)[0]

    def touching(self, lo, hi, gap: float = TOUCH) -> np.ndarray:
        """Indexes of the boxes (no trees) that touch or enter the box [lo, hi]: the wall or post a thing is fixed to."""
        return np.nonzero((self.lo[:, 0] - gap <= hi[0]) & (lo[0] <= self.hi[:, 0] + gap) & (self.lo[:, 1] - gap <= hi[1])
                          & (lo[1] <= self.hi[:, 1] + gap) & (self.lo[:, 2] - gap <= hi[2]) & (lo[2] <= self.hi[:, 2] + gap)
                          & ~self.tree)[0]

    def near_top(self, x: float, y: float, z: float, reach: float, below: float, above: float) -> np.ndarray:
        """Indexes of the boxes (trees too) that come within `reach` across of (x, y) and between z - below and
        z + above: the candidates a hanging thing's top may hang from (judged on their meshes by hung_from)."""
        lo, hi = self.lo, self.hi
        return np.nonzero((lo[:, 0] - reach <= x) & (x <= hi[:, 0] + reach) & (lo[:, 1] - reach <= y) & (y <= hi[:, 1] + reach)
                          & (lo[:, 2] <= z + above) & (hi[:, 2] >= z - below))[0]


HANG_REACH, HANG_BELOW, HANG_ABOVE = 40.0, 20.0, 60.0
HANG_UNDER_CROWN = 240.0   # a thing hung on a rope from a tree's limb: the limb may be this far over its top


_TREES: dict = {}


def _model_tree(mod):
    """A model's surface points in its own frame as a k-d tree, made once a run per model."""
    k = id(mod)
    if k not in _TREES:
        from scipy.spatial import cKDTree
        _TREES[k] = (mod, cKDTree(np.asarray(mod.P, float)))
    return _TREES[k][1]


def _holds_near(T, x: float, y: float, z0: float, z1: float) -> bool:
    """Whether the posed piece has a surface point within HANG_REACH across of (x, y), between z0 and z1. An upright
    piece (turned about z, scaled evenly: nearly every piece) is asked in its own frame: the point taken into the
    model, its cloud never posed (the same answer; 246 asks on Helstrom posed 38 s of clouds); any other is posed."""
    M, mod = T.M, T._mod
    A2 = M[:2, :2]
    s = float(np.hypot(A2[0, 0], A2[1, 0]))
    upright = not T.tilted and s > 1e-9 and abs(float(np.hypot(A2[0, 1], A2[1, 1])) - s) < 1e-6 * s \
        and abs(float(A2[:, 0] @ A2[:, 1])) < 1e-6 * s * s
    if not upright or not len(mod.cols):
        if not len(mod.cols) or not (np.isfinite(z0) and np.isfinite(z1)):
            P = T.P
            if not len(P):
                return False
            d = np.hypot(P[:, 0] - x, P[:, 1] - y)
            return bool(((d <= HANG_REACH) & (P[:, 2] >= z0) & (P[:, 2] <= z1)).any())
        # a tilted piece: only the model's points inside the ball that holds the asked cylinder are posed (a tree's
        # cloud posed whole for each hanging thing near it was 98 of Helstrom's 165 s of footing)
        A, t = M[:3, :3], M[:3, 3]
        c = np.array([x, y, (z0 + z1) / 2.0])
        R = float(np.hypot(HANG_REACH, (z1 - z0) / 2.0))
        sig = float(np.linalg.svd(A, compute_uv=False).min())
        if sig <= 1e-9:
            P = T.P
            d = np.hypot(P[:, 0] - x, P[:, 1] - y)
            return bool(((d <= HANG_REACH) & (P[:, 2] >= z0) & (P[:, 2] <= z1)).any())
        idx = _model_tree(mod).query_ball_point(np.linalg.solve(A, c - t), R / sig + 1e-6)
        if not idx:
            return False
        P = mod.P[np.asarray(idx)].astype(float) @ A.T + t
        d = np.hypot(P[:, 0] - x, P[:, 1] - y)
        return bool(((d <= HANG_REACH) & (P[:, 2] >= z0) & (P[:, 2] <= z1)).any())
    Pl = mod.P
    q = np.linalg.solve(A2, np.array([x - M[0, 3], y - M[1, 3]]))
    a22, tz = float(M[2, 2]), float(M[2, 3])
    lz0, lz1 = sorted(((z0 - tz) / a22, (z1 - tz) / a22)) if abs(a22) > 1e-12 else (-np.inf, np.inf)
    zs = Pl[:, 2]
    m = (zs >= lz0) & (zs <= lz1)
    if not m.any():
        return False
    sub = Pl[m]
    r = HANG_REACH / s
    return bool(((sub[:, 0] - q[0]) ** 2 + (sub[:, 1] - q[1]) ** 2 <= r * r).any())


def hung_from(S, B: "Boxes") -> list[str]:
    """What a hanging piece's top hangs from, on the meshes: a piece with a surface point within HANG_REACH across of
    its hang point and from HANG_BELOW under to HANG_ABOVE over it (a limb, a beam, an eave, a hook). A roof's box round
    the top holds nothing by itself, nor does a crown whose mesh is read and has no limb there; a tree whose mesh cannot
    be read holds what hangs within its box."""
    x, y, z = S.hang_point()
    out = []
    for i in B.near_top(x, y, z, HANG_REACH, HANG_BELOW, max(HANG_ABOVE, HANG_UNDER_CROWN)):
        T = shape.posed(B.by[B.ids[i]])
        if not T.mesh:   # a tree whose mesh cannot be read (its box stands in): its box round the hang point holds it
            if B.tree[i] and B.lo[i, 0] <= x <= B.hi[i, 0] and B.lo[i, 1] <= y <= B.hi[i, 1] \
                    and B.lo[i, 2] <= z <= B.hi[i, 2]:
                out.append(B.ids[i])
            continue
        top = z + (HANG_UNDER_CROWN if B.tree[i] else HANG_ABOVE)   # under a tree's limbs a rope may be long
        if _holds_near(T, x, y, z - HANG_BELOW, top):
            out.append(B.ids[i])
    return out


def _kept_key(p: dict, B: "Boxes", by_id: dict, near: dict, ground, tol: float) -> str | None:
    """The key of a piece's own grounding (look/piecekeep.py): its pose's box, feet and hang point, and every
    candidate the same box queries as below return for them, each by row and mesh; the ground under it."""
    from tools.places.look import piecekeep
    ps = piecekeep.pose(p)
    if ps is None:
        return None
    lo, hi, low = np.array(ps["lo"]), np.array(ps["hi"]), ps["low"]
    cands = {B.ids[i] for i in B.under_box(lo, hi, low, tol)}
    for f in ps["legs"]:   # as feet_held asks
        if ps["body"] is None or f["z"] > ps["body"] - shape.STEP:
            continue
        (x, y), z = f["at"], f["z"]
        cands |= {B.ids[i] for i in np.nonzero(B._over(x, y) & (B.hi[:, 2] >= z - shape.STEP)
                                                & (B.lo[:, 2] <= z + shape.STEP) & ~B.tree)[0]}
    if hangs(p) and ps["hang"]:   # as hung_from asks
        x, y, z = ps["hang"]
        cands |= {B.ids[i] for i in B.near_top(x, y, z, HANG_REACH, HANG_BELOW, max(HANG_ABOVE, HANG_UNDER_CROWN))}
    if wall_fixed(p) or p.get("kind") == "door":
        cands |= {B.ids[i] for i in B.touching(lo, hi)}
    car = (p.get("seat") or {}).get("carrier")
    if isinstance(car, str) and car in by_id:     # a carrier given as a position (a list) names no piece
        cands.add(car)
    cands.discard(p["id"])
    return piecekeep.key(p, ps, sorted(cands), near, ground,
                         (tol, REACH, FIRE_CONTACT, vessel(p), hangs(p), wall_fixed(p), car, "floors by triangle 2"))


@functools.lru_cache(maxsize=6)
def _in_world(model: str, m: bytes):
    """A piece's own triangles where it stands and each one's reach, axis by axis: a room's shell is one model asked of for
    everything in it, so the last few asked are kept."""
    from tools.places.look.outline import model_tris
    T = model_tris(model)
    if T is None or not len(T):
        return None
    M = np.frombuffer(m).reshape(4, 4)
    T = (np.asarray(T, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]).reshape(-1, 3, 3)
    return T, T.min(1).T.copy(), T.max(1).T.copy()


def floor_under(S, q: dict, tol: float) -> bool:
    """Whether a level surface of the piece q, wherever among its floors, meets the underside of S (tol under its lowest
    point to a step over it): read from q's own triangles, for a paved court is two of them and holds few cloud points."""
    got = _in_world(str(q.get("model")), np.asarray(q["m"], float).tobytes())
    if got is None:
        return False
    T, lo, hi = got
    low = S.low()
    x, y = (S.lo[:2] + S.hi[:2]) / 2
    k = np.flatnonzero((lo[0] <= x) & (hi[0] >= x))
    k = k[(lo[1][k] <= y) & (hi[1][k] >= y) & (lo[2][k] <= low + shape.STEP) & (hi[2][k] >= low - tol)]
    T = T[k].astype(float)
    if not len(T):
        return False
    u, v = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    n = np.cross(u, v)
    k = np.abs(n[:, 2]) > shape.WALK_NZ * np.linalg.norm(n, axis=1)
    T, u, v, n = T[k], u[k], v[k], n[k]
    w = np.array([x, y]) - T[:, 0, :2]
    a = (w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / n[:, 2]
    b = (u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]) / n[:, 2]
    z = T[:, 0, 2] + a * u[:, 2] + b * v[:, 2]
    return bool(((a >= -1e-6) & (b >= -1e-6) & (a + b <= 1 + 1e-6) & (z >= low - tol) & (z <= low + shape.STEP)).any())


def grounding(pieces: list[dict], ground, boxes: dict | None = None, tol: float = FLOAT_TOL, world=()) -> dict:
    """For each drawn piece: its lowest point's height over the ground under it, what it rests on, and whether a
    chain of resting reaches the ground (a deck on posts on the ground is grounded; a deck on a deck in the air is not).
    `world`: the world's own things about the place (its trees, rocks): each holds up what rests on it."""
    boxes = boxes or {q["id"]: aabb(q) for q in pieces}
    for q in world:
        boxes.setdefault(q["id"], aabb(q))
    B = Boxes(list(pieces) + list(world), boxes)
    by_id = {q["id"]: q for q in pieces}
    info = {}
    from tools.places.look import piecekeep
    near = {**B.by, **by_id}
    for p in pieces:
        if not p.get("model") or p.get("missing") or not p.get("resolved") or p.get("kind") in ("light", "marker") or effect(p):
            continue
        k = None
        if piecekeep.ON[0]:   # the draft check: a piece whose every input is unchanged is read back, never posed
            k = _kept_key(p, B, by_id, near, ground, tol)
            got = piecekeep.get(k) if k else None
            if got is not None:
                info[p["id"]] = got
                continue
        S = shape.posed(p)
        lo, hi = S.lo, S.hi
        low = S.low()
        cl = S.clearance(ground)
        over = cl["over"] if cl else None
        on = set()
        if over is not None and over > tol:
            on.update(B.ids[i] for i in B.under_box(lo, hi, low, tol)          # the box first, then the meshes
                      if shape.rests_on(S, shape.posed(B.by[B.ids[i]]), tol, REACH))
            if not on:   # a city's piece with a floor between its lowest and an awning over it: its own surface points
                on.update(B.ids[i] for i in B.under_box(lo, hi, low, tol) if B.whole[i] and not B.hull[i]
                          and B.ids[i] != p["id"] and floor_under(S, B.by[B.ids[i]], tol))
            on.update(feet_held(S, B, p["id"]))   # its own legs on or in a mesh: held by it (grounded if that is)
            if hangs(p):   # a lantern, a sconce, a sign: held by what its top hangs from
                on.update(hung_from(S, B))
            if wall_fixed(p) or p.get("kind") == "door":   # a lantern, sconce, window, sign or door: held by the wall it is set in
                on.update(B.ids[i] for i in B.touching(lo, hi))
            if KIT_PART.match(str(p.get("edid") or "")):   # a kit's cheek or coping: held by the wall its maker let it into
                on.update(B.ids[i] for i in B.touching(lo, hi) if B.ids[i] != p["id"]
                          and KIT_PART.match(str(B.by[B.ids[i]].get("edid") or ""))
                          and shape.overlap(S, shape.posed(B.by[B.ids[i]])))
            car = (p.get("seat") or {}).get("carrier")   # an egg in its nest, a cup on its tray: held by the carrier it
            for car in ([car] if isinstance(car, str) else car or []):   # rests on, whatever its kind (one id or a
                if car in by_id:                         # list of them); a sign's rod or beam: by the wall or post
                    C = shape.posed(by_id[car])          # its mesh is let into
                    if shape.rests_on(S, C, tol, REACH) or shape.overlap(S, C):
                        on.add(car)
            # a plant, a clutter piece or a rock is held only by a surface under its own foot (the rests_on test
            # above) or, hanging, by what its top hangs from: never by a box it merely sits inside (a Hist's, a hut's)
            on.discard(p["id"])
            # a fire's logs and flames hold nothing up across a gap: a pot over a fire hangs from its own stand,
            # a tripod or a spit, so a pot whose own geometry stands clear of the flames is held by none of them
            held = lambda i: B.by.get(i) or by_id[i]   # a carrier is not in the near index when it is no building
            on = {i for i in on if not (FIRE_HOLDS_NOT.search(_words(held(i))) and
                                        low - float(shape.posed(held(i)).hi[2]) > FIRE_CONTACT)}
        afloat = False
        if vessel(p) and hasattr(ground, "water"):   # a boat floats on the water: held when its hull dips into it
            cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
            w = ground.water(cx, cy)
            afloat = w is not None and w - DRAUGHT <= low <= w + 8.0
        info[p["id"]] = {"over": over, "low": round(low, 1), "on": sorted(on),
                         "grounded": over is None or over <= tol or afloat,
                         "gmin": cl["gmin"] if cl else None, "top": round(float(hi[2]), 1)}
        if k:
            piecekeep.put(k, dict(info[p["id"]]))   # before the chain below: kept is the piece's own part
    changed = True
    while changed:
        changed = False
        for i, r in info.items():
            if not r["grounded"] and any(info.get(j, {"grounded": True})["grounded"] for j in r["on"]):
                r["grounded"] = changed = True
    return info


def faults(pieces: list[dict], ground, world=()) -> list[dict]:
    """Every piece that floats (no chain of resting reaches the ground), every missing base and unresolved model,
    every span end with nothing under it, every door with no ground before it."""
    boxes = {q["id"]: aabb(q) for q in list(pieces) + list(world)}
    gr = grounding(pieces, ground, boxes, world=world)
    allp = list(pieces) + list(world)
    out = []
    for p in pieces:
        if p.get("kind") in ("marker", "light", "sound", "actor") and not p.get("model"):
            continue
        if p.get("missing") and not stage_made(p):
            out.append({"id": p["id"], "fault": "missing base", "base": p.get("base"), "cluster": p.get("cluster"),
                        "why": "its base is in no bundle: the studio draws nothing there and the build cannot place it"})
            continue
        if p.get("model") and not p.get("resolved"):
            out.append({"id": p["id"], "fault": "unresolved", "edid": p.get("edid"), "model": p.get("model"),
                        "cluster": p.get("cluster"), "why": "its model did not load: the studio shows a stand-in box"})
            continue
        if not p.get("model") or p.get("kind") in ("light", "marker") or editor_only(str(p["model"])):
            continue
        g = gr.get(p["id"])
        top = g["top"] if g else float(boxes[p["id"]][1][2])
        # buried: its top under the ground even where the ground under it is lowest (a rock half in a bank shows)
        if p.get("kind") in PLANTS:   # a plant: most of it under the ground by height AND cell by cell over its plan
            sunk = g and g["gmin"] is not None and not out_of_reach(p) and is_buried(g["low"], top, g["gmin"], True) \
                and shape.posed(p).sunk_share(ground) > 0.5
        else:
            sunk = g and g["gmin"] is not None and not out_of_reach(p) and \
                is_buried(g["low"], top, g["gmin"], False, is_part(p))
        if sunk:
            out.append({"id": p["id"], "fault": "buried", "edid": p.get("edid"), "cluster": p.get("cluster"),
                        "over": g["over"], "z": g["low"],
                        "why": f"its top is {say(g['gmin'] - top)} under the lowest ground under it: nobody can see it"})
            continue
        def end_held(e):
            r = end_report(e, ground, allp, p["id"], boxes)
            return (r["held_by"] and gr.get(r["held_by"], {"grounded": True})["grounded"]) or \
                (r["over_ground"] is not None and r["over_ground"] <= END_TOL)
        # a bridge hung between two held ends (a rope bridge sagging between decks) floats over nothing in between
        slung = "bridge" in str(p.get("edid") or "").lower() and all(end_held(e) for e in end_lines(p))
        if g and not g["grounded"] and not slung:
            sup = [i for i in g["on"]]
            out.append({"id": p["id"], "fault": "floats", "edid": p.get("edid"), "cluster": p.get("cluster"),
                        "over": g["over"], "z": g["low"], "on": sup[:4],
                        "why": f"its lowest point is {say(g['over'])} over the ground"
                        + (f", resting only on {len(sup)} piece(s) that do not reach the ground themselves" if sup else " with nothing under it")})
        if is_span(p):
            for e in end_lines(p):
                r = end_report(e, ground, allp, p["id"], boxes)
                held = r["held_by"] and gr.get(r["held_by"], {"grounded": True})["grounded"]
                if not (held or (r["over_ground"] is not None and r["over_ground"] <= END_TOL)):
                    out.append({"id": p["id"], "fault": "unsupported end", "edid": p.get("edid"), "cluster": p.get("cluster"),
                                "at": r["at"], "over": r["over_ground"],
                                "why": f"an end at {r['at'][:2]} is {r['over_ground']} units over the ground with nothing under it"})
        if p.get("kind") == "door" and p.get("door"):
            r = door_report(p, ground, allp, boxes)
            if r and not r["walkable"]:
                out.append({"id": p["id"], "fault": "no ground at door", "edid": p.get("edid"), "cluster": p.get("cluster"),
                            "at": r["at"], "why": f"the ground before it is at {r['ground']}, its sill at {r['sill']}, nothing to stand on"})
    return out


# ---------- camera ----------
def nice(v: float, steps=(1, 2, 5)) -> float:
    """The round number at or under v (1, 2, 5 x 10^k)."""
    if v <= 0:
        return 1.0
    e = 10 ** math.floor(math.log10(v))
    return max(s * e for s in steps if s * e <= v) if any(s * e <= v for s in steps) else e


def frame(lo, hi, side: str = "se", height: str = "oblique", w: int = 768, h: int = 576, fov: float = 50.0,
          ground_z: float | None = None, fill: float = 0.85) -> dict:
    """A perspective camera that fills the frame with the box [lo, hi] seen from a compass side. Returns
    {pos, target, up, fov, w, h}. `eye`: from a person's eye over the ground, looking at the box's middle."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    c = (lo + hi) / 2
    r = max(float(np.linalg.norm(hi - lo)) / 2, 60.0)
    vf = math.radians(fov) / 2
    hf = math.atan(math.tan(vf) * w / h)
    d = r / math.sin(min(vf, hf)) / fill
    az = math.radians(SIDES[side])
    gz = float(lo[2]) if ground_z is None else ground_z
    if height == "eye":
        horiz = max(d, r * 1.2)
        pos = np.array([c[0] + horiz * math.cos(az), c[1] + horiz * math.sin(az), gz + EYE])
        tgt = np.array([c[0], c[1], max(gz + EYE * 0.6, min(c[2], gz + EYE + horiz * 0.25))])
    else:
        el = math.radians(ELEV[height])
        pos = c + d * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
        tgt = c
    up = [0.0, 1.0, 0.0] if height == "top" else [0.0, 0.0, 1.0]
    if height == "top":
        pos = np.array([c[0], c[1], c[2] + d])
    return {"pos": [round(float(v), 2) for v in pos], "target": [round(float(v), 2) for v in tgt], "up": up,
            "fov": fov, "w": w, "h": h,
            # nothing past a few subject widths behind it is drawn: the software rasteriser pays per triangle
            "far": round(d + 3 * r + 2000)}


def axes(cam: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The camera's right, up and back (three.js lookAt: back = pos - target)."""
    pos, tgt = np.asarray(cam["pos"], float), np.asarray(cam["target"], float)
    z = pos - tgt
    z /= np.linalg.norm(z)
    up = np.asarray(cam.get("up") or [0, 0, 1], float)
    x = np.cross(up, z)
    if np.linalg.norm(x) < 1e-6:
        x = np.cross([0.0, 1.0, 0.0], z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return x, y, z


def project(cam: dict, pts) -> np.ndarray:
    """World points to pixels [px, py, depth] (depth > 0 in front of the camera)."""
    P = np.atleast_2d(np.asarray(pts, float)) - np.asarray(cam["pos"], float)
    x, y, z = axes(cam)
    cx, cy, cz = P @ x, P @ y, P @ z
    w, h = cam["w"], cam["h"]
    if cam.get("ortho"):
        nx, ny, depth = cx / cam["ortho"]["halfW"], cy / cam["ortho"]["halfH"], -cz
    else:
        t = math.tan(math.radians(cam.get("fov", 50.0)) / 2)
        depth = -cz
        with np.errstate(divide="ignore", invalid="ignore"):
            nx = cx / (np.where(depth == 0, 1e-9, depth) * t * w / h)
            ny = cy / (np.where(depth == 0, 1e-9, depth) * t)
    return np.stack([(nx + 1) / 2 * w, (1 - ny) / 2 * h, depth], axis=1)


def ray(cam: dict, px: float, py: float) -> tuple[np.ndarray, np.ndarray]:
    """The ray through a pixel: origin and unit direction."""
    x, y, z = axes(cam)
    w, h = cam["w"], cam["h"]
    nx, ny = px / w * 2 - 1, 1 - py / h * 2
    if cam.get("ortho"):
        o = np.asarray(cam["pos"], float) + x * nx * cam["ortho"]["halfW"] + y * ny * cam["ortho"]["halfH"]
        return o, -z
    t = math.tan(math.radians(cam.get("fov", 50.0)) / 2)
    d = -z + x * nx * t * w / h + y * ny * t
    return np.asarray(cam["pos"], float), d / np.linalg.norm(d)


def ray_box(o, d, p: dict) -> float | None:
    """Distance along the ray to a piece's box (in its own frame), or None."""
    m = np.asarray(p["m"], float)
    inv = np.linalg.inv(m)
    lo_ = inv @ np.append(o, 1.0)
    ld = inv[:3, :3] @ d
    t0, t1 = -math.inf, math.inf
    for i in range(3):
        if abs(ld[i]) < 1e-12:
            if not (p["lo"][i] <= lo_[i] <= p["hi"][i]):
                return None
            continue
        a, b = (p["lo"][i] - lo_[i]) / ld[i], (p["hi"][i] - lo_[i]) / ld[i]
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
    if t1 < max(t0, 0):
        return None
    s = max(t0, 0)
    return float(s * np.linalg.norm(m[:3, :3] @ ld) / max(np.linalg.norm(d), 1e-12))


def pick(cam: dict, px: float, py: float, pieces: list[dict], clip=None) -> list[tuple[float, dict]]:
    """Pieces under a pixel, nearest first (their boxes; the smallest box wins a near tie: the thing, not the
    building around it). clip: planes [nx, ny, nz, d] a hit point must keep (n.p + d >= 0)."""
    o, d = ray(cam, px, py)
    hits = []
    for p in pieces:
        if not p.get("model"):
            continue
        t = ray_box(o, d, p)
        if t is None or t <= 0:   # no hit, or the eye is inside the box (a tree's crown about the camera): not what is seen
            continue
        if clip:
            # a section's slab: the hit must lie within it; walk the box until it does
            lo, hi = aabb(p)
            if not any(all(np.dot(pl[:3], q) + pl[3] >= -1 for pl in clip) for q in _along(o, d, t, float(np.linalg.norm(hi - lo)))):
                continue
        vol = float(np.prod(np.subtract(p["hi"], p["lo"])))
        hits.append((t, vol, p))
    hits.sort(key=lambda h: (round(h[0] / 64), h[1]))
    return [(t, p) for t, _, p in hits]


def _along(o, d, t, span):
    return [o + d * (t + span * k / 8) for k in range(9)]


# ---------- section ----------
def section_camera(a, b, zlo: float, zhi: float, w: int = 768, h: int = 576, slab: float = 96.0, margin: float = 0.08) -> dict:
    """An orthographic camera looking square at the vertical plane through a-b (from its left side, so a is on the
    left), at one scale both ways, with the slab of the world within `slab` units of the plane kept."""
    a, b = np.asarray(a[:2], float), np.asarray(b[:2], float)
    t = b - a
    L = float(np.linalg.norm(t))
    t /= L
    n = np.array([t[1], -t[0]])            # the right of the line: the camera stands there and looks left
    mid = (a + b) / 2
    zc = (zlo + zhi) / 2
    upp = max(L * (1 + 2 * margin) / w, (zhi - zlo) * (1 + 2 * margin) / h)   # units per pixel
    pos = [mid[0] - n[0] * 50000, mid[1] - n[1] * 50000, zc]
    cam = {"pos": [float(v) for v in pos], "target": [float(mid[0]), float(mid[1]), float(zc)], "up": [0, 0, 1],
           "w": w, "h": h, "ortho": {"halfW": upp * w / 2, "halfH": upp * h / 2}, "near": 50000 - slab - 64, "far": 50000 + slab + 64,   # only the slab is drawn
           "clip": [[float(n[0]), float(n[1]), 0.0, float(-(n @ mid) + slab)],
                    [float(-n[0]), float(-n[1]), 0.0, float((n @ mid) + slab)]],
           "line": [a.tolist(), b.tolist()], "upp": upp, "slab": slab}
    # project() looks along -back: make sure a lands left of b
    pa, pb = project(cam, [[*a, zc], [*b, zc]])
    if pa[0] > pb[0]:
        cam["pos"] = [mid[0] + n[0] * 50000, mid[1] + n[1] * 50000, zc]
    return cam


def crosses(p: dict, a, b, slab: float, box=None) -> bool:
    """Whether a piece's footprint comes within slab of the segment a-b (its box corners, in plan)."""
    lo, hi = box if box is not None else aabb(p)
    a, b = np.asarray(a[:2], float), np.asarray(b[:2], float)
    t = b - a
    L = float(np.linalg.norm(t))
    t /= L
    n = np.array([-t[1], t[0]])
    c = corners(p)[:, :2] - a
    along, off = c @ t, c @ n
    return along.max() >= 0 and along.min() <= L and off.max() >= -slab and off.min() <= slab


def profile(ground, a, b, step: float = 32.0) -> list[tuple[float, float | None, float | None]]:
    """(distance along, ground height, water height) every step along a-b."""
    a, b = np.asarray(a[:2], float), np.asarray(b[:2], float)
    L = float(np.linalg.norm(b - a))
    n = max(2, int(L / step) + 1)
    out = []
    for i in range(n):
        s = L * i / (n - 1)
        x, y = a + (b - a) * (s / L)
        out.append((s, ground.height(x, y), ground.water(x, y) if hasattr(ground, "water") else None))
    return out


def long_axis(p: dict, extra: float = 300.0):
    """A line through a piece's (or box's) middle along its longer plan axis, past both ends."""
    lo, hi, m = p["lo"], p["hi"], np.asarray(p["m"], float)
    c = m @ np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2], 1.0])
    ax = np.array([1.0, 0, 0]) if hi[0] - lo[0] >= hi[1] - lo[1] else np.array([0, 1.0, 0])
    L = max(hi[0] - lo[0], hi[1] - lo[1]) / 2 + extra
    d = m[:3, :3] @ ax
    d = d[:2] / max(np.linalg.norm(d[:2]), 1e-9)
    return (c[:2] - d * L).tolist(), (c[:2] + d * L).tolist()


# ---------- walking ----------
def route(paths: list[list], a, b, join: float = 160.0) -> list[list[float]]:
    """The shortest way along the paths' polylines from the point nearest a to the point nearest b; points of
    different paths within `join` of each other are joined. [a, b] when there are no paths."""
    import heapq
    pts, edges = [], {}
    for line in paths:
        base = len(pts)
        pts += [list(map(float, q[:2])) for q in line]
        for i in range(len(line) - 1):
            edges.setdefault(base + i, []).append(base + i + 1)
            edges.setdefault(base + i + 1, []).append(base + i)
    if not pts:
        return [list(a[:2]), list(b[:2])]
    P = np.array(pts)
    for i in range(len(P)):
        d = np.linalg.norm(P - P[i], axis=1)
        for j in np.nonzero(d < join)[0]:
            if j != i:
                edges.setdefault(i, []).append(int(j))
    s = int(np.argmin(np.linalg.norm(P - np.asarray(a[:2]), axis=1)))
    t = int(np.argmin(np.linalg.norm(P - np.asarray(b[:2]), axis=1)))
    dist, prev, q = {s: 0.0}, {}, [(0.0, s)]
    while q:
        d0, u = heapq.heappop(q)
        if u == t:
            break
        if d0 > dist.get(u, math.inf):
            continue
        for v in edges.get(u, []):
            nd = d0 + float(np.linalg.norm(P[u] - P[v]))
            if nd < dist.get(v, math.inf):
                dist[v], prev[v] = nd, u
                heapq.heappush(q, (nd, v))
    if t not in dist:
        return [list(a[:2]), list(b[:2])]
    way = [t]
    while way[-1] != s:
        way.append(prev[way[-1]])
    return [list(a[:2])] + [pts[i] for i in reversed(way)] + [list(b[:2])]


def stations(way: list[list[float]], n: int = 6) -> list[tuple[list[float], list[float]]]:
    """n evenly spaced points along a polyline, each with the unit direction of travel there."""
    P = np.asarray(way, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    L = float(seg.sum())
    if L == 0:
        return [(P[0].tolist(), [0.0, 1.0])] * n
    out = []
    cum = np.concatenate([[0], np.cumsum(seg)])
    for k in range(n):
        s = L * k / max(n - 1, 1) * 0.999
        i = int(np.searchsorted(cum, s, side="right") - 1)
        i = min(max(i, 0), len(seg) - 1)
        while seg[i] == 0 and i < len(seg) - 1:
            i += 1
        f = (s - cum[i]) / seg[i] if seg[i] else 0.0
        p = P[i] + (P[i + 1] - P[i]) * f
        d = (P[i + 1] - P[i]) / (seg[i] or 1.0)
        out.append((p.tolist(), d.tolist()))
    return out


def hull(points) -> list[tuple[float, float]]:
    """The convex hull of plan points (monotone chain), counter-clockwise."""
    pts = sorted(set((float(x), float(y)) for x, y in points))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]
