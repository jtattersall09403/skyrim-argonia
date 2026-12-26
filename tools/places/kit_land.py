"""No land stands above a kit city's paving: the check, and the cure in the place's own land patch.

    python -m tools.places.kit_land gideon,giovesse [--level X0 Y0 X1 Y1 --land <ProjectDraft>/LAND.npz] [--write]

Every upward face of the city's paving (its yards, lanes, squares and streets) is sampled each half metre and the land under
it read both ways its square may be split. Land less than 4 units under the paving, or over it, shows through as a patch
of earth or is walked on in the paving's stead. --write lowers the vertices round each such spot by the least that puts
the land under and never deeper than the paving there, on the land's own 8-unit step, as rows `by: "agent"` of the place that already writes the cell (the
first place named where none does); it never raises, and it takes no dry ground of the province's own under the water
(`crossings`, the draft check's rule). Exits 1 while a spot is left.

The heights are the world's own land. A clone that has none (a cloud session's) reads tools/cloud_data/land/<place>.npz, the
same heights for the cells round the place, and stops at any vertex outside them.

--level raises a walled yard's ground, between two corners in world units, to the kit's own: our patch gives the kit's
heights only at its pieces' feet and falls to our ground between them, so a yard wider than its feet reach sinks into a
hollow. The land under the yard's paving is lowered again in the same run."""
from __future__ import annotations

import argparse
import functools
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from tools.kits.economy import blocks as K
from tools.places.kit_intake import ROOT, UNITS, load

GROUND = re.compile(r"(Yard|Lane|Pav|Street|Plaza|Path|Road|Setts|Flags)(?!.*(Wall|Rail|Lamp|Sign))")
# a light kit names its paving pieces its own way (Tsonac's are its ground by square, and its `Yard` pieces are furniture)
OF_KIT = {"tsonac": re.compile(r"^ARGTsoGround\d"),
          "thorn": re.compile(r"^ARGTho(PaveSetts|PaveFlags|LaneFlags|IslandPave|IslandLandings|GrainYard|FortYard|TollRoad|SouthRoad|StoneQuay|ClaimsStair)"),
          "thornmoth": re.compile(r"^ARGFtm(Court|Quay|RoadWest|Toll|GateEast|GateWest)$"),
          # Highwater has no street: its people walk on the tops of its leaves and on the planks between them
          "highwater": re.compile(r"^ARGHig(Leaf|Planks)\d")}
CLEAR, STEP, WHY = 4.0, 128, ("the land lowered to lie under the kit's paving (python -m tools.places.kit_land)")
OWED = "waterline_owed.jsonl"
MOST = 1016.0          # units: the land record keeps a step between two points in a signed byte of 8 units
LEVEL = "a walled yard's ground raised to the kit's own between its pieces' feet (python -m tools.places.kit_land --level)"
SMALL = ROOT / "tools" / "cloud_data" / "land"      # the land round one place, for a clone that has no world (tools/cloud_inputs.py)


def unsaid(places: list[str], root: Path | None = None) -> list[str]:
    """The kits of these places whose paving nobody has said: their land would be judged against nothing and pass."""
    spaces = {(json.loads(f.read_text()).get("kit") or {}).get("namespace") for p in places
              if (f := (root or ROOT / "newworld" / "places") / p / "place.json").exists()}
    return sorted(n for n in spaces if n and n != "gideon" and n not in OF_KIT)


def is_paving(row: dict) -> bool:
    """Whether a kit static (a row of the kit table) is a piece people walk on."""
    return bool(OF_KIT.get(row.get("namespace"), GROUND).search(row.get("kit") or ""))


def paving(places: list[str]) -> np.ndarray:
    """Points on the paving's upward faces, world units."""
    table, geo, out = load(), {}, []
    for r in (r for p in places for r in K.rows_of(p)):
        t = table.get(r["base"], {})
        if not is_paving(t):
            continue
        f = K.model_file(r, table)
        if f not in geo:
            t, leaf = K.faces(K.once(f)[1])
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            geo[f] = t[~leaf & (n[:, 2] > .7 * np.linalg.norm(n, axis=1).clip(1e-12))]
        if len(geo[f]):
            t = geo[f] @ (K.turn(*r["rot"]) * r["scale"]).T
            # a hair in from each edge, so a kerb's own face never speaks for the step beside it
            t = t + (t.mean(1, keepdims=True) - t) * .02
            out.append(np.concatenate([K.spread(t.astype("f8"), .5)[0], t.reshape(-1, 3)]) * UNITS + r["pos"])
    return np.concatenate(out) if out else np.zeros((0, 3))      # a landing on a beach has no paving


