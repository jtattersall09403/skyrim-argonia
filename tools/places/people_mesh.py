"""`python -m tools.places people_mesh <place>... [--out DIR] [--all] [--fix]`: every spot of every person of a built
place against its walking mesh: where they are first stood, each package's stop, bed and work spot, each patrol point.

A spot is right when it stands on the island of the walking mesh the place's arrival stands on (the way in that
`arrival.json` names; through doors into rooms), so a person walks to it and a player walks up to them:

- `off`: no walking mesh within a body's width (OFF) of a spot one stands on, or within the stop lookup's reach of a
  piece of furniture one sits, lies or leans at from the mesh beside it;
- `no way out`: its room's doors lead outside only where no walking mesh the arrival reaches lies at the threshold (a
  door names its nearest triangle however far that is, so its room reads as joined);
- `cut off`: the mesh there is an island the arrival does not reach;
- `in a solid`: outdoors, a wall, counter or crate stands nearer than half a body (ROOM) at the height a body fills, so
  nobody can stand on the point (a kit piece's own origin taken for the spot of whoever works at it);
- `beside a shut island`: another island lies inside the ring the person wanders at that stop, nothing joining it to
  the rest: a person was found on such an island (Gideon, F010: a stall mark 19 units off the mesh, the ground inside a
  closed shell 47 units away, its ring 64).

Prints the faults, one a line (`--all`: every spot), then the count for each place; exit 1 when there is one. `--fix`
moves each spot written as a point in `people.jsonl` onto the nearest mesh the arrival reaches, a body clear of its edge
where the mesh is wide enough, within MOVE and with no solid between, then stands apart every two people who keep to one
spot at one hour (`apart`): the ones it cannot, it says, to be set by hand.
The build's `people` check runs the same rule on every kit-built place."""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from tools.game_units import say

OFF = 41.2      # a body's width (2 x reach.ACTOR_RADIUS): farther off, the game stands the person on whatever mesh is nearest
ROOM = 16.0     # a solid nearer than this to a point leaves no room for the walking body (its capsule's radius is 20.6)
MOVE = 128.0    # --fix moves a spot no farther than this
INSET = 24.0    # and this far in from the mesh's edge
APART = 72.0    # two people who keep to one spot at one hour are stood this far from each other


def _tri_d(geo, p, at) -> np.ndarray:
    """The plan distance from p to each of a mesh's triangles `at` (0 inside one)."""
    from tools.places.check import _seg_d
    a, b, c = (g[at] for g in geo[:3])
    x, y = float(p[0]), float(p[1])
    s = [(v[:, 0] - u[:, 0]) * (y - u[:, 1]) - (v[:, 1] - u[:, 1]) * (x - u[:, 0]) for u, v in ((a, b), (b, c), (c, a))]
    inside = ((s[0] >= 0) & (s[1] >= 0) & (s[2] >= 0)) | ((s[0] <= 0) & (s[1] <= 0) & (s[2] <= 0))
    return np.where(inside, 0.0, np.minimum(np.minimum(_seg_d(x, y, a, b), _seg_d(x, y, b, c)), _seg_d(x, y, c, a)))


def near(ctx, comp: dict, space: str, pos, reach: float) -> dict:
    """{island: (how far off in plan, mesh, triangle)} of every island within `reach` of a spot, at its level."""
    from tools.places import check as C
    got: dict = {}
    for n in C.nav_index(ctx).around(space, pos, reach):
        g = n._geom()
        at = np.flatnonzero(np.abs(g[3] - float(pos[2])) <= C.STOP_Z_TOL)
        if not len(at):
            continue
        d = _tri_d(g, pos, at)
        lev = np.minimum(np.minimum(np.abs(g[0][at, 2] - pos[2]), np.abs(g[1][at, 2] - pos[2])), np.abs(g[2][at, 2] - pos[2]))
        for i in np.flatnonzero((d <= reach) & (np.minimum(lev, np.abs(g[3][at] - pos[2])) <= C.STOP_LEVEL)):
            c = comp.get((n.fk, int(at[i])))
            if c not in got or d[i] < got[c][0]:
                got[c] = (float(d[i]), n, int(at[i]))
    return got


def arrival_island(ctx, comp: dict):
    """The island the place's arrival stands on (arrival.json), else the largest."""
    from tools.places import check as C
    f = Path(ctx.get("place_dir") or "") / "arrival.json"
    try:
        a = json.loads(f.read_text())
        x, y = float(a["x"]), float(a["y"])
    except (OSError, ValueError, KeyError, TypeError):
        return C._main_comp(comp)
    best = (math.inf, None)
    for n in C.nav_index(ctx).around("exterior", (x, y), C.STOP_PLAN_TOL):
        g = n._geom()
        if len(g[3]):
            d = _tri_d(g, (x, y), np.arange(len(g[3])))
            i = int(np.argmin(d))
            if d[i] < best[0]:
                best = (float(d[i]), comp.get((n.fk, i)))
    return best[1] if best[0] <= C.STOP_PLAN_TOL else None


