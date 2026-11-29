"""A kit piece's place on its kit's grid, measured from its rendered geometry: where its openings are (the sides a
neighbour continues it), the grid's phase against the piece's origin, the grid cells it covers and its pivot.

    python3 -m tools.places.kit <mesh path>... [--module 128] [--json] [--corner x,y --heading deg]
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


def main(argv: list[str] | None = None) -> int:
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
