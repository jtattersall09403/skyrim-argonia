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

UNHIDE_M = 500.0         # how far an animal may move to open ground, the nearest first, within its own region
COUNTRY_MIN = 5         # a place's country is judged for a kind it holds at least this many of
OPEN_MIN = 0.05         # and whose cells hold this share of ground open to the kind's height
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


def unhide(shards: dict, actors: dict, out: Path, log=print, taken: set | None = None) -> Counter:
    """Each calm animal of a small kind standing in grass taller than itself moved to open ground of its habitat within
    UNHIDE_M, in a cell of its own region (the nearest first) under its band's cap, clear of places, roads' centre
    lines and the prey gap round hostiles, given the band actor of the cell it moves into and judged by the ecology
    check's own test; one with no such ground stays."""
    from tools.newworld.ecology import approach as A
    from tools.newworld.ecology.country import SPOT_M
    high = stands()
    rows, _, _, _ = P.load_sources()
    row_of = {(reg, r["kind"]): r for reg, rs in rows.items() for r in rs}
    region_of = {(c["x"], c["y"]): c["region_id"] for c in P.jsonl("cell")}
    clear_pts, carried, by_place = P.place_clear(out, laid=True)
    place_of = {c: name for name, cs in by_place.items() for c in cs}
    walked = T.walked_roads(out)          # the roads round built places stay at the country rule's ceiling
    reach_w, spots = P.promises()        # a kind the walk promises at a travel spot stays within reach of it
    land = P.landings(out)
    promised = [(land[n], set(k)) for n, k in spots.items() if n in land]
    world = A.World(out)
    judge = P.RowJudge(out)
    n = Counter()
    jj, ii = np.mgrid[0:32, 0:32]
    views = {}
    every, foes = Counter(), defaultdict(list)
    for rel, lines in shards.items():
        if "/" not in rel:
            for ln in lines:
                if ln:
                    o = json.loads(ln)
                    every[tuple(o["cell"])] += 1
                    if actors.get(o.get("actor"), {}).get("hostile", o.get("hostile")):
                        foes[tuple(o["cell"])].append((o["x"], o["y"]))
    foe = {r["id"]: r["foe_level"] for r in P.jsonl("danger_band")}
    tough = P.toughness.load()

    def rebanded(o: dict, c: tuple) -> dict:
        """The row in cell c: the band actor of c's band for the same record (approach._actor_line's naming)."""
        b = judge.band(c)
        if b == o["band"]:
            return dict(o, cell=list(c))
        a = actors[o["actor"]]
        p = {"rec": a["src"], "kind": o["kind"], "size": o["size"], "hostile": False, "people": False, "hab": o["hab"],
             "x": o["x"], "y": o["y"], "z": o["z"], "rz": o.get("rz", 0.0)}
        new = json.loads(A._actor_line(p, b, o["region"], o.get("cls"), c, o["id"], actors, foe, tough, set()))
        return dict(o, band=b, actor=new["actor"], cell=list(c))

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
    from tools.newworld.ecology import country as Cn
    walked_all = Cn.walked(out)
    walked_cells = {c for c in walked_all["country"] if P.ONLY is None or c in P.ONLY}    # the walked country (the road cells hold the most life already)
    road_cells = set(walked_all["road"])
    had = spot_counts(shards, actors, walked_cells)    # the calm life in the walker's spot of each walked cell round built places

    for rel, lines in shards.items():
        if "/" in rel:
            continue
        keep = []
        for ln in lines:
            o = json.loads(ln) if ln and '"hostile": false' in ln and any(f'"kind": "{x}"' in ln for x in high) else None
            if o is None or (P.ONLY is not None and tuple(o["cell"]) not in P.ONLY) \
                    or G.at(np.array([o["x"]]), np.array([o["y"]]))[0] < high[o["kind"]]:
                keep.append(ln)
                continue
            if any(o["kind"] in k and math.hypot(o["x"] - xy[0], o["y"] - xy[1]) <= reach_w for xy, k in promised):
                keep.append(ln)          # the walk's promise at a travel spot: it stays where the owner was told
                continue
            u, r = high[o["kind"]], row_of.get((o.get("region"), o["kind"]))
            rng = np.random.default_rng((0x5EE, int(hashlib.sha256(o["id"].encode()).hexdigest()[:8], 16)))
            got, home = [], None
            near = sorted({(cx, cy) for cx in range(math.floor((o["x"] - reach) / 4096), math.floor((o["x"] + reach) / 4096) + 1)
                           for cy in range(math.floor((o["y"] - reach) / 4096), math.floor((o["y"] + reach) / 4096) + 1)},
                          key=lambda c: (c != tuple(o["cell"]), math.hypot((c[0] + .5) * 4096 - o["x"], (c[1] + .5) * 4096 - o["y"])))
            for c in [q for q in near if P.ONLY is None or q in P.ONLY] if r else []:
                b = judge.band(c)
                own = c == tuple(o["cell"])
                home_place = place_of.get(tuple(o["cell"]))   # in a place's country it moves only within that country,
                # so the place's country count stands; on the roads the country rule judges, only among them
                if c in carried or place_of.get(c) != home_place or (c in walked and tuple(o["cell"]) not in walked) \
                        or region_of.get((c[0] // 2, c[1] // 2)) != o.get("region") \
                        or not b or (every[c] >= P.CAP[b] and not own):
                    continue
                got_v = view(c)
                if got_v is None:
                    continue
                v, wx, wy = got_v
                allow = (np.hypot(wx - o["x"], wy - o["y"]) <= reach) & open_to(v, u)
                for x, y in T.near_foes(foes, c):
                    allow &= np.hypot(wx - x, wy - y) > P.PREY_GAP_M * 70.0
                got = []
                if own and home_place:
                    # in a place's country its own cell's walker's spot first (country.SPOT_M round the cell's middle),
                    # so moving it out of tall grass never empties the spot a walker meets it in
                    spot = allow & (np.hypot(wx - (c[0] + .5) * 4096, wy - (c[1] + .5) * 4096) <= SPOT_M * 70.0)
                    if spot.any():
                        got = P.spot(v, r, 1, b, False, rng, *c, kind=o["kind"], size=r["size_class"], rec="", allow=spot)
                got = got or P.spot(v, r, 1, b, False, rng, *c, kind=o["kind"], size=r["size_class"], rec="", allow=allow)
                got = [rebanded(dict(o, x=g["x"], y=g["y"], z=g["z"]), c) for g in got
                       if g["z"] >= T.ground()(g["x"], g["y"]) - T.BODY]          # off its sample's level
                got = [g for g in got if not judge(g, actors)]                     # the ecology check's own test
                if got:
                    home = c
                    break
            if not got:
                n["stays"] += 1
                keep.append(ln)
                continue
            every[tuple(o["cell"])] -= 1
            every[home] += 1

            o = got[0]
            n["moved"] += 1
            moved.append(o)
        shards[rel] = keep
    for o in moved:
        shards.setdefault(f"cy{o['cell'][1]:+04d}.jsonl", []).append(json.dumps(o, sort_keys=True))
    if taken is not None:
        n["seen_in_spot"] = keep_spots(shards, actors, out, had, walked_cells, every, taken, row_of, view, judge, foe,
                                       tough, high, road_cells)
    log(f"ecology patch: unhide: {n['moved']} small calm animals moved out of grass taller than themselves, "
        f"{n['stays']} with no open ground of their habitat within {UNHIDE_M:.0f} m; {n['seen_in_spot']} calm animals "
        f"that stand above the grass laid in the walker's spots of place country they left empty")
    return n


def spot_counts(shards: dict, actors: dict, cells: set) -> Counter:
    """Of `cells`, the calm animals within country.SPOT_M of each one's middle."""
    from tools.newworld.ecology.country import SPOT_M
    r2, got = (SPOT_M * 70.0) ** 2, Counter()
    for rel, lines in shards.items():
        if "/" in rel:
            continue
        for ln in lines:
            if ln and '"hostile": false' in ln:
                o = json.loads(ln)
                if actors.get(o.get("actor"), {}).get("hostile", True):
                    continue
                cx, cy = math.floor(o["x"] / 4096), math.floor(o["y"] / 4096)
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        c = (cx + dx, cy + dy)
                        if c in cells and (o["x"] - (c[0] + .5) * 4096) ** 2 + (o["y"] - (c[1] + .5) * 4096) ** 2 <= r2:
                            got[c] += 1
    return got


def keep_spots(shards, actors, out, had: Counter, cells: set, every: Counter, taken, row_of, view, judge, foe, tough,
               high, roads: set = frozenset()) -> int:
    """Each walked country cell round the built places whose walker's spot (country.SPOT_M round its middle) holds
    fewer calm animals than before unhide (`had`), or less calm life than Skyrim's median for its country
    (country.SKYRIM_OUT): calm animals of its region that stand above the grass there, laid in the spot until it does,
    under the cell's band's cap; one laid counts for every spot it stands in."""
    from tools.newworld.ecology import approach as A
    from tools.newworld.ecology.country import SPOT_M
    _, bind, _, _ = P.load_sources()
    given = {int(f, 16) for f in taken}
    laid = 0
    from tools.newworld.ecology import country as Cn
    sky = json.loads(Cn.SKYRIM_OUT.read_text())
    calm_min = sky["benign_within_spot"]["country"]["median"]
    life_min = sky["life_within_spot"]["country"]["median"]
    now = spot_counts(shards, actors, cells)
    r2 = (SPOT_M * 70.0) ** 2
    bugs = Counter()           # critter spawners in each cell's spot: the rest of the calm life a walker meets
    for rel, lines in shards.items():
        if rel.startswith("critters/"):
            for ln in lines:
                if ln:
                    o = json.loads(ln)
                    cx, cy = math.floor(o["x"] / 4096), math.floor(o["y"] / 4096)
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            q = (cx + dx, cy + dy)
                            if q in cells and (o["x"] - (q[0] + .5) * 4096) ** 2 + (o["y"] - (q[1] + .5) * 4096) ** 2 <= r2:
                                bugs[q] += 1
    for c in sorted(cells):
        # as much calm life in sight as before unhide, and at least Skyrim's median of the country round its villages
        want = math.ceil(max(had[c], calm_min, life_min - bugs[c]) - now[c])
        if want <= 0:
            continue
        got_v = view(c)
        b = judge.band(c)
        if got_v is None or not b:
            continue
        v, wx, wy = got_v
        spot = np.hypot(wx - (c[0] + .5) * 4096, wy - (c[1] + .5) * 4096) <= SPOT_M * 70.0
        for q in ((c[0] + dx, c[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            if q in roads:     # never in a road cell's spot: the roads round built places hold the most life already
                spot &= np.hypot(wx - (q[0] + .5) * 4096, wy - (q[1] + .5) * 4096) > SPOT_M * 70.0
        reg = _region_of(c)
        kinds = [(kind, r) for (rg, kind), r in sorted(row_of.items()) if rg == reg and r["hostility"] == "benign"
                 and kind in bind["kinds"] and P.SIZE_WEIGHT[b][r["size_class"]] > 0]
        k = 0
        for tries in range(want * max(1, len(kinds)) * 2):
            if k >= want or not kinds or every[c] >= P.CAP[b]:
                break
            kind, r = kinds[tries % len(kinds)]
            ok = spot & (open_to(v, high[kind]) if kind in high else True)
            rng = np.random.default_rng((0x5EE2, int(hashlib.sha256(f"{kind}/{c}/{tries}".encode()).hexdigest()[:8], 16)))
            got = P.spot(v, r, 1, b, False, rng, *c, kind=kind, size=r["size_class"],
                         rec=P.pick_record(bind["kinds"][kind]["records"], b, rng), allow=ok)
            for p in [p for p in got if p["z"] >= T.ground()(p["x"], p["y"]) - T.BODY]:
                line = A._actor_line(p, b, reg, v.cls(), c, f"seen/{c[0]},{c[1]}/{kind}/{k}", actors, foe, tough, given)
                if judge(json.loads(line), actors):
                    continue
                taken.add(json.loads(line)["fid"])
                shards.setdefault(f"cy{c[1]:+04d}.jsonl", []).append(line)
                laid += 1
                k += 1
                every[c] += 1
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        q = (c[0] + dx, c[1] + dy)
                        if q in cells and (p["x"] - (q[0] + .5) * 4096) ** 2 + (p["y"] - (q[1] + .5) * 4096) ** 2 <= r2:
                            now[q] += 1
                break
    return laid


def _region_of(c: tuple) -> str | None:
    if not hasattr(_region_of, "m"):
        _region_of.m = {(x["x"], x["y"]): x["region_id"] for x in P.jsonl("cell")}
    return _region_of.m.get((c[0] // 2, c[1] // 2))


def faults(shards_dir: Path, actors: dict) -> list[str]:
    """Each region's small calm kind, and each built place's country's, of which more than HIDDEN_MAX stands in grass
    taller than itself (the check)."""
    high = stands()
    _, _, by_place = P.place_clear(Path(shards_dir).parent)
    country = {c: f"{name}'s country" for name, cs in by_place.items() for c in cs}   # where a walker arrives
    seen, hid = Counter(), Counter()
    for f in sorted(Path(shards_dir).glob("cy*.jsonl")):
        pts = defaultdict(list)
        for ln in f.read_text().splitlines():
            if ln and '"hostile": false' in ln:
                o = json.loads(ln)
                if o.get("kind") in high and not actors.get(o.get("actor"), {}).get("hostile"):
                    pts[(o["region"], o["kind"])].append((o["x"], o["y"]))
                    if tuple(o["cell"]) in country:
                        pts[(country[tuple(o["cell"])], o["kind"])].append((o["x"], o["y"]))
        for key, xy in pts.items():
            a = np.array(xy)
            h = G.at(a[:, 0], a[:, 1]) >= high[key[1]]
            seen[key] += len(a)
            hid[key] += int(h.sum())
    def judged(key) -> bool:
        """A region's kind always; a place's country's when it holds COUNTRY_MIN of the kind and its cells hold
        OPEN_MIN of open ground for the kind's height (a country of tall grass all through has nowhere to show it)."""
        name, k = key
        if not name.endswith("'s country"):
            return True
        if seen[key] < COUNTRY_MIN:
            return False
        cs = [c for c, n in country.items() if n == name]
        g = np.concatenate([x.ravel() for x in (G.cell(*c) for c in cs) if x is not None]) if cs else np.zeros(0)
        return bool(len(g)) and float((g < high[k]).mean()) >= OPEN_MIN
    return [f"{reg}: {hid[(reg, k)]} of {seen[(reg, k)]} {k} stand in grass taller than themselves "
            f"(over {HIDDEN_MAX:.0%}: a walker cannot see them)" for reg, k in sorted(seen)
            if hid[(reg, k)] > HIDDEN_MAX * seen[(reg, k)] and judged((reg, k))]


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
