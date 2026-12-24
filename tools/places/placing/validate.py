"""The proof a proposal is put to before anything is written: the room's own judge over the room as the layout
would leave it (rooms_rest.judge: floats, cuts, furniture a person cannot use, a walker's ways), and the kit's
own walking check with every floor thing solid (roomcheck.validate, Recast). Each finding is of one thing, so the
solver can give that thing another place and the proof be made again; what cannot be proved is said as not proved.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

CACHE = Path.home() / ".argonia" / "cache" / "placing"
MOST_RUNS = 9   # how many times the walk is made again to find what cuts a way


TOUCH = 140.0   # units: a thing this near one that moved is judged again: past the room any person needs about a piece


def judge(place: str, room: str, session_ops, ops: list, ids: set, kept: dict | None = None) -> dict:
    """The judge's findings on the layout's own things, with the room as the strokes would leave it:
    {ref id: [{rule, into, text}]}. `kept`: what an earlier round of the same run left here; only what has moved, come or
    gone since, and what stands within TOUCH of it, is judged again, and the rest keeps its findings."""
    from tools.places import rooms_rest, shape
    from .scene import look_of
    kept = {} if kept is None else kept
    sc = kept.get("scene")
    if sc is None:
        sc = kept["scene"] = look_of(place, room, session_ops)
    v = rooms_rest.after(sc, ops)
    now = {}
    for p in v.pieces:
        if p["id"] in ids and p.get("m") is not None:
            S = shape.posed(p)
            now[p["id"]] = (str(p.get("model")), np.asarray(p["m"], float).tobytes(), np.asarray(S.lo, float), np.asarray(S.hi, float))
    was = kept.get("stood")
    again = set(ids)
    if was is not None:
        moved = [i for i in {*was, *now} if i not in was or i not in now or was[i][:2] != now[i][:2]]
        about = [q[i][2:] for i in moved for q in (was, now) if i in q]
        again = {i for i in ids if i not in now or i in moved or any((now[i][2] <= hi + TOUCH).all() and (now[i][3] >= lo - TOUCH).all() for lo, hi in about)}
    out = {i: fs for i, fs in (kept.get("said") or {}).items() if i in ids and i not in again}
    for f in rooms_rest.judge(v, also=again, only=again) if again else []:
        out.setdefault(f["id"], []).append(dict(rule=f["rule"], into=f.get("into"), text=f["text"]))
    kept.update(stood=now, said=dict(out))
    return out


WAY_SPOTS = ("arrival", "gallery", "foot", "landing", "wake", "head", "door")      # where the room itself is come into and gone through


def furnished_over(marks: dict, his: list) -> list:
    """The room's old spots its builder has since stood furniture on or against (a table in the middle of the floor, a chest
    where evidence was handed over): who comes there comes to the thing's own side, which is a station of its own."""
    out = []
    for k, at in marks.items():
        if k.startswith(WAY_SPOTS):
            continue
        for p in his:
            lo, hi = p.box()
            if abs(lo[2] - at[2]) < 0.5 and float(np.hypot(*np.maximum(np.maximum(lo[:2] - at[:2], at[:2] - hi[:2]), 0))) < 0.35:
                out.append(k)
                break
    return out


