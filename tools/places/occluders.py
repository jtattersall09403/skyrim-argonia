"""Occlusion planes for a place whose kit gave none: set where its own closed buildings and walls have room, those that spare its heaviest views most.

Skyrim's cities have 26 to 45 of them inside their walls and halls (docs/design/skyrim-asset-methods.md, 2.9). The place is read by the metre: a
spot is closed when no ray from it gets out through the drawn triangles, and nowhere near one is walked. The widest upright rectangles of closed
spots are the candidates; of these the ones are taken, one at a time, that hide most triangles in the views that draw most. Each is then held to
occlusion.py's own rays: what lets the eye out is not set.

    python -m tools.places.occluders <place> [--write]
"""
from __future__ import annotations

import argparse
import json
import math
import sys

import numpy as np

from tools.places import occlusion
from tools.places.occlusion import UPM

LEAST = 40          # m2: a smaller one hides too little from anywhere
LONG, TALL = 5, 4   # m: its least length and height
HEAD = 3.2          # m over a walked spot that is never closed
OFTEN = 500         # candidates weighed


def rects(M: np.ndarray, top: int = 3) -> list[tuple]:
    """The largest rectangles of a grid of closed spots (along, up), none over another: (area, x0, x1, y0, y1)."""
    out, M = [], M.copy()
    for _ in range(top):
        h, best = np.zeros(M.shape[0], int), (0,)
        for y in range(M.shape[1]):
            h, st = np.where(M[:, y], h + 1, 0), []
            for x in range(len(h) + 1):
                c, s = h[x] if x < len(h) else 0, x
                while st and st[-1][1] >= c:
                    s, was = st.pop()
                    if was * (x - s) > best[0] and was >= TALL and x - s >= LONG:
                        best = (int(was * (x - s)), s, x, int(y - was + 1), y + 1)
                st.append((s, c))
        if best[0] < LEAST:
            break
        out.append(best)
        M[best[1]:best[2], best[3]:best[4]] = False
    return out


