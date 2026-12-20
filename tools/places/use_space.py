"""Furniture a person uses: the room it needs to be used, read from the furniture markers in its own mesh.

One test, run by the settle stroke (settle.py) on each piece it seats and by the rooms rule (rooms_rest.py) on every
piece of ours in a room:

- use space: a bed's sleeping room. The bed's plan, inset INSET along its length, from the sleep marker's height (the
  mattress top, read from the mesh's marker) to LIE above it. Nothing of the room (its shell included) or of another
  piece may stand deeper than DEPTH inside that plan; a wall face touching the bed's side or head is contact. Calibrated
  on Gideon's 53 beds (2026-12-20): wall contact reads 2.9 to 9.0 inside the bed's bounds, a wall or a sill over the
  mattress 14 to 50.
- entry: at least one of the marker's entry sides has standing room (STAND deep beyond the piece's edge, clear from
  knee to head) and no door's leaf sweeps it (its width about its hinge, on the same floor).
- seat: the piece's feet (its lowest columns, within FOOT of its lowest point) are held up by something under them (within CONTACT, in the column or the next)
  over at least HELD of their plan; settle's own rest() seats a piece on its one best-held column, so a bed hung half
  off a platform's edge seated there.

Sit markers (chairs, benches, stools) get entry and seat; their use space is not tested, since a chair is pushed in
under its table as Skyrim's own rooms set it, and the table's top over the seat is how it is used.

The marker record (BSFurnitureMarkerNode): per marker x, y, z, heading (four floats), then kind (uint16: 1 sit,
2 sleep, 4 lean) and entry bits (uint16: 1 front, 2 behind, 4 right, 8 left, 16 up), front being the heading's way.
"""
from __future__ import annotations

import math
import struct

import numpy as np

INSET = 12.0      # the bed's plan is inset this far along its length (head and foot boards are the bed's own)
LIE = 40.0        # the sleeper's room reaches this far over the mattress
DEPTH = 12.0      # a thing this far inside the bed's plan over the mattress is in the sleeper's place
STAND = 24.0      # standing room beyond an entry side: this deep and twice WIDE across
WIDE = 15.0
KNEE, HEAD = 20.0, 120.0
DOOR_LEVEL = 100.0  # a door this far above or below the piece is on another floor
FOOT = 6.0        # the feet: underside columns within this of the lowest point
CONTACT = 8.0     # a foot column is held by a surface within this of it
HELD = 0.95       # share of the feet that must be held
SLEEP, SIT = 2, 1
SIDES = {1: (0.0, 1.0), 2: (0.0, -1.0), 4: (1.0, 0.0), 8: (-1.0, 0.0)}   # entry bit -> way out in the marker's frame

_MARK: dict[str, list[tuple]] = {}
_REG: dict[str, list[tuple]] = {}


def register(model: str, marks: list[tuple]) -> None:
    """Made-up markers for a made-up model (tests): (x, y, z, heading, kind, entry)."""
    _REG[model.lower()] = marks


def markers(model: str | None) -> list[tuple]:
    """(x, y, z, heading, kind, entry) of each furniture marker in the model's own mesh; [] when it has none."""
    if not model:
        return []
    m = model.lower()
    if m in _REG:
        return _REG[m]
    if m not in _MARK:
        out = []
        from tools.places import shape
        if shape.REAL:
            try:
                from tools.navmesh.nif import Nif
                from tools.places.assets import resolver
                from tools.places.assets.resolve import norm
                b = resolver().read(norm(model, "meshes"))
                n = Nif(b) if b else None
                for i, t in enumerate(n.types if n else ()):
                    if t == "BSFurnitureMarkerNode":
                        o = n.offsets[i]
                        for j in range(n.u32(o + 4)):
                            at = o + 8 + 20 * j
                            x, y, z, h = struct.unpack_from("<4f", b, at)
                            k, e = struct.unpack_from("<HH", b, at + 16)
                            out.append((x, y, z, h, k, e))
            except Exception:  # noqa: BLE001 - an unreadable model has no markers to judge by
                out = []
        _MARK[m] = out
    return _MARK[m]


def _frame(p: dict):
    M = np.asarray(p["m"], float)
    s = float(np.linalg.norm(M[:3, 0])) or 1.0
    return M[:3, 3], M[:3, :3] / s, s


def _local(pts: np.ndarray, p: dict) -> np.ndarray:
    o, R, s = _frame(p)
    return ((pts - o) @ R) / s


def _others(p: dict, pieces: list[dict]):
    from tools.places import shape
    S = shape.posed(p)
    for q in pieces:
        if q["id"] == p["id"] or not q.get("model") or q.get("kind") in ("light", "marker", "actor", "sound"):
            continue
        Q = shape.posed(q)
        if shape.boxes_apart(S, Q, 2 * STAND):
            continue
        yield q, Q


