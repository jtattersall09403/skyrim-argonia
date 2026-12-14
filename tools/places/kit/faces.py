"""An outdoor kit piece measured from its real triangles: its size, where its origin sits in it, the heights of its
level tops (where a person or the next piece stands), each side seen from outside (finished, an open back drawn only
from inside, or see-through), whether it carries collision and which textures it draws.

    python3 -m tools.places.kit faces <mesh path>... [--json]

A side is judged by rays cast square onto it from outside on a grid over the side's rectangle: the first triangle met
is `finished` when its face looks back at the ray (by the mesh's vertex normals, else its winding), `back` when the ray
meets a face from behind (an open back: the game draws nothing there, the player sees through to what is behind), and
`miss` when nothing is met (a gap in the outline: stepped or open pieces miss on purpose). Every number is in game
units (70 = 1 m).
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np

SIDES = {"+X": (0, 1), "-X": (0, -1), "+Y": (1, 1), "-Y": (1, -1), "+Z": (2, 1), "-Z": (2, -1)}
GRID = 12          # rays per side along each axis
TOP_MIN_AREA = 2500.0  # a level top smaller than this (half a metre square) is a trim, not a standing surface


def _facing(head: dict) -> tuple[np.ndarray, np.ndarray]:
    """Triangles (n, 3, 3) and, for each, its outward normal: the cross product, flipped where the vertex normals
    say the face looks the other way."""
    from tools.places.assets.nifglb import drawable
    T, N = [], []
    for s in drawable(head):
        if s.get("alpha"):
            continue
        m = np.asarray(s.get("m") or [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0], float).reshape(3, 4)
        P = s["P"].astype(float) @ m[:, :3].T + m[:, 3]
        I = s["I"].astype(np.int64)
        tri = P[I]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        if s.get("N") is not None:
            vn = s["N"].astype(float) @ m[:, :3].T
            agree = np.einsum("ij,ij->i", n, vn[I].sum(1))
            n = np.where((agree < 0)[:, None], -n, n)
        T.append(tri)
        N.append(n)
    if not T:
        raise ValueError("no solid geometry")
    return np.vstack(T), np.vstack(N)


def _first(o: np.ndarray, d: np.ndarray, tris: np.ndarray) -> int:
    """Index of the nearest triangle (either face) a ray from o along d meets, or -1."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    e1, e2 = b - a, c - a
    p = np.cross(d, e2)
    det = np.einsum("ij,ij->i", e1, p)
    ok = np.abs(det) > 1e-9
    inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
    s = o - a
    u = np.einsum("ij,ij->i", s, p) * inv
    q = np.cross(s, e1)
    w = (q @ d) * inv
    t = np.einsum("ij,ij->i", e2, q) * inv
    hit = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 1e-3)
    if not hit.any():
        return -1
    i = np.flatnonzero(hit)
    return int(i[np.argmin(t[i])])


def sides(tris: np.ndarray, normals: np.ndarray, grid: int = GRID) -> dict:
    """Each side's share of rays finished, back and miss."""
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    out = {}
    for name, (ax, sg) in SIDES.items():
        u, w = [a for a in range(3) if a != ax]
        cnt = {"finished": 0, "back": 0, "miss": 0}
        for fu in (np.arange(grid) + 0.5) / grid:
            for fw in (np.arange(grid) + 0.5) / grid:
                o = np.zeros(3)
                o[u] = lo[u] + fu * (hi[u] - lo[u])
                o[w] = lo[w] + fw * (hi[w] - lo[w])
                o[ax] = (hi[ax] + 50) if sg > 0 else (lo[ax] - 50)
                d = np.zeros(3)
                d[ax] = -sg
                i = _first(o, d, tris)
                if i < 0:
                    cnt["miss"] += 1
                else:
                    cnt["finished" if float(normals[i] @ d) < 0 else "back"] += 1
        n = grid * grid
        out[name] = {k: round(v / n, 2) for k, v in cnt.items()}
    return out


def tops(tris: np.ndarray, normals: np.ndarray) -> list[dict]:
    """Level surfaces facing up, grouped by height to 4 units: [{z, area (square units)}], largest first."""
    ln = np.linalg.norm(normals, axis=1)
    up = (ln > 1e-9) & (normals[:, 2] / np.maximum(ln, 1e-9) > 0.97)
    z = tris[up][:, :, 2].mean(1)
    area = ln[up] / 2
    groups: dict = {}
    for zz, aa in zip(np.round(z / 4) * 4, area):
        groups[float(zz)] = groups.get(float(zz), 0.0) + float(aa)
    return sorted(({"z": k, "area": round(v)} for k, v in groups.items() if v >= TOP_MIN_AREA),
                  key=lambda g: -g["area"])


def textures(head: dict) -> list[str]:
    from tools.places.assets.nifglb import drawable
    return sorted({str((s.get("tex") or [""])[0] or "").lower() for s in drawable(head)} - {""})


def measure(nif: bytes) -> dict:
    from tools.places.assets.nifglb import dump
    head = dump(nif)
    tris, normals = _facing(head)
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    return {"lo": [round(float(x), 1) for x in lo], "hi": [round(float(x), 1) for x in hi],
            "size_m": [round(float(x) / 70, 2) for x in hi - lo],
            "tris": int(len(tris)), "tops": tops(tris, normals)[:6], "sides": sides(tris, normals),
            "collision": b"bhk" in nif, "textures": textures(head)}


def main(argv: list[str]) -> int:
    from tools.places.assets.resolve import default, norm
    ap = argparse.ArgumentParser(prog="tools.places.kit faces", description=__doc__.splitlines()[0])
    ap.add_argument("_")
    ap.add_argument("meshes", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    r, bad = default(), 0
    for m in a.meshes:
        b = r.read(norm(m, "meshes"))
        if b is None:
            print(f"{m}: not found", file=sys.stderr)
            bad = 1
            continue
        try:
            k = measure(b)
        except ValueError as e:
            print(f"{m}: {e}", file=sys.stderr)
            bad = 1
            continue
        if a.json:
            print(json.dumps({"mesh": m} | k))
            continue
        sd = " ".join(f"{s}:{v['finished']:.0%}" + (f"/back {v['back']:.0%}" if v["back"] else "")
                      for s, v in k["sides"].items())
        tp = ", ".join(f"z{t['z']:g} ({t['area'] / 4900:.1f} m2)" for t in k["tops"]) or "none"
        print(f"{m}: {k['size_m'][0]}x{k['size_m'][1]}x{k['size_m'][2]} m, lo {k['lo']} hi {k['hi']}, "
              f"{k['tris']} tris, collision {'yes' if k['collision'] else 'NO'}")
        print(f"  tops: {tp}")
        print(f"  sides finished: {sd}")
        print(f"  textures: {', '.join(k['textures'])}")
    return bad