def weights(P: np.ndarray) -> list[tuple[np.ndarray, np.ndarray]]:
    """[(vertices (n, 3, 2), weights (n, 3))] of the land triangle over each point, for each way its square is split."""
    g = np.floor(P[:, :2] / STEP).astype(int)
    u, v = (P[:, :2] / STEP - g).T
    o = np.ones_like(u)
    a = np.where((u >= v)[:, None, None], [[0, 0], [1, 0], [1, 1]], [[0, 0], [0, 1], [1, 1]])
    wa = np.where((u >= v)[:, None], np.column_stack([o - u, u - v, v]), np.column_stack([o - v, v - u, u]))
    b = np.where((u + v <= 1)[:, None, None], [[0, 0], [1, 0], [0, 1]], [[1, 1], [0, 1], [1, 0]])
    wb = np.where((u + v <= 1)[:, None], np.column_stack([o - u - v, u, v]), np.column_stack([u + v - 1, o - u, o - v]))
    return [(g[:, None] + a, wa), (g[:, None] + b, wb)]


def lowered(P: np.ndarray, height, clear: float = CLEAR, floor=None) -> tuple[dict, int]:
    """({(gx, gy): change in units, a multiple of 8}, points the land stood over) that puts `height(gx, gy)` under P, no
    vertex lower than `floor(gx, gy)`."""
    W = weights(P)
    V = np.concatenate([w[0].reshape(-1, 2) for w in W])
    keys, back = np.unique(V, axis=0, return_inverse=True)
    was = np.array([height(int(x), int(y)) for x, y in keys], float)
    least = np.array([floor(int(x), int(y)) if floor else -np.inf for x, y in keys], float)
    n = len(P)
    I = [back.ravel()[i * 3 * n:(i + 1) * 3 * n].reshape(n, 3) for i in range(2)]   # noqa: E741
    z, over = was.copy(), np.zeros(n, bool)
    for turn in range(400):
        worst = np.zeros(len(keys))
        for i, (_, w) in zip(I, W):
            e = (z[i] * w).sum(1) - (P[:, 2] - clear)
            k = e > .01
            if not turn:
                over |= k
            # no vertex goes deeper than the paving itself asks: a bed just under it, never a pit beside it
            room = np.minimum(z[i][k] - P[k, 2:] + clear, z[i][k] - least[i][k]).clip(0)
            q = w[k] * (room > 0)
            step = np.minimum(e[k, None] * q / (q ** 2).sum(1, keepdims=True).clip(1e-12), room)
            np.maximum.at(worst, i[k].ravel(), step.ravel())
        if not worst.any():
            break
        z -= worst
    d = np.maximum(np.floor((z - was + 1e-6) / 8) * 8, np.ceil((least - was) / 8) * 8)
    return {tuple(map(int, k)): float(x) for k, x in zip(keys, d) if x < 0}, int(over.sum())


def patched(places: list[str], root: Path | None = None, by: str | None = None, why: str | None = None) -> tuple[dict, dict]:
    """({vertex: every place's change there, the first place named speaking first}, {cell: (the place that writes it, its
    rows' changes)}): a cell's ground is written by one place alone (draft check, landshare). `by`, `why`: only the rows that say so."""
    from tools.places.build import jsonl, summed_land
    total, cells, root = {}, {}, root or ROOT / "newworld" / "places"
    names = [d.name for d in sorted(root.iterdir())]
    for p in [*places, *(n for n in names if n not in places)]:
        for (cx, cy), verts in summed_land([r for r in jsonl(root / p / "land.jsonl") if by in (None, r.get("by")) and why in (None, r.get("why"))]).items():
            cells.setdefault((cx, cy), (p, verts))
            for (row, col), dz in verts.items():
                total.setdefault((cx * 32 + col, cy * 32 + row), dz)
    return total, cells


def own_land():
    """This machine's land of the world, or None where it has none (a cloud session's clone)."""
    from tools.navmesh import world
    from tools.places.build import WORLD_DIR
    return world.Land.load(WORLD_DIR) if (WORLD_DIR / "land" / "manifest.json").is_file() else None


@functools.lru_cache(maxsize=None)
def steps_of(f: Path) -> np.ndarray:
    """A small file's heights in units, laid out as `Land.heights`."""
    print(f"no land of the world on this machine: heights read from {f}", file=sys.stderr)
    z = np.load(f)
    return z["steps"].astype("f4") * np.float32(z["step"])


