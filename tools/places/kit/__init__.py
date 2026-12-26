"""A kit piece's place on its kit's grid, measured from its rendered geometry: where its openings are (the sides a
neighbour continues it), the grid's phase against the piece's origin, the grid cells it covers and its pivot.

    python3 -m tools.places.kit <mesh path>... [--module 128] [--json] [--corner x,y --heading deg]
    python3 -m tools.places.kit faces <mesh path>... [--json]   (an outdoor piece: size, tops, sides, collision; faces.py)
    python3 -m tools.places.kit gaps|map ...                   (a room's walking islands and what lies between them; its floor and walls drawn in letters: plan.py)
        with --corner: where each piece goes with its first cell's corner there (in the room's units) and that heading,
        and the world side and plane of each opening; e.g. meshes\\dungeons\\imperial\\smallhall\\imphall2way01.nif (resolved as the game resolves it, loose then archives)

Two pieces join when an opening of one faces an opening of the other on the same grid line: the second piece's
origin is its cell corner plus its pivot, turned by a quarter turn at a time. Measured this way Skyrim's own kits sit
on a 128-unit grid (Imperial and Nordic halls and rooms), shifted where the game needs by multiples of 16.

The method is SkyrimDungeonPlanner's (dickeyf, GPL-3.0: its files kit_geometry.py and 04-catalogue.md in that repository),
ported onto our nifdump geometry: vertices welded by position (0.1 unit) so UV seams do not split the surface; an
open edge is an edge of one triangle only; an opening is a plane near a side of the bounds whose vertices span floor
to ceiling (200 units or more), lie on open edges (10% or more), and are at least 64 wide at the floor.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from dataclasses import asdict, dataclass

import numpy as np

PLANE_TOL = 1.0
EDGE_TOL = 6.0
GRID_TOL = 4.0
MIN_OPEN_VERTS = 20
MIN_OPEN_HEIGHT = 200.0
MIN_RIM_SHARE = 0.1
MIN_OPEN_WIDTH = 64.0
WELD = 0.1


@dataclass
class Opening:
    dir: str          # +X, -X, +Y, -Y: the side of the piece it opens on
    plane: float      # its coordinate on that axis, piece space
    span: tuple       # its extent along the other axis at floor level
    z: tuple          # floor to top of its rim


def geometry(head: dict) -> tuple[np.ndarray, np.ndarray]:
    """Every drawn solid shape's vertices in piece space (each shape's transform applied) and its triangles."""
    from tools.places.assets.nifglb import drawable
    vs, ts, base = [], [], 0
    for s in drawable(head):
        if s.get("alpha"):
            continue  # decals and grime: not structure
        m = np.asarray(s.get("m") or [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], float).reshape(3, 4)
        vs.append(s["P"].astype(float) @ m[:, :3].T + m[:, 3])
        ts.append(s["I"].astype(np.int64) + base)
        base += len(s["P"])
    if not vs:
        raise ValueError("no solid geometry")
    return np.vstack(vs), np.vstack(ts)


def rim_mask(v: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Per vertex: it lies on an open edge (an edge used by one triangle), after welding by position."""
    _, first, weld = np.unique(np.round(v / WELD).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    weld = weld.reshape(-1)
    wt = weld[t]
    e = np.sort(np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]]), axis=1)
    uniq, n = np.unique(e, axis=0, return_counts=True)
    on = np.zeros(len(first), bool)
    on[uniq[n == 1].reshape(-1)] = True
    return on[weld]


def openings(v: np.ndarray, rim: np.ndarray) -> list[Opening]:
    lo, hi = v.min(0), v.max(0)
    out = []
    for axis, label in ((0, "X"), (1, "Y")):
        other = 1 - axis
        for sign, edge in (("-", lo[axis]), ("+", hi[axis])):
            near = v[np.abs(v[:, axis] - edge) <= EDGE_TOL]
            if len(near) < MIN_OPEN_VERTS:
                continue
            for plane, count in sorted(Counter(np.round(near[:, axis] * 2) / 2).items(), key=lambda pc: abs(pc[0] - edge)):
                if count < MIN_OPEN_VERTS:
                    continue
                mask = np.abs(v[:, axis] - plane) < PLANE_TOL
                on = v[mask]
                z0, z1 = float(on[:, 2].min()), float(on[:, 2].max())
                if z1 - z0 < MIN_OPEN_HEIGHT:
                    continue
                r = int(rim[mask].sum())
                if r < MIN_OPEN_VERTS or r / len(on) < MIN_RIM_SHARE:
                    continue
                low = on[on[:, 2] < z0 + 60]
                if np.ptp(low[:, other]) >= MIN_OPEN_WIDTH:
                    out.append(Opening(f"{sign}{label}", float(plane),
                                       (round(float(low[:, other].min()), 1), round(float(low[:, other].max()), 1)),
                                       (round(z0, 1), round(z1, 1))))
                break
    return out


