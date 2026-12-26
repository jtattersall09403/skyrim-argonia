"""What a room's floor and walls are at a spot, in words, before any build:

    python -m tools.places.kit gaps <place> <room>                         each island of its walking mesh, and what lies between it and the
                                                                           nearest other: how far, whether a person walks through, how clear
    python -m tools.places.kit map <place> <space> x0,y0,x1,y1 z [step]    the real triangles at the height z, a letter a piece, y up
"""
from __future__ import annotations

import json
import string

import numpy as np

NEAR = 250.0        # units: islands farther apart than this in plan are no gap of one another
LEVEL = 60.0        # or in height
HEIGHTS = (20.0, 60.0, 110.0)     # over the floor: a shin, a hip and a chest


def gaps(V, T, solid: np.ndarray) -> list[dict]:
    """Each island of a walking mesh, the largest first, and its gap to the nearest other: {n, tris, lo, hi, to, gap, a, b, passes,
    clear: {height: [left, right]}} (`to` None where none lies near)."""
    from tools.places import kit
    comp, P = np.array(kit._components(T)), np.asarray(V, float)[np.asarray(T, int)]
    ids = sorted(set(comp.tolist()), key=lambda c: -int((comp == c).sum()))
    w = np.array([[i, j, 6 - i - j] for i in range(7) for j in range(7 - i)], float) / 6
    pts = {c: np.unique(np.round(np.einsum("wk,tkc->twc", w, P[comp == c]).reshape(-1, 3), 1), axis=0) for c in ids}
    out = []
    for n, c in enumerate(ids):
        box, best = P[comp == c].reshape(-1, 3), None
        for m, o in enumerate(ids):
            for s in range(0, len(pts[c]) if o != c else 0, 512):
                D = pts[o][None] - pts[c][s:s + 512, None]
                d = np.hypot(D[..., 0], D[..., 1]) + np.where(np.abs(D[..., 2]) > LEVEL, 1e9, 0)
                i, j = np.unravel_index(int(d.argmin()), d.shape)
                if d[i, j] <= NEAR and (best is None or d[i, j] < best[0]):
                    best = float(d[i, j]), m, pts[c][s + i], pts[o][j]
        r = dict(n=n, tris=int((comp == c).sum()), lo=box.min(0).round().tolist(), hi=box.max(0).round().tolist(), to=None)
        if best:
            gap, r["to"], a, b = best
            on, mid = (b - a)[:2] / max(gap, 1e-6), (a + b) / 2
            side = np.array([-on[1], on[0], 0.0])
            r |= dict(gap=round(gap, 1), a=a.round().tolist(), b=b.round().tolist(), passes=bool(kit.passes(a, b, solid)),
                      clear={int(h): [round(float(v)) if np.isfinite(v) else None for v in kit._dist(mid + [0, 0, h], np.array([side, -side]), solid, 300.0)]
                             for h in HEIGHTS})
        out.append(r)
    return out


def across(pieces: list, box, z: float, step: float) -> tuple[list[str], dict]:
    """The rows of the map, north first, and {letter: piece}: `pieces` [(name, world triangles)]; a spot is a piece's where a face
    of it passes within half a step of it at that height."""
    x0, y0, x1, y1 = box
    xs, ys = np.arange(x0, x1 + 1e-6, step), np.arange(y0, y1 + 1e-6, step)
    grid, names, half = np.full((len(ys), len(xs)), ".", dtype="<U1"), {}, step / 2
    n = 0
    letters = string.ascii_uppercase + string.ascii_lowercase + string.digits
    for name, t in pieces:
        t = np.asarray(t, float)
        t = t[(t[:, :, 2].min(1) <= z + half) & (t[:, :, 2].max(1) >= z - half) & (t[:, :, 0].min(1) <= x1 + half) & (t[:, :, 0].max(1) >= x0 - half)
              & (t[:, :, 1].min(1) <= y1 + half) & (t[:, :, 1].max(1) >= y0 - half)]
        hit = []
        for a, b, c in t:         # each face's own points, half a step apart
            k = int(np.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / half)) + 1
            i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing="ij")
            i, j = i[i + j <= k] / k, j[i + j <= k] / k
            p = a + i[:, None] * (b - a) + j[:, None] * (c - a)
            hit.append(p[np.abs(p[:, 2] - z) <= half])
        q = np.concatenate(hit) if hit else np.zeros((0, 3))
        ij = np.round((q[:, :2] - [x0, y0]) / step).astype(int)
        ij = ij[((ij >= 0) & (ij < [len(xs), len(ys)])).all(1)]
        if len(ij):
            le, n = letters[n % len(letters)], n + 1
            names[le] = f"{names[le]}, {name}" if le in names else name
            free = grid[ij[:, 1], ij[:, 0]] == "."
            grid[ij[free, 1], ij[free, 0]] = le
    return [f"{y:7.0f} {''.join(r)}" for y, r in zip(ys[::-1], grid[::-1])], names


def pieces_of(place: str, space: str, box, step: float) -> list:
    """Every placed piece near the box, by its id and its base's editor id, in the space's own units."""
    from tools.places import kit
    from tools.places.draft import fires, io
    f = io.PLACES / place / "spaces" / space / "refs.jsonl"
    rows = [r for r in io.read_jsonl(f) if r.get("pos") and not r.get("removed") and r.get("kind") not in ("marker", "light", "actor", "sound")] \
        if space == "exterior" else kit.room_rows(place, space)
    bases = io.catalogue_bases({r["base"] for r in rows if r.get("base")})
    mid, reach, out = np.array([box[0] + box[2], box[1] + box[3]]) / 2, np.hypot(box[2] - box[0], box[3] - box[1]) / 2 + step, []
    for r in rows:
        b = bases.get(r.get("base")) or {}
        far = float(np.abs(np.asarray(b["bounds"], float)).max()) * 1.8 * float(r.get("scale") or 1) if b.get("bounds") else 5000.0
        if np.hypot(*(np.asarray(r["pos"][:2]) - mid)) <= reach + far and (t := fires._world(r, bases)) is not None:
            out.append((f"{r['id']} {b.get('edid') or r['base']}", t))
    return out


def main(argv: list[str]) -> int:
    from tools.places import kit
    if argv[0] == "gaps" and len(argv) == 3:
        V, T, *_ = kit._meshed(*argv[1:])
        for r in gaps(V, T, kit.room_tris(argv[1], argv[2], ("static", "building", "furniture", "container"))):
            print(f"island {r['n']}: {r['tris']} triangles, {r['lo']} to {r['hi']}; " + (
                "none other near" if r["to"] is None else f"{r['gap']} from island {r['to']}, {r['a']} to {r['b']}: "
                f"{'a person walks through (kit walk --join)' if r['passes'] else 'no way through'}; clear left and right at each height {json.dumps(r['clear'])}"))
        return 0
    if argv[0] == "map" and len(argv) in (5, 6):
        box, z, step = [float(v) for v in argv[3].split(",")], float(argv[4]), float(argv[5]) if len(argv) > 5 else 8.0
        lines, names = across(pieces_of(argv[1], argv[2], box, step), box, z, step)
        print("\n".join([*lines, *(f"{k}  {v}" for k, v in names.items())]))
        return 0
    print(__doc__)
    return 2