class Window:
    """The land where this machine has none of the world: of the small files of the places named, the first that covers them
    all. With none named, every small file is opened, and each vertex is read from those that have it."""

    def __init__(self, places: list[str] | None = None):
        from tools.places.build import WORLD_DIR, jsonl
        files = [SMALL / f"{p}.npz" for p in places] if places else sorted(SMALL.glob("*.npz"))
        # the first and last vertex of each, west to east and south to north
        self.box = {f: (c[:2] * 32, c[2:] * 32 + 32) for f in files if f.is_file() for c in [np.load(f)["cell"].astype(int)]}
        if places and self.box:
            at = np.array([r["pos"][:2] for p in places for r in jsonl(ROOT / "newworld" / "places" / p / "spaces/exterior/refs.jsonl")]).reshape(-1, 2)
            self.box = dict([(f, (lo, hi)) for f, (lo, hi) in self.box.items() if (at >= lo * STEP).all() and (at <= hi * STEP).all()][:1])
        if not self.box:
            raise SystemExit(f"the heights of the land are missing: there is no {WORLD_DIR / 'land' / 'manifest.json'}. No small file "
                             f"covers {' and '.join(places or ['any place'])} ({', '.join(map(str, files)) or SMALL / '<place>.npz'}). The "
                             "build machine writes one: python -m tools.cloud_inputs land <place>")
        for f in self.box if places else ():
            steps_of(f)

    def block(self, lo, hi) -> np.ndarray:
        """The heights from vertex `lo` to vertex `hi`, both ends in: row 0 north, column 0 west."""
        got = [steps_of(f)[b[1] - hi[1]:b[1] - lo[1] + 1, lo[0] - a[0]:hi[0] - a[0] + 1] for f, (a, b) in self.box.items()
               if a[0] <= lo[0] and a[1] <= lo[1] and hi[0] <= b[0] and hi[1] <= b[1]]
        first, last = (f"{v[0] * STEP}, {v[1] * STEP}" for v in (lo, hi))
        where = f"at {first}" if first == last else f"from {first} to {last}"
        if not got:
            raise SystemExit(f"stopped: the land {where} lies outside {', '.join(map(str, self.box))}")
        if any(not np.array_equal(got[0], g) for g in got[1:]):
            raise SystemExit(f"stopped: the small files under {SMALL} give the land {where} different heights. Write them again on the "
                             "build machine: python -m tools.cloud_inputs land <place>")
        return got[0]


def ground(total: dict, places: list[str] | None = None):
    """The world's land with these changes on it: height (units) of the vertex x, y. `places` choose the small file."""
    L = own_land()
    if L is None:
        W = Window(places)
        return lambda x, y: float(W.block((x, y), (x, y))[0, 0]) + total.get((x, y), 0.0)
    H, g = L.finished(), L.grid
    return lambda x, y: float(H[g.cy_top * 32 + 32 - y, x - g.cx0 * 32]) + total.get((x, y), 0.0)


def water() -> float:
    """The height the world's water stands at, units."""
    if L := own_land():
        return float(L.grid.water)
    at = {f: float(np.load(f)["water"]) for f in Window().box}
    print(f"no land of the world on this machine: the water's height read from {', '.join(map(str, at))}", file=sys.stderr)
    if len(set(at.values())) > 1:
        raise SystemExit(f"stopped: the small files under {SMALL} give the world's water different heights: {sorted(set(at.values()))}")
    return next(iter(at.values()))


def dry_floor(province, height, sea: float):
    """`floor(x, y)`: the lowest a tool may take a vertex. The water's height where the province's own ground stands dry and
    still does; no limit where the water is the province's own or the kit's (a harbour it dug)."""
    return lambda x, y: sea if province(x, y) >= sea and height(x, y) >= sea else -np.inf


