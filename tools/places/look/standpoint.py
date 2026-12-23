"""Where a person stands to see a thing: the stand a look or the game walk takes when it is not given one, or when the
one given is blocked.

A subject (a piece, a structure, a unit or a point) is read from its real triangles: a sample of points on its
surface, each with the face's normal, its centre and its size. A stand is a point a person can walk to (a triangle of
the place's built walking mesh, else the ground or a deck under a point), the eye STAND_EYE over it and in no mesh,
far enough off for the subject to fill the frame (STAND_FILL of the lens's width, at least BUILDING_OFF for a
building), and with the subject in the open: of its sample points, the share whose line from the eye meets the subject before any other triangle
(trees, trunks, decks) is the stand's `in_view`. The best stand is the one with the most
in view, then nearest its stand-off, then nearest the side asked for (a building's door, else the start's side).
The answer faces the subject: heading and pitch to its centre, so a fire high on a rock is looked up at and a deck's
underside is looked at from under its edge."""
from __future__ import annotations

import math

import numpy as np

from tools.places.look import framing, geom, rays

FOV = 60.0            # the lens a stand is chosen for (the game's and the look's)
STAND_FILL = 0.8      # the subject spans this share of the frame's width at the stand-off
MIN_OFF = 128.0       # never nearer the subject's centre than this (plan): a small thing is looked at from two paces
BUILDING_OFF = 700.0  # a building is seen from 10 m at least, square on
DOOR_REACH = 140.0    # a door alone is stood at within the game's reach of it (its prompt and name show from here)
MAX_OFF = 2000.0
SAMPLES = 48          # points read on the subject's surface
TRIES = 80            # stands whose view is read, best placed first
GOOD = 0.9            # a stand with this share in view is taken at once
DOOR_GOOD = 0.6       # a door's stand square on to its leaf is taken with this share (its frame hides its edges)
DOOR_STEP = 64.0      # a door's stand floor is within a step of its leaf's foot (never the bed under a ship's deck)
ENOUGH = 0.5          # under this share in view, no stand is offered


def subject(pieces: list[dict], door=None, point=None, ground=None) -> dict:
    """The subject read from its pieces' real triangles (or a bare point): sample points and normals, centre, radius,
    the ids it is made of, and the bearing of its door from its centre when it has one. With `ground`, only what
    stands above the land is the subject (a hearth's ground disc sunk under the dirt is no part a stand must fit)."""
    if point is None and not pieces:
        raise ValueError("the subject has no piece and no point was given")
    if point is not None:
        P = np.asarray([point], float)
        return {"P": P, "N": None, "centre": P[0], "radius": 0.0, "ids": set(), "door": None, "building": False}
    T = np.concatenate([w for p in pieces if len(w := rays.world_tris(p))] or [np.zeros((0, 3, 3))])
    if not len(T):
        lo = np.min([geom.aabb(p)[0] for p in pieces], axis=0)
        hi = np.max([geom.aabb(p)[1] for p in pieces], axis=0)
        c = (lo + hi) / 2
        return {"P": c[None], "N": None, "centre": c, "radius": float(np.linalg.norm(hi - lo)) / 2,
                "ids": {p["id"] for p in pieces}, "door": None, "building": False}
    cr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    area = np.linalg.norm(cr, axis=1)
    keep = area > 1e-6
    if ground is not None:
        C = T.mean(1)
        g = np.array([ground.height(x, y) if ground.has(x, y) else -1e9 for x, y in C[:, :2]])
        keep &= C[:, 2] > g + 2.0   # a face whose middle is under the land is buried there
        if not keep.any():
            keep = area > 1e-6
    T, cr, area = T[keep], cr[keep], area[keep]
    N = cr / area[:, None]
    rng = np.random.default_rng(0)
    k = rng.choice(len(T), size=min(SAMPLES, len(T)), replace=len(T) < SAMPLES, p=area / area.sum())
    u, v = rng.random(len(k)), rng.random(len(k))
    flip = u + v > 1
    u, v = np.where(flip, 1 - u, u), np.where(flip, 1 - v, v)
    P = T[k, 0] + u[:, None] * (T[k, 1] - T[k, 0]) + v[:, None] * (T[k, 2] - T[k, 0])
    V = T.reshape(-1, 3)
    lo, hi = V.min(0), V.max(0)
    c = (lo + hi) / 2
    door_b = None
    if door is not None:
        door_b = math.degrees(math.atan2(door[0] - c[0], door[1] - c[1])) % 360
    return {"P": P, "N": N[k], "centre": c, "radius": float(np.linalg.norm(hi[:2] - lo[:2])) / 2,
            "ids": {p["id"] for p in pieces}, "door": door_b,
            "building": any(p.get("kind") in ("building", "house") for p in pieces),
            "door_leaf": bool(pieces) and all(p.get("kind") == "door" for p in pieces),
            "door_axis": _axis(pieces[0]) if pieces else None,
            "foot": float(lo[2])}


