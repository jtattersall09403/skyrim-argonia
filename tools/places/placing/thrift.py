"""What grows in a place's streets, brought to the fewest triangles that dress them as Skyrim's are.

    python -m tools.places.placing thrift <place> [--ops ops.json] [--cure ops.json | --write "<why>"]

`tools.places furnish` runs it on every streets run before anything is written (`sown`), so a place comes out at its cost the first time;
`--write` does the same to a place that was planted before.

A Skyrim street is dressed by a few plants that each fill a good part of a walker's view (newworld/sources/life/skyrim_streets.json: 3 to 6 a
hundred square metres), and its whole heaviest view holds 100 to 300 of them. Planted by the length of a wall, ours came to ten times as many,
most of them behind one another, and were most of what the view cost (tools/kits/view_cost.py).

So each plant is asked what it shows: from every stand of every street and space a look every ten degrees round, as the measure of a dressed
street takes them (street_life.looks), and each ray is the plant's it meets. A small plant with room round it stands nearer the size it was modelled at, where it shows twice as much for the same triangles, and a dear plant has given way to its light kin before that (kin.py), but not where the ground has little to spare (`needed`). A plant that shows little for its triangles, in looks that have
plenty without it, is not planted, while each ground it is seen from stays over its mark (FULL: Skyrim's middle street and yard with a tenth
over, in dressed share and in blank looks both). What was behind it is then seen in its place, so the looks are cast again after each round.
Trees, potted plants, goods, lamps and whatever a hand set are never touched, and a ground that is short keeps all that shows in it."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

from . import street_life as L
from .geom import Rays

GROWN = re.compile(r"^(hangs down the wall|with (climb|foot|bank|verge)\d+|grows (beside the road|at the edge of the trodden ground|at the wall's foot))")
FULL = 1.1          # of Skyrim's middle dressed share, that stays
BLANK = 0.9         # of Skyrim's middle share of blank looks, the most that may be
SPARE = 1.3         # times its mark: a ground that shows less keeps its plants as they are
ROUND = 0.3         # of what a ground has over its mark, the most one round takes: what a plant hid is seen when it goes
ROUNDS = 16
TURNS = 36


def plant(r: dict) -> bool:
    """Whether a row is a plant this may leave out: a run of ours along a street, or one the kit's own code set by the hundred in the earth or
    along a wall's ledge (never what fills a pot, and never a tree)."""
    if r.get("locked"):
        return False
    if r.get("layout"):
        return bool(GROWN.match(str(r.get("why"))))
    kit = r.get("kit") or {}
    return r.get("kind") == "plant" and bool(kit.get("plant")) and kit.get("in") in ("built in", "earth")