def phase(planes: list[float], module: float) -> tuple[float, bool]:
    """The grid lines' offset from the origin on one axis, in [0, module), and whether every opening agrees."""
    if not planes:
        return 0.0, True
    p = planes[0] % module
    ok = all(abs(((q - p + module / 2) % module) - module / 2) <= GRID_TOL for q in planes)
    return (0.0 if min(p, module - p) <= GRID_TOL else round(p, 1)), ok


def cells(lo: float, hi: float, module: float) -> list[int]:
    """Grid cells [c*module, (c+1)*module) that [lo, hi] overlaps by more than a quarter module."""
    first, last = int(np.floor(lo / module)), int(np.floor((hi - 1e-6) / module))
    got = [c for c in range(first, last + 1) if min(hi, (c + 1) * module) - max(lo, c * module) > module / 4]
    return got or [first]


def measure(nif: bytes, module: float = 128.0) -> dict:
    from tools.places.assets.nifglb import dump
    v, t = geometry(dump(nif))
    ops = openings(v, rim_mask(v, t))
    lo, hi = v.min(0), v.max(0)
    ph, cx, cy, agree = [], [], [], True
    for axis, out in ((0, cx), (1, cy)):
        p, ok = phase([o.plane for o in ops if o.dir[1] == "XY"[axis]], module)
        agree &= ok
        ph.append(p)
        out += cells(lo[axis] - p, hi[axis] - p, module)
    corner = [min(cx) * module + ph[0], min(cy) * module + ph[1]]
    return {"module": module, "openings": [asdict(o) for o in ops], "phase": ph, "phase_agrees": agree,
            "cells": [len(cx), len(cy)], "pivot": [round(-corner[0], 1), round(-corner[1], 1)],
            "bounds": [[round(float(x), 1) for x in lo], [round(float(x), 1) for x in hi]]}


def turn(xy, heading: float) -> tuple[float, float]:
    """A model-space (x, y) in world axes for a piece at a compass heading in degrees: Rz(-heading), clockwise from
    above, as the studio and the game turn a reference (docs/design/place-studio.md, rotations)."""
    a = -np.radians(heading)
    x, y = xy
    return (round(float(x * np.cos(a) - y * np.sin(a)), 3), round(float(x * np.sin(a) + y * np.cos(a)), 3))


def placed(k: dict, corner: tuple[float, float], heading: float, z: float = 0.0) -> dict:
    """A measured piece laid with its first cell's corner at `corner`: its position, and each opening's world side and
    the world coordinate of its plane, so two pieces join where their planes meet with opposite sides."""
    px, py = turn(k["pivot"], heading)
    pos = (corner[0] + px, corner[1] + py)
    sides = []
    for o in k["openings"]:
        axis = 0 if o["dir"][1] == "X" else 1
        n = [0.0, 0.0]
        n[axis] = 1.0 if o["dir"][0] == "+" else -1.0
        p = [0.0, 0.0]
        p[axis] = o["plane"]
        wn, wp = turn(n, heading), turn(p, heading)
        waxis = 0 if abs(wn[0]) > 0.5 else 1
        ends = []
        for s in o["span"]:
            q = [0.0, 0.0]
            q[axis], q[1 - axis] = o["plane"], s
            ends.append(pos[1 - waxis] + turn(q, heading)[1 - waxis])
        sides.append({"dir": ("+" if wn[waxis] > 0 else "-") + "XY"[waxis], "plane": round(pos[waxis] + wp[waxis], 1),
                      "span": [round(min(ends), 1), round(max(ends), 1)], "floor": round(z + o["z"][0], 1)})
    return {"pos": [round(float(pos[0]), 1), round(float(pos[1]), 1)], "heading": heading, "openings": sides}


def placed_at(k: dict, pos, heading: float) -> dict:
    """placed() for a piece given by its reference's position [x, y, z] (as a cell or a place file holds it)."""
    px, py = turn(k["pivot"], heading)
    return placed(k, (pos[0] - px, pos[1] - py), heading, pos[2] if len(pos) > 2 else 0.0)