def _axis(piece: dict) -> float | None:
    """The bearing a piece's own y axis points (a door's leaf faces along it), from its pose matrix, else its turn."""
    m = piece.get("m")
    if m is not None:
        y = np.asarray(m, float)[:3, 1]
        return math.degrees(math.atan2(y[0], y[1])) % 360 if abs(y[0]) + abs(y[1]) > 1e-9 else None
    return math.degrees(float((piece.get("rot") or [0, 0, 0])[2])) % 360


def stand_off(sub: dict, fov: float = FOV) -> float:
    """How far off the subject's centre a stand fits it in the frame (its plan's half width filling STAND_FILL of
    the lens's half width, past the subject's own near side). A door alone is stood at within DOOR_REACH of its
    leaf, where the game shows its prompt: framing a wide door whole would stand past the reach that is the point."""
    d = sub["radius"] / (STAND_FILL * math.tan(math.radians(fov) / 2)) + sub["radius"] * 0.5
    if sub.get("door_leaf"):
        return float(min(d, DOOR_REACH))
    return float(min(MAX_OFF, max(d, BUILDING_OFF if sub["building"] else MIN_OFF)))


def in_view(pieces, sub: dict, eye) -> tuple[float, str | None]:
    """The share of the subject's sample points the eye sees the subject at: the first face along the line to each
    is the subject's own (its near side hiding its far side is seen) or nothing, never another piece's; and what hid
    the most of the rest."""
    eye = np.asarray(eye, float)
    seen, by = 0, {}
    for p in sub["P"]:
        d = p - eye
        L = float(np.linalg.norm(d))
        h = rays.first_hit(pieces, eye, d, L + 4.0)
        if h is None or h["piece"]["id"] in sub["ids"]:
            seen += 1
        else:
            k = rays.label(h["piece"])
            by[k] = by.get(k, 0) + 1
    return seen / max(len(sub["P"]), 1), (max(by, key=by.get) if by else None)


def candidates(pieces: list[dict], ground, sub: dict, off: float, mesh=None) -> list[list[float]]:
    """Points a person can stand on round the subject, from half to twice the stand-off: rings of points on the built
    walking mesh when there is one (with its own triangles' middles: every island, a deck's, a jetty's), else on the
    ground or deck under them."""
    c = sub["centre"]
    out = []
    step = max(32.0, off / 8)
    for r in np.arange(0.5 * off, 2.0 * off + 1, step):   # a ring of points round the subject, every step
        n = max(12, int(2 * math.pi * r / (1.5 * step)))
        for k in range(n):
            a = 2 * math.pi * k / n
            x, y = c[0] + r * math.sin(a), c[1] + r * math.cos(a)
            if mesh is not None and len(mesh.T):
                _t, z = mesh.tri_at(x, y)
            else:
                z, _ = framing.stand_surface(pieces, ground, x, y)
            if z is not None:
                out.append([x, y, float(z)])
    if mesh is not None and len(mesh.T):   # and the walking mesh's own triangles in the band (a deck's, a jetty's)
        C = mesh.C
        dd = np.linalg.norm(C[:, :2] - c[:2], axis=1)
        idx = np.nonzero((dd >= 0.5 * off) & (dd <= 2.0 * off))[0]
        if len(idx) > 1200:
            idx = idx[np.linspace(0, len(idx) - 1, 1200).astype(int)]
        out += [list(C[i]) for i in idx]
    return out


