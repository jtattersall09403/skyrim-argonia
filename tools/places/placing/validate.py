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


def judge(place: str, room: str, session_ops, ops: list, ids: set) -> dict:
    """The judge's findings on the layout's own things, with the room as the strokes would leave it:
    {ref id: [{rule, into, text}]}."""
    from tools.places import rooms_rest
    from tools.places.look.scene import Scene as Look
    sc = Look(place, session_ops or None, space=room)
    v = rooms_rest.after(sc, ops)
    out: dict = {}
    for f in rooms_rest.judge(v, also=set(ids), only=set(ids)):
        out.setdefault(f["id"], []).append(dict(rule=f["rule"], into=f.get("into"), text=f["text"]))
    return out


def walk(space, ctx, things: dict, taken=()) -> dict:
    """The kit's walking check of the room with the layout's floor things solid: {status, issues, own (the issues
    the layout's things make), cut_by {thing id: [issues it alone makes]}, stations}. A room the kit did not
    build has no stations of the kit's: {status: "not run"}."""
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
        _key, driver = nav.recast(_recast_dir(nav))

        def run(ids):
            mesh = np.ascontiguousarray(np.concatenate(room + [ctx.placed[i].tris().astype("f") for i in ids]), "f")
            return nav.validate(mesh, driver, 4, marks, lines, sc.room)
        scan = run(floor)
        issues = list(scan["issues"])
        res = dict(status="every station reached" if not issues else "review", issues=issues, own=[], cut_by={},
                   stations=len(marks))
        if issues:
            bare = set(run([])["issues"])
            res["own"] = sorted(set(issues) - bare)
            res["rooms_own"] = sorted(bare & set(issues))
            left, runs = set(res["own"]), 0
            for issue in res["own"]:   # which thing makes it: those nearest where it is, taken away one by one
                if issue not in left or runs >= MOST_RUNS:
                    continue
                for tid in _nearest(issue, marks, lines, ctx, floor)[:3]:
                    runs += 1
                    freed = set(res["own"]) - set(run([i for i in floor if i != tid])["issues"])
                    if freed:
                        res["cut_by"].setdefault(tid, [])
                        res["cut_by"][tid] = sorted(set(res["cut_by"][tid]) | freed)
                        left -= freed
                    if issue not in left or runs >= MOST_RUNS:
                        break
            if not res["own"]:
                res["status"] = "every station the room itself reaches is reached"
        return res
    except Exception as e:   # said, never passed over
        return dict(status="not run", why=f"{type(e).__name__}: {e}"[:400])
    finally:
        os.chdir(here)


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
