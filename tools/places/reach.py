"""`python -m tools.places reach <place> --from <ref|x,y,z> --to <ref|x,y,z> [--space S] [--out DIR]`: is B reachable
on foot from A in this place? Answered from the place's built walking mesh, with no game and no browser: the
triangles joined by shared edges, edge links and paired doors.

  yes  <length> units over <n> triangles, steepest step <rise> up in <run> units
  no   A is on island <n> triangles; the nearest it comes to B is <d> units off at <x,y,z> (where the mesh ends)

A point is a ref of the place (its id or key) or `x,y,z` (in `--space`, default exterior; a ref uses its own space).
Whether a way exists on foot is settled here and by the studio's probe --mesh and playwalk, never by a walk in the
game; a fault of the kind "cannot reach / blocked" is recorded only with this answer attached (tools.ingame.faults).
Exit 0 for yes, 1 for no, 2 for a point that stands on no mesh."""
from __future__ import annotations

import argparse
import heapq
import math
import sys
from pathlib import Path

import numpy as np

STEP_RUN = 64.0   # the rise of a step is read over this much plan distance


def centroids(navs: dict) -> dict:
    out = {}
    for n in navs.values():
        v = np.asarray(n.verts, float).reshape(-1, 3)
        for i, t in enumerate(np.asarray(n.tri, int).reshape(-1, 3)):
            out[(n.fk, i)] = v[t].mean(axis=0)
    return out


def neighbours(navs: dict, pairs: dict) -> dict:
    """{triangle: [triangle]}: shared edges, edge links, and the triangles of paired doors."""
    adj: dict = {}
    door_tris: dict = {}
    for n in navs.values():
        for i in range(len(n.tri)):
            adj.setdefault((n.fk, i), set())
            for k in range(3):
                e = int(n.edge[i][k])
                if n.flags[i] & (1 << k):
                    if 0 <= e < len(n.links):
                        _, tgt, tt = n.links[e]
                        if tgt in navs:
                            adj[(n.fk, i)].add((tgt, tt))
                            adj.setdefault((tgt, tt), set()).add((n.fk, i))
                elif e >= 0:
                    adj[(n.fk, i)].add((n.fk, e))
                    adj.setdefault((n.fk, e), set()).add((n.fk, i))
        for ti, d in n.doors:
            door_tris.setdefault(d, []).append((n.fk, ti))
    for d, p in pairs.items():
        for a in door_tris.get(d, []):
            for b in door_tris.get(p, []):
                adj.setdefault(a, set()).add(b)
                adj.setdefault(b, set()).add(a)
    return adj


def solve(navs: dict, pairs: dict, a: tuple, b: tuple) -> dict:
    """The shortest walk over triangle centres from triangle a to triangle b (keys (mesh, index)):
    {"yes": True, "length", "tris", "path", "steep": (rise, run)} or {"yes": False, "island": [triangles]}."""
    adj, cen = neighbours(navs, pairs), centroids(navs)
    dist, prev, heap, seen = {a: 0.0}, {}, [(0.0, 0, a)], {a}
    n = 0
    while heap:
        d, _, t = heapq.heappop(heap)
        if t == b:
            path = [t]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            path.reverse()
            steep = (0.0, 1.0)
            for p, q in zip(path, path[1:]):
                run = max(float(np.hypot(*(cen[q] - cen[p])[:2])), 1e-6)
                rise = float(cen[q][2] - cen[p][2])
                if run >= 1 and rise / run > steep[0] / steep[1]:
                    steep = (rise, run)
            return {"yes": True, "length": d, "tris": len(path), "path": path, "steep": steep}
        if d > dist.get(t, math.inf):
            continue
        for u in adj.get(t, ()):
            nd = d + float(np.linalg.norm(cen[u] - cen[t]))
            if nd < dist.get(u, math.inf):
                dist[u], prev[u] = nd, t
                n += 1
                heapq.heappush(heap, (nd, n, u))
            seen.add(u)
    return {"yes": False, "island": sorted(dist), "centres": cen}


def point(ctx: dict, text: str, space: str) -> tuple[str, list[float]]:
    """(space, [x, y, z]) of a ref of the place by id or key, or of `x,y,z`."""
    try:
        v = [float(x) for x in text.split(",")]
        if len(v) == 3:
            return space, v
    except ValueError:
        pass
    for r in ctx["plan"]["refs"]:
        if text in (r.get("id"), r.get("fk")) and r.get("pos"):
            return r["space"], list(r["pos"][:3])
    raise SystemExit(f"reach: {text!r} is neither a ref of the place nor x,y,z")


def answer(ctx: dict, frm: str, to: str, space: str = "exterior") -> tuple[int, str]:
    from tools.places import check as C
    sa, pa = point(ctx, frm, space)
    sb, pb = point(ctx, to, space)
    idx = C.nav_index(ctx)
    ta, tb = idx.at(sa, pa), idx.at(sb, pb)
    for what, t, p in (("from", ta, pa), ("to", tb, pb)):
        if t is None:
            return 2, f"off the mesh: the {what} point {[round(x) for x in p]} stands on no walking mesh"
    r = solve(ctx["navs"], C.door_pairs(ctx), ta, tb)
    if r["yes"]:
        rise, run = r["steep"]
        return 0, f"yes {r['length']:.0f} units over {r['tris']} triangles, steepest step {rise:.0f} up in {run:.0f} units"
    cen = r["centres"]
    best = min(r["island"], key=lambda t: float(np.linalg.norm(cen[t] - np.asarray(pb))))
    d = float(np.linalg.norm(cen[best] - np.asarray(pb)))
    return 1, (f"no: A is on an island of {len(r['island'])} triangles; the nearest it comes to B is {d:.0f} units off, "
               f"at {[round(float(x)) for x in cen[best]]}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places reach", description=__doc__.split("\n\n")[0])
    ap.add_argument("place")
    ap.add_argument("--from", dest="frm", required=True)
    ap.add_argument("--to", required=True)
    ap.add_argument("--space", default="exterior")
    ap.add_argument("--out")
    o = ap.parse_args(argv)
    from tools.places import check as C
    ctx = C.load(o.place, Path(o.out) if o.out else C.B.OUT)
    rc, text = answer(ctx, o.frm, o.to, o.space)
    print(text)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
