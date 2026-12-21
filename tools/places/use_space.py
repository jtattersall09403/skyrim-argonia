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
- seat: floor under its whole footprint at its own height (held: a GRID of points, each covered, or a point REACH
  from it covered, by a flat triangle within LEVEL of its underside); settle's own rest() seats a piece on its one best-held column,
  so a bed hung half off a platform's edge or laid across a stair head seated there.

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
GRID = (5, 9)     # the footprint's points the floor must hold (across, along the piece's length)
GRID_IN = 6.0     # inset from the footprint's edge
FLAT = 0.85       # a surface whose normal's z is past this faces the floor's way
LEVEL = 8.0       # floor this near the piece's underside in height is the floor it stands on
REACH = 14.0      # a footprint point with such floor this near in plan is held (a seam between two floor pieces)
HELD = 1.0        # every point held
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


def _upright(p: dict):
    """The frame a person's heights are read in about p: its own frame while it stands upright; for a piece laid over
    (a sack on its side, as makers lay MiscSack02Small), world up with its long axis across the floor, so knee and
    head are heights over the floor and never along the piece's own z. Returns (to_frame(pts), lo, hi)."""
    from tools.places import shape
    o, R, s = _frame(p)
    if abs(R[2, 2]) > 0.99:
        P = np.asarray(shape.model(p["model"]).P, float)
        return (lambda pts: ((pts - o) @ R) / s), P.min(0), P.max(0)
    W = np.asarray(shape.posed(p).P, float)
    xy = W[:, :2] - W[:, :2].mean(0)
    _, vec = np.linalg.eigh(xy.T @ xy)
    a = vec[:, -1]
    F = np.array([[a[0], -a[1], 0.0], [a[1], a[0], 0.0], [0.0, 0.0, 1.0]])   # columns: long axis, across, up
    L = (W - o) @ F
    return (lambda pts: (pts - o) @ F), L.min(0), L.max(0)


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


def entries(p: dict, pieces: list[dict], *, indexed=False) -> list[dict]:
    """Each entry side of each marker: {way, clear, by}; `by` what stands in its standing room or the door at it."""
    from tools.places import shape
    marks = [(i, m) for i, m in enumerate(markers(p.get("model"))) if m[4] in (SLEEP, SIT)]
    if not marks:
        return []
    P = np.asarray(shape.model(p["model"]).P, float)
    lo, hi = P.min(0), P.max(0)
    near = list(_others(p, pieces))
    o, R, s = _frame(p)
    out = []
    for index, (mx, my, mz, h, kind, e) in marks:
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
            out.append({"way": way, "clear": by is None, "by": by, **({"marker": index} if indexed else {})})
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


_FLOOR: dict = {}


def _floor_tris(q: dict) -> np.ndarray:
    """The piece's drawn triangles that lie flat (their normal's z past FLAT, either winding), in the world; kept per
    piece and pose, as the fit search asks of the same room many times. Its triangles, never its surface cloud: a
    room shell's cloud is sampled 60 to 90 units apart, too sparse to say what lies under a bed."""
    from tools.places import interiors
    key = (q["id"], str(q.get("model")), np.asarray(q["m"], float).tobytes())
    got = _FLOOR.get(key)
    if got is None:
        T = interiors._solid_tris(q)
        if T is None:
            got = np.zeros((0, 3, 3))
        else:
            n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            got = T[np.abs(n[:, 2]) > FLAT * np.maximum(np.linalg.norm(n, axis=1), 1e-9)]
        if len(_FLOOR) > 5000:
            _FLOOR.clear()
        _FLOOR[key] = got
    return got