def spots(ctx) -> list[dict]:
    """[{who, name, what, space, pos, sits, ring}]: every spot of every person of the place as the plugin holds it."""
    from tools.places import check as C
    m, dump = C.mine(ctx), ctx["dump"]
    refs = {r["fk"]: r for r in dump["refs"]}
    pk = {p["fk"]: p for p in dump["packages"]}
    out = []
    for a in m["actors"].values():
        n = m["npcs"].get(a["base"])
        if n is None:
            continue
        me = {"who": (n.get("edid") or "").rsplit("_", 1)[-1], "name": n.get("name") or n["fk"]}

        def add(what, r, ring=0.0):
            lean = "leanmarker" in (r.get("base_edid") or "").lower()
            out.append({**me, "what": what, "space": r.get("space"), "pos": [float(v) for v in r["pos"][:3]],
                        "sits": r.get("base_type") == "FURN" and not lean, "ring": ring})
        if a.get("pos"):
            add("first stood", {**a, "base_type": None})
        for k in n.get("packages") or []:
            p = pk.get(k)
            if p is None:
                continue
            what = (p.get("edid") or k).rsplit("_", 1)[-1]
            if p.get("target_linked"):
                kw = p.get("link_keyword") or ""
                cur = next((ln["ref"] for ln in a.get("linked") or [] if (ln.get("keyword") or "") == kw), None)
                seen = []
                while cur in refs and cur not in seen:
                    seen.append(cur)
                    add(f"{what} point {len(seen)}", refs[cur])
                    cur = next((ln["ref"] for ln in refs[cur].get("linked") or [] if not ln.get("keyword")), None)
                continue
            r = refs.get(p.get("location") or p.get("target"))
            if r is not None:
                add(what, r, float(p.get("radius") or 0))
    return out


def ways(ctx, comp: dict, home) -> tuple[set, dict]:
    """(the rooms one walks into from the arrival's mesh, {room: how far off that mesh its nearest door lands})."""
    from tools.places import check as C
    refs = {r["fk"]: r for r in ctx["dump"]["refs"] if r.get("door")}
    beside: dict = {}
    off: dict = {}
    for r in refs.values():
        p = refs.get(r["door"].get("to_ref"))
        if p is None or p["space"] == r["space"]:
            continue
        if r["space"] == "exterior":   # one leaves the room by p and lands at p's arrival point
            at = p["door"]["to_pos"]
            d = near(ctx, comp, "exterior", at, 4 * C.STOP_PLAN_TOL).get(home, (math.inf,))[0]
            off[p["space"]] = min(d, off.get(p["space"], math.inf))
        elif p["space"] != "exterior":
            beside.setdefault(r["space"], set()).add(p["space"])
            beside.setdefault(p["space"], set()).add(r["space"])
    got = {k for k, d in off.items() if d <= C.STOP_PLAN_TOL}
    todo = list(got)
    while todo:
        for q in beside.get(todo.pop(), ()):
            if q not in got:
                got.add(q)
                todo.append(q)
    return got, off


def judged(ctx, comp: dict) -> list[dict]:
    """spots(), each with its `fault` ("" when right) and how far `off` the arrival's mesh it stands."""
    from tools.places import check as C, shut_in
    home = arrival_island(ctx, comp)
    open_, land = ways(ctx, comp, home)
    out = []
    for s in spots(ctx):
        # a stop in a crowd of islands is asked no farther than a keeper's pin: past it a ring is a day's roaming
        reach = max(C.STOP_PLAN_TOL, min(s["ring"], C.PIN))
        got = near(ctx, comp, s["space"], s["pos"], reach)
        d = got[home][0] if home in got else math.inf
        tol = C.STOP_PLAN_TOL if s["sits"] else OFF
        others = {c: v[0] for c, v in got.items() if c != home}
        o = min(others.values(), default=math.inf)
        fault = ""
        if d > tol:
            fault = (f"cut off: the walking mesh there ({say(o)} from it) is an island the arrival does not reach" if o <= tol
                     else f"off: the mesh the arrival reaches is {say(d)} away" if d < math.inf
                     else f"off: no walking mesh the arrival reaches within {say(reach)}")
        elif d > 0 and not s["sits"] and o <= min(s["ring"], C.PIN):
            fault = (f"beside a shut island: it stands {say(d)} off the mesh the arrival reaches, and an island nothing "
                     f"joins lies {say(o)} from it, inside its ring ({say(s['ring'])})")
        if not fault and s["space"] in land and s["space"] not in open_:
            far = land[s["space"]]
            fault = (f"no way out: the door of {s['space']} lands " + (f"{say(far)} off the mesh" if far < math.inf else
                     "far from any mesh") + " the arrival reaches")
        if not fault and s["space"] == "exterior" and not s["sits"]:
            w = _wall_d(shut_in.walls_near(shut_in.solids(ctx), s["pos"], ROOM), s["pos"])
            if w < ROOM:
                fault = f"in a solid: {say(w)} from a wall or a piece at a body's height, with no room to stand"
        out.append({**s, "off": d, "fault": fault})
    return out


