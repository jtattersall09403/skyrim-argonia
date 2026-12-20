"""Where to stand inside a room to see a thing whole: stands at eye height on the room's floor round the thing (several
bearings and distances), each kept only when the eye is closed in by the room (a ray out each way and up strikes
something: never outside a one-piece shell or under its floor), and scored by rays from the eye to points over the
thing's own triangles, met by any other piece (the shell, a partition, bars) before the thing. `at` inside a room
takes the best few in turn and judges each by its id buffer; the share here only orders them."""
from __future__ import annotations

import math

import numpy as np

from tools.places.look import geom, rays

BEARINGS = 16                       # stands every 22.5 degrees round the thing
REACH = (60.0, 120.0, 200.0, 320.0)  # out from the thing's plan edge (units)
EYES = (geom.EYE, 170.0)            # eye over the floor: a person's, and a tall person's over a bar or a bunk rail
SHUT = 4000.0                       # a ray out from an eye inside a room strikes the room within this
COARSE = 12                         # points every stand is first scored by
REFINE = 16                         # the best stands by those, scored again by all POINTS
POINTS = 48                         # points over the thing's surface the rays are cast to
SPENT: dict = {}
MAX_FOV = 90.0                      # widest lens a stand may need to hold the whole thing


def points(pieces: list[dict], n: int = POINTS) -> np.ndarray:
    """n points spread over the thing's real triangles (their centres and corners, farthest-point spread)."""
    P = [rays.world_tris(p) for p in pieces]
    P = [t for t in P if len(t)]
    if not P:
        return np.zeros((0, 3))
    T = np.concatenate(P)
    Q = np.concatenate([T.mean(1), T.reshape(-1, 3)])
    if len(Q) <= n:
        return Q
    got = [int(np.argmax(Q[:, 2]))]
    d = np.linalg.norm(Q - Q[got[0]], axis=1)
    while len(got) < n:
        i = int(np.argmax(d))
        got.append(i)
        d = np.minimum(d, np.linalg.norm(Q - Q[i], axis=1))
    return Q[got]


def hits(T: np.ndarray, O: np.ndarray, D: np.ndarray, L: np.ndarray, chunk: int = 4096) -> np.ndarray:
    """Per ray (origin O, unit direction D, length L): whether any of the triangles T lies across it within L."""
    out = np.zeros(len(O), bool)
    if not len(T) or not len(O):
        return out
    for s in range(0, len(T), chunk):
        a, b, c = T[s:s + chunk, 0], T[s:s + chunk, 1], T[s:s + chunk, 2]
        e1, e2 = b - a, c - a
        p = np.cross(D[:, None, :], e2[None])                      # (R, t, 3)
        det = np.einsum("tk,rtk->rt", e1, p)
        ok = np.abs(det) > 1e-9
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        sv = O[:, None, :] - a[None]
        u = np.einsum("rtk,rtk->rt", sv, p) * inv
        q = np.cross(sv, e1[None])
        v = np.einsum("rtk,rk->rt", q, D) * inv
        t = np.einsum("tk,rtk->rt", e2, q) * inv
        out |= (ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-3) & (t < L[:, None])).any(1)
    return out


def blockers(pieces: list[dict], skip: set, lo, hi) -> np.ndarray:
    """The triangles of every solid piece but the thing's own whose box meets [lo, hi]."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    out = []
    for p in pieces:
        if p["id"] in skip or p.get("m") is None or p.get("lo") is None or not geom.solid(p):
            continue
        a, b = geom.aabb(p)
        if (np.asarray(a) <= hi).all() and (np.asarray(b) >= lo).all():
            T = rays.world_tris(p)
            if len(T):
                T = T[(T.max(1) >= lo).all(1) & (T.min(1) <= hi).all(1)]   # only its faces inside the box
                if len(T):
                    out.append(T)
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


class Tris:
    """Triangles with their boxes, read once, for many segments among the same pieces."""
    def __init__(self, T: np.ndarray):
        self.T = T
        self.lo, self.hi = (T.min(1), T.max(1)) if len(T) else (np.zeros((0, 3)), np.zeros((0, 3)))

    def __len__(self):
        return len(self.T)


def within(T: Tris, lo, hi) -> np.ndarray:
    """The triangles of T whose box meets [lo, hi] (each ray needs only those its segment's box reaches)."""
    if not len(T):
        return T.T
    return T.T[(T.hi >= np.asarray(lo, float)).all(1) & (T.lo <= np.asarray(hi, float)).all(1)]


def shut_in(T: "Tris", eye) -> bool:
    """The eye is closed in by the room: a ray out to each of eight bearings and straight up strikes something."""
    eye = np.asarray(eye, float)
    D = [[math.cos(a), math.sin(a), 0.0] for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)] + [[0.0, 0.0, 1.0]]
    for d in np.asarray(D):
        e = eye + d * SHUT
        if not hits(within(T, np.minimum(eye, e), np.maximum(eye, e)), eye[None], d[None], np.array([SHUT]))[0]:
            return False
    return True


