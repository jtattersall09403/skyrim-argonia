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


def stand(target, away, want: float, floor, blocked, scales=(1.0, 0.8, 1.25, 0.6, 1.6, 0.45, 2.0),
          turns=(0, 20, -20, 40, -40, 65, -65)) -> dict | None:
    """A person's eye for looking at target from the direction `away` (xy) about `want` units off: the first spot,
    nearest the asked distance and side, where floor(x, y) gives a surface a person stands on and blocked(eye) is
    None. Returns {pos, scale, turn} or None."""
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
            if blocked(eye) or blocked([eye[0], eye[1], float(z) + 40.0]):
                continue
            return {"pos": [round(v_, 2) for v_ in eye], "scale": s, "turn": a, "floor": round(float(z), 1)}
    return None


def blocker(pieces: list[dict], ground) -> callable:
    """blocked(eye): why a camera there cannot see (capture.camera_inside), over the pieces near it; with no ground
    the pieces are a room's, and the room's own shell never blocks."""
    boxes = [(p, *geom.aabb(p)) for p in pieces if p.get("model")]

    def blocked(eye, crowns_cut=None):
        near = [p for p, lo, hi in boxes if lo[0] - 8 <= eye[0] <= hi[0] + 8 and lo[1] - 8 <= eye[1] <= hi[1] + 8
                and lo[2] - 8 <= eye[2] <= hi[2] + 8]
        g = ground.height(eye[0], eye[1]) if ground is not None else None
        return capture.camera_inside(eye, near, g, room=ground is None, crowns_cut=crowns_cut)
    return blocked


STAND_EYE = 120.0   # `at --stand x,y`: the eye this far over the surface under the point
HEADROOM = 1.4 * geom.PERSON   # `--stand`: room over a surface for it to be stood on (a deck 1.2 m over a rock is not)


def _posed_near(pieces: list[dict], x: float, y: float):
    from tools.places import shape
    for p in pieces:
        if not p.get("model") or not geom.solid(p):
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
        return f"{p.get('edid') or p['id']} ({p['id']})"
    return None


def stand_camera(pieces: list[dict], ground, point, lo, hi, w: int, h: int, fov: float = 60.0, face: float | None = None,
                 eye_over: bool = False) -> dict:
    """`at <subject> --stand x,y[,z]`: a camera at the eye (STAND_EYE) over the surface under (x, y) (stand_surface),
    or at z when given (with `eye_over`, --eye: z is the floor and the eye stands STAND_EYE over it), looking at the
    subject box's middle; with `face` (compass degrees, 0 north, 90 east, as the game's setangle z) looking level
    along that heading instead, as a player standing there faces. Refused (ValueError) inside a piece's mesh."""
    x, y = float(point[0]), float(point[1])
    if len(point) > 2:
        eye, on = [x, y, float(point[2]) + (STAND_EYE if eye_over else 0.0)], "asked"
    else:
        z, on = stand_surface(pieces, ground, x, y)
        if z is None:
            raise ValueError(f"--stand {x:.0f},{y:.0f}: no ground or deck under the point")
        eye, on = [x, y, float(z) + STAND_EYE], on or "ground"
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
            "fov": fov, "w": w, "h": h, "near": 8, "far": round(d + 3 * r + 2000), "stood": {"on": on}}


STAND_RING = 48.0     # the nearest free stand: rings this far apart, out from the asked point
STAND_REACH = 1536.0  # ... and no farther than this
STAND_STEP = 48.0     # ... a candidate every this many units round each ring
STAND_NEAR = 64.0     # ... and never nearer the subject's centre than this
STAND_STEP_UP = 48.0  # ... on the ground, or on a deck within a step of the height a person walks at the start


