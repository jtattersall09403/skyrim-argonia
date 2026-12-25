"""Where the camera may stand: the order a view retries in when a capture fails, and a person's eye standing on the
walkable ground or a deck, never inside a piece. Pure functions (tools/tests/test_places_look.py)."""
from __future__ import annotations

import math

import numpy as np

from tools.places.look import capture, geom

SIDES8 = ["n", "ne", "e", "se", "s", "sw", "w", "nw"]
TALL = 1.6        # a subject this many times taller than wide is framed whole, and its base in a second view
TALL_MIN = 600.0  # and at least this tall


def by_turn(side: str) -> list[str]:
    """The eight sides, nearest first to the one asked for."""
    i = SIDES8.index(side)
    return [SIDES8[(i + k) % 8] for k in (0, 1, -1, 2, -2, 3, -3, 4)]


def candidates(side: str, height: str, canopy_cut: bool = False, n: int = 12,
               distance: float = 1.0) -> list[tuple[str, str, float, bool]]:
    """The tries of one view, in order: (side, height, distance scale, canopy cut). The one asked for first, then the
    other sides, then further away, then higher, then with the canopy cut away. `distance` scales every try's
    distance (`at --distance 2` stands twice as far back, 0.5 half as far)."""
    out: list[tuple[str, str, float, bool]] = []
    sides = by_turn(side)

    def add(t):
        t = (t[0], t[1], round(t[2] * distance, 3), t[3])
        if t not in out:
            out.append(t)
    add((side, height, 1.0, canopy_cut))
    for s in sides[1:5]:
        add((s, height, 1.0, canopy_cut))
    add((side, height, 1.6, canopy_cut))
    for hh in ("oblique", "high"):
        if hh != height:
            add((side, hh, 1.0, canopy_cut))
    add((side, height, 1.0, True))
    add((side, "high", 1.3, True))
    for s in sides[1:4]:
        add((s, "high", 1.3, True))
    return out[:n]


def is_tall(lo, hi) -> bool:
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    tall = float(hi[2] - lo[2])
    return tall >= TALL_MIN and tall > TALL * float(max(hi[0] - lo[0], hi[1] - lo[1]))