def walk(space, ctx, things: dict, taken=(), narrow=()) -> dict:
    """The kit's walking check of the room with the layout's floor things solid: {status, issues, own (the issues
    the layout's things make), cut_by {thing id: [issues it alone makes]}, stations}. A room the kit did not
    build has no stations of the kit's: {status: "not run"}. `narrow`: the spots its builder's own check found are come to past a
    bed on the place built for it, by less than this walker's metre and no less than 0.6 m: a way to them is no way cut."""
    sc = space.scene
    if sc.work is None or sc.city is None:
        return dict(status="not run", why="the kit did not build this room: its ways are the judge's to read")
    import os

    from . import scene as scene_mod
    here = os.getcwd()
    try:
        _c, nav = scene_mod.kit(sc.work)
        floor = [tid for tid, p in ctx.placed.items() if ctx.on.get(tid) is None and things[tid].kind not in ("hung", "over")
                 and not p.body.flat and not p.body.soft]
        room = [np.asarray(sc.fabric, "f")] + [np.asarray(p.render, "f") for p in sc.pieces]
        marks = {k: list(v) for k, v in sc.marks.items()}
        lines = {k: list(v) for k, v in sc.lines.items()}
        for q in space.reserves:   # where the kit stands a person at a reserve
            if q["kind"] == "actor" and not any(np.allclose(p, q["position"][:3], atol=1e-6) for p in marks.values()):
                marks[q["id"]] = list(q["position"][:3])
        # a reserve taken to another place in the room has no station where the reserve was: its user stands at
        # the thing's own side, said with the thing
        for role in taken:
            for k in (role, role + "Access"):
                marks.pop(k, None)
                lines.pop(k, None)
            for q in space.reserves:
                if q["role"] in (role, role + "Access", role + " access"):
                    marks.pop(q["id"], None)
        for u in ctx.users:
            marks[u.id] = [float(u.centre[0]), float(u.centre[1]), float(u.centre[2] - u.half[2] - 0.03)]
        his = [ctx.placed[i] for i in floor if (things[i].raw or {}).get("put_at")]
        for k in furnished_over({k: v for k, v in marks.items() if k not in {u.id for u in ctx.users}}, his):
            gone = marks.pop(k)
            lines = {n: v for n, v in lines.items() if min(float(np.hypot(*np.subtract(v[e][:2], gone[:2]))) for e in (0, -1)) > 0.05}
        room = np.concatenate(room)
        swept = space.swept = getattr(space, "swept", None) or {}
        _key, driver = nav.recast(_recast_dir(nav))

        def run(ids):
            _near_direct(nav, room, {i: ctx.placed[i] for i in ids}, swept)
            mesh = np.ascontiguousarray(np.concatenate([room] + [ctx.placed[i].tris().astype("f") for i in ids]), "f")
            got = nav.validate(mesh, driver, 4, marks, lines, sc.room)
            got["issues"] = [i for i in got["issues"] if not _brush(i, got["direct"]) and i.partition("/")[2] not in narrow]
            return got
        scan = run(floor)
        issues = list(scan["issues"])
        res = dict(status="every station reached" if not issues else "review", issues=issues, own=[], cut_by={},
                   stations=len(marks))
        if issues:
            asked = repr((sorted(marks.items()), sorted(lines.items())))       # the empty room's own answer is the same every round
            kept = getattr(space, "walked_bare", None)
            if kept is None or kept[0] != asked:
                kept = space.walked_bare = (asked, set(run([])["issues"]))
            bare = kept[1]
            # a route that is walked but steps on a kerb on its way (floor/) is no way cut
            res["own"] = sorted(i for i in set(issues) - bare if not i.startswith("floor/"))
            res["rooms_own"] = sorted(bare & set(issues))
            left, runs = set(res["own"]), 0
            for issue in res["own"]:   # which thing makes it: those nearest where it is, taken away one by one
                if issue not in left or runs >= MOST_RUNS:
                    continue
                # the fewest of the nearest that must go for the way to open: the last of them is the one that cuts it,
                # found by halves (two things may cut a way that neither cuts alone)
                near = _nearest(issue, marks, lines, ctx, floor)
                lo, hi, freed = 0, len(near), {issue}
                while hi - lo > 1:
                    mid = min((lo + hi) // 2, lo + 2) if hi == len(near) else (lo + hi) // 2
                    runs += 1
                    got = set(res["own"]) - set(run([i for i in floor if i not in near[:mid]])["issues"])
                    lo, hi, freed = (lo, mid, got) if issue in got else (mid, hi, freed)
                if near:
                    tid = near[hi - 1]
                    res["cut_by"][tid] = sorted(set(res["cut_by"].get(tid) or []) | freed)
                    left -= freed
            if not res["own"]:
                res["status"] = "every station the room itself reaches is reached"
        return res
    except Exception as e:   # said, never passed over
        return dict(status="not run", why=f"{type(e).__name__}: {e}"[:400])
    finally:
        os.chdir(here)


REACHED = 0.55   # m: the body is 0.46 m about its line; what of the room lies farther from it in plan it never meets
CELL = 0.25


def bounds(tri: np.ndarray) -> tuple:
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    return np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)


UNDER, OVER, SLAB = 0.6, 2.3, 1.0    # m: what lies lower or higher than this from a walked line neither bears the body nor meets it