def held(p: dict, pieces: list[dict]) -> float:
    """The share of a GRID over the piece's footprint (inset GRID_IN) that has floor under it: a flat triangle of the
    room or another piece whose plan covers the point (or a point REACH from it, across a seam) at a height within
    LEVEL of the piece's underside. A stair's treads lie flat too, but at their own heights, so a bed laid across a
    stair head is held only where the landing is (2026-12-20: Home36's and the weaver's beds over their stair tops
    read held when any geometry near a foot counted)."""
    from tools.places import interiors, shape
    S = shape.posed(p)
    if not len(S.P):
        return 1.0
    P = np.asarray(shape.model(p["model"]).P, float)
    lo, hi = P.min(0), P.max(0)
    us, vs = GRID
    g = np.array([[u, v, lo[2]] for u in np.linspace(lo[0] + GRID_IN, hi[0] - GRID_IN, us)
                  for v in np.linspace(lo[1] + GRID_IN, hi[1] - GRID_IN, vs)])
    M = np.asarray(p["m"], float)
    w = g @ M[:3, :3].T + M[:3, 3]
    z0 = S.low()
    T = [_floor_tris(q) for q, _ in _others(p, pieces)]
    T = np.concatenate([t for t in T if len(t)]) if any(len(t) for t in T) else np.zeros((0, 3, 3))
    if len(T):
        T = T[(T[:, :, 2].min(1) <= z0 + LEVEL) & (T[:, :, 2].max(1) >= z0 - LEVEL)
              & (T[:, :, 0].max(1) >= S.lo[0] - REACH) & (T[:, :, 0].min(1) <= S.hi[0] + REACH)
              & (T[:, :, 1].max(1) >= S.lo[1] - REACH) & (T[:, :, 1].min(1) <= S.hi[1] + REACH)]
    got = np.zeros(len(w), bool)
    offs = [(0.0, 0.0)] + [(REACH * math.cos(t), REACH * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    for n, (x, y, _) in enumerate(w):
        for ox, oy in offs:
            z = interiors._tri_z(T, x + ox, y + oy) if len(T) else ()
            if any(abs(v - z0) <= LEVEL for v in z):
                got[n] = True
                break
    return float(got.mean())


LID_WORDS = r"chest|trunk|coffer|strongbox|footlocker|lockbox"


def container_faults(p: dict, pieces: list[dict], *, front=None, lid=False) -> list[str]:
    """What stops a person opening a container: a chest's lid has no room to swing (anything of the room standing over
    its top, within its own depth above it), or no long side has standing room (STAND deep, KNEE to HEAD) to open it
    from. Its front is not assumed: either long side will do, as either is where a person may kneel at it."""
    import re
    from tools.places import interiors, shape
    if p.get("kind") != "container" or not p.get("model") or interiors.soft(p):
        return ["no measurable native rigid container"] if front is not None else []
    model = shape.model(p["model"])
    P = np.asarray(model.P, float)
    if not len(P) or (front is not None and not model.mesh):
        return ["unreadable container mesh"] if front is not None else []
    if front is not None and abs(_frame(p)[1][2, 2] - 1.0) >= 0.01:
        return ["authored front requires an upright rigid container"]
    to, lo, hi = _upright(p)
    near = list(_others(p, pieces))
    out = []
    if lid or re.search(LID_WORDS, (p.get("edid") or "") + " " + str(p["model"]), re.I):
        lift = float(min(hi[0] - lo[0], hi[1] - lo[1]))
        for q, Q in near:
            L = to(Q.P)
            k = ((L[:, 0] > lo[0] + 4) & (L[:, 0] < hi[0] - 4) & (L[:, 1] > lo[1] + 4) & (L[:, 1] < hi[1] - 4)
                 & (L[:, 2] > hi[2] + 2) & (L[:, 2] < hi[2] + lift))
            if k.sum() >= 3:
                out.append(f"its lid cannot open: {q['id']} stands over it")
                break
    long_x = (hi[0] - lo[0]) >= (hi[1] - lo[1])
    clear = []
    sides = ("+y", "-y") if long_x else ("+x", "-x")
    if front is not None and front not in sides:
        return out + ["authored front is not a screened long side"]
    for sgn in (1, -1):
        if long_x:
            edge = hi[1] if sgn > 0 else lo[1]
            spot, half = np.array([(lo[0] + hi[0]) / 2, edge + sgn * (2 + STAND / 2)]), (WIDE, STAND / 2)
        else:
            edge = hi[0] if sgn > 0 else lo[0]
            spot, half = np.array([edge + sgn * (2 + STAND / 2), (lo[1] + hi[1]) / 2]), (STAND / 2, WIDE)
        by = None
        for q, Q in near:
            if q.get("kind") == "door" and _swings_over(q, Q, p, spot, half):
                by = q["id"]
                break
            L = to(Q.P)
            k = ((np.abs(L[:, 0] - spot[0]) < half[0]) & (np.abs(L[:, 1] - spot[1]) < half[1])
                 & (L[:, 2] > lo[2] + KNEE) & (L[:, 2] < lo[2] + HEAD))
            if k.sum() >= 3:
                by = q["id"]
                break
        clear.append(by)
    if front is not None:
        by = clear[sides.index(front)]
        if by:
            out.append(f"authored front {front} is blocked by {by}")
    elif all(clear):
        out.append(f"no side to open it from: {clear[0]} and {clear[1]} stand at its two long sides")
    return out


def faults(p: dict, pieces: list[dict]) -> list[str]:
    """What stops a person using p, in words; [] when it can be used (or has no markers to judge by)."""
    if p.get("kind") == "container":
        return container_faults(p, pieces)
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
        out.append(f"only {h:.0%} of its footprint has floor under it at its own height (it hangs off an edge or "
                   f"lies over a stair)")
    return out



def kit_marker_faults(p: dict, pieces: list[dict], kind: int, required: list[int]) -> list[str]:
    """Strict kit-only screen for every intended sit/sleep marker.

    Indices are the zero-based order in the measured NIF, not an ordinal
    among only the markers of one kind. The base's enabled-marker flags
    and animation/motion still need independent record and engine checks.
    """
    from tools.places import shape
    marks = markers(p.get("model"))
    if (not p.get("model") or not shape.model(p["model"]).mesh or not len(shape.model(p["model"]).P) or not required
            or len(required) != len(set(required)) or kind not in (SIT, SLEEP)
            or any(type(i) is not int or i < 0 or i >= len(marks) or marks[i][4] != kind for i in required)):
        return ["missing, invalid or unmeasurable required marker"]
    out = []
    es = entries(p, pieces, indexed=True)
    for i in required:
        if not any(r["marker"] == i and r["clear"] for r in es):
            out.append(f"marker {i} has no screened clear entry")
    if kind == SLEEP:
        d, by = use_space(p, pieces)
        if d > DEPTH:
            out.append(f"{by} intrudes into sleeping space ({d:.1f})")
    h = held(p, pieces)
    if h < HELD:
        out.append(f"only {h:.0%} of furniture footprint held")
    return out
