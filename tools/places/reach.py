"""`python -m tools.places reach <place> --from <ref|x,y,z> --to <ref|x,y,z> [--space S] [--out DIR]`: is B reachable
on foot from A in this place? Answered from the place's built walking mesh, with no game and no browser: the
triangles joined by shared edges, edge links and paired doors.

  yes  <length> units over <n> triangles, steepest step <rise> up in <run> units
  no   A is on island <n> triangles; the nearest it comes to B is <d> units off at <x,y,z> (where the mesh ends)
  yes ...; narrowest at <x,y>: <w> wide: every way there crosses a strip of mesh narrower than a body (41); look there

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
from tools.game_units import say

STEP_RUN = 64.0   # the rise of a step is read over this much plan distance
# a way counts only where a person fits: the walking collision of Skyrim's human skeleton is a capsule of radius 20.0
# (skeleton.nif, Skyrim - Meshes0.bsa, its last bhkCapsuleShape: 0.28575 Havok units / 0.0142875), scaled by
# NordRace's height 1.03: 20.6, so a strip of walking mesh narrower than 41.2 lets no one through
ACTOR_RADIUS = 20.6
# a mesh edge bounds a walker only where it lies within a body's height of his feet: the same capsule runs from its foot
# point 0.28575 to its head point 1.37160 Havok units with that radius, so it stands 1.65735 / 0.0142875 = 116.0 units,
# by NordRace's 1.03 119.5; the edge of a loft, a roof's top or a deck more than that above or below is no wall of a floor
BODY_HEIGHT = (1.37160 + 0.28575) / 0.0142875 * 1.03


def centroids(navs: dict) -> dict:
    out = {}
    for n in navs.values():
        v = np.asarray(n.verts, float).reshape(-1, 3)
        for i, t in enumerate(np.asarray(n.tri, int).reshape(-1, 3)):
            out[(n.fk, i)] = v[t].mean(axis=0)
    return out


def neighbours(navs: dict, pairs: dict) -> dict:
    """{triangle: {triangle: where they meet}}: shared edges (the edge's middle), edge links and the triangles of paired
    doors (the middle between their centres)."""
    adj: dict = {}
    door_tris: dict = {}
    cen = centroids(navs)

    def join(p, q, at):
        adj.setdefault(p, {})[q] = at
        adj.setdefault(q, {})[p] = at
    for n in navs.values():
        v = np.asarray(n.verts, float).reshape(-1, 3)
        for i in range(len(n.tri)):
            adj.setdefault((n.fk, i), {})
            for k in range(3):
                e = int(n.edge[i][k])
                if n.flags[i] & (1 << k):
                    if 0 <= e < len(n.links):
                        _, tgt, tt = n.links[e]
                        if tgt in navs:
                            join((n.fk, i), (tgt, tt), (cen[(n.fk, i)] + cen[(tgt, tt)]) / 2)
                elif e >= 0:
                    join((n.fk, i), (n.fk, e), (v[n.tri[i][k]] + v[n.tri[i][(k + 1) % 3]]) / 2)
        for ti, d in n.doors:
            door_tris.setdefault(d, []).append((n.fk, ti))
    for d, p in pairs.items():
        for a in door_tris.get(d, []):
            for b in door_tris.get(p, []):
                join(a, b, (cen[a] + cen[b]) / 2)
    return adj


def _boundary(n) -> np.ndarray:
    """The segments [[x0, y0, z0, x1, y1, z1], ...] where a nav's walking mesh ends: edges with no neighbour and no
    link."""
    v = np.asarray(n.verts, float).reshape(-1, 3)
    segs = []
    for i in range(len(n.tri)):
        for k in range(3):
            if int(n.edge[i][k]) < 0 and not (n.flags[i] & (1 << k)):
                a, b = v[n.tri[i][k]], v[n.tri[i][(k + 1) % 3]]
                segs.append([a[0], a[1], a[2], b[0], b[1], b[2]])
    return np.asarray(segs, float).reshape(-1, 6)


def _clear(segs: np.ndarray, p: np.ndarray) -> float:
    """The plan distance from p to the nearest place the mesh ends within a body's height of p (BODY_HEIGHT): the edge
    of another storey above or below in the same nav (a loft, a roof's top) bounds nobody on this floor."""
    p = np.asarray(p, float)
    if len(segs) and len(p) > 2:
        lo, hi = np.minimum(segs[:, 2], segs[:, 5]), np.maximum(segs[:, 2], segs[:, 5])
        segs = segs[(lo < p[2] + BODY_HEIGHT) & (hi > p[2] - BODY_HEIGHT)]
    if not len(segs):
        return math.inf
    a, b = segs[:, [0, 1]], segs[:, [3, 4]]
    d = b - a
    t = np.clip(((p[:2] - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
    return float(np.sqrt((((a + d * t[:, None]) - p[:2]) ** 2).sum(1)).min())


class Widths:
    """The width of a shared edge inside a nav, (width, where): twice the most clearance any point of the edge has from
    where the mesh ends (the widest a person can pass there), and that point. Measured for an edge when it is asked
    for and kept, never for a whole place's mesh: a way crosses a few hundred edges of Gideon's hundred thousand.
    With `up_to`, a width past it is only known to be wider: the mesh ends farther off than that are not measured."""

    def __init__(self, navs: dict):
        self.navs = {n.fk: n for n in navs.values()}
        self.held, self.ends = {}, {}

    def get(self, p: tuple, q: tuple, up_to: float | None = None) -> tuple[float, np.ndarray | None]:
        if p[0] != q[0]:   # a link between navs or a door: no edge of one mesh
            return math.inf, None
        key = (*sorted((p, q)), up_to)
        if key not in self.held:
            self.held[key] = self._measure(p, q, up_to)
        return self.held[key]

    def _measure(self, p, q, up_to):
        n = self.navs[p[0]]
        if p[0] not in self.ends:
            self.ends[p[0]] = _boundary(n), np.asarray(n.verts, float).reshape(-1, 3)
        segs, v = self.ends[p[0]]
        lo, hi = min(p[1], q[1]), max(p[1], q[1])
        k = next((k for k in range(3) if int(n.edge[lo][k]) == hi and not (n.flags[lo] & (1 << k))), None)
        if k is None:
            return math.inf, None
        a, b = v[n.tri[lo][k]], v[n.tri[lo][(k + 1) % 3]]
        if up_to is not None and len(segs):
            m0, m1 = np.minimum(a, b)[:2] - up_to, np.maximum(a, b)[:2] + up_to
            segs = segs[(np.minimum(segs[:, 0], segs[:, 3]) <= m1[0]) & (np.maximum(segs[:, 0], segs[:, 3]) >= m0[0])
                        & (np.minimum(segs[:, 1], segs[:, 4]) <= m1[1]) & (np.maximum(segs[:, 1], segs[:, 4]) >= m0[1])]
        best = max(((_clear(segs, a + (b - a) * f), a + (b - a) * f) for f in np.linspace(0, 1, 9)), key=lambda x: x[0])
        return 2 * best[0], best[1]


def solve(navs: dict, pairs: dict, a: tuple, b: tuple, pa=None, pb=None, fit: float | None = None,
          adj: dict | None = None, cen: dict | None = None, widths: Widths | None = None) -> dict:
    """The shortest walk from triangle a (at point pa) to triangle b (at pb), straight across each triangle between the
    middles of the edges it crosses; with `fit`, only across edges a body of that radius passes (Widths).
    {"yes": True, "length", "tris", "path", "steep": (rise, run), "points": the walk's turning points} or {"yes": False, "island": [triangles], "centres"}.
    `adj` and `cen` (neighbours, centroids) are given by a caller that solves many walks over one mesh."""
    adj = neighbours(navs, pairs) if adj is None else adj
    cen = centroids(navs) if cen is None else cen
    wide = (widths or Widths(navs)) if fit else None
    pa = cen[a] if pa is None else np.asarray(pa, float)
    pb = cen[b] if pb is None else np.asarray(pb, float)
    # a state is (triangle entered, the edge crossed to enter it); the start stands at pa
    start = (a, None)
    at = lambda s: pa if s[1] is None else adj[s[0]][s[1]]
    dist, prev, heap, n = {start: 0.0}, {}, [(0.0, 0, start)], 0
    best = None
    while heap:
        d, _, s = heapq.heappop(heap)
        if d > dist.get(s, math.inf):
            continue
        if s[0] == b:
            tot = d + float(np.linalg.norm(pb - at(s)))
            if best is None or tot < best[0]:
                best = (tot, s)
            if best[0] <= d:
                break
        for u, m in adj.get(s[0], {}).items():
            if fit and wide.get(s[0], u, up_to=fit)[0] < 2 * fit:
                continue
            ns = (u, s[0])
            nd = d + float(np.linalg.norm(m - at(s)))
            if nd < dist.get(ns, math.inf):
                dist[ns], prev[ns] = nd, s
                n += 1
                heapq.heappush(heap, (nd, n, ns))
    if best is None:
        return {"yes": False, "island": sorted({s[0] for s in dist}), "centres": cen}
    s, pts, path = best[1], [pb], []
    while True:
        pts.append(at(s)); path.append(s[0])
        if s not in prev:
            break
        s = prev[s]
    pts.reverse(); path.reverse()
    steep = (0.0, 1.0)
    for p, q in zip(pts, pts[1:]):
        run = float(np.hypot(*(q - p)[:2]))
        if run >= 1 and (q[2] - p[2]) / run > steep[0] / steep[1]:
            steep = (float(q[2] - p[2]), run)
    return {"yes": True, "length": best[0], "tris": len(path), "path": path, "steep": steep,
            "points": [[round(float(v), 1) for v in p] for p in pts]}


def mesh_space(space: str, spaces: set) -> str:
    """The name a space's walking mesh carries: a room's plan name lacks the cell prefix its mesh has (01Ship, ANP_01Ship)."""
    return space if space in spaces else next((x for x in sorted(spaces) if x.endswith(space)), space)


def point(ctx: dict, text: str, space: str) -> tuple[str, list[float]]:
    """(space, [x, y, z]) of a ref of the place by id or key, or of `x,y,z`."""
    spaces = {n.space for n in ctx["navs"].values()}
    try:
        v = [float(x) for x in text.split(",")]
        if len(v) == 3:
            return mesh_space(space, spaces), v
    except ValueError:
        pass
    t = text.strip().lower()
    tail = t.rsplit(":", 1)[-1].lstrip("0") or "0"
    for r in ctx["plan"]["refs"]:   # an id or key whole, a source ref (`1BEC76`), or our form id (`018000`, `1C018000`)
        if not r.get("pos"):
            continue
        whole = (str(r.get("id")).lower(), str(r.get("fk")).lower(), str(r.get("src")).lower())
        if t in whole or any(w.rsplit(":", 1)[-1].lstrip("0") == tail for w in whole[1:] if ":" in w) \
                or (len(tail) >= 7 and str(r.get("fk")).lower().rsplit(":", 1)[-1].lstrip("0") == tail[-6:].lstrip("0")):
            ctx.setdefault("_reach_refs", {})[text] = r
            return mesh_space(r["space"], spaces), list(r["pos"][:3])
    raise SystemExit(f"reach: {text!r} is neither a ref of the place nor x,y,z")


def door_link(ctx: dict, text: str):
    """A door's real link to the walking mesh: the triangle its navmesh names as its door triangle (the one the build
    links it by, where people path through it), never the triangle nearest its position (a door raised onto a step
    stands over the floor but is linked to the step)."""
    r = (ctx.get("_reach_refs") or {}).get(text)
    if not r or not r.get("door") or not r.get("fk"):
        return None
    for n in ctx["navs"].values():
        for ti, d in n.doors:
            if d == r["fk"]:
                return (n.fk, ti)
    return None


def answer(ctx: dict, frm: str, to: str, space: str = "exterior") -> tuple[int, str]:
    from tools.places import check as C
    sa, pa = point(ctx, frm, space)
    sb, pb = point(ctx, to, space)
    idx = C.nav_index(ctx)
    ta = door_link(ctx, frm) or idx.at(sa, pa)
    tb = door_link(ctx, to) or idx.at(sb, pb)
    spaces = {n.space for n in ctx["navs"].values()}
    for what, s_, t, p in (("from", sa, ta, pa), ("to", sb, tb, pb)):
        if s_ not in spaces:
            return 2, f"no walking mesh: the room {s_} has none, so its people cannot move and followers cannot enter"
        if t is None:
            return 2, f"off the mesh: the {what} point {[round(x) for x in p]} stands on no walking mesh"
    pairs = ctx["pairs"] if "pairs" in ctx else C.door_pairs(ctx)
    adj, cen = neighbours(ctx["navs"], pairs), centroids(ctx["navs"])
    r = solve(ctx["navs"], pairs, ta, tb, pa, pb, adj=adj, cen=cen)
    if r["yes"]:
        rise, run = r["steep"]
        text = f"yes {say(r['length'])} over {r['tris']} triangles, steepest step {say(rise)} up in {say(run)}"
        wide = Widths(ctx["navs"])
        w, at = min((wide.get(p, q) for p, q in zip(r["path"], r["path"][1:])), key=lambda x: x[0], default=(math.inf, pa))
        if w < 2 * ACTOR_RADIUS and not solve(ctx["navs"], pairs, ta, tb, pa, pb, fit=ACTOR_RADIUS, adj=adj, cen=cen,
                                              widths=wide)["yes"]:
            text += (f"; narrowest at {round(float(at[0]))},{round(float(at[1]))}: {w:.0f} wide, under a body's "
                     f"{2 * ACTOR_RADIUS:.0f} (look there: a strip of hand-laid mesh that narrow is a body's squeeze)")
        return 0, text
    best = min(r["island"], key=lambda t: float(np.linalg.norm(cen[t] - np.asarray(pb))))
    d = float(np.linalg.norm(cen[best] - np.asarray(pb)))
    return 1, (f"no: A is on an island of {len(r['island'])} triangles; the nearest it comes to B is {say(d)} off, "
               f"at {[round(float(x)) for x in cen[best]]}")


READY_OUT = Path.home() / ".argonia" / "wt" / "ready" / "out" / "places"   # the shared test's checked game files of main


def built_out(place: str, given: Path | None, own: Path, ready: Path | None = None) -> tuple[Path | None, str]:
    """The built game files to read: --out when given; else this tree's own when it built the place; else main's
    checked ones (the shared test's), said so; else none, said why."""
    def built(d: Path) -> bool:
        return (d / "shards" / place / "plan.json").is_file() and (d / "plugin" / "ArgoniaNWPlaces.esp").is_file()

    def behind(d: Path) -> bool:   # planned again and the plugin never written of it (--no-write, or a write refused)
        return (d / "shards" / place / "plan.json").stat().st_mtime > (d / "plugin" / "ArgoniaNWPlaces.esp").stat().st_mtime
    for d in (given or own,):
        if built(d) and behind(d):
            return None, (f"the plugin in {d} was written before {place}'s plan: the last build wrote none (its log's `write:` lines say "
                          "why), so its walking mesh and people are the older ones: build again")
    if given is not None:
        return (given, "") if built(given) else (None, f"{given} holds no built {place} (shards/{place}/plan.json and the plugin)")
    if built(own):
        return own, ""
    ready = ready or READY_OUT
    if built(ready):
        return ready, f"this tree has not built {place}: read main's checked game files ({ready})"
    return None, f"no built {place} here or in main's checked game files: build it (tooling/check_my_place.sh) or give --out"


def room_ctx(place: str, out: Path, room: str, navs_of=None) -> dict | None:
    """What a reach inside one room needs, and only that: the place's plan (its refs and rooms) and the walking mesh of
    that room's cell, read from the built plugin's navmeshes. None when no room of the place has that name."""
    import json
    from tools.places import check as C
    plan = json.loads((out / "shards" / place / "plan.json").read_text())
    rooms = {i["fk"]: i["edid"] for i in plan.get("interiors") or [] if i.get("fk") and i.get("edid")}
    want = next((fk for fk, e in rooms.items() if e == room), None) or \
        next((fk for fk, e in rooms.items() if e.endswith(room)), None)
    if want is None:
        return None
    navs = {k: n for k, n in (navs_of or C.plugin_navs)(out / "plugin" / C.B.PLUGIN).items() if n.space == want}
    for n in navs.values():
        n.space = rooms[want]
    return {"place_id": place, "plan": plan, "navs": navs, "pairs": {}}


def _tell(ctx: dict, o) -> int:
    """Every end asked for, a line each; the worst answer is the command's."""
    worst = 0
    for to in o.to:
        rc, text = answer(ctx, o.frm, to, o.space)
        print(text if len(o.to) == 1 else f"{to}: {text}")
        worst = max(worst, rc)
    return worst


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places reach", description=__doc__.split("\n\n")[0])
    ap.add_argument("place")
    ap.add_argument("--from", dest="frm", required=True)
    ap.add_argument("--to", required=True, nargs="+", help="one end or several, all answered on one reading of the mesh")
    ap.add_argument("--space", default="exterior")
    ap.add_argument("--out")
    o = ap.parse_args(argv)
    import time
    t0 = time.time()
    from tools.places import check as C
    out, said = built_out(o.place, Path(o.out) if o.out else None, C.B.OUT)
    if out is None:
        print(f"reach: {said}")
        return 2
    if said:
        print(f"reach: {said}")
    # a reach inside one room reads that room's cell and its walking mesh only (seconds), never the whole place
    room = room_ctx(o.place, out, o.space) if o.space != "exterior" else None
    if room is not None:
        rc = _tell(room, o)
        print(f"reach: {time.time() - t0:.1f} s (the room {o.space} alone)")
        return rc
    try:
        ctx = C.load(o.place, out)
    except (OSError, SystemExit, RuntimeError, ValueError) as e:
        print(f"reach: the built game files in {out} could not be read ({str(e).strip()[-200:]}): build the place "
              f"(tooling/check_my_place.sh) or give --out the folder of a built one")
        return 2
    rc = _tell(ctx, o)
    print(f"reach: {time.time() - t0:.1f} s (the whole place)")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
