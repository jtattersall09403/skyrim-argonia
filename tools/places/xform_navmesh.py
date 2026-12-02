"""The engine's reading of a reference's three angles, proven from Bethesda's own navmesh over Bethesda's own pieces.

Skyrim.esm's Tamriel navmesh was generated over the placed collision as the game poses it. For every static tilted by
at least MIN on both X and Y whose top the navmesh walks over, each candidate reading (xform.CANDIDATES) poses its
collision (the game's own meshes); the score is how many of the navmesh vertices inside the piece's reach lie on its
posed top surface (within TOL units). The engine's reading puts Bethesda's walked vertices on the surface; a wrong one
leaves them in the air or inside the rock. Large tilts on two axes tell every candidate apart, the order of X and Y
included, which a ground-conformed plant's small tilt cannot (xform.prove_slopes).

    python -m tools.places xform prove-navmesh [--min 0.5] [--out FILE.json]

Exit 1 unless xform.CONVENTION seats the most pieces. Reads the game's Data (Skyrim.esm and its archives); writes
only numbers (the pieces' record angles and the per-reading counts) to --out: xform_navmesh_evidence.json is one."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.places import xform

TOL = 12.0
CELL = 4096.0
EVIDENCE = Path(__file__).with_name("xform_navmesh_evidence.json")


def _wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def top_at(W: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """For each plan point, the highest z of the posed triangles W (n, 3, 3) over it (nan where none)."""
    out = np.full(len(pts), np.nan)
    a, b, c = W[:, 0], W[:, 1], W[:, 2]
    den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    ok = np.abs(den) > 1e-6
    a, b, c, den = a[ok], b[ok], c[ok], den[ok]
    for i, p in enumerate(pts):
        l1 = ((b[:, 1] - c[:, 1]) * (p[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (p[1] - c[:, 1])) / den
        l2 = ((c[:, 1] - a[:, 1]) * (p[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (p[1] - c[:, 1])) / den
        m = (l1 >= 0) & (l2 >= 0) & (1 - l1 - l2 >= 0)
        if m.any():
            out[i] = (l1[m] * a[m, 2] + l2[m] * b[m, 2] + (1 - l1[m] - l2[m]) * c[m, 2]).max()
    return out


def hits(tris: np.ndarray, pos, rot, scale: float, verts: np.ndarray) -> dict[str, int]:
    """Per candidate reading: how many of `verts` lie on the top of the collision `tris` (model frame) posed so."""
    T = tris.reshape(-1, 3)
    out = {}
    for k, f in xform.CANDIDATES.items():
        M = np.asarray(f(*rot), float)
        W = (T @ (M * scale).T + np.asarray(pos, float)).reshape(-1, 3, 3)
        out[k] = int(np.nansum(np.abs(verts[:, 2] - top_at(W, verts[:, :2])) < TOL))
    return out


def measure(min_tilt: float = 0.5) -> dict:
    from tools.navmesh import meshes, vanilla
    from tools.places.assets.resolve import DATA
    path = DATA / "Skyrim.esm"
    bases, navm, refs = vanilla.read(path, 0x3C)
    res = meshes.Resolver(path.parent, stack=Path("/nonexistent"))
    navv = {k: np.unique(v.reshape(-1, 3), axis=0) for k, v in navm.items()}
    tot: dict = defaultdict(int)
    rows = []
    for base, pos, rot, s in refs:
        if min(abs(_wrap(rot[0])), abs(_wrap(rot[1]))) < min_tilt:
            continue
        V = navv.get((int(pos[0] // CELL), int(pos[1] // CELL)))
        sig, modl = bases[base]
        c = res.collision(modl) if V is not None else None
        if c is None or c.tris is None or not len(c.tris):
            continue
        reach = float(np.linalg.norm(c.tris.reshape(-1, 3), axis=1).max()) * s
        near = V[np.hypot(V[:, 0] - pos[0], V[:, 1] - pos[1]) < reach]
        if len(near) < 3:
            continue
        h = hits(c.tris, pos, rot, s, near)
        if max(h.values()) < 3:
            continue
        rows.append({"base": f"Skyrim.esm:{base:06X}", "model": modl, "pos": [round(v, 1) for v in pos],
                     "rot": [round(v, 4) for v in rot], "scale": round(s, 3), "hits": h})
        best = max(h.values())
        for k, v in h.items():
            tot[k] += v
            tot["best:" + k] += int(v == best)
    rows.sort(key=lambda r: -(max(r["hits"].values()) - sorted(r["hits"].values())[-2]))
    winner = max(xform.CANDIDATES, key=lambda k: tot["best:" + k])
    return {"min_tilt": min_tilt, "tol": TOL, "pieces": len(rows), "winner": winner, "totals": dict(tot),
            "telling": rows[:12]}


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="python -m tools.places xform prove-navmesh")
    ap.add_argument("--min", type=float, default=0.5)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    got = measure(a.min)
    print(f"{got['pieces']} pieces tilted at least {a.min} rad on X and Y under Tamriel's navmesh")
    for k in xform.CANDIDATES:
        print(f"  {k:22s} vertices on the posed top {got['totals'].get(k, 0):6d}   pieces seated best "
              f"{got['totals'].get('best:' + k, 0)}")
    print(f"the engine's reading: {got['winner']} (ours: {xform.CONVENTION})")
    if a.out:
        a.out.write_text(json.dumps(got, indent=1) + "\n")
    return 0 if got["winner"] == xform.CONVENTION else 1