def shares(at: np.ndarray, rays: Rays, mark: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(each look's dressed share, stands by turns; the triangle each ray meets, -1 for none; each ray's own part of a look's near view)."""
    az, pt = np.radians(np.arange(TURNS) * 360 / TURNS), np.radians(L.PITCH)
    d = np.array([[np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)] for a in az for b in pt])
    floor = np.tile([L.EYE / -np.sin(b) <= L.FAR if b < 0 else False for b in pt], TURNS)
    area = np.tile(np.cos(pt), TURNS)
    prims = []
    for k in range(0, len(at), 400):
        q = at[k:k + 400]
        prims.append(rays.cast(np.repeat(q + [0, 0, L.EYE], len(d), axis=0), np.tile(d, (len(q), 1)), L.FAR)[1].reshape(len(q), -1).astype(np.int32))
    prim = np.concatenate(prims)
    good = np.where(prim >= 0, mark[prim], 0) > 0
    near = (prim >= 0) | floor
    w = range(-(L.WIDE // 20), L.WIDE // 20 + 1)
    g, n = ((v * area).reshape(len(at), TURNS, -1).sum(2) for v in (good, near))
    g, n = (sum(np.roll(v, i, axis=1) for i in w) for v in (g, n))
    n = np.maximum(n, 1e-6)
    share = g / n
    # a ray is in the looks either side of its own: what it adds there counts for more where there is little else
    worth = sum(np.roll(1 / n / (share + 0.03), i, axis=1) for i in w) / len(w)
    return share, prim, (np.repeat(worth, len(L.PITCH), axis=1) * area).astype("f4")


def spend(ground: np.ndarray, at: np.ndarray, tri: np.ndarray, mark: np.ndarray, own: np.ndarray, cost: np.ndarray, marks: list, say=None) -> np.ndarray:
    """Which plants are not planted. `ground`: whose ground each stand is on; `own`: the plant each triangle is of, -1 for all else; `cost`: each
    plant's triangles; `marks`: for each ground (the least dressed share, the most blank looks)."""
    gone, left, stay = np.zeros(len(cost), bool), np.ones(len(tri), bool), np.zeros(len(cost), bool)
    last, was = np.zeros((len(marks), len(cost))), np.zeros(len(marks), bool)
    for turn in range(ROUNDS):
        keep = np.flatnonzero(left)
        share, prim, worth = shares(at, Rays(tri[keep]), mark[keep])
        seen = met(ground, prim, worth, own[keep], len(cost), len(marks))
        spare, over = np.zeros(len(marks)), np.zeros(len(marks), bool)
        for g, (full, blank) in enumerate(marks):
            q = share[ground == g]
            if len(q) and np.median(q) > full and (q < 0.01).mean() < blank:
                spare[g], over[g] = seen[g].sum() * min(1.0, 1 - full / np.median(q)) * ROUND, True
        back = gone & (last[was & ~over] > 0).any(0)          # a ground the last round brought under its mark has what it lost again, for good
        gone &= ~back
        stay |= back
        was, last = over, np.zeros_like(last)
        value = seen.sum(0) / cost
        n = 0
        for p in np.argsort(value, kind="stable"):
            if gone[p] or stay[p] or (seen[:, p] > spare).any():
                continue
            last[:, p] = seen[:, p]
            spare -= seen[:, p]
            gone[p], n = True, n + 1
        left = ~((own >= 0) & gone[np.maximum(own, 0)])
        if say:
            say(f"  round {turn + 1}: {n} not planted, {int(back.sum())} put back, {int(cost[~gone].sum()):,} triangles left in {int((~gone).sum())}")
        if not back.any() and n < max(3, 0.004 * len(cost)):
            return gone & ~(last > 0).any(0)                   # the last few were never looked at again: they stay
    return gone & ~(last > 0).any(0)


def met(ground, prim, worth, who_of, n: int, grounds: int) -> np.ndarray:
    """What each ground's stands see of each of n plants. `who_of`: the plant each triangle is of."""
    who = np.where(prim >= 0, who_of[prim], -1)
    r, c = np.nonzero(who >= 0)
    seen = np.zeros((grounds, n))
    np.add.at(seen, (ground[r], who[r, c]), worth[r, c])
    return seen


def laid(place: str, ops=None, of=None) -> tuple | None:
    """The place's grounds and plants (or the rows `of`, by id) with the strokes `ops` on them: (the rows, the plants' ids, `spend`'s arguments)."""
    import shapely as sh

    from tools.places.look import outline
    lines: dict = {}
    got = L.grounds(place, lines)
    if not got:
        return None
    f = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces/exterior/refs.jsonl"
    rows = {r["id"]: r for r in map(json.loads, filter(str.strip, f.read_text().splitlines()))}
    for o in ops or []:
        if o.get("op") in ("delete", "ref.remove"):
            rows.pop(o.get("id"), None)
        elif o.get("ref"):
            rows[o["ref"]["id"]] = o["ref"]
    whose: list = []
    _things, tri, mark, _pieces = L.stood(place, sh.union_all([g for _k, g, _z in got.values()]), ops, whose)
    outline._TRIS.clear()
    size: dict = {}
    for i, n in whose:
        if (r := rows.get(i)) and (plant(r) if of is None else i in of):
            size[i] = size.get(i, 0) + n
    ids = list(size)
    num = {i: n for n, i in enumerate(ids)}
    own = np.repeat([num.get(i, -1) for i, _n in whose], [n for _i, n in whose])
    rays, goods = Rays(tri[mark == 0]), Rays(tri[mark > 1])
    b, at, ground, marks = L.bar(), [], [], []
    for name, (kind, g, z) in got.items():
        q = L.walked(g, lines.get(name, z), rays, goods)
        if len(q):
            at.append(q)
            ground.append(np.full(len(q), len(marks)))
            marks.append((b[kind]["dressed"] * FULL, b[kind]["blank"] * BLANK))
    if not at or not ids:
        return None
    return rows, ids, (np.concatenate(ground), np.concatenate(at), tri, mark, own, np.array([size[i] for i in ids], float), marks)


def read(place: str, ops=None, say=None) -> list[dict]:
    """The place's rows that are not worth their triangles."""
    if (got := laid(place, ops)) is None:
        return []
    rows, ids, a = got
    return [rows[i] for i, k in zip(ids, spend(*a, say), strict=True) if k]


def needed(place: str, of: set[str], ops=None) -> set[str]:
    """Which of the plants and trees `of` are seen from a ground that has little to spare as it stands: a flatter kin would show less there (`SPARE`)."""
    if (got := laid(place, ops, of)) is None:
        return set()
    _rows, ids, (ground, at, tri, mark, own, _cost, marks) = got
    share, prim, worth = shares(at, Rays(tri), mark)
    seen = met(ground, prim, worth, own, len(ids), len(marks))
    poor = [g for g, (full, blank) in enumerate(marks) if np.median(q := share[ground == g]) < full * SPARE or (q < 0.01).mean() > blank / SPARE]
    return {i for i, s in zip(ids, seen[poor].sum(0), strict=True) if s > 0}


def bare(r: dict) -> dict:
    return {k: v for k, v in r.items() if k[0] != "_"}


def swapped(new: dict[str, dict], stands: dict) -> list[dict]:
    """The strokes that put a row's light kin where it stands (kin.py)."""
    return [o for i, r in new.items() for o in (dict(op="ref.remove", space="exterior", id=i, call="fault", before=bare(stands[i])),
                                                dict(op="ref.add", space="exterior", call="fault", _free=True, ref=bare(r)))]


def strokes(rows: list[dict]) -> list[dict]:
    return [dict(op="ref.remove", space="exterior", id=r["id"], call="fault", before=bare(r)) for r in rows]


def parts(ops: list[dict], most: int = 1500) -> list[list[dict]]:
    """Strokes in lists short enough for a save each (furnish.saves_of), what is taken up and put down again under one id never parted."""
    out: list = []
    for k, o in enumerate(ops):
        if not out or len(out[-1]) >= most and not (o["op"] == "ref.add" and ops[k - 1].get("id") == o["ref"]["id"]):
            out.append([])
        out[-1].append(o)
    return out


def same(a: dict, b: dict) -> bool:
    return all(a.get(k) == b.get(k) for k in ("base", "pos", "rot", "scale"))


def sown(place: str, spaces: list[list[dict]], stands: dict, kept: Path, say=None) -> list[list[dict]]:
    """A run's strokes, a list a space, without the plants not worth their triangles, and with those taken up that stand already. `kept`: what
    earlier runs left out, so that a space they placed and this one did not brings none of it back."""
    out = {r["id"]: r for r in (json.loads(kept.read_text()) if kept.exists() else [])}

    def left(o: dict) -> bool:
        return o["op"] == "ref.add" and (r := out.get(o["ref"]["id"])) is not None and same(r, o["ref"])
    from . import kin
    spaces = [[o for o in s if not left(o)] for s in spaces]
    new = {o["ref"]["id"]: o["ref"] for s in spaces for o in s if o["op"] == "ref.add"}
    light = kin.change(place, stands | new, lambda of: needed(place, of, [o for s in spaces for o in s]))
    spaces = [[{**o, "ref": light.get(o["ref"]["id"], o["ref"])} if o["op"] == "ref.add" else o for o in s] for s in spaces]
    old = {i: r for i, r in light.items() if i in stands and i not in new}
    gone = {r["id"]: r for r in read(place, [*swapped(old, stands), *(o for s in spaces for o in s)], say)}
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(json.dumps(list((out | {i: new.get(i, r) for i, r in gone.items()}).values())))         # as its space sets it, before its kin or its growth
    spaces = [[o for o in s if not (o["op"] == "ref.add" and o["ref"]["id"] in gone)] for s in spaces]
    taken = {o["id"] for s in spaces for o in s if o["op"] == "ref.remove"}
    return [*spaces, *parts(strokes([stands[i] for i in gone if i in stands and i not in taken])
                            + swapped({i: r for i, r in old.items() if i not in taken and i not in gone}, stands))]


def main(argv: list[str]) -> int:
    from . import kin
    place = argv[0]
    given = lambda n: argv[argv.index(n) + 1] if n in argv else None
    f = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces/exterior/refs.jsonl"
    stands = {r["id"]: r for r in map(json.loads, filter(str.strip, f.read_text().splitlines()))}
    light = kin.change(place, stands, lambda of: needed(place, of))
    out = [stands[r["id"]] for r in read(place, swapped(light, stands), lambda s: print(s, flush=True))]
    gone = {r["id"] for r in out}
    light = {i: r for i, r in light.items() if i not in gone}
    print(f"{place}: {len(out)} plants show too little for what they cost, {len(light)} pieces give way to a light one or stand larger")
    ops = strokes(out) + swapped(light, stands)
    if f := given("--cure"):
        Path(f).write_text(json.dumps(ops))
    if (why := given("--write")) and ops:
        from tools.places.look import verbs
        saves = [verbs.write_agent_save(place, [p], why) for p in parts(ops)]
        from tools.places.kit_plants import _stay_out
        _stay_out(place, out)                     # the kit's own are not taken in again
        print(f"written: {len(ops)} strokes, {' '.join(s['save'] for s in saves)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