def base_box(lo, hi) -> tuple[list, list]:
    """The lower part of a tall subject: as high as it is wide (at least a person's height and a half)."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    wide = float(max(hi[0] - lo[0], hi[1] - lo[1]))
    return lo.tolist(), [float(hi[0]), float(hi[1]), float(lo[2] + max(wide, 1.5 * geom.PERSON))]


SWIM_EYE = 24.0     # over water deeper than he is tall: the eye this far over the surface, a swimmer's head


def over_water(ground, eye: list) -> bool:
    """Lift an eye that stands over the bed of deep water to a swimmer's, SWIM_EYE over the surface (True when lifted):
    from under it the scene draws no surface and the bed reads as dry sand. Every eye set over a floor goes through here."""
    level = ground.water(eye[0], eye[1]) if hasattr(ground, "water") else None
    if level is None or eye[2] >= float(level) + SWIM_EYE:
        return False
    eye[2] = float(level) + SWIM_EYE
    return True


def stand(target, away, want: float, floor, blocked, scales=(1.0, 0.8, 1.25, 0.6, 1.6, 0.45, 2.0),
          turns=(0, 20, -20, 40, -40, 65, -65), ground=None) -> dict | None:
    """A person's eye for looking at target from the direction `away` (xy) about `want` units off: the first spot,
    nearest the asked distance and side, where floor(x, y) gives a surface a person stands on and blocked(eye) is
    None; over deep water of `ground`, at its surface (over_water). Returns {pos, scale, turn} or None."""
    t = np.asarray(target[:2], float)
    u = np.asarray(away[:2], float)
    u = u / max(float(np.linalg.norm(u)), 1e-9)
    for s in scales:
        for a in turns:
            r = math.radians(a)
            v = np.array([u[0] * math.cos(r) - u[1] * math.sin(r), u[0] * math.sin(r) + u[1] * math.cos(r)])
            x, y = t + v * want * s
            z = floor(float(x), float(y))
            if z is None:
                continue
            eye = [float(x), float(y), float(z) + geom.EYE]
            over_water(ground, eye)
            if blocked(eye) or blocked([eye[0], eye[1], float(z) + 40.0]):
                continue
            return {"pos": [round(v_, 2) for v_ in eye], "scale": s, "turn": a, "floor": round(float(z), 1)}
    return None


SAME_ORIGIN = 96.0   # buildings posed this near one origin are pieces of one thing (a ship's hull and its rigging)


def blocker(pieces: list[dict], ground) -> callable:
    """blocked(eye): why a camera there cannot see (capture.camera_inside), over the pieces near it; with no ground
    the pieces are a room's, and the room's own shell never blocks."""
    boxes = [(p, *geom.aabb(p)) for p in pieces if p.get("model")]

    def floor_of(on):
        """The ids of the thing a camera stands on: the piece under it and every building of it, those of its
        cluster and those posed at its own origin (a ship's hull, masts and rigging are pieces laid at one point)."""
        if not on:
            return None
        under = next((p for p, _, _ in boxes if p.get("id") == on), None)
        if under is None:
            return {on}
        cl, o = under.get("cluster"), np.asarray(under["m"], float)[:3, 3]
        return {on} | {p["id"] for p, _, _ in boxes if p.get("kind") == "building" and (
            (cl and p.get("cluster") == cl) or np.linalg.norm(np.asarray(p["m"], float)[:3, 3] - o) <= SAME_ORIGIN)}

    def blocked(eye, crowns_cut=None, floor_id=None):
        near = [p for p, lo, hi in boxes if lo[0] - 8 <= eye[0] <= hi[0] + 8 and lo[1] - 8 <= eye[1] <= hi[1] + 8
                and lo[2] - 8 <= eye[2] <= hi[2] + 8]
        g = ground.height(eye[0], eye[1]) if ground is not None else None
        return capture.camera_inside(eye, near, g, room=ground is None, crowns_cut=crowns_cut,
                                     floor=floor_of(floor_id))
    blocked.floor_of = floor_of
    return blocked


STAND_EYE = 120.0   # `at --stand x,y`: the eye this far over the surface under the point
HEADROOM = 1.4 * geom.PERSON   # `--stand`: room over a surface for it to be stood on (a deck 1.2 m over a rock is not)


def _posed_near(pieces: list[dict], x: float, y: float):
    from tools.places import shape
    for p in pieces:
        # a tree is never stood in nor on: its crown is open air to an eye among its branches, and its leaves no deck
        if not p.get("model") or not geom.solid(p) or p.get("kind") == "tree":
            continue
        lo, hi = geom.aabb(p)
        if lo[0] - shape.CELL <= x <= hi[0] + shape.CELL and lo[1] - shape.CELL <= y <= hi[1] + shape.CELL:
            yield p, shape.posed(p)


def stand_surface(pieces: list[dict], ground, x: float, y: float) -> tuple[float | None, str | None]:
    """The surface a person stands on at (x, y): the lowest walked surface of a piece's mesh (shape.py: its walk or
    lowest walk) over the ground there (a stilt deck, not the roof over it), else the ground. (height, piece id)."""
    g = ground.height(x, y) if ground is not None else None
    found, unders = [], []
    for p, S in _posed_near(pieces, x, y):
        u = S.at(x, y, "under")
        if u is not None:
            unders.append(u)
        for f in ("walk", "walk_low"):
            w = S.at(x, y, f)
            if w is not None and (g is None or w >= g - 8.0):
                found.append((w, p["id"]))
    # the lowest with a person's room over it: a raised deck's beams and the walkways under it have walked tops too,
    # and an eye over one of those stands in the deck's scaffolding (the Hist deck at Jal-Veesa: no ground drawn); a
    # roof is well over a person's head, so a deck under an eave is still stood on
    found.sort(key=lambda s: s[0])
    for w, pid in found:
        if not any(w + 8.0 < u <= w + HEADROOM for u in unders):
            return w, pid
    return found[0] if found else (g, None)


def floor_under(pieces: list[dict], ground, x: float, y: float, z: float, reach: float = 16.0
                ) -> tuple[float | None, str | None]:
    """The floor a person stands on at (x, y) on the level of z: the highest walked surface of a piece's mesh, or the
    ground, no higher than z + reach. (height, piece id), or (None, None) when nothing is under the point."""
    best: tuple[float | None, str | None] = (None, None)
    g = ground.height(x, y) if ground is not None else None
    if g is not None and g <= z + reach:
        best = (float(g), None)
    for p, S in _posed_near(pieces, x, y):
        for f in ("walk", "walk_low"):
            w = S.at(x, y, f)
            if w is not None and w <= z + reach and (best[0] is None or w > best[0]):
                best = (float(w), p["id"])
    return best


def in_air(S, x: float, y: float, z: float) -> bool:
    """The point lies in the air a piece's mesh encloses, not in its solid: the nearest surface of the mesh over the
    point, in its column, faces down (a vault or a ceiling seen from under it), as a solid's top faces up."""
    import numpy as np
    from tools.places import shape
    P = S.P
    if not len(P):
        return False
    m = (np.abs(P[:, 0] - x) <= shape.CELL / 2) & (np.abs(P[:, 1] - y) <= shape.CELL / 2) & (P[:, 2] > z)
    if not m.any():
        return False
    i = np.flatnonzero(m)[np.argmin(P[m, 2])]
    return bool(S.N[i, 2] < 0)


def inside_mesh(pieces: list[dict], pt) -> str | None:
    """The piece whose mesh holds the point (between its underside and its top there, not standing over a walked
    surface of it: a hut's own floor under its roof is room to stand in), else None."""
    x, y, z = (float(v) for v in pt[:3])
    for p, S in _posed_near(pieces, x, y):
        u, t = S.at(x, y, "under"), S.at(x, y, "top")
        if u is None or t is None or not (u + 4.0 < z < t - 4.0):
            continue
        floors = [w for f in ("walk", "walk_low") if (w := S.at(x, y, f)) is not None and w <= z]
        if any(z - w <= STAND_EYE + 2 * geom.PERSON for w in floors):
            continue
        if in_air(S, x, y, z):
            continue   # under a ceiling of it (a root tunnel's vault), its floor another piece's: room to stand in
        return f"{p.get('edid') or p['id']} ({p['id']})"
    return None


FAR = 20000            # a person's own view reaches this far: nearer, the trees behind the thing were cut to crowns with no trunks


def stand_camera(pieces: list[dict], ground, point, lo, hi, w: int, h: int, fov: float = 60.0, face: float | None = None,
                 eye_over: bool = False, walk=None) -> dict:
    """`at <subject> --stand x,y[,z]`: a camera at the eye (STAND_EYE) over the surface under (x, y) (stand_surface;
    in a room with `walk`, its walking floor, the floor a player walks there, never a cavity under a ramp);
    over deep water, SWIM_EYE over its surface; with z, at z; with z and `eye_over` (--eye: z names the floor), STAND_EYE over the floor truly under the point on
    z's level (floor_under: a split-level room's lower floor when z is over it; in a room, `walk` given, always so:
    the eye is a standing person's, never a hand over the planks), else over z, looking at the
    subject box's middle; with `face` (compass degrees, 0 north, 90 east, as the game's setangle z) looking level
    along that heading instead, as a player standing there faces. Refused (ValueError) inside a piece's mesh."""
    x, y = float(point[0]), float(point[1])
    level = None                              # the walking floor a z in a room picked out
    if len(point) > 2 and walk is not None:   # in a room a z names the level: a person stands on its walking floor
        wh = walk.height(x, y)
        if wh is not None and float(wh) <= float(point[2]) + 16.0 and float(point[2]) - float(wh) < 2 * STAND_EYE:
            point, level = [x, y], float(wh)
        else:
            eye_over = True
    if len(point) > 2:   # with --eye z names the level (a split-level room): the eye stands over the floor truly there
        f, fid = floor_under(pieces, ground, x, y, float(point[2])) if eye_over else (None, None)
        if f is not None:
            eye, on = [x, y, f + STAND_EYE], fid or "ground"
        else:
            eye, on = [x, y, float(point[2]) + (STAND_EYE if eye_over else 0.0)], "asked"
    elif walk is not None and walk.height(x, y) is not None:   # a room: the lowest floor its walking mesh lies on there
        fh = level if level is not None else float(walk.lowest(x, y) if hasattr(walk, "lowest") else walk.height(x, y))
        f, fid = floor_under(pieces, None, x, y, fh)
        eye, on = [x, y, (f if f is not None and abs(f - fh) <= 16.0 else fh) + STAND_EYE], fid or "the walking floor"
    else:
        z, on = stand_surface(pieces, ground, x, y)
        if z is None:
            raise ValueError(f"--stand {x:.0f},{y:.0f}: no ground or deck under the point")
        eye, on = [x, y, float(z) + STAND_EYE], on or "ground"
        if over_water(ground, eye):   # over his depth he swims: never an eye on the bed
            on = "the water"
    hit = inside_mesh(pieces, eye)
    if hit:
        raise ValueError(f"--stand {','.join(f'{v:.0f}' for v in eye)} is inside the mesh of {hit}: stand elsewhere")
    if face is not None:
        a = np.radians(float(face))
        tgt = np.asarray(eye, float) + np.array([np.sin(a), np.cos(a), -0.05]) * 4000.0
        d, r = 4000.0, 2000.0
    else:
        tgt = (np.asarray(lo, float) + np.asarray(hi, float)) / 2
        d = float(np.linalg.norm(tgt - np.asarray(eye)))
        r = float(np.linalg.norm(np.asarray(hi, float) - np.asarray(lo, float))) / 2
    return {"pos": [round(v, 2) for v in eye], "target": [round(float(v), 2) for v in tgt], "up": [0, 0, 1],
            "fov": fov, "w": w, "h": h, "near": 8, "far": max(FAR, round(d + 3 * r + 2000)), "stood": {"on": on}}   # what stands behind the thing is drawn whole