def unjoined(layout: list[dict], tol: float = GRID_TOL) -> list[tuple[int, dict]]:
    """Every opening of a laid room (pieces from placed()) that no other piece's opening meets: the opposite side, the
    same plane, overlapping spans and the same floor. Each is a hole into the void until a piece closes it."""
    out = []
    for i, a in enumerate(layout):
        for o in a["openings"]:
            opp = ("-" if o["dir"][0] == "+" else "+") + o["dir"][1]
            if not any(j != i and p["dir"] == opp and abs(p["plane"] - o["plane"]) <= tol
                       and min(p["span"][1], o["span"][1]) - max(p["span"][0], o["span"][0]) > tol
                       and abs(p["floor"] - o["floor"]) <= 2 * tol
                       for j, b in enumerate(layout) for p in b["openings"]):
                out.append((i, o))
    return out


LEAK_DIRS = 64        # rays cast from each point (a Fibonacci sphere)
LEAK_STEP = 128.0     # floor points one per this square
LEAK_EYE = 96.0       # how far over the floor a point stands
LEAK_REACH = 8192.0   # a ray that meets nothing this far has left the room


def world_tris(v: np.ndarray, t: np.ndarray, pos, rot_z: float, scale: float = 1.0) -> np.ndarray:
    """A piece's triangles (n, 3, 3) in the room: turned by its reference's z rotation (radians, as a place row holds
    it; clockwise from above), scaled and moved to its position."""
    c, s = np.cos(-rot_z), np.sin(-rot_z)
    R = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    W = (v * scale) @ R.T + np.asarray(pos, float)[:3]
    return W[t]


def floor_points(tris: np.ndarray, step: float = LEAK_STEP, eye: float = LEAK_EYE) -> np.ndarray:
    """Points a player stands at: on the lowest upward-facing surface of each `step` square, `eye` over it."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    n = np.cross(b - a, c - a)
    ln = np.linalg.norm(n, axis=1)
    up = (ln > 1e-6) & (n[:, 2] / np.maximum(ln, 1e-9) > 0.85)
    best: dict = {}
    for a, b, c in tris[up]:   # each square's middle, where an upward face lies under it
        lo, hi = np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)
        for i in range(int(np.floor(lo[0] / step)), int(np.floor(hi[0] / step)) + 1):
            for j in range(int(np.floor(lo[1] / step)), int(np.floor(hi[1] / step)) + 1):
                x, y = (i + 0.5) * step, (j + 0.5) * step
                d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(d) < 1e-9:
                    continue
                l1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
                l2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
                if min(l1, l2, 1 - l1 - l2) < -1e-6:
                    continue
                z = l1 * a[2] + l2 * b[2] + (1 - l1 - l2) * c[2]
                if (i, j) not in best or z < best[(i, j)][2]:
                    best[(i, j)] = (x, y, z)
    return np.array([[x, y, z + eye] for x, y, z in best.values()]).reshape(-1, 3)


def _dirs(n: int) -> np.ndarray:
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], axis=1)


def _hits(o: np.ndarray, D: np.ndarray, tris: np.ndarray, reach: float) -> np.ndarray:
    """For rays from o along each of D: whether any triangle (either face) lies within reach."""
    return np.isfinite(_dist(o, D, tris, reach))


def _dist(o: np.ndarray, D: np.ndarray, tris: np.ndarray, reach: float) -> np.ndarray:
    """For rays from o along each of D: the distance to the nearest triangle (either face) within reach, else inf."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    e1, e2 = b - a, c - a
    out = np.full(len(D), np.inf)
    for i, d in enumerate(D):
        p = np.cross(d, e2)
        det = np.einsum("ij,ij->i", e1, p)
        ok = np.abs(det) > 1e-9
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        s = o - a
        u = np.einsum("ij,ij->i", s, p) * inv
        q = np.cross(s, e1)
        w = (q @ d) * inv
        tt = np.einsum("ij,ij->i", e2, q) * inv
        hit = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (tt > 1e-3) & (tt < reach)
        if hit.any():
            out[i] = float(tt[hit].min())
    return out


ROUND = np.array([[np.cos(a), np.sin(a), 0.0] for a in np.arange(8) * np.pi / 4])
CLEAR = 32.0     # a floor point nearer a wall than this stands in or against it: not where a player's eye is


def in_room(o: np.ndarray, tris: np.ndarray) -> bool:
    """Whether a point stands where a player stands: every way round it a wall, none nearer than CLEAR (a point inside
    a wall's thickness or on a trim sees out of the room's back faces and is no leak)."""
    d = _dist(o, ROUND, tris, LEAK_REACH)
    return bool(np.all(d >= CLEAR))