def closed(T: np.ndarray, walked: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(the grid of spots a metre apart that no ray leaves, its low corner) for triangles and walked points in metres."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    lo, hi = T.min((0, 1)), T.max((0, 1))
    sc = EmbreeScene()
    TriangleMesh(sc, np.ascontiguousarray(T, "f"))
    X = np.stack(np.meshgrid(*[np.arange(a + .5, b, 1.) for a, b in zip(lo, hi)], indexing="ij"), -1)
    sh, Q = X.shape[:3], X.reshape(-1, 3).astype("f")
    ok = np.arange(len(Q))
    for d in np.vstack([[[0, 0, 1]], occlusion.directions()]).astype("f"):
        if not len(ok):
            break
        t = sc.run(np.ascontiguousarray(Q[ok]), np.ascontiguousarray(np.tile(d, (len(ok), 1))), output=1)
        ok = ok[(t["geomID"] >= 0) & (t["tfar"] < occlusion.REACH / UPM)]
    E = np.zeros(len(Q), bool)
    E[ok] = True
    E = E.reshape(sh)
    for dz in np.arange(-.3, HEAD, .5) if len(walked) else ():
        q = np.floor(walked + [0, 0, dz] - lo).astype(int)
        q = q[((q >= 0) & (q < sh)).all(1)]
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                E[np.clip(q[:, 0] + a, 0, sh[0] - 1), np.clip(q[:, 1] + b, 0, sh[1] - 1), q[:, 2]] = False
    return E, lo


def candidates(E: np.ndarray, lo: np.ndarray) -> list[tuple]:
    """The upright rectangles that closed spots hold, the largest first, no two nearly alike: (middle, half its width as a vector, half its height), metres."""
    sh, c = E.shape, np.array(E.shape[:2]) / 2
    L, got = int(np.hypot(*sh[:2]) / 2) + 1, []
    al = np.arange(-L, L) + .5
    for ang in np.radians(range(0, 180, 15)):
        u = np.array([math.cos(ang), math.sin(ang)])
        n = np.array([-u[1], u[0]])
        for off in np.arange(-L, L, 2.):
            q = np.floor(c + al[:, None] * u + off * n).astype(int)
            o = ((q >= 0) & (q < sh[:2])).all(1)
            M = np.zeros((len(al), sh[2]), bool)
            M[o] = E[q[o, 0], q[o, 1]]
            if M.sum() < LEAST:
                continue
            for a, b in np.flatnonzero(np.diff(np.r_[0, M.any(1).astype(int), 0])).reshape(-1, 2):
                for A, x0, x1, y0, y1 in rects(M[a:b]) if b - a >= LONG else ():
                    mid = np.r_[c + (al[a] + (x0 + x1 - 1) / 2) * u + off * n, (y0 + y1) / 2] + lo
                    got.append((A, mid, np.r_[u, 0] * ((x1 - x0) / 2 - .6), (y1 - y0) / 2 - .4))
    keep: list = []
    for x in sorted(got, key=lambda x: -x[0]):
        if all(np.linalg.norm(x[1] - k[1]) > 4 or abs(x[2] @ k[2]) < .8 * np.linalg.norm(x[2]) * np.linalg.norm(k[2]) for k in keep):
            keep.append(x)
        if len(keep) >= OFTEN:
            break
    return [x[1:] for x in keep]


def chosen(planes: list, got: list, eyes: list, most: int = occlusion.MOST) -> list[int]:
    """Which planes, the best first: each time the one that hides most triangles, the views that draw most counted heaviest."""
    from tools.kits import view_cost as V
    C, R, T = np.array([t[2] for t in got]), np.array([t[3] for t in got]), np.array([t[4] for t in got], float)
    ee = [np.array(e, float) + [0, 0, V.EYE] for e in eyes]
    view = [(i, V.in_view(e, h, C, R) & (np.linalg.norm(C[:, :2] - e[:2], axis=1) < V.FAR)) for i, e in enumerate(ee) for h in range(0, 360, 30)]
    of, K = np.array([i for i, _ in view]), np.array([k for _, k in view])
    H = np.array([[V.hidden(e, C, R, [p]) for e in ee] for p in planes])
    hid, out = np.zeros((len(ee), len(C)), bool), []
    while len(out) < min(most, len(planes)):
        now = K & ~hid[of]
        t = now @ T
        W = np.zeros((len(ee), len(C)))
        np.add.at(W, of, now * ((t / t.max()) ** 8)[:, None])
        s = np.einsum("aec,ec->a", H, W * T, optimize=True)
        s[out] = 0
        if s.max() <= 0:
            break
        out.append(int(s.argmax()))
        hid |= H[out[-1]]
    return out


def plan(place: str) -> tuple[list[dict], list[str]]:
    """(the rows of the place's planes, what let the eye out and is not set)."""
    from tools.kits import view_cost as V
    from tools.kits.economy import blocks
    from tools.places import footing
    from tools.places.draft.doors import place_inputs
    from tools.places.draft.io import PLACES, mint
    from tools.places.interiors import _solid_tris
    from tools.places.kit_intake import PLANES
    there = [json.loads(x) for x in (PLACES / place / "spaces/exterior/refs.jsonl").read_text().splitlines()]
    built = {r["id"]: {k: r.get(k) for k in ("pos", "rot", "scale")} for r in there if r.get("kit") and r.get("kind") not in ("door", "plant", "tree", "marker", "light")}
    tris = np.concatenate([t for p in footing.scene_pieces(place, built)[0] if p["id"] in built and p.get("model") and p.get("m") is not None
                           and (t := _solid_tris(p)) is not None])
    org, f = tris.mean((0, 1)), blocks.WALKS / f"{place}.npz"
    walked = np.concatenate(blocks.kept(f)) if f.exists() else np.zeros((0, 3, 3))
    pts = (blocks.spread(walked.astype("f4"), .7)[0] - org / UPM) if len(walked) else np.zeros((0, 3))
    E, lo = closed((tris - org) / UPM, pts)
    cand = [(m * UPM + org, u * UPM, np.array([0, 0, h * UPM])) for m, u, h in candidates(E, lo)]
    height, rows, bad = place_inputs(place)[2].height, [], []
    for m, u, w in cand:
        r = {"id": mint(place, "plane", json.dumps([round(float(v)) for v in (*m, *u, w[2])])), "edid": None, "base": occlusion.PLANE, "kind": "marker",
             "pos": [round(float(v), 1) for v in m], "rot": [0, 0, round(-math.atan2(u[1], u[0]), 5)], "scale": 1.0,
             "primitive": occlusion.shape(round(float(np.linalg.norm(u)), 1), round(float(w[2]), 1)), "layer": "place", "flags": [], "seat": {"mode": "free"},
             "why": f"{PLANES}: found by its closed mass"}
        rows.append(r)
    if not rows:
        return [], bad
    got, _lamps, eyes, _ = V.things([place])
    C = [t[2] for t in got if t[0] != "world"]
    held: set = set()
    while True:                     # only what would be set is put to the rays, and what lets the eye out makes way for another
        pick = [rows[i] for i in chosen(V.planes_of(rows), got, [*eyes, *C[:: max(1, len(C) // 80)]])]
        lost = {r["id"]: q for r in pick if r["id"] not in held and (q := occlusion.faults([r], tris, height))}
        held |= {r["id"] for r in pick}
        bad += [x for q in lost.values() for x in q]
        rows = [r for r in rows if r["id"] not in lost]
        if not lost:
            return pick, bad


@__import__("tools.places.heavy_lock", fromlist=["heavy_main"]).heavy_main("occluders")
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places.occluders", description=(__doc__ or "").split("\n")[0])
    ap.add_argument("place")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    from tools.places.draft.io import PLACES
    have = [r for r in map(json.loads, (PLACES / a.place / "spaces/exterior/refs.jsonl").read_text().splitlines()) if r.get("base") == occlusion.PLANE]
    if have and not all("found by its closed mass" in str(r.get("why")) for r in have):
        print(f"{a.place}: its kit gave it {len(have)} planes; they stand")
        return 0
    rows, bad = plan(a.place)
    print(f"{a.place}: {len(rows)} planes, {len(bad)} candidates let the eye out and are not set")
    if a.write and rows:
        from tools.places.look import verbs
        ops = [dict(op="ref.remove", space="exterior", id=r["id"], call="fault", before=r) for r in have]
        print(verbs.write_agent_save(a.place, [ops + [dict(op="ref.add", space="exterior", call="fault", _free=True, ref=r) for r in rows]],
                                     "occlusion planes in its closed walls and halls, as Skyrim's cities have them")["save"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