def _wall_d(segs: np.ndarray, p) -> float:
    from tools.places.check import _seg_d
    return float(_seg_d(float(p[0]), float(p[1]), segs[:, :2], segs[:, 2:]).min()) if len(segs) else math.inf


def faults(ctx, comp: dict) -> list[str]:
    if arrival_island(ctx, comp) is None:
        return ["the place's arrival (arrival.json) stands on no walking mesh: nobody walks in, so no spot is reached"]
    return [f"{r['name']} ({r['who']}): {r['what']} at {[round(v) for v in r['pos']]} in {r['space']} is {r['fault']} "
            f"(python -m tools.places people_mesh {ctx.get('place_id', '<place>')})" for r in judged(ctx, comp) if r["fault"]]


def landing(ctx, comp: dict, space: str, pos, walls: np.ndarray | None, taken=(),
            move: float = MOVE) -> list[float] | None:
    """The nearest point of the arrival's island to a spot, INSET in from the mesh's edge where it is that wide, with
    no solid between (`walls`: segments the solids make at a body's height), unless the spot is itself in a solid;
    APART or more from each point of `taken`."""
    from tools.places import check as C, reach as R
    home = arrival_island(ctx, comp)
    best = (math.inf, None)
    off = np.arange(-move, move + 1, 8.0)
    grid = np.stack(np.meshgrid(off, off), axis=-1).reshape(-1, 2)
    grid = grid[np.hypot(*grid.T) <= move] + np.asarray(pos[:2], float)
    for t in taken:
        grid = grid[np.hypot(*(grid - np.asarray(t[:2], float)).T) >= APART]
    if not len(grid):
        return None
    for n in C.nav_index(ctx).around(space, pos, move):
        g = n._geom()
        at = [int(i) for i in np.flatnonzero(np.abs(g[3] - pos[2]) <= C.STOP_LEVEL) if comp.get((n.fk, int(i))) == home]
        if not at:
            continue
        segs = R._boundary(n)
        for i in at:
            A, Bb, D = (np.asarray(g[k][i], float) for k in range(3))
            M = np.array([Bb[:2] - A[:2], D[:2] - A[:2]]).T
            if abs(np.linalg.det(M)) < 1e-6:
                continue
            uv = np.linalg.solve(M, (grid - A[:2]).T).T   # the grid's points that lie on this triangle
            for u, v in uv[(uv >= 0).all(axis=1) & (uv.sum(axis=1) <= 1)]:
                q = A + u * (Bb - A) + v * (D - A)
                score = math.dist(q[:2], pos[:2]) + 4 * max(0.0, INSET - R._clear(segs, q))
                if score < best[0] and not _crosses(walls, pos, q):
                    best = (score, [round(float(x), 1) for x in q])
    return best[1]


def _crosses(segs, p, q) -> bool:
    if segs is None or not len(segs):
        return False
    p, q = np.asarray(p[:2], float), np.asarray(q[:2], float)
    side = lambda a, b, c: (b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0])
    a, b = segs[:, :2], segs[:, 2:]
    return bool(((side(p, q, a) * side(p, q, b) < 0) & (side(a, b, p) * side(a, b, q) < 0)).any())


def fix(ctx, comp: dict) -> tuple[list[str], list[str]]:
    """Move the faulty points of people.jsonl onto the mesh: (what moved, what a hand must set)."""
    from tools.places import hands, shut_in
    f = Path(ctx["place_dir"]) / "people.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    moved, owed, done = [], [], {}
    for r in judged(ctx, comp):
        if not r["fault"]:
            continue
        key = (r["who"], tuple(round(v) for v in r["pos"]))
        if key in done:
            continue
        mine = next((p for p in rows if p["id"].endswith(r["who"])), None)
        at = [a for a in _points(mine) if math.dist(a["pos"][:2], r["pos"][:2]) < 1.0] if mine else []
        walls = None
        if r["space"] == "exterior":
            walls = shut_in.walls_near(shut_in.solids(ctx), r["pos"], 2 * MOVE)
            # a point inside a piece, or in the crack beside it, is let out of it the nearest way
            if shut_in.closed_point(r["pos"], shut_in.solids(ctx)) or _wall_d(walls, r["pos"]) < ROOM:
                walls = None
        q = landing(ctx, comp, r["space"], r["pos"], walls) if at else None
        done[key] = q
        line = f"{r['name']}: {r['what']} {[round(v) for v in r['pos']]} in {r['space']}"
        if q is None:
            owed.append(f"{line}: {r['fault']}" + ("" if at else "; it is no point of people.jsonl (its room's arrival or a piece's own place)"))
            continue
        for a in at:
            a["pos"] = q
        moved.append(f"{line} -> {q}, {say(math.dist(q[:2], r['pos'][:2]))}")
    if moved:
        hands.write_rows(f, rows)
    return moved, owed


