"""A kit piece's place on its kit's grid, measured from its rendered geometry: where its openings are (the sides a
neighbour continues it), the grid's phase against the piece's origin, the grid cells it covers and its pivot.

    python3 -m tools.places.kit <mesh path>... [--module 128] [--json] [--corner x,y --heading deg]
    python3 -m tools.places.kit faces <mesh path>... [--json]   (an outdoor piece: size, tops, sides, collision; faces.py)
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


def room_tris(place_id: str, space: str) -> np.ndarray:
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
    rows = [r for r in rows if not r.get("removed") and r.get("pos") and r.get("kind") in ("static", "building", "door")]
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
    from tools.places import draft_bundle
    from tools.places.draft import io
    pdir = io.PLACES / place_id / "spaces" / space
    info = json.loads((pdir / "space.json").read_text())
    rows = io.read_jsonl(pdir / "refs.jsonl")
    if info.get("copy_of"):
        place = json.loads((io.PLACES / place_id / "place.json").read_text())
        rows = draft_bundle.copy_space(info, rows, draft_bundle.copy_src(info, io.BUNDLES / f"src.{place['source_id']}"))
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


def off_the_mesh(verts: list, tris: list, arrivals: list, stands: list[tuple[str, list]]) -> list[str]:
    """The names in `stands` (name, point) with no triangle of the arrivals' own island within REACH in plan on their
    floor: what a room's furniture has shut off from its ways in."""
    V, T = np.asarray(verts, float), np.asarray(tris, int)
    if not len(T):
        return [n for n, _ in stands]
    comp = np.asarray(_components(tris))
    P = V[T]
    def near(p, k):
        """The least plan distance from p to the triangles `k`, over points spread on each."""
        w = np.array([[i, j, 6 - i - j] for i in range(7) for j in range(7 - i)], float) / 6
        Q = np.einsum("wk,tkc->twc", w, P[k]).reshape(-1, 3)
        Q = Q[np.abs(Q[:, 2] - p[2]) <= STOREY]
        return float(np.hypot(*(Q[:, :2] - np.asarray(p[:2], float)).T).min()) if len(Q) else np.inf
    ids = sorted(set(comp.tolist()))
    main = {min(ids, key=lambda c: near(p, comp == c)) for p in arrivals}
    on = np.isin(comp, list(main))
    return [n for n, p in stands if near(p, on) > REACH]


def cut_off(place_id: str, space: str) -> list[str]:
    """The beds and seats of a room that its ways in do not reach, before any build."""
    import tempfile
    from pathlib import Path
    from tools.places import build
    from tools.places.draft import io
    (io.BUNDLES.parent / "tmp").mkdir(parents=True, exist_ok=True)
    rows = room_rows(place_id, space)
    arrivals = [d["door"]["to_pos"] for f in sorted((io.PLACES / place_id / "spaces").glob("*/refs.jsonl"))
                for d in io.read_jsonl(f) if (d.get("door") or {}).get("to_space") == space and d["door"].get("to_pos")]
    with tempfile.TemporaryDirectory(dir=io.BUNDLES.parent / "tmp") as work:
        V, T = build.recast_refs(rows, Path(work), space, ground=True, ramps=True)
    return [f"{n} is cut off from the room's ways in: a thing by the stair, a doorway or its foot is in the way"
            for n in off_the_mesh(V, T, arrivals, [(r["id"], r["pos"]) for r in rows if r.get("kind") == "furniture"])]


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
        ap.add_argument("points", nargs="*", help="x,y,z: each arrival, and a point in each room of the plan; none given: "
                                                  "every bed and seat of the room is judged from its ways in")
        a = ap.parse_args(argv)
        if not a.points:
            off = cut_off(a.place, a.room)
            print("\n".join(off + [f"{a.room}: " + (f"{len(off)} beds or seats cut off" if off else "every bed and seat reached")]))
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
