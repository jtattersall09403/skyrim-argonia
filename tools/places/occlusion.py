"""Occlusion planes in the open world: right only where closed solid mass holds them whole.

A plane hides everything behind it from the eye, so one that reaches the open air makes things vanish. Skyrim sets
them inside its walls, towers and mountains (measured: docs/design/skyrim-asset-methods.md, 2.9), upright, and at most
45 in any 25 cells. `faults` holds a place's planes to that by rays from the plane through the place's own drawn
triangles and the ground. A row of one: base PLANE, kind "marker", `primitive` as SHAPE gives it."""
from __future__ import annotations

import math

import numpy as np

PLANE = "Skyrim.esm:000017"
UPM = 70.0
STEP = 0.5 * UPM          # a point this often over the rectangle
REACH = 60.0 * UPM        # how far a ray may travel before the place counts as open
RISE = math.radians(35.0)
UPRIGHT = 0.02
MOST = 45                 # in any 5 by 5 cells
CELL = 4096.0


def shape(half_width: float, half_height: float) -> dict:
    """The primitive of a flat plane as Skyrim.esm's own in the open world are written (226 of them read, 2026-12-23):
    a Plane, 1 unit in its thin half extent, white, 0.15."""
    return {"type": "Plane", "bounds": [half_width, 1.0, half_height], "color": [255, 255, 255], "unknown": 0.15}


def directions() -> np.ndarray:
    level = [(math.cos(a), math.sin(a), 0.0) for a in np.arange(16) * math.pi / 8]
    up = [(math.cos(a) * math.cos(RISE), math.sin(a) * math.cos(RISE), math.sin(RISE)) for a in np.arange(8) * math.pi / 4]
    return np.array(level + up)


def points(row: dict) -> tuple[np.ndarray, np.ndarray]:
    """(points over the plane's rectangle in the world, their (along, up) from its middle in metres)."""
    from tools.places import xform
    hx, _, hz = (abs(float(v)) for v in row["primitive"]["bounds"])
    s = float(row.get("scale") or 1.0)
    m = np.asarray(xform.matrix(row["pos"], row.get("rot") or [0, 0, 0], s), float)
    u = np.linspace(-hx, hx, max(2, math.ceil(2 * hx * s / STEP) + 1))
    w = np.linspace(-hz, hz, max(2, math.ceil(2 * hz * s / STEP) + 1))
    U, W = (g.ravel() for g in np.meshgrid(u, w))
    local = np.stack([U, np.zeros_like(U), W], 1)
    return local @ m[:3, :3].T + m[:3, 3], np.stack([U, W], 1) * s / UPM


def _ground_tris(lo, hi, height, step: float = 2 * UPM) -> np.ndarray:
    xs, ys = np.arange(lo[0], hi[0] + step, step), np.arange(lo[1], hi[1] + step, step)
    Z = np.array([[np.nan if (h := height(float(x), float(y))) is None else h for y in ys] for x in xs])
    P = np.stack([*np.meshgrid(xs, ys, indexing="ij"), Z], -1)
    a, b, c, d = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]
    T = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])
    return T[np.isfinite(T).all((1, 2))]


def escape(row: dict, tris: np.ndarray, height=None) -> np.ndarray | None:
    """The first point of the plane (along, up, in metres from its middle) from which a ray gets out, or None."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    P, at = points(row)
    lo, hi = P.min(0) - REACH, P.max(0) + REACH
    T = tris[((tris.max(1) >= lo) & (tris.min(1) <= hi)).all(1)] if len(tris) else tris
    if height is not None:
        T = np.concatenate([T, _ground_tris(lo, hi, height)])
        under = np.array([(h := height(float(x), float(y))) is not None and z < h for x, y, z in P])   # in the earth
        P, at = P[~under], at[~under]
    if not len(P):
        return None
    if not len(T):
        return at[0]
    mid = P.mean(0)                    # the caster works in 32 bits: close to its own middle
    sc = EmbreeScene()
    TriangleMesh(sc, np.ascontiguousarray(T - mid, "f"))
    o = np.ascontiguousarray(P - mid, "f")
    out = np.zeros(len(P), bool)
    for d in directions():
        h = sc.run(o, np.ascontiguousarray(np.tile(d, (len(o), 1)), "f"), output=1)
        out |= (h["geomID"] < 0) | (h["tfar"] > REACH)
    return at[int(np.argmax(out))] if out.any() else None


def faults(rows: list[dict], tris: np.ndarray, height=None) -> list[str]:
    """`rows`: the place's exterior rows whose base is PLANE; `tris`: its built pieces' drawn triangles, doors left
    out (n, 3, 3) in the world; `height(x, y)`: the ground."""
    bad = []
    for r in rows:
        rot = r.get("rot") or [0.0, 0.0, 0.0]
        if not (r.get("primitive") or {}).get("bounds"):
            bad.append(f"{r['id']}: an occlusion plane with no size (`primitive`)")
            continue
        if abs(math.sin(rot[0])) >= UPRIGHT or abs(math.sin(rot[1])) >= UPRIGHT:
            bad.append(f"{r['id']}: an occlusion plane that leans: it stands upright")
            continue
        at = escape(r, tris, height)
        if at is not None:
            bad.append(f"{r['id']}: an occlusion plane reaches the open air at {at[0]:.1f} m along, {at[1]:.1f} m up from its "
                       "middle: only wholly inside closed solid mass")
    if most := crowded(rows):
        bad.append(f"{len(most)} occlusion planes in 25 cells: {MOST} at most, the largest kept")
    return bad


def crowded(rows: list[dict]) -> list[dict]:
    """The rows of the fullest 5 by 5 cells, in their own order, where those are more than MOST; else none."""
    at = [(int(r["pos"][0] // CELL), int(r["pos"][1] // CELL)) for r in rows]
    corners = {(x - a, y - b) for x, y in at for a in range(5) for b in range(5)}
    full = max(([r for r, (x, y) in zip(rows, at) if cx <= x < cx + 5 and cy <= y < cy + 5] for cx, cy in sorted(corners)),
               key=len, default=[])
    return full if len(full) > MOST else []
