"""A thing of ours that stands where the game's rules let nothing stand (nobody can open or lie on it, it blocks a doorway, it cuts into a wall) goes to the
nearest place that is free, with all that lies on it and the seats drawn up to it.

    python -m tools.places.placing moved <place> [--rooms A,B] [--again] [--dry]      (the command's step `move`)

The free places are found first, from the triangles of everything that stands about it at its own height (`free`), nearest first; the room's one judge
(rooms_rest.judge) then says of each whether the thing can be used there and nothing beside it is spoilt. A room is read again only when its rows changed.
What has no such place within REACH is told, for its own list to give it another wall."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REACH = 210.0       # units, three metres: past it a thing has left the group it was written into
CELL = 3.0          # units, in plan
HIGH = 8.0          # units, up
TOUCHES = 3.0       # units: as much of its own rim as may touch what it stands beside
APART = 9.0         # units: two free places nearer each other than this are one to the judge
MOST = 40           # free places asked of the judge
STILL = 40.0        # units: a place this near one where the way stayed shut shuts it too
DRAWN_UP = 75.0     # units from a table's edge to a seat that is its own


def free(own: np.ndarray, about: np.ndarray, reach: float = REACH, cell: float = CELL) -> np.ndarray:
    """Every shift (dx, dy) within `reach` at which the points `own` meet none of the points `about`, nearest first."""
    lo = own.min(0)
    mid = (own.min(0) + own.max(0))[:2] / 2
    half = np.maximum((own.max(0) - own.min(0))[:2] / 2, 1e-6)
    p = own[own[:, 2] > lo[2] + TOUCHES].copy()
    if not len(p):
        p = own.copy()
    p[:, :2] = mid + (p[:, :2] - mid) * np.maximum(0.0, 1 - TOUCHES / half)
    n = int(reach // cell)
    base = np.array([*(np.floor(p[:, :2].min(0) / cell) - n - 1), np.floor(p[:, 2].min() / HIGH)])
    grid = lambda q: np.column_stack((np.floor(q[:, :2] / cell), np.floor(q[:, 2] / HIGH))).astype(int) - base.astype(int)  # noqa: E731
    mine = np.unique(grid(p), axis=0)
    size = mine.max(0) + [n + 2, n + 2, 1]
    full = np.zeros(size, bool)
    q = grid(about) if len(about) else np.zeros((0, 3), int)
    q = q[((q >= 0) & (q < size)).all(1)]
    full[tuple(q.T)] = True
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if i * i + j * j <= n * n and (i or j) and not full[mine[:, 0] + i, mine[:, 1] + j, mine[:, 2]].any():
                out.append((i * cell, j * cell))
    out = np.array(out, float).reshape(-1, 2)
    return out[np.argsort(np.hypot(*out.T), kind="stable")]


def with_it(sc, i: str, seats: bool = True) -> set:
    """What goes where this thing goes: all that lies on it, the light each carries, and (`seats`) the seats drawn up to a table."""
    from tools.places import shape, use_space
    ours = {p["id"]: p for p in sc.pieces if p["id"].startswith("LAY") and p.get("m") is not None}
    S = {k: shape.posed(p) for k, p in ours.items()}
    down, todo = {i}, [i]
    while todo:
        b = S[todo.pop()]
        for k, a in S.items():
            if k not in down and a.lo[2] > b.lo[2] + HIGH and (a.lo[:2] < b.hi[:2]).all() and (a.hi[:2] > b.lo[:2]).all() and shape.rests_on(a, b):
                down.add(k)
                todo.append(k)
    seat = lambda p: any(m[4] == use_space.SIT for m in use_space.markers(p.get("model")))  # noqa: E731
    if seats and not seat(ours[i]) and ours[i].get("kind") != "container":
        b = S[i]
        for k, p in ours.items():
            mid = (S[k].lo + S[k].hi)[:2] / 2
            to = np.clip(mid, b.lo[:2], b.hi[:2]) - mid
            if k in down or not seat(p) or np.hypot(*to) > DRAWN_UP or abs(S[k].lo[2] - b.lo[2]) > 20:
                continue
            a = float((sc.refs[k].get("rot") or [0, 0, 0])[2])
            if np.hypot(*to) < 1 or np.dot(to / np.hypot(*to), [np.sin(a), np.cos(a)]) > 0.7:
                down.add(k)
    return down | {f"{k}L" for k in down if f"{k}L" in sc.refs}


def strokes(sc, ids: set, shift) -> list:
    """The strokes that take these rows over by `shift`."""
    out = []
    for i in sorted(ids):
        r = sc.refs[i]
        to = dict(r, pos=[round(float(r["pos"][0] + shift[0]), 2), round(float(r["pos"][1] + shift[1]), 2), r["pos"][2]])
        out += [dict(op="ref.remove", space=sc.space, id=i, call="fault", before=r), dict(op="ref.add", space=sc.space, call="fault", _free=True, ref=to)]
    return out


def world(p: dict) -> np.ndarray:
    """A piece's own triangles where it stands."""
    from tools.places import interiors
    from tools.places.look import outline
    t = outline.model_tris(p["model"]) if p.get("model") else None
    return np.zeros((0, 3, 3)) if t is None or not len(t) else np.asarray(interiors._world_tris(t, np.asarray(p["m"], float)), float)