def apart(ctx, comp: dict) -> tuple[list[str], list[str]]:
    """No two people on one spot at one hour: (who was stood beside, what a hand must set). A person a quest places keeps
    the quest's spot, then the first in the file; each later one who keeps to a spot within a body's width of theirs at the
    same hour is stood on the nearest free floor of the arrival's island, APART from everyone there then, no wall between."""
    from tools.places import hands, life, shut_in
    f = Path(ctx["place_dir"]) / "people.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    qf = f.with_name("quests.jsonl")
    quest = [json.loads(x) for x in qf.read_text().splitlines() if x.strip()] if qf.exists() else []
    fixed = [q["pos"] for q in quest if q.get("pos") and "npc." in str(q.get("ref"))]

    def stays(p):
        got: dict = {}
        for s in p.get("routine") or []:
            at = s.get("at") or {}
            if s.get("kind") in life.STAY and at.get("pos") and (at.get("radius") or 0) < life.ROAM:
                got.setdefault((at["space"], *(round(v) for v in at["pos"])), set()).update((s["start"] + h) % 24 for h in range(s["hours"]))
        return got

    def placed(p):
        return any(math.dist(k[1:3], q[:2]) < 2 for k in stays(p) for q in fixed)
    taken, moved, owed = [], [], []
    for p in sorted(rows, key=lambda p: not placed(p)):
        for (space, *pos), hours in stays(p).items():
            there = [t for sp, t, h in taken if sp == space and h & hours and math.dist(t[:2], pos[:2]) < 4 * MOVE]
            if any(math.dist(t[:2], pos[:2]) < life.BODY for t in there):
                walls = shut_in.walls_near(shut_in.solids(ctx), pos, 4 * MOVE) if space == "exterior" else None
                q = landing(ctx, comp, space, pos, walls, there) or landing(ctx, comp, space, pos, walls, there, 3 * MOVE)
                line = f"{p.get('name')}: {pos} in {space}"
                if q is None:
                    owed.append(f"{line}: no free floor within {say(3 * MOVE)}")
                    continue
                for a in _points(p):
                    if a.get("space") == space and [round(v) for v in a["pos"]] == pos:
                        a["pos"] = q
                moved.append(f"{line} -> {q}")
                pos = q
            taken.append((space, pos, hours))
    if moved:
        hands.write_rows(f, rows)
    return moved, owed


def _points(p: dict) -> list[dict]:
    """Every {space, pos} a person's row stands them at: work, home, each stop, each patrol point."""
    pts = p.get("patrol") or []
    pts = (pts.get("points") or []) if isinstance(pts, dict) else pts
    got = [p.get("work"), p.get("home_at"), *(s.get("at") for s in p.get("routine") or []), *(q for q in pts if isinstance(q, dict))]
    return [a for a in got if isinstance(a, dict) and a.get("pos")]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places people_mesh", description=__doc__.split("\n\n")[0])
    ap.add_argument("places", nargs="+")
    ap.add_argument("--out")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--fix", action="store_true")
    o = ap.parse_args(argv)
    from tools.places import check as C, reach as R
    shared: dict = {}
    bad = 0
    for pid in o.places:
        out, said = R.built_out(pid, Path(o.out) if o.out else None, C.B.OUT)
        if out is None:
            print(f"people_mesh: {said}")
            return 2
        if said:
            print(f"people_mesh: {said}")
        ctx = C.load(pid, out, shared)
        comp = C.components(ctx["navs"], C.door_pairs(ctx))
        rows = judged(ctx, comp)
        wrong = [r for r in rows if r["fault"]]
        for r in rows if o.all else wrong:
            print(f"{pid} | {r['name']} | {r['what']} | {r['space']} | {[round(v) for v in r['pos']]} | {r['fault'] or 'right'}")
        print(f"{pid}: {len({r['who'] for r in rows})} people, {len(rows)} spots, {len(wrong)} not on the mesh the arrival reaches")
        bad += len(wrong)
        if o.fix and wrong:
            moved, owed = fix(ctx, comp)
            print("\n".join([f"moved {x}" for x in moved] + [f"by hand: {x}" for x in owed]))
        if o.fix:
            moved, owed = apart(ctx, comp)
            print("\n".join([f"stood beside {x}" for x in moved] + [f"by hand: {x}" for x in owed]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