def leaks(tris: np.ndarray, points: np.ndarray | None = None, n: int = LEAK_DIRS,
          reach: float = LEAK_REACH) -> list[dict]:
    """Where a room laid from kit pieces is not sealed: rays cast in every direction from points a player stands at
    (by default on its floors) that meet no geometry, each {at, dirs: the leaking directions}. A room is closed when
    the list is empty; `unjoined` proves openings meet, this proves the eye sees no void."""
    pts = [p for p in floor_points(tris) if in_room(p, tris)] if points is None else np.asarray(points, float)
    D = _dirs(n)
    out = []
    for o in pts:
        miss = ~_hits(o, D, tris, reach)
        if miss.any():
            out.append({"at": [round(float(x), 1) for x in o], "dirs": [[round(float(x), 2) for x in d] for d in D[miss]]})
    return out


def room_tris(place_id: str, space: str, kinds=("static", "building", "door")) -> np.ndarray:
    """Every structural piece of a room made new or grown (the place's room as its draft bundle composes it: the kept
    source refs and ours), in the room, from its rendered geometry."""
    from tools.places import draft_bundle
    from tools.places.assets.nifglb import dump
    from tools.places.assets.resolve import default, norm
    from tools.places.draft import io
    pdir = io.PLACES / place_id / "spaces" / space
    info = json.loads((pdir / "space.json").read_text())
    rows = io.read_jsonl(pdir / "refs.jsonl")
    if info.get("copy_of"):
        place = json.loads((io.PLACES / place_id / "place.json").read_text())
        src = io.BUNDLES / f"src.{place['source_id']}"
        rows = draft_bundle.copy_space(info, rows, draft_bundle.copy_src(info, src))
    rows = [r for r in rows if not r.get("removed") and r.get("pos") and r.get("kind") in kinds]
    bases = io.catalogue_bases({r["base"] for r in rows})
    res, got, cache = default(), [], {}
    for r in rows:
        m = (bases.get(r["base"]) or {}).get("model")
        if not m:
            continue
        if m not in cache:
            b = res.read(norm(m, "meshes"))
            try:
                cache[m] = geometry(dump(b)) if b else None
            except ValueError:
                cache[m] = None
        if cache[m] is None:
            continue
        rot = (r.get("rot") or [0, 0, 0])[2]
        got.append(world_tris(*cache[m], r["pos"], float(rot), float(r.get("scale") or 1.0)))
    return np.concatenate(got) if got else np.zeros((0, 3, 3))


def room_rows(place_id: str, space: str) -> list[dict]:
    """A room's refs as the build meshes them (the draft bundle's composition: kept source refs and ours)."""
    return as_meshed(rows_of(place_id, space))


def rows_of(place_id: str, space: str) -> list[dict]:
    """A room's rows as its files hold them, a copied room's source rows among them."""
    from tools.places import draft_bundle
    from tools.places.draft import io
    pdir = io.PLACES / place_id / "spaces" / space
    info = json.loads((pdir / "space.json").read_text())
    rows = io.read_jsonl(pdir / "refs.jsonl")
    if info.get("copy_of"):
        place = json.loads((io.PLACES / place_id / "place.json").read_text())
        rows = draft_bundle.copy_space(info, rows, draft_bundle.copy_src(info, io.BUNDLES / f"src.{place['source_id']}"))
    return rows


def as_meshed(rows: list[dict]) -> list[dict]:
    """Those of a room's rows the walking mesh is cut from."""
    return [dict(r, fk=r["id"], rot=r.get("rot") or [0.0, 0.0, 0.0], scale=r.get("scale", 1.0)) for r in rows
            if not r.get("removed") and r.get("pos") and not r.get("disabled")
            and r.get("kind") not in ("marker", "light", "door", "actor")]


def islands(verts: list, tris: list) -> list[dict]:
    """A walking mesh's islands (triangles sharing an edge), largest first: {tris, lo, hi}."""
    groups: dict = {}
    for i, c in enumerate(_components(tris)):
        groups.setdefault(c, []).append(i)
    V = np.asarray(verts, float)
    out = []
    for ts in groups.values():
        P = V[np.asarray([tris[i] for i in ts]).ravel()]
        out.append({"tris": len(ts), "lo": P.min(0).round(1).tolist(), "hi": P.max(0).round(1).tolist()})
    return sorted(out, key=lambda g: -g["tris"])


