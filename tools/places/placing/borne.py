"""What a player can take lies on something solid: `placing borne <place> [--rooms A,B] [--settle] [--take-up]`.

`--settle` lays each thing that would come down SETTLE or less, on a shelf made again since it was laid, where it comes to rest, and
writes only those rows; one that would sink into what is drawn there, or falls farther, is said and stays for its room's next run.
`--take-up` is for a room that gets no other run: what still falls after settling is taken out of its rows, unless a row of the place speaks of it
(`placing loose <place> --every --write` then takes its stock row).

A thing is drawn on what is drawn under it and the game holds it by what is solid there, and the two differ: a sill's stone is
drawn to its front edge and is solid only from twelve units in, a basket's rim is drawn and its hollow is not solid. Nothing holds a loose thing up by
its record either: of Skyrim's 58,089 loose things placed in Skyrim.esm, 2.1% carry Don't Havok Settle; the rest lie on
what is solid. So each loose thing of a room is let down, by the real solid triangles, onto the solid of all else that stands there.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

DROP = 0.08        # m: a fall no player sees; a small model is solid to within this of what is drawn
SETTLE = 0.25      # m: a jar stood a little over its board; farther is another shelf, which its room's run chooses
NEAR = 6.0         # m: another piece whose origin is farther off than its own reach and this bears nothing here
GRID = 7           # rays a side over a thing's foot


@lru_cache(maxsize=None)
def solid(base: str):
    """A base's solid triangles in its own units, or None."""
    from tools.places.draft_bundle import catalogue
    from tools.places.seat import _collision_tris
    m = (catalogue().get(base) or {}).get("model")
    try:
        t = _collision_tris(m) if m else None
    except (OSError, ValueError, KeyError, IndexError, AttributeError, SystemExit):
        return None
    return None if t is None or not len(t) else np.asarray(t, float).reshape(-1, 3, 3)


@lru_cache(maxsize=None)
def drawn(base: str):
    """A base's drawn triangles in its own units, or None."""
    from tools.places.draft_bundle import catalogue
    from tools.places.look import outline
    m = (catalogue().get(base) or {}).get("model")
    try:
        t = outline.model_tris(m) if m else None
    except (OSError, ValueError, KeyError, IndexError, AttributeError, SystemExit):
        return None
    return None if t is None or not len(t) else np.asarray(t, float).reshape(-1, 3, 3)


def drop(thing: np.ndarray, under: np.ndarray) -> float:
    """How far these triangles come down before they meet those (metres; inf when nothing is under them)."""
    from .geom import Rays
    p = thing.reshape(-1, 3)
    lo, hi = p.min(0), p.max(0)
    x, y = (np.linspace(lo[k] + (hi[k] - lo[k]) * 0.04, hi[k] - (hi[k] - lo[k]) * 0.04, GRID) for k in (0, 1))
    at = np.array([[a, b] for a in x for b in y])
    foot = Rays(thing).cast(np.column_stack((at, np.full(len(at), lo[2] - 0.05))), [0.0, 0.0, 1.0])[0] + lo[2] - 0.05
    met = np.isfinite(foot)
    if not met.any() or not len(under):
        return np.inf
    down = Rays(under).cast(np.column_stack((at[met], foot[met] + 0.05)), [0.0, 0.0, -1.0])[0] - 0.05
    return float(down.min())