def places(sc, i: str, group: set | None = None, apart: float = APART):
    """(what goes with it, its free places nearest first and no two alike)."""
    from . import fast
    group = group or with_it(sc, i)
    of = {p["id"]: p for p in sc.pieces if p.get("m") is not None}
    own = np.concatenate([fast.points(world(of[k]), CELL) for k in group if k in of])
    lo, hi = own.min(0) - [REACH + 5, REACH + 5, 0], own.max(0) + [REACH + 5, REACH + 5, 0]
    about = [np.zeros((0, 3))]
    for k, p in of.items():
        if k in group or p.get("kind") in ("light", "marker", "sound"):
            continue
        t = world(p)
        t = t[((t.min(1) <= hi) & (t.max(1) >= lo)).all(1)]
        if len(t):
            about.append(fast.points(t, CELL))
    kept: list = []
    for d in free(own, np.concatenate(about)):
        if all(np.hypot(*(d - e)) >= apart for e in kept):
            kept.append(d)
            if len(kept) == MOST:
                break
    return group, kept


def beside(sc, ids: set, far: float) -> set:
    """Our things within `far` units of any of these, and they themselves."""
    from tools.places import shape
    S = {p["id"]: shape.posed(p) for p in sc.pieces if p["id"].startswith("LAY") and p.get("m") is not None}
    about = [S[i] for i in ids if i in S]
    return {k for k, a in S.items() if k in ids or any((a.lo <= b.hi + far).all() and (a.hi >= b.lo - far).all() for b in about)}


def one(sc, i: str, judge, was: set, still=None):
    """(the strokes, how far in metres) that take this thing to the nearest free place where the judge finds nothing against it nor anything new
    against what stands about it; None where there is none. `still(strokes)`: what else must be so there."""
    from tools.places import rooms_rest
    from .validate import TOUCH
    group, spots = places(sc, i, apart=APART if still is None else STILL / 2)
    shut: list = []
    for d in spots:
        if any(np.hypot(*(d - e)) < STILL for e in shut):
            continue
        ops = strokes(sc, group, d)
        v = rooms_rest.after(sc, ops)
        said = {rooms_rest._key(f) for f in judge(v, beside(sc, group, TOUCH) | beside(v, group, TOUCH))}
        if any(k[0] == i for k in said) or said - was:
            continue
        if still is None or still(ops):
            return ops, float(np.hypot(*d)) / 70
        shut.append(d)
    return None


def room(place: str, name: str) -> dict:
    """{ops, went: [line], stays: [line]} for one room as its files stand."""
    from tools.places import rooms_rest
    from tools.places.look.scene import Scene
    sc = Scene(place, None, space=name)
    judge = lambda v, only=None: rooms_rest.judge(v, only=only)  # noqa: E731
    found, out = judge(sc), dict(ops=[], went=[], stays=[])
    for i in sorted({f["id"] for f in found if str(f["id"]).startswith("LAY")}):
        was = {rooms_rest._key(f) for f in found}
        why = next((f for f in found if f["id"] == i), None)
        if why is None:                 # what stood in its way has gone since
            continue
        of = sc.refs[i]
        said = f"{i} ({of.get('edid') or of.get('why') or of['base']}): {why['rule']}, {str(why['into'])[:120]}"
        got = one(sc, i, judge, was)
        if got is None:
            out["stays"].append(said)
            continue
        out["ops"].append(got[0])
        out["went"].append(f"{said}: moved {got[1]:.2f} m")
        sc = rooms_rest.after(sc, got[0])
        found = judge(sc)
    return out


def kept(place: str) -> Path:
    return Path.home() / ".argonia/scratch/furnish" / place / "moved.json"


def main(argv: list) -> int:
    from tools.places import rooms_rest
    from tools.places.look import verbs
    from . import roomkey
    place, f = argv[0], kept(argv[0])
    base = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces"
    names = argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else sorted(d.name for d in base.iterdir() if d.name != "exterior" and (d / "refs.jsonl").exists())
    last = json.loads(f.read_text()) if f.exists() else {}
    went = stays = 0
    for n in names:
        if '"LAY' not in (base / n / "refs.jsonl").read_text():
            continue
        if "--again" not in argv and last.get(n, {}).get("rows") == roomkey.rows(place, n):
            got = dict(ops=[], went=[], stays=last[n]["stays"])
        else:
            got = room(place, n)
            rooms_rest.release()
        for w in got["went"]:
            print(f"{n} {w}", flush=True)
        for w in got["stays"]:
            print(f"{n} {w}: no free place within {REACH / 70:.0f} m; its list gives it another wall", flush=True)
        went, stays = went + len(got["went"]), stays + len(got["stays"])
        if "--dry" in argv:
            continue
        if got["ops"]:
            verbs.write_agent_save(place, got["ops"], "a thing nobody could use, or in a way, goes to the nearest free place")
        last[n] = dict(rows=roomkey.rows(place, n), stays=got["stays"])
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(last))
    print(f"{place}: {went} things moved to the nearest free place, {stays} with none, in {len(names)} rooms", flush=True)
    return 1 if stays else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