def stand_blocked(pieces: list[dict], ground, x: float, y: float, level: float | None = None) -> tuple[list | None, str | None]:
    """(eye, None) when a person can stand at (x, y): a ground or deck under it and the eye in no mesh; else
    (eye or None, why). `level`: the height a person walks at there; a piece's top more than STAND_STEP_UP from it
    (a stall's roof, a crate stack) is no stand, the ground always is."""
    z, on = stand_surface(pieces, ground, x, y)
    if z is None:
        return None, "no ground or deck under it"
    if on is not None and level is not None and abs(float(z) - level) > STAND_STEP_UP:
        return None, f"on top of {on}, not a floor a person walks"
    eye = [x, y, float(z) + STAND_EYE]
    hit = inside_mesh(pieces, eye)
    return (eye, f"inside the mesh of {hit}") if hit else (eye, None)


def free_stand(pieces: list[dict], ground, subject, start, skip=frozenset()) -> dict | None:
    """The nearest point to `start` (x, y) at eye height from which `subject` (a point: the subject's centre) is in
    the open: ground, or a deck within STAND_STEP_UP of the floor at the start (`start`'s z when given, else the
    ground there, else the floor under it in a room), under it, the eye in no mesh, and an unblocked line to the subject by the pieces' real
    triangles (rays.first_hit; `skip`: the subject's own pieces). Searched outward in rings of STAND_RING to
    STAND_REACH, the start itself first; in a ring, the candidate nearest the line from the start to the subject
    first. {stand: eye, heading: compass degrees to the subject, moved: units from start, why: what blocked the
    start (None when it was free)}; None when no ring holds a free stand."""
    from tools.places.look import rays
    T = np.asarray(subject, float)
    sx, sy = float(start[0]), float(start[1])
    toward = math.atan2(T[0] - sx, T[1] - sy)
    first_why = None
    lo = np.minimum([sx - STAND_REACH, sy - STAND_REACH], T[:2]) - shape_cell()
    hi = np.maximum([sx + STAND_REACH, sy + STAND_REACH], T[:2]) + shape_cell()
    pieces = [p for p in pieces if p.get("m") is not None and p.get("lo") is not None
              and _box_meets(geom.aabb(p), lo, hi)]   # only what the search can reach, read once
    if len(start) > 2:   # the floor a person walks at, given: a deck's
        z0 = float(start[2])
    elif ground is not None and ground.has(sx, sy):   # outside: the ground's, so a stall's or a crate's top is no stand
        z0 = ground.height(sx, sy)
    else:   # in a room: the floor under the start
        z0 = stand_surface(pieces, ground, sx, sy)[0]
    r = 0.0
    while r <= STAND_REACH:
        n = 1 if r == 0 else max(8, int(2 * math.pi * r / STAND_STEP))
        angs = [toward + 2 * math.pi * k / n for k in range(n)]
        angs.sort(key=lambda a: abs(math.remainder(a - toward, 2 * math.pi)))
        for a in angs:
            x, y = sx + r * math.sin(a), sy + r * math.cos(a)
            eye, why = stand_blocked(pieces, ground, x, y, None if z0 is None else float(z0))
            if why is None:
                d = T - np.asarray(eye)
                L = float(np.linalg.norm(d))
                plan = float(np.linalg.norm(d[:2]))
                h = rays.first_hit(pieces, eye, d, L - 1.0, skip=skip) if plan >= STAND_NEAR else None
                if plan < STAND_NEAR:
                    why = "on the subject itself"
                elif h is not None:
                    why = f"the view is blocked by {rays.label(h['piece'])}"
            if why is None:
                head = math.degrees(math.atan2(T[0] - x, T[1] - y)) % 360
                return {"stand": [round(v, 1) for v in eye], "heading": round(head, 1), "moved": round(r, 1),
                        "why": first_why}
            if r == 0:
                first_why = why
        r += STAND_RING
    return None


def shape_cell() -> float:
    from tools.places import shape
    return float(shape.CELL)


def _box_meets(box, lo, hi) -> bool:
    return bool((box[0][:2] <= hi).all() and (box[1][:2] >= lo).all())