def unborne(rows: list, only=None, by=None) -> list:
    """[(row, how far it falls)] of the loose things of a space with nothing solid under them (`by=drawn`: nothing drawn)."""
    from scipy.spatial import cKDTree

    from tools.places import xform
    from tools.places.draft_bundle import catalogue

    from .hung import _reach
    from .resting import LOOSE
    cat = catalogue()
    mine = [i for i, r in enumerate(rows) if (cat.get(r["base"]) or {}).get("type") in LOOSE and (r.get("layout") if only is None else r["id"] in only)]
    if not mine:
        return []

    @lru_cache(maxsize=None)
    def tris(i):
        t = (by or solid)(rows[i]["base"])
        if t is None:
            return None
        M = np.asarray(xform.matrix(rows[i]["pos"], rows[i].get("rot") or [0, 0, 0], rows[i].get("scale") or 1.0), float)
        q = ((t.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / 70).reshape(-1, 3, 3)
        a, b = q.min(1), q.max(1)
        return q, a, b, a.min(0), b.max(0)
    at = np.array([r["pos"] for r in rows], float) / 70
    tree = cKDTree(at)
    big = [i for i, r in enumerate(rows) if _reach(r["base"]) / 70 > NEAR / 2]
    out = []
    for i in mine:
        if tris(i) is None:
            continue
        t, _a, _b, lo, hi = tris(i)
        near = []
        for k in {*tree.query_ball_point(at[i], NEAR), *big} - {i}:
            if tris(k) is None:
                continue
            q, a, b, low, high = tris(k)
            if (low[:2] >= hi[:2]).any() or (high[:2] <= lo[:2]).any() or low[2] >= lo[2] + 0.1:
                continue
            q = q[((a[:, :2] < hi[:2]) & (b[:, :2] > lo[:2])).all(1) & (a[:, 2] < lo[2] + 0.1)]
            if len(q):
                near.append(q)
        d = drop(t, np.concatenate(near) if near else np.zeros((0, 3, 3)))
        if d > DROP:
            out.append((rows[i], d))
    return out


def falling(refs: dict, stand: list) -> dict:
    """{id: why} of the loose things of a run ({id: ref}) that would fall among what stands: what lay on one that goes is asked again."""
    from tools.places.draft_bundle import catalogue
    out: dict = {}
    while True:
        rows = [*(dict(r, id=f"new:{k}") for k, r in refs.items() if k not in out), *(r for r in stand if r.get("pos") and r.get("base") and not r.get("removed"))]
        got = {r["id"][4:]: d for r, d in unborne(rows, {f"new:{k}" for k in refs})}
        if not got:
            return out
        out.update({k: f"it would fall{f' {d * 100:.0f} cm' if np.isfinite(d) else ''} when the room loads: {(catalogue().get(refs[k]['base']) or {}).get('edid')} "
                       "lies where its shelf is drawn and not solid" for k, d in got.items()})


def stood(f: Path) -> list:
    """All that stands in the space of this refs.jsonl: its own rows and, where the room is a copy of a source's, the source's under them
    (draft_bundle.copy_space, as the game files are made): a table the source left there is what a thing of ours lies on."""
    from tools.places import draft_bundle as D
    rows, s = [r for r in map(json.loads, f.read_text().splitlines()) if r], f.parent / "space.json"
    info = json.loads(s.read_text()) if s.exists() else {}
    if f.parent.name != "exterior" and info.get("copy_of"):
        place = json.loads((f.parents[2] / "place.json").read_text())
        rows = D.copy_space(info, rows, D.BUNDLES / f"src.{place['source_id']}")
    return [r for r in rows if r.get("pos") and r.get("base") and not r.get("removed")]


def settle(rows: list) -> tuple[dict, list]:
    """({id: how far down it is laid}, [the rows left as they are]): the lowest first, since what stands on one comes down with it.
    `rows` are moved where they lie."""
    down: dict = {}
    for _ in range(4):
        bad = sorted(unborne(rows), key=lambda q: q[0]["pos"][2])
        seen = {r["id"]: d for r, d in unborne(rows, {r["id"] for r, _d in bad}, by=drawn)}      # nothing drawn is in the way of so much
        go = [(r, d) for r, d in bad if d <= SETTLE and seen.get(r["id"], 0.0) > d - 0.03]
        if not go:
            return down, bad
        for r, d in go:
            r["pos"][2] = round(r["pos"][2] - d * 70, 2)
            down[r["id"]] = down.get(r["id"], 0.0) + d
    return down, unborne(rows)


def _written(f: Path, rows: list, down: dict) -> None:
    """Only the heights of the rows moved, each line else as it stands."""
    now, out = {r["id"]: r for r in rows if r["id"] in down}, []
    for line in f.read_text().splitlines():
        was = json.loads(line) if line.strip() else {}
        if was.get("id") in now:
            for sep in ((",", ":"), (", ", ": ")):
                line = line.replace(json.dumps(was["pos"], separators=sep), json.dumps(now[was["id"]]["pos"], separators=sep))
            assert json.loads(line)["pos"] == now[was["id"]]["pos"]
        out.append(line)
    f.write_text("\n".join(out) + "\n")


def spoken_of(folder: Path, stock: Path, by: str | None = None) -> str:
    """All that a place's own files say outside its rooms' rows and its saved edits: a thing whose id is in it is promised to somebody.
    `by`: the mark of the chests a tool filled, left out."""
    from .loose import WHY
    said = [f.read_text() for f in folder.glob("*.json*") if not f.name.startswith("formids")]      # every thing has a form id
    doc = json.loads(stock.read_text()) if stock.exists() else {}
    doc["loose"] = [q for q in doc.get("loose") or [] if not str(q.get("why")).startswith(WHY)]     # what `placing loose` writes of each thing laid
    doc["containers"] = [c for c in doc.get("containers") or [] if by is None or by not in (c.get("cites") or [])]
    return "\n".join([*said, json.dumps(doc)])


def promised(place: str, rows: list) -> set:
    """Those of these rows the place's own files speak of, by hand: a chest somebody filled for a reason, a thing a person or a quest is given. What
    `stock.fill` wrote of itself is no promise: it is written again for whatever stands there next."""
    from tools.places.stock.fill import MARK
    root = Path(__file__).resolve().parents[3] / "newworld"
    said = spoken_of(root / "places" / place, root / "sources/stock/places" / f"{place}.json", by=MARK)
    return {r["id"] for r in rows if r["id"].split(".")[-1] in said}


def take_up(f: Path, gone: set) -> None:
    """The rows without these, each line else as it stands."""
    f.write_text("".join(x for x in f.read_text().splitlines(True) if not x.strip() or json.loads(x).get("id") not in gone))


def main(argv: list[str]) -> int:
    root, hits = Path(__file__).resolve().parents[3] / "newworld/places" / argv[0] / "spaces", 0
    rooms = argv[argv.index("--rooms") + 1].split(",") if "--rooms" in argv else None
    said = spoken_of(root.parent, root.parents[2] / "sources/stock/places" / f"{argv[0]}.json") if "--take-up" in argv else ""
    for f in sorted(root.glob("*/refs.jsonl")):
        if f.parent.name == "exterior" or rooms and f.parent.name not in rooms:
            continue
        rows = stood(f)
        if "--settle" in argv:
            down, _ = settle(rows)
            if down:
                _written(f, rows, down)
                print(f"{f.parent.name}: {len(down)} laid down where they come to rest", flush=True)
        fall = unborne(rows)
        while "--take-up" in argv and (gone := {r["id"] for r, _d in fall if r["id"].split(".")[-1] not in said}):
            take_up(f, gone)
            print(f"{f.parent.name}: {len(gone)} taken up: {', '.join(sorted(gone))}", flush=True)
            rows = [r for r in rows if r["id"] not in gone]
            fall = unborne(rows)           # what lay on one of them is asked again
        for r, d in fall:
            hits += 1
            print(f"{f.parent.name} {r['id']} {r['base']} at {[round(v) for v in r['pos']]}: nothing solid is under it" + (f" for {d * 100:.0f} cm" if np.isfinite(d) else "") + f" ({r.get('why')})", flush=True)
    print(f"{argv[0]}: {hits} loose things fall when their room loads")
    return 1 if hits else 0