def seen_from(near: "Tris", eye: np.ndarray, P: np.ndarray) -> float:
    """The share of the points P that a ray from the eye reaches before any other triangle."""
    Dv = P - eye
    L = np.linalg.norm(Dv, axis=1)
    Tn = within(near, np.minimum(eye, P.min(0)), np.maximum(eye, P.max(0)))
    return 1.0 - float(hits(Tn, np.repeat(eye[None], len(P), 0), Dv / L[:, None], L - 2.0).mean())


def lens(eye, lo, hi, w: int, h: int) -> float:
    """The vertical field of view (degrees) that holds the box [lo, hi] whole from the eye, aimed at its middle."""
    eye, lo, hi = np.asarray(eye, float), np.asarray(lo, float), np.asarray(hi, float)
    c = (lo + hi) / 2
    f = c - eye
    f /= max(float(np.linalg.norm(f)), 1e-9)
    r = np.cross(f, [0.0, 0.0, 1.0])
    r /= max(float(np.linalg.norm(r)), 1e-9)
    u = np.cross(r, f)
    need = 0.0
    for k in range(8):
        q = np.array([(hi if k & 1 else lo)[0], (hi if k & 2 else lo)[1], (hi if k & 4 else lo)[2]]) - eye
        z = float(q @ f)
        if z <= 1.0:
            return 180.0
        hx = math.atan(abs(float(q @ r)) / z)
        vy = math.atan(abs(float(q @ u)) / z)
        need = max(need, vy, math.atan(math.tan(hx) * h / w))
    return math.degrees(2 * need) * 1.1


def camera(eye, lo, hi, w: int, h: int, space: str) -> dict:
    """The camera at the eye aimed at the thing's middle, its lens just wide enough to hold it (50 to MAX_FOV)."""
    c = (np.asarray(lo, float) + np.asarray(hi, float)) / 2
    fov = min(MAX_FOV, max(50.0, lens(eye, lo, hi, w, h)))
    return {"pos": [round(float(v), 2) for v in eye], "target": [round(float(v), 2) for v in c], "up": [0.0, 0.0, 1.0],
            "fov": round(fov, 1), "w": w, "h": h, "near": 4, "far": 20000, "space": space}


def stands(floor, pieces: list[dict], subject: list[dict], lo, hi, side_deg: float | None = None, keep: int = 12) -> list[dict]:
    """Every stand round the thing that is shut in by the room, best first: {eye, seen (share of the thing's points
    the rays reach), fov}; the first `keep` of them, the shut-in test run in that order. side_deg narrows the bearings to within 50 degrees of that compass bearing."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    c = (lo + hi) / 2
    half = float(np.linalg.norm(hi[:2] - lo[:2])) / 2
    import time as _t
    t0 = _t.time()
    skip = {p["id"] for p in subject}
    P = points(subject)
    SPENT["points"] = round(_t.time() - t0, 2)
    if not len(P):
        return []
    reach = half + max(REACH) + 50
    T = blockers(pieces, skip, [c[0] - reach - SHUT, c[1] - reach - SHUT, lo[2] - 400], [c[0] + reach + SHUT, c[1] + reach + SHUT, hi[2] + SHUT])
    near = blockers(pieces, skip, [c[0] - reach, c[1] - reach, lo[2] - 400], [c[0] + reach, c[1] + reach, hi[2] + 600])
    T, near = Tris(T), Tris(near)
    SPENT["blockers"] = round(_t.time() - t0, 2)
    SPENT["tris"] = [len(T), len(near)]
    base = float(getattr(floor, "floor", lo[2]))
    out = []
    for k in range(BEARINGS):
        a = 2 * math.pi * k / BEARINGS
        if side_deg is not None and abs((math.degrees(a) - side_deg + 180) % 360 - 180) > 50:
            continue
        for d in REACH:
            x, y = c[0] + (half + d) * math.cos(a), c[1] + (half + d) * math.sin(a)
            g = floor.height(x, y) if len(getattr(floor, "T", ())) else base
            if g is None:
                continue
            for e in EYES:
                eye = np.array([x, y, float(g) + e])
                seen = seen_from(near, eye, P[:COARSE])
                fov = lens(eye, lo, hi, 4, 3)
                out.append({"eye": [float(v) for v in eye], "seen": round(seen, 3), "fov": round(fov, 1),
                            "bearing": round(math.degrees(a)), "out": d})
    # most of the thing seen first; then a stand whose lens holds it at no more than MAX_FOV; then the lower eye
    rank = lambda s: (-round(s["seen"], 1), s["fov"] > MAX_FOV, s["eye"][2], -s["seen"], abs(s["fov"] - 70))  # noqa: E731
    out.sort(key=rank)
    for s in out[:REFINE]:   # the best by the coarse points, scored again by all of them
        s["seen"] = round(seen_from(near, np.asarray(s["eye"]), P), 3)
    out[:REFINE] = sorted(out[:REFINE], key=rank)
    SPENT["seen"] = round(_t.time() - t0, 2)
    kept = []
    for s in out:
        if shut_in(T, s["eye"]):
            kept.append(s)
            if len(kept) >= keep:
                break
    SPENT["shut"] = round(_t.time() - t0, 2)
    return kept