def crossings(rows: list[dict], province, water, kit_place: bool = True) -> list[tuple]:
    """[(cell, (row, column), from, to)] of the vertices that these rows of one land.jsonl take across the waterline: the one
    rule of the draft check (section 8) and of every tool that writes a kit place's ground. The kit's own rows (`by: "kit"`)
    lay land and water by design, so a vertex is judged from the ground they leave to the ground with all the rows on it.
    At a kit place two crossings are right, where that tool's own rows make them: ground raised out of the province's own
    water, taken back under it by kit_banks or kit_land; and water raised dry at a kit road's end (kit_ends). `province(x, y)`: the height of a vertex with no row
    on it, None where there is no land; `water(x, y)`: the water's height there, None where there is none."""
    from tools.places import kit_banks, kit_ends
    from tools.places.build import summed_land
    kit, ours, whys, out = summed_land([r for r in rows if r.get("by") == "kit"]), [r for r in rows if r.get("by") != "kit"], defaultdict(dict), []
    for r in ours:
        for row, col, dz in r["verts"]:
            v = whys[tuple(r["cell"]), (row, col)]
            v[r.get("why")] = v.get(r.get("why"), 0.0) + dz
    for (cx, cy), verts in summed_land(ours).items():
        for (row, col), dz in sorted(verts.items()):
            x, y = cx * 32 + col, cy * 32 + row
            own, w = province(x, y), water(x, y)
            if own is None or w is None:
                continue
            was = own + kit.get((cx, cy), {}).get((row, col), 0.0)
            if (was < w) == (was + dz < w):
                continue
            right = ({kit_banks.WHY, kit_banks.DRAWN, WHY} if own < w else set()) if was >= w else {kit_ends.WHY}
            others = was + sum(d for why, d in whys[(cx, cy), (row, col)].items() if why not in right)
            if kit_place and (others < w) == (was < w):         # without that tool's rows it would not cross
                continue
            out.append(((cx, cy), (row, col), was, was + dz))
    return out


def owed(place: str, pdir: Path, crossed: list[tuple]) -> tuple[list[str], int]:
    """(what fails, how many are owed) of `crossings`. A row of OWED ({"key": "cx,cy", "verts": [[row, column]], "why"}) holds the
    vertices of one cell that already crossed when the rule came to see them: said, never failed, till its lane cures the land.
    A vertex on no row fails; so does a row none of whose vertices crosses any more, with the command that deletes it."""
    from tools.places import owedlist
    from tools.places.build import jsonl
    rows = {r["key"]: {tuple(v) for v in r["verts"]} for r in jsonl(pdir / OWED)}
    held = [f for f in crossed if f[1] in rows.get("{},{}".format(*f[0]), ())]
    live = {"{},{}".format(*f[0]) for f in held}
    return [f"land patch at cell {list(c)} ({row},{col}) moves the ground across the waterline, from {was:.0f} to {now:.0f}"
            for c, (row, col), was, now in crossed if (c, (row, col)) not in {f[:2] for f in held}] \
        + owedlist.stale(place, OWED, [k for k in rows if k not in live]), len(held)


def refuse_crossings(before: list[dict], new: list[dict], province, sea: float) -> None:
    """Stop, with nothing written, where the new rows take a vertex across the waterline that the rows before did not."""
    old = {(c, v) for c, v, _, _ in crossings(before, province, lambda x, y: sea)}
    if bad := [f for f in crossings([*before, *new], province, lambda x, y: sea) if f[:2] not in old]:
        raise SystemExit(f"nothing written: {len(bad)} vertices would cross the waterline, which the draft check refuses: "
                         + "; ".join(f"cell {c[0]},{c[1]} vertex {v[0]},{v[1]} from {a:.0f} to {b:.0f}" for c, v, a, b in bad[:10]))


def levelled(box: tuple[float, float, float, float], X, Y, Z, W, height, sea: float = -np.inf) -> dict:
    """{vertex: units up} to the kit's ground (LAND.npz) inside the box, where the kit gives one whole and ours is lower;
    ground under the water (`sea`) is never raised dry."""
    (a, b), (c, d) = ((min(p), max(p)) for p in ((box[0], box[2]), (box[1], box[3])))
    out = {}
    for j, i in zip(*np.nonzero(np.outer((Y >= c) & (Y <= d), (X >= a) & (X <= b)) & (W >= .999))):
        v = int(X[i]) // STEP, int(Y[j]) // STEP
        up = round((float(Z[j, i]) - height(*v)) / 8) * 8.
        if up > 0 and not height(*v) < sea <= height(*v) + up:
            out[v] = up
    return out


def too_steep(height, vertices) -> list[tuple]:
    """[(units, vertex, its neighbour)] of the steps at these vertices that the game's land record cannot hold (MOST)."""
    out = set()
    for x, y in vertices:
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (d := abs(height(x, y) - height(*n))) > MOST:
                out.add((d, *sorted([(x, y), n])))
    return sorted(out, reverse=True)


def place_faults(place: str, root: Path | None = None) -> list[str]:
    """The steps at this place's own ground changes that the land record cannot hold: they stop the build of every place there;
    and at a place built from a kit each vertex taken across the waterline (`crossings`), as the whole draft check says it."""
    from tools.places.build import jsonl
    total, _ = patched([place], root)
    mine, pdir = patched_alone(place, root), (root or ROOT / "newworld" / "places") / place
    rec = pdir / "place.json"
    over = owed(place, pdir, crossings(jsonl(pdir / "land.jsonl"), ground({}), lambda x, y, sea=water(): sea))[0] \
        if mine and rec.exists() and json.loads(rec.read_text()).get("kit") else []
    return over + [f"land step of {d:.0f} units from {a[0] * STEP}, {a[1] * STEP} to {b[0] * STEP}, {b[1] * STEP}: the land record holds "
            f"{MOST:.0f}: grade it over more points (tools.places.kit_spikes --write)" for d, a, b in too_steep(ground(total), mine)]


