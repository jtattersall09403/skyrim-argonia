"""Seen, not only there: a small calm animal stands where a walker's eye reaches it, on its own habitat's open ground
(the water's edge, a mudflat, a bare bank, a verge) rather than in grass taller than itself (docs/design/ecology.md,
Seen, not only there; owner, 2026-12-10: "couldn't find the benign animals").

A kind is small when its bindings row gives `stands` (its smallest record's standing height, measured from its mesh
and scale); a sample is open to it when the grass the engine grows there (grass.py, the median blade) is lower than it.
The patch row {"op": "unhide"} moves each such animal of the fixed base that stands hidden to open ground of its
habitat within UNHIDE_M of where it stood, in its own region (same identity and form id); thicken lays new ones on open ground first."""
from __future__ import annotations

import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from tools.newworld.ecology import grass as G, place as P, thicken as T

UNHIDE_M = 250.0         # how far an animal may move to open ground: a few cells, within its own region
HIDDEN_MAX = 0.5         # a region's small kind fails when more than this share of it stands in grass taller than it


def stands() -> dict:
    """kind -> standing height in units, for the kinds whose bindings row measures one."""
    b = json.loads((P.SRC / "bindings.json").read_text())["kinds"]
    return {k: v["stands"]["units"] for k, v in b.items() if v.get("stands")}


def open_to(v, units: float) -> np.ndarray:
    """[32, 32] the cell's samples whose grass stands lower than an animal `units` tall."""
    jj, ii = np.mgrid[0:32, 0:32]
    tall = np.zeros((32, 32))
    for dj in (0.0, 1.0):          # every corner of the sample's square: an animal anywhere in it stands lower
        for di in (0.0, 1.0):
            wx, wy = v.world(jj + dj, ii + di)
            tall = np.maximum(tall, G.at(wx, wy))
    return tall < units


def prefer(v, r: dict, ok: np.ndarray, high: dict) -> np.ndarray:
    """Where a group of row r may stand: within `ok`, and for a small kind only its open ground (a cell with none
    takes none of it)."""
    u = high.get(r["kind"])
    return ok if u is None else ok & open_to(v, u)


def unhide(shards: dict, actors: dict, out: Path, log=print) -> Counter:
    """Each calm animal of a small kind standing in grass taller than itself moved to open ground of its habitat within
    UNHIDE_M, in a cell of its own region (the nearest first), clear of places and roads' centre lines; one with no
    such ground stays."""
    from tools.newworld.ecology import approach as A
    high = stands()
    rows, _, _, _ = P.load_sources()
    row_of = {(reg, r["kind"]): r for reg, rs in rows.items() for r in rs}
    region_of = {(c["x"], c["y"]): c["region_id"] for c in P.jsonl("cell")}
    clear_pts, carried, by_place = P.place_clear(out)
    held = set().union(*by_place.values()) if by_place else set()
    world = A.World(out)
    n = Counter()
    jj, ii = np.mgrid[0:32, 0:32]
    views = {}

    def view(c):
        if c not in views:
            v = world.view(*c)
            if v is not None:
                v = A._copy(v)
                v.keep_clear(clear_pts.get(c, []), P.CLEAR_M)
                road_ok = v.road >= P.ROAD_CELL_M
                v.masks = {kk: mm & road_ok for kk, mm in v.masks.items()}
                views[c] = (v, *v.world(jj + 0.5, ii + 0.5))
            else:
                views[c] = None
            if len(views) > 4000:
                views.pop(next(iter(views)))
        return views.get(c)
    reach = UNHIDE_M * 70.0
    moved = []
    for rel, lines in shards.items():
        if "/" in rel:
            continue
        keep = []
        for ln in lines:
            o = json.loads(ln) if ln and '"hostile": false' in ln and any(f'"kind": "{x}"' in ln for x in high) else None
            if o is None or G.at(np.array([o["x"]]), np.array([o["y"]]))[0] < high[o["kind"]]:
                keep.append(ln)
                continue
            u, r = high[o["kind"]], row_of.get((o.get("region"), o["kind"]))
            rng = np.random.default_rng((0x5EE, int(hashlib.sha256(o["id"].encode()).hexdigest()[:8], 16)))
            got, home = [], None
            near = sorted({(cx, cy) for cx in range(math.floor((o["x"] - reach) / 4096), math.floor((o["x"] + reach) / 4096) + 1)
                           for cy in range(math.floor((o["y"] - reach) / 4096), math.floor((o["y"] + reach) / 4096) + 1)},
                          key=lambda c: (c != tuple(o["cell"]), math.hypot((c[0] + .5) * 4096 - o["x"], (c[1] + .5) * 4096 - o["y"])))
            for c in near if r else []:
                if c in carried or c in held or region_of.get((c[0] // 2, c[1] // 2)) != o.get("region"):
                    continue
                got_v = view(c)
                if got_v is None:
                    continue
                v, wx, wy = got_v
                allow = (np.hypot(wx - o["x"], wy - o["y"]) <= reach) & open_to(v, u)
                got = P.spot(v, r, 1, o["band"], False, rng, *c, kind=o["kind"], size=r["size_class"], rec="", allow=allow)
                got = [g for g in got if g["z"] >= T.ground()(g["x"], g["y"]) - T.BODY]   # off its sample's level
                if got:
                    home = c
                    break
            if not got:
                n["stays"] += 1
                keep.append(ln)
                continue
            o.update(x=got[0]["x"], y=got[0]["y"], z=got[0]["z"], cell=list(home))
            n["moved"] += 1
            moved.append(o)
        shards[rel] = keep
    for o in moved:
        shards.setdefault(f"cy{o['cell'][1]:+04d}.jsonl", []).append(json.dumps(o, sort_keys=True))
    log(f"ecology patch: unhide: {n['moved']} small calm animals moved out of grass taller than themselves, "
        f"{n['stays']} with no open ground of their habitat within {UNHIDE_M:.0f} m")
    return n


def faults(shards_dir: Path, actors: dict) -> list[str]:
    """Each region's small calm kind of which more than HIDDEN_MAX stands in grass taller than itself (the check)."""
    high = stands()
    seen, hid = Counter(), Counter()
    for f in sorted(Path(shards_dir).glob("cy*.jsonl")):
        pts = defaultdict(list)
        for ln in f.read_text().splitlines():
            if ln and '"hostile": false' in ln:
                o = json.loads(ln)
                if o.get("kind") in high and not actors.get(o.get("actor"), {}).get("hostile"):
                    pts[(o["region"], o["kind"])].append((o["x"], o["y"]))
        for key, xy in pts.items():
            a = np.array(xy)
            h = G.at(a[:, 0], a[:, 1]) >= high[key[1]]
            seen[key] += len(a)
            hid[key] += int(h.sum())
    return [f"{reg}: {hid[(reg, k)]} of {seen[(reg, k)]} {k} stand in grass taller than themselves "
            f"(over {HIDDEN_MAX:.0%}: a walker cannot see them)" for reg, k in sorted(seen)
            if hid[(reg, k)] > HIDDEN_MAX * seen[(reg, k)]]


def tally(shards_dir: Path) -> dict:
    """kind -> (placed, hidden) over the province, for the report."""
    high = stands()
    out = defaultdict(lambda: [0, 0])
    for f in sorted(Path(shards_dir).glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln and '"hostile": false' in ln:
                o = json.loads(ln)
                if o.get("kind") in high:
                    out[o["kind"]][0] += 1
                    out[o["kind"]][1] += int(G.at(np.array([o["x"]]), np.array([o["y"]]))[0] >= high[o["kind"]])
    return {k: tuple(v) for k, v in out.items()}