def near_lines(tri: np.ndarray, lines: dict, held: tuple | None = None) -> np.ndarray:
    """The triangles that come within REACHED in plan of any of the lines (a cell of the grid over), between UNDER below that
    line and OVER above it. `held`: their bounds, where they are known."""
    pts = []
    for line in lines.values():
        q = np.asarray(line, float).reshape(-1, 3)
        pts.append(q)
        for a, b in zip(q, q[1:]):
            pts.append(np.linspace(a, b, int(np.hypot(*(b - a)[:2]) / CELL) + 2))
    if not pts or not len(tri):
        return tri
    from scipy import ndimage
    P = np.concatenate(pts)
    low, high = held if held is not None else bounds(tri)
    lo = P[:, :2].min(0) - REACHED - CELL
    n = np.ceil((P[:, :2].max(0) + REACHED + CELL - lo) / CELL).astype(int) + 1
    r = int(np.ceil(REACHED / CELL)) + 1
    keep = np.zeros(len(tri), bool)
    slab = np.floor(P[:, 2] / SLAB).astype(int)
    for s in np.unique(slab):                    # the lines of one storey, or of one step of a stair, at a time
        Q = P[slab == s]
        ids = np.flatnonzero(~keep & (high[:, 2] > Q[:, 2].min() - UNDER) & (low[:, 2] < Q[:, 2].max() + OVER))
        on = np.zeros(tuple(n), bool)
        k = np.floor((Q[:, :2] - lo) / CELL).astype(int)
        on[k[:, 0], k[:, 1]] = True
        total = np.zeros(tuple(n + 1), int)      # how many marked cells lie before each corner: a box's count is four of them
        total[1:, 1:] = ndimage.maximum_filter(on, 2 * r + 1).cumsum(0).cumsum(1)
        a = np.clip(np.floor((low[ids, :2] - lo) / CELL).astype(int), 0, n)
        b = np.clip(np.floor((high[ids, :2] - lo) / CELL).astype(int) + 1, 0, n)
        keep[ids[(total[b[:, 0], b[:, 1]] - total[a[:, 0], b[:, 1]] - total[b[:, 0], a[:, 1]] + total[a[:, 0], a[:, 1]]) > 0]] = True
    return tri[keep]


def _near_direct(nav, room: np.ndarray, stands: dict, swept: dict) -> None:
    """The kit's own sweep of a body along each line, given only what lies by the lines: it sorts every triangle it is given
    by size and place, and is asked again for each thing that may be what cuts a way. The room's triangles, `room`, come
    first each time, so their bounds are taken once; and as the room never changes in a run, a line's answer is the same until
    a thing comes to it, leaves it or moves beside it (`swept` keeps one room's answers)."""
    whole = getattr(nav.direct, "whole", nav.direct)
    boxes = [(i, tuple(np.round(p.at, 4)), round(p.yaw, 3), *p.box()) for i, p in stands.items()]

    def by(line) -> tuple:
        q = np.asarray(line, float).reshape(-1, 3)
        lo, hi = q.min(0) - [REACHED + 2 * CELL, REACHED + 2 * CELL, UNDER + SLAB], q.max(0) + [REACHED + 2 * CELL, REACHED + 2 * CELL, OVER + SLAB]
        return (q.tobytes(), *sorted(b[:3] for b in boxes if (b[3] <= hi).all() and (b[4] >= lo).all()))

    def direct(tri, lines):
        keys = {k: by(v) for k, v in lines.items()}
        ask = {k: v for k, v in lines.items() if keys[k] not in swept}
        if ask:
            tri = np.asarray(tri)
            if "bounds" not in swept:
                swept["bounds"] = bounds(room)
            more = bounds(tri[len(room):])
            got = whole(near_lines(tri, ask, tuple(np.concatenate(q) for q in zip(swept["bounds"], more))), ask)
            if not got:                      # nothing at all lies by these lines: said as the kit says it, and not kept
                return got
            swept.update((keys[k], v) for k, v in got.items())
        return {k: swept[keys[k]] for k in lines}
    direct.whole = whole
    nav.direct = direct


BRUSH = 0.06     # m: a walked route is drawn on cells of 0.057 m, so it is that near to what it goes round


def _brush(issue: str, swept: dict) -> bool:
    """A route the walker does walk, whose drawn line comes less than a cell too near a jamb, is no way cut."""
    kind, _, name = issue.partition("/")
    if kind != "body" or not name.startswith("route/"):
        return False
    from headroom import RADIUS  # noqa: PLC0415 - the kit's own, on the path with its nav
    return all(c["distance"] >= RADIUS - BRUSH for c in swept[name]["contacts"])


def _nearest(issue: str, marks: dict, lines: dict, ctx, floor: list) -> list:
    """The floor things nearest where a walking issue is (its station, or its line), nearest first."""
    name = issue.split("/", 1)[1]
    name = name.split("/", 1)[1] if name.split("/", 1)[0] in ("line", "route") and "/" in name else name
    pts = [marks[name]] if name in marks else lines.get(name) or []
    if not pts:
        return list(floor)
    pts = np.asarray([p[:2] for p in pts], float)

    def d(tid):
        lo, hi = ctx.placed[tid].box()
        c = (lo[:2] + hi[:2]) / 2
        if len(pts) == 1:
            return float(np.linalg.norm(pts[0] - c))
        a, b = pts[:-1], pts[1:]
        ab = b - a
        u = np.clip(((c - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1)
        return float(np.linalg.norm(a + u[:, None] * ab - c, axis=1).min())
    return sorted(floor, key=d)


def _recast_dir(nav) -> Path:
    key, _ = nav.recast(CACHE)
    d = CACHE / f"recast-{str(key)[:16]}"
    d.mkdir(parents=True, exist_ok=True)
    return d