def room_walk(place_id: str, space: str, points: list) -> dict:
    """The room's walking mesh as the build makes it (build.recast_refs over its collision, stairs as ramps), before
    any build: its islands, and the island under each point (an arrival): one island holding every point is a room
    walkable end to end."""
    import tempfile
    from pathlib import Path
    from tools.places import build
    from tools.places.draft import io
    (io.BUNDLES.parent / "tmp").mkdir(parents=True, exist_ok=True)     # a fresh worktree's out/ has none yet
    with tempfile.TemporaryDirectory(dir=io.BUNDLES.parent / "tmp") as work:
        V, T = build.recast_refs(room_rows(place_id, space), Path(work), space, ground=True, ramps=True)
    isl = islands(V, T)
    Va = np.asarray(V, float)
    comp = _components(T)
    where = []
    for p in points:     # each point's island: the triangle under it in plan, nearest in height (within 96)
        best = None
        for i, t in enumerate(T):
            a, b, c = Va[t[0]], Va[t[1]], Va[t[2]]
            d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(d) < 1e-9:
                continue
            l1 = ((b[1] - c[1]) * (p[0] - c[0]) + (c[0] - b[0]) * (p[1] - c[1])) / d
            l2 = ((c[1] - a[1]) * (p[0] - c[0]) + (a[0] - c[0]) * (p[1] - c[1])) / d
            if min(l1, l2, 1 - l1 - l2) < -0.02:
                continue
            z = l1 * a[2] + l2 * b[2] + (1 - l1 - l2) * c[2]
            if abs(z - p[2]) <= 96 and (best is None or abs(z - p[2]) < best[0]):
                best = (abs(z - p[2]), comp[i])
        where.append(None if best is None else best[1])
    sizes: dict = {}
    for c in comp:
        sizes[c] = sizes.get(c, 0) + 1
    return {"triangles": len(T), "islands": isl, "points": [{"at": list(p), "island_tris": sizes.get(w)} for p, w in
                                                             zip(points, where)],
            "one": len(set(where)) == 1 and None not in where}


REACH, STOREY = 96.0, 64.0   # a person gets into a bed or seat from this near it in plan, on its own floor (people_mesh)


def _near(p, tris: np.ndarray) -> float:
    """The least plan distance from p to the triangles on its own floor, over points spread on each."""
    w = np.array([[i, j, 6 - i - j] for i in range(7) for j in range(7 - i)], float) / 6
    Q = np.einsum("wk,tkc->twc", w, tris).reshape(-1, 3)
    Q = Q[np.abs(Q[:, 2] - p[2]) <= STOREY]
    return float(np.hypot(*(Q[:, :2] - np.asarray(p[:2], float)).T).min()) if len(Q) else np.inf


def _one_walk(verts: list, tris: list, joins=()) -> np.ndarray:
    """Which walk each triangle belongs to: its island, islands that a `join` row (a pair of points) bridges being one."""
    comp, P = np.asarray(_components(tris)), np.asarray(verts, float)[np.asarray(tris, int)]
    for a, b in joins:
        i, j = (min(set(comp.tolist()), key=lambda c: _near(p, P[comp == c])) for p in (a, b))
        comp = np.where(comp == j, i, comp)
    return comp


def off_the_mesh(verts: list, tris: list, arrivals: list, stands: list[tuple[str, list]], joins=()) -> list[str]:
    """The names in `stands` (name, point) with no triangle of the arrivals' own island within REACH in plan on their
    floor: what a room's furniture has shut off from its ways in."""
    V, T = np.asarray(verts, float), np.asarray(tris, int)
    if not len(T):
        return [n for n, _ in stands]
    comp = _one_walk(verts, tris, joins)
    P = V[T]
    def near(p, k):
        return _near(p, P[k])
    ids = sorted(set(comp.tolist()))
    main = {min(ids, key=lambda c: near(p, comp == c)) for p in arrivals}
    on = np.isin(comp, list(main))
    return [n for n, p in stands if near(p, on) > REACH]


GAP, STEP_UP = 200.0, 48.0   # two islands of a room are one walk where a body passes between edges this near, in plan and in height
BODY = [(h, o) for h in (24.0, 60.0, 100.0) for o in (-10.0, 0.0, 10.0)]   # what of a person must pass: heights over the floor, to each side