def use_space(p: dict, pieces: list[dict]) -> tuple[float, str | None]:
    """How deep (units) something stands inside the bed's plan over its mattress, and what; (0, None) when clear."""
    from tools.places import shape
    sleeps = [m for m in markers(p.get("model")) if m[4] == SLEEP]
    if not sleeps:
        return 0.0, None
    P = np.asarray(shape.model(p["model"]).P, float)
    lo, hi = P.min(0), P.max(0)
    mz = max(m[2] for m in sleeps)
    worst, by = 0.0, None
    for q, Q in _others(p, pieces):
        L = _local(Q.P, p)
        k = ((L[:, 1] > lo[1] + INSET) & (L[:, 1] < hi[1] - INSET) & (L[:, 2] > mz) & (L[:, 2] < mz + LIE)
             & (L[:, 0] > lo[0]) & (L[:, 0] < hi[0]))
        if k.sum() < 3:
            continue
        x = L[k, 0]
        d = float(np.sort(np.minimum(x - lo[0], hi[0] - x))[-3])   # the third deepest: one stray point is no wall
        if d > worst:
            worst, by = d, q["id"]
    return worst, by


def entries(p: dict, pieces: list[dict]) -> list[dict]:
    """Each entry side of each marker: {way, clear, by}; `by` what stands in its standing room or the door at it."""
    from tools.places import shape
    marks = [m for m in markers(p.get("model")) if m[4] in (SLEEP, SIT)]
    if not marks:
        return []
    P = np.asarray(shape.model(p["model"]).P, float)
    lo, hi = P.min(0), P.max(0)
    near = list(_others(p, pieces))
    o, R, s = _frame(p)
    out = []
    for (mx, my, mz, h, kind, e) in marks:
        c, sn = math.cos(h), math.sin(h)
        for bit, (ax, ay) in SIDES.items():
            if not e & bit:
                continue
            wx, wy = ax * c + ay * sn, -ax * sn + ay * c      # the side's way out in the piece's frame
            if abs(wx) >= abs(wy):
                edge = hi[0] if wx > 0 else lo[0]
                spot = np.array([edge + math.copysign(2 + STAND / 2, wx), my])
            else:
                edge = hi[1] if wy > 0 else lo[1]
                spot = np.array([mx, edge + math.copysign(2 + STAND / 2, wy)])
            by = None
            for q, Q in near:
                L = _local(Q.P, p)
                half = (STAND / 2, WIDE) if abs(wx) >= abs(wy) else (WIDE, STAND / 2)
                k = ((np.abs(L[:, 0] - spot[0]) < half[0]) & (np.abs(L[:, 1] - spot[1]) < half[1])
                     & (L[:, 2] > lo[2] + KNEE) & (L[:, 2] < lo[2] + HEAD))
                if q.get("kind") == "door" and _swings_over(q, Q, p, spot, half):
                    by = q["id"]
                    break
                if k.sum() >= 3:
                    by = q["id"]
                    break
            way = {1: "front", 2: "behind", 4: "right", 8: "left"}[bit]
            out.append({"way": way, "clear": by is None, "by": by})
    return out


def _swings_over(q: dict, Q, p: dict, spot, half) -> bool:
    """Whether door q's leaf, swung about its hinge (the leaf's origin) through its width, sweeps the standing box."""
    h = _local(np.asarray(q["m"], float)[:3, 3][None, :], p)[0]
    if abs(h[2]) > DOOR_LEVEL:
        return False
    w = float(max(Q.hi[:2] - Q.lo[:2]))
    dx = max(abs(h[0] - spot[0]) - half[0], 0.0)
    dy = max(abs(h[1] - spot[1]) - half[1], 0.0)
    return math.hypot(dx, dy) < w


def held(p: dict, pieces: list[dict]) -> float:
    """The share of the piece's feet held up by something under them (1.0 with no feet to judge)."""
    from tools.places import shape
    S = shape.posed(p)
    cells = S.cells("under")
    if not len(cells):
        return 1.0
    feet = cells[cells[:, 2] <= S.low() + FOOT]
    if not len(feet):
        return 1.0
    got = np.zeros(len(feet), bool)
    fi = np.floor(feet[:, :2] / shape.CELL).astype(np.int64)
    for q, Q in _others(p, pieces):
        U = Q.P[np.abs(Q.P[:, 2] - S.low()) <= FOOT + CONTACT] if len(Q.P) else Q.P
        if not len(U):
            continue
        at: dict = {}
        for (i, j), z in zip(map(tuple, np.floor(U[:, :2] / shape.CELL).astype(np.int64).tolist()), U[:, 2].tolist()):
            at.setdefault((i, j), []).append(z)
        for n, ((i, j), z) in enumerate(zip(map(tuple, fi.tolist()), feet[:, 2].tolist())):
            if not got[n] and any(abs(t - z) <= CONTACT for a in (-1, 0, 1) for b in (-1, 0, 1)
                                    for t in at.get((i + a, j + b), ())):
                got[n] = True
    return float(got.mean())


def faults(p: dict, pieces: list[dict]) -> list[str]:
    """What stops a person using p, in words; [] when it can be used (or has no markers to judge by)."""
    if not any(m[4] in (SLEEP, SIT) for m in markers(p.get("model"))):
        return []
    out = []
    d, by = use_space(p, pieces)
    if d > DEPTH:
        out.append(f"{by} stands {d:.0f} units inside its sleeping place (over {DEPTH:.0f} is a sleeper's room taken)")
    es = entries(p, pieces)
    if es and not any(e["clear"] for e in es):
        out.append("no way in: every entry side is taken (" + ", ".join(f"{e['way']} by {e['by']}" for e in es) + ")")
    h = held(p, pieces)
    if h < HELD:
        out.append(f"only {h:.0%} of its feet stand on anything (under {HELD:.0%}: it hangs off an edge)")
    return out