def _bearing(frm, to) -> float:
    return math.degrees(math.atan2(to[0] - frm[0], to[1] - frm[1])) % 360


def aim(eye, centre) -> tuple[float, float]:
    """Heading (compass degrees) and pitch (degrees, up positive) from the eye to the subject's centre."""
    d = np.asarray(centre, float) - np.asarray(eye, float)
    return _bearing(eye, centre), math.degrees(math.atan2(d[2], max(float(np.linalg.norm(d[:2])), 1e-9)))


def find(pieces: list[dict], ground, sub: dict, start=None, mesh=None, near: bool = False, fov: float = FOV) -> dict:
    """The best stand for the subject. `start` (x, y[, z]): the side to stand on (its bearing from the subject), or
    with `near` the point the stand should be nearest (a blocked stand moved). The answer: stand (the eye), heading,
    pitch, in_view, distance, why (what hid most when no stand has the subject well in view); stand None when none
    has ENOUGH in view."""
    c = sub["centre"]
    off = stand_off(sub, fov)
    reach = 2.0 * off + framing.STAND_EYE + sub["radius"]
    lo = c[:2] - reach - 512.0
    hi = c[:2] + reach + 512.0
    if start is not None:
        lo, hi = np.minimum(lo, np.asarray(start[:2], float) - 512.0), np.maximum(hi, np.asarray(start[:2], float) + 512.0)
    near_p = [p for p in pieces if p.get("m") is not None and p.get("lo") is not None
              and _meets(geom.aabb(p), lo, hi)]
    boxes = rays.Boxes(near_p)
    side = sub["door"] if sub["door"] is not None else (_bearing(c, start) if start is not None else None)
    cands = candidates(near_p, ground, sub, off, mesh)

    def rank(q):
        if near and start is not None:
            return math.dist(q[:2], start[:2])
        r = abs(math.dist(q[:2], c[:2]) - off) / off
        if side is not None:
            r += abs(math.remainder(_bearing(c, q) - side, 360.0)) / 180.0
        if sub.get("door_leaf") and sub.get("door_axis") is not None:   # square on to the leaf, either face
            b = _bearing(c, q) - sub["door_axis"]
            r += min(abs(math.remainder(b, 360.0)), abs(math.remainder(b + 180.0, 360.0))) / 45.0
        return r
    cands.sort(key=rank)
    best, tried = None, 0
    if sub.get("door_leaf") and sub.get("foot") is not None:   # stood at from the floor its leaf opens onto
        cands = [q for q in cands if abs(q[2] - sub["foot"]) <= DOOR_STEP]
    for q in cands:
        if tried >= TRIES:
            break
        eye = [q[0], q[1], q[2] + framing.STAND_EYE]
        if framing.inside_mesh(near_p, eye):
            continue
        tried += 1
        frac, by = in_view(boxes, sub, eye)
        if best is None or frac > best[0] + 1e-9:
            best = (frac, eye, by)
        if frac >= (DOOR_GOOD if sub.get("door_leaf") else GOOD):
            break
    if best is None or best[0] < ENOUGH:
        return {"stand": None, "in_view": round(best[0], 2) if best else 0.0, "tried": tried, "stand_off": round(off),
                "why": f"no stand of {tried} read had half the subject in view" + (f"; most hidden by {best[2]}" if best and best[2] else "")}
    frac, eye, by = best
    head, pitch = aim(eye, c)
    return {"stand": [round(v, 1) for v in eye], "heading": round(head, 1), "pitch": round(pitch, 1),
            "in_view": round(frac, 2), "distance": round(math.dist(eye, c)), "stand_off": round(off),
            "why": None if frac >= GOOD else f"partly hidden by {by}"}


def _meets(box, lo, hi) -> bool:
    return bool((box[0][:2] <= hi).all() and (box[1][:2] >= lo).all())