def passes(a, b, tris: np.ndarray, step: float = 12.0) -> bool:
    """Whether a person walks straight from a to b: floor under every step, no higher from one to the next than a stair's
    tread, and nothing solid across the body."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    run = float(np.hypot(*(b - a)[:2]))
    lo, hi = np.minimum(a, b) - 24.0, np.maximum(a, b) + 24.0
    tris = tris[np.all(tris[:, :, :2].min(1) <= hi[:2], axis=1) & np.all(tris[:, :, :2].max(1) >= lo[:2], axis=1)]
    if run < 1e-6:
        return abs(b[2] - a[2]) <= 24.0
    d = np.array([*(b - a)[:2] / run, 0.0])
    side = np.array([-d[1], d[0], 0.0])
    n = max(1, int(np.ceil(run / step)))
    z, feet = a[2], []
    for i in range(n + 1):
        p = a + (b - a) * i / n
        t = _dist(np.array([p[0], p[1], max(z, p[2]) + 40.0]), np.array([[0.0, 0.0, -1.0]]), tris, 100.0)[0]
        if not np.isfinite(t) or abs(max(z, p[2]) + 40.0 - t - z) > 24.0 + (24.0 if i == 0 else 0.0):
            return False
        z = max(z, p[2]) + 40.0 - t
        feet.append(np.array([p[0], p[1], z]))
    for p, q in zip(feet, feet[1:]):
        v = q - p
        L = float(np.linalg.norm(v))
        if any(_hits(p + np.array([0, 0, h]) + side * o, (v / L)[None], tris, L) for h, o in BODY):
            return False
    return True


def links(verts: list, tris: list, solid: np.ndarray, want: set, home: set, comp=None) -> list[tuple[list, list]]:
    """The fewest, shortest walks over the gaps between a mesh's islands that take a person from `home` to each island of
    `want` (component numbers of `_components`): each (point on one island's open edge, point on the next one's)."""
    import heapq
    V, comp = np.asarray(verts, float), _components(tris) if comp is None else comp
    seen: Counter = Counter(tuple(sorted(e)) for t in tris for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])))
    edge: dict = {}
    for t, k in zip(tris, comp):
        for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            if seen[tuple(sorted(e))] == 1:
                n = max(2, int(np.linalg.norm(V[e[1]] - V[e[0]]) // 12) + 1)
                edge.setdefault(k, []).append(V[e[0]] + (V[e[1]] - V[e[0]]) * np.linspace(0, 1, n)[:, None])
    edge = {k: np.concatenate(v) for k, v in edge.items()}
    link: dict = {}

    def between(i, j):
        if (i, j) not in link:
            D = edge[j][None] - edge[i][:, None]
            far = np.hypot(D[..., 0], D[..., 1])
            far[(far > GAP) | (np.abs(D[..., 2]) > STEP_UP)] = np.inf
            got = None
            for f in np.argsort(far, axis=None)[:1500]:
                a, b = np.unravel_index(f, far.shape)
                if not np.isfinite(far[a, b]):
                    break
                if passes(edge[i][a], edge[j][b], solid):
                    got = (float(far[a, b]), edge[i][a].tolist(), edge[j][b].tolist())
                    break
            link[i, j] = got
            link[j, i] = got and (got[0], got[2], got[1])
        return link[i, j]
    out, home = [], set(home)
    for w in sorted(want - home):
        heap, best = [(0.0, h, ()) for h in sorted(home)], set()
        while heap:
            c, k, path = heapq.heappop(heap)
            if k in best:
                continue
            best.add(k)
            if k == w:
                out += [link[p] for p in path]
                home |= {k for p in path for k in p}
                break
            for j in edge:
                if j not in best and (g := between(k, j)):
                    heapq.heappush(heap, (c + g[0], j, (*path, (k, j))))
    return [(a, b) for _, a, b in out]


def bridge(place_id: str, space: str, write: bool = False) -> list[str]:
    """The walks a person makes in a room that its mesh leaves open (a narrow doorway, a stair's foot), found on the room's
    own triangles and written as `join` rows of the place's walk.jsonl (walknav) with `write`."""
    from tools.places.draft import io
    V, T, arrivals, stands, _ = _meshed(place_id, space)
    P, comp = np.asarray(V, float)[np.asarray(T, int)], _one_walk(V, T, _joins(place_id, space))
    ids = sorted(set(comp.tolist()))
    home = {min(ids, key=lambda c: _near(p, P[comp == c])) for p in arrivals}
    want = {min(ids, key=lambda c: _near(p, P[comp == c])) for n, p in stands
            if min((_near(p, P[comp == c]) for c in home), default=np.inf) > REACH}
    solid = room_tris(place_id, space, ("static", "building", "furniture", "container"))
    got = links(V, T, solid, want, home, comp.tolist())
    f = io.PLACES / place_id / "walk.jsonl"
    rows = io.read_jsonl(f) if f.is_file() else []
    k = 1 + sum(str(r["id"]).startswith(f"{place_id}.{space}.walk.gap-") for r in rows)
    new = [{"by": "agent", "id": f"{place_id}.{space}.walk.gap-{k + i}", "kind": "join",
            "note": "a person walks through here, measured on the room's triangles; the mesher left it open",
            "points": [[round(x) for x in a], [round(x) for x in b]], "gap": round(max(96.0, math.dist(a[:2], b[:2]) + 48)),
            "space": space} for i, (a, b) in enumerate(got)]
    if write and new:
        io.write_jsonl(f, sorted(rows + new, key=lambda r: r["id"]))
    return [f"{space}: {r['points'][0]} to {r['points'][1]}" for r in new]


def in_the_way(things: list[str], open_without) -> list[str]:
    """The fewest of `things` that, taken away together, open what is shut: `open_without(set of names)` says whether it
    opens. Halves are put back while it stays open without the rest. Nothing where taking all away does not open it."""
    if not things or not open_without(set(things)):
        return []
    gone, step = list(things), max(1, len(things) // 2)
    while True:
        k = 0
        while k < len(gone):
            rest = gone[:k] + gone[k + step:]
            if open_without(set(rest)):
                gone = rest
            else:
                k += step
        if step == 1:
            return gone
        step = max(1, step // 2)


def _joins(place_id: str, space: str) -> list[list]:
    """The pairs of points a place's walk.jsonl joins in a room."""
    from tools.places.draft import io
    f = io.PLACES / place_id / "walk.jsonl"
    return [r["points"] for r in (io.read_jsonl(f) if f.is_file() else []) if r["kind"] == "join" and r.get("space") == space]


def _meshed(place_id: str, space: str, gone=frozenset(), rows: list | None = None) -> tuple:
    """A room meshed as the build meshes it, without the refs in `gone`: (corners, triangles, its arrivals, its beds and seats, its rows)."""
    import tempfile
    from pathlib import Path
    from tools.places import build
    from tools.places.draft import io
    (io.BUNDLES.parent / "tmp").mkdir(parents=True, exist_ok=True)
    rows = room_rows(place_id, space) if rows is None else as_meshed(rows)
    arrivals = [d["door"]["to_pos"] for f in sorted((io.PLACES / place_id / "spaces").glob("*/refs.jsonl"))
                for d in io.read_jsonl(f) if (d.get("door") or {}).get("to_space") == space and d["door"].get("to_pos")]
    with tempfile.TemporaryDirectory(dir=io.BUNDLES.parent / "tmp") as work:
        V, T = build.recast_refs([r for r in rows if r["id"] not in gone], Path(work), space, ground=True, ramps=True)
    return V, T, arrivals, [(r["id"], r["pos"]) for r in rows if r.get("kind") == "furniture"], rows


def shut_off(place_id: str, space: str, rows: list, gone=frozenset()) -> list[str]:
    """The beds and seats its ways in do not reach in a room that holds these rows, less `gone`."""
    V, T, arrivals, stands, _ = _meshed(place_id, space, gone, rows)
    return off_the_mesh(V, T, arrivals, [q for q in stands if q[0] not in gone], _joins(place_id, space))


def cut_off(place_id: str, space: str, why: bool = False) -> list[str]:
    """The beds and seats of a room that its ways in do not reach, before any build; `why`: and what stands in the way."""
    V, T, arrivals, stands, rows = _meshed(place_id, space)

    def off(gone=frozenset()) -> list[str]:
        return off_the_mesh(*(_meshed(place_id, space, gone)[:2] if gone else (V, T)), arrivals, stands, _joins(place_id, space))
    shut = off()
    out = [f"{n} is cut off from the room's ways in: a thing by the stair, a doorway or its foot is in the way" for n in shut]
    if why and shut:
        ours = [r["id"] for r in rows if str(r["id"]).startswith("LAY")]           # what a placing run laid; the rest is the shell
        best = len(off(frozenset(ours)))
        if best == len(shut):
            return [*out, "no thing laid in the room shuts it: the room itself does (its shell, its stair or its arrival)"]
        by = {r["id"]: r for r in rows}
        for n in in_the_way(ours, lambda gone: len(off(frozenset(gone))) <= best):
            r = by[n]
            out.append(f"in the way: {n} {r.get('base')} at {[round(v) for v in r['pos']]} ({r.get('why') or r.get('role') or ''})")
        if best:
            out.append(f"{best} stay cut off with every laid thing gone: the room itself shuts them")
    return out


def _components(T: list) -> list:
    par = list(range(len(T)))

    def root(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    edge: dict = {}
    for i, t in enumerate(T):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            k = (min(a, b), max(a, b))
            if k in edge:
                par[root(i)] = root(edge[k])
            else:
                edge[k] = i
    return [root(i) for i in range(len(T))]


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if argv[:1] == ["walk"]:
        ap = argparse.ArgumentParser(prog="tools.places.kit walk")
        ap.add_argument("_")
        ap.add_argument("place")
        ap.add_argument("room")
        ap.add_argument("--join", action="store_true", help="join, in the place's walk.jsonl, what a person walks through and the mesher left open")
        ap.add_argument("--why", action="store_true", help="and the fewest laid things that, moved, would open it")
        ap.add_argument("points", nargs="*", help="x,y,z: each arrival, and a point in each room of the plan; none given: "
                                                  "every bed and seat of the room is judged from its ways in")
        a = ap.parse_args(argv)
        if not a.points:
            if a.join:
                print("\n".join([*(got := bridge(a.place, a.room, write=True)), f"{a.room}: {len(got)} walks joined"]))
                return 0
            off = cut_off(a.place, a.room, a.why)
            n = sum("is cut off" in x for x in off)
            print("\n".join(off + [f"{a.room}: " + (f"{n} beds or seats cut off" if n else "every bed and seat reached")]))
            return int(bool(off))
        got = room_walk(a.place, a.room, [[float(v) for v in p.split(",")] for p in a.points])
        print(f"{a.room}: {got['triangles']} triangles, {len(got['islands'])} islands: "
              + ", ".join(f"{g['tris']} ({g['lo'][:2]}..{g['hi'][:2]})" for g in got["islands"][:6]))
        for p in got["points"]:
            print(f"  {p['at']}: " + (f"on the island of {p['island_tris']} triangles" if p["island_tris"] else "on no mesh"))
        print("walkable end to end" if got["one"] else "NOT one island under every point")
        return 0 if got["one"] else 1
    return _main(argv)


def _main(argv: list[str]) -> int:
    if argv[:1] in (["gaps"], ["map"]):
        from tools.places.kit import plan
        return plan.main(argv)
    if argv[:1] == ["faces"]:
        from tools.places.kit import faces
        return faces.main(argv)
    if argv[:1] == ["leaks"]:
        ap = argparse.ArgumentParser(prog="tools.places.kit leaks")
        ap.add_argument("_")
        ap.add_argument("place")
        ap.add_argument("room")
        a = ap.parse_args(argv)
        found = leaks(room_tris(a.place, a.room))
        for f in found:
            print(f"leak at {f['at']}: {len(f['dirs'])} of {LEAK_DIRS} rays meet nothing (e.g. toward {f['dirs'][0]})")
        print(f"{a.room}: {'sealed' if not found else f'{len(found)} points see the void'}")
        return 1 if found else 0
    return _measure_main(argv)


def _measure_main(argv: list[str] | None = None) -> int:
    from tools.places.assets.resolve import default, norm
    ap = argparse.ArgumentParser(prog="tools.places.kit", description=__doc__.splitlines()[0])
    ap.add_argument("meshes", nargs="+")
    ap.add_argument("--module", type=float, default=128.0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--corner", help="x,y of the piece's first cell's corner")
    ap.add_argument("--heading", type=float, default=0.0)
    a = ap.parse_args(argv)
    r, bad = default(), 0
    for m in a.meshes:
        b = r.read(norm(m, "meshes"))
        if b is None:
            print(f"{m}: not found", file=sys.stderr)
            bad = 1
            continue
        k = measure(b, a.module)
        if a.corner:
            k["placed"] = placed(k, tuple(float(c) for c in a.corner.split(",")), a.heading)
        if a.json:
            print(json.dumps({"mesh": m} | k))
        else:
            ops = " ".join(f"{o['dir']}@{o['plane']:g}" for o in k["openings"]) or "none"
            print(f"{m}: cells {k['cells'][0]}x{k['cells'][1]} pivot {k['pivot']} phase {k['phase']}"
                  f"{'' if k['phase_agrees'] else ' (openings disagree)'} openings {ops}")
            if a.corner:
                pl = k["placed"]
                print(f"  at {pl['pos']} heading {pl['heading']:g}: " + " ".join(f"{o['dir']}@{o['plane']:g}" for o in pl["openings"]))
    return bad


if __name__ == "__main__":
    sys.exit(main())