def patched_alone(place: str, root: Path | None = None) -> set:
    """The vertices the place's own land.jsonl changes."""
    from tools.places.build import jsonl, summed_land
    return {(cx * 32 + col, cy * 32 + row) for (cx, cy), verts in
            summed_land(jsonl((root or ROOT / "newworld" / "places") / place / "land.jsonl")).items() for row, col in verts}


def record(places: list[str], change: dict, total: dict, held: dict, why: str, height=None, sea: float | None = None) -> None:
    """`change` ({vertex: units}) added to land.jsonl, each cell in the file of the place that writes it already. Nothing
    is written while a vertex it moves stands steeper to a neighbour than the land record holds: that stops every build;
    nor while one crosses the waterline against the draft check's rule (`crossings`). `sea`: the water's height."""
    from tools.places.build import jsonl
    at = height or ground(total, places)
    if bad := too_steep(lambda x, y: at(x, y) + change.get((x, y), 0.0), change):
        raise SystemExit(f"nothing written: {len(bad)} steps of land over the {MOST:.0f} units the land record holds, so no place "
                         "beside them would build. Grade them over more points: "
                         + "; ".join(f"{d:.0f} units from {a[0] * STEP}, {a[1] * STEP} to {b[0] * STEP}, {b[1] * STEP}" for d, a, b in bad[:10]))
    cells: dict = defaultdict(lambda: defaultdict(list))
    for (x, y), d in change.items():
        for cx in {x // 32, (x - 1) // 32}:
            for cy in {y // 32, (y - 1) // 32}:
                p, own = held.get((cx, cy), (places[0], {}))
                v = (y - cy * 32, x - cx * 32)
                more = total.get((x, y), 0.0) + d - own.get(v, 0.0)
                if more:
                    cells[p][cx, cy].append([*v, more])
    rows = {p: [{"cell": list(c), "verts": sorted(v), "by": "agent", "why": why} for c, v in sorted(by.items())] for p, by in cells.items()}
    sea = water() if sea is None else sea
    for p, new in rows.items():
        refuse_crossings(jsonl(ROOT / "newworld" / "places" / p / "land.jsonl"), new, lambda x, y: at(x, y) - total.get((x, y), 0.0), sea)
    for p, by in rows.items():
        f = ROOT / "newworld" / "places" / p / "land.jsonl"
        text = f.read_text() if f.exists() else ""
        f.write_text(text + "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in by))
        print(p, len(by), "cells")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places.kit_land", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("places")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--level", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"), help="two corners of a walled yard to raise to the kit's ground")
    ap.add_argument("--land", type=Path, help="with --level: the kit's ProjectDraft/LAND.npz")
    a = ap.parse_args(argv)
    places = a.places.split(",")
    if new := unsaid(places):
        raise SystemExit(f"say in OF_KIT which pieces of {', '.join(new)} people walk on (its courts, quays and roads): the land over them is judged by it")
    total, held = patched(places)
    if a.level:
        if not a.land:
            ap.error("--level needs --land")
        z = np.load(a.land)
        up = levelled(a.level, z["x"], z["y"], z["z"], z["weight"], ground(total, places), water())
        print(f"{len(up)} vertices to raise, by up to {max(up.values(), default=0):.0f} units")
        if a.write and up:
            record(places, up, total, held, LEVEL)
            total, held = patched(places)
    P = paving(places)
    at, sea = ground(total, places), water()
    floor = dry_floor(ground({}, places), at, sea)
    change, n = lowered(P, at, floor=floor)
    over = lowered(P, lambda x, y: at(x, y) + change.get((x, y), 0.0), floor=floor)[1] if n else 0
    print(f"{len(P)} points of paving; the land over it at {n}; {len(change)} vertices to lower, by up to {-min(change.values(), default=0):.0f} units"
          + f"; the land stays over the paving at {over} points, for it goes no lower than the water where the province is dry: the kit's "
          f"own ground has to be dug there" * bool(over))
    if a.write and change:
        record(places, change, total, held, WHY)
    return bool(n)


if __name__ == "__main__":
    raise SystemExit(main())
