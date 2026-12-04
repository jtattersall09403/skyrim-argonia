"""A stand in the street: the point on a path's centre line a walker reaches D metres from a thing, walked back along
the place's ways (its paths and each door's way to the nearest path, tools/places/ways.py) from the thing's door, never
straight through a field; of the candidate points (one a street), the one with the thing most in front of its door,
by the door's way-out line (from the door to the spot a player arrives at outside it)."""
from __future__ import annotations

import heapq
import math

import numpy as np

UNITS_PER_M = 70.0   # Skyrim's units per metre
STEP = 50.0          # the centre lines sampled every STEP units
JOIN = 90.0          # samples of two ways nearer than this are one junction
SLACK = 120.0        # a candidate lies within this of the asked walking distance


def _door_of(files: dict, th: dict) -> dict | None:
    """The thing's door: itself when it is one, else the outside door nearest the thing (within its size and a margin)."""
    ext = ((files.get("spaces") or {}).get("exterior") or {}).get("refs") or []
    doors = [r for r in ext if r.get("kind") == "door" and not r.get("removed") and r.get("pos")]
    ids = {p.get("id") for p in th.get("pieces") or []}
    for r in doors:
        if r["id"] in ids:
            return r
    lo, hi = np.asarray(th["lo"][:2], float), np.asarray(th["hi"][:2], float)
    c, reach = (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2 + 400.0
    near = [(math.dist(r["pos"][:2], c), r) for r in doors]
    near = [x for x in near if x[0] <= reach]
    return min(near, key=lambda x: x[0])[1] if near else None


def _arrival(files: dict, door: dict) -> list | None:
    """Where a player stands outside a door after coming out of it: the inner door's to_pos."""
    for sid, sp in (files.get("spaces") or {}).items():
        if sid == "exterior":
            continue
        for r in sp.get("refs") or []:
            d = r.get("door") or {}
            if d.get("to_ref") == door["id"] and d.get("to_pos"):
                return d["to_pos"]
    return None


def _graph(ways: list[dict]):
    """Sample points of every way, with their way's id, and the edges between them (along a way, and at junctions)."""
    pts, owner, adj = [], [], {}
    for w in ways:
        ps = w["points"]
        first = len(pts)
        for a, b in zip(ps, ps[1:]):
            n = max(1, int(math.dist(a[:2], b[:2]) // STEP))
            for i in range(n):
                pts.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
                owner.append(w["id"])
        pts.append(tuple(ps[-1][:2]))
        owner.append(w["id"])
        for i in range(first, len(pts) - 1):
            dd = math.dist(pts[i], pts[i + 1])
            adj.setdefault(i, []).append((i + 1, dd))
            adj.setdefault(i + 1, []).append((i, dd))
    P = np.asarray(pts, float)
    for i in range(len(pts)):   # junctions: samples of different ways close together
        dd = np.hypot(*(P - P[i]).T)
        for j in np.nonzero(dd <= JOIN)[0]:
            j = int(j)
            if j != i and owner[j] != owner[i]:
                adj.setdefault(i, []).append((j, float(dd[j])))
    return P, owner, adj


def find(files: dict, th: dict, metres: float) -> dict:
    """The street stand for a thing at `metres` walked from its door: {stand: [x, y], walked_m, straight_m, way, ahead,
    door, streets: [{way, stand, ahead}]}; stand None with `why` when the place's ways do not reach that far."""
    from tools.places import ways as W
    ws = W.ways(files)
    if not ws:
        return {"stand": None, "why": "the place has no paths (paths.jsonl)"}
    door = _door_of(files, th)
    centre = [(a + b) / 2 for a, b in zip(th["lo"][:2], th["hi"][:2])]
    start = (_arrival(files, door) if door else None) or (door["pos"] if door else centre)
    P, owner, adj = _graph(ws)
    s = int(np.argmin(np.hypot(*(P - np.asarray(start[:2], float)).T)))
    dist = {s: math.dist(P[s], start[:2])}
    q = [(dist[s], s)]
    while q:
        dv, v = heapq.heappop(q)
        if dv > dist.get(v, math.inf):
            continue
        for u, w in adj.get(v, ()):
            if dv + w < dist.get(u, math.inf):
                dist[u] = dv + w
                heapq.heappush(q, (dv + w, u))
    want = metres * UNITS_PER_M
    cands = [v for v, dv in dist.items() if abs(dv - want) <= SLACK]
    if not cands:
        far = max(dist.values())
        return {"stand": None, "door": door and door["id"],
                "why": f"the paths walked from it reach only {far / UNITS_PER_M:.0f} m, not {metres:g} m"}
    origin = np.asarray((door or {}).get("pos", centre)[:2], float)
    off = [v for v in cands if math.dist(P[v], origin) >= want / 3]   # a walk that loops back to the door stands too near
    cands = off or cands
    out_dir = None
    if door and start is not door.get("pos") and math.dist(start[:2], origin) > 1:
        out_dir = (np.asarray(start[:2], float) - origin) / math.dist(start[:2], origin)

    def ahead(v):   # the cosine of the stand off the door's way-out line (1 straight in front); no door: from the centre
        rel = P[v] - origin
        n = float(np.linalg.norm(rel)) or 1.0
        return float(rel @ out_dir) / n if out_dir is not None else 1.0 - n / (want + 1.0)
    best: dict = {}
    for v in cands:   # one candidate per street: the one most in front
        if owner[v] not in best or ahead(v) > ahead(best[owner[v]]):
            best[owner[v]] = v
    streets = sorted(({"way": k, "stand": [round(float(P[v][0])), round(float(P[v][1]))], "ahead": round(ahead(v), 2),
                       "walked_m": round(dist[v] / UNITS_PER_M, 1)} for k, v in best.items()), key=lambda x: -x["ahead"])
    top = streets[0]
    return {"stand": top["stand"], "walked_m": top["walked_m"], "way": top["way"], "ahead": top["ahead"],
            "straight_m": round(math.dist(top["stand"], centre) / UNITS_PER_M, 1),
            "door": door and door["id"], "streets": streets}
