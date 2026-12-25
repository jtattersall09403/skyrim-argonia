"""Calm life round each built place's ways in and along the roads that come to it, as Skyrim keeps it round its villages.

The ecology patch row {"op": "approach", "places": "built"} (tools/newworld/ecology/patch.py) lays it over the
creatures' fixed base, for every built place (a folder of newworld/places with arrival.json and approaches.json and a
built plan, out/places/shards/<place>/plan.json; never a variant). Skyrim's numbers are measured by `python3 -m
tools.newworld.ecology.country villages` (newworld/sources/ecology/skyrim_villages.json): round twelve of its
villages, the median count of wild calm animals and of critter spawners within 100 m and 200 m beyond the village's
edge, the median distance from the edge to the nearest wild calm animal and to the nearest hostile creature, and the
calm animals and critter spawners a road cell near the village.

A place's ways in are its arrival and the threshold of each way of approaches.json; its roads near it are the routes of
those ways. For each built place:

1. Every hostile creature or roaming person within Skyrim's median nearest hostile of a way in is taken out.
2. Each way in, arrival first, with no calm animal within Skyrim's median nearest calm animal gets a group of the
   region's calm kinds within that distance.
3. Calm groups are added until each ring round the ways in (100 m, then 200 m) holds the surrounding country's own
   density (calm animals and critter spawners per km2 of land within LOCAL_M, the places' own cells left out) on its
   open land (dry, CLEAR_M from what the place built and from its walks), times how much Skyrim's villages thicken their
   rings over Skyrim's country (`ratio_*`), and never fewer than Skyrim's median count round a village.
4. The road cells a route crosses within Skyrim's village road reach (600 m) hold the surrounding country's density a
   cell times Skyrim's road-to-country ratio near its villages, never under Skyrim's own count a road cell, added
   beside the route where they fall short.

The critter spawners a place set by hand among its own things (spaces/exterior/refs.jsonl: a Hist's torchbugs, life
it dressed round its arrival) count toward every number, so the rule adds only what they leave short.

A thing is laid as the ecology stage lays it (tools/newworld/ecology/place.py): the region's rows of the cell's
region by its habitat, signature rows twice as likely and weighted by the band's size weights, the record and the
band actor by the cell's band at its fixed level (never the player's), a group scattered round its first; never on
water, a road surface or a slope for a walker, CLEAR_M from everything the place built and from its walks
(paths.jsonl), ROAD_CELL_M off a road, PREY_GAP_M from a hostile, within the cell's cap. The landcover's place pad (a
footprint guessed for the place before it was built, wider than what it built) is not read: the built things are the
footprint. Where a place carries the ground itself (its land layer), the ground is the world's height plus the
place's land.jsonl lift, so the place's own cells round its ways in are filled too.
"""
from __future__ import annotations

import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from tools.newworld import frame as _frame
from tools.newworld.ecology import place as P
from tools.newworld.world import relief_read as RR

REPO = Path(__file__).resolve().parents[3]
PLACES = REPO / "newworld/places"
VILLAGES = REPO / "newworld/sources/ecology/skyrim_villages.json"
U = 70.0
CELL = 4096.0
PATH_STEP = 4.0 * U        # a walk is kept clear at points this far apart along it
PAD = 2                    # the landcover's place-pad flag (legend.json flags)


def measures(path: Path | None = None) -> dict:
    """Skyrim's numbers round its villages, as the rule reads them (medians over its villages)."""
    v = json.loads(Path(path or VILLAGES).read_text())
    return {"rings": {float(r): (math.ceil(v["wild_calm"][r]["median"]), math.ceil(v["critters"][r]["median"]))
                      for r in v["wild_calm"]},
            "nearest_calm_m": v["nearest_calm_m"]["median"],
            "nearest_critter_m": (v.get("nearest_critter_m") or {}).get("median"),
            "nearest_hostile_m": v["nearest_hostile_m"]["median"],
            "road_calm": v["road_calm_a_cell"]["median"], "road_critters": v["road_critters_a_cell"]["median"],
            "ratio": {float(r): (v["ratio_calm"][r]["median"], v["ratio_critters"][r]["median"]) for r in v["ratio_calm"]},
            "road_ratio": (v["road_ratio_calm"], v["road_ratio_critters"])}


def built(places: Path = PLACES, shards: Path | None = None) -> list[str]:
    from tools.places import variant
    shards = Path(shards or P.SHARDS)
    return [p for p in variant.game_places(places)
            if (places / p / "arrival.json").exists() and (places / p / "approaches.json").exists()
            and (shards / p / "plan.json").exists()]


def ways(name: str, places: Path = PLACES) -> tuple[list, list]:
    """([(x, y)] of its ways in, arrival first; [[(x, y), ...]] the routes of its roads, each ending at its threshold)."""
    a = json.loads((places / name / "arrival.json").read_text())
    pts, routes = [(float(a["x"]), float(a["y"]))], []
    for w in json.loads((places / name / "approaches.json").read_text()).get("ways", []):
        t = w.get("threshold")
        if t:
            pts.append((float(t[0]), float(t[1])))
        if w.get("route"):
            routes.append([(float(p[0]), float(p[1])) for p in w["route"]] + ([tuple(map(float, t[:2]))] if t else []))
    return pts, routes


def walk_points(name: str, places: Path = PLACES) -> list:
    """Points along every walk of the place, PATH_STEP apart."""
    f = places / name / "paths.jsonl"
    out = []
    for ln in (f.read_text().splitlines() if f.exists() else []):
        if not ln.strip():
            continue
        pts = [p[:2] for p in json.loads(ln).get("points") or []]
        for a, b in zip(pts, pts[1:]):
            n = max(1, int(math.dist(a, b) / PATH_STEP))
            out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
        out += pts[-1:]
    return out


def lifts(places: Path = PLACES) -> dict:
    """(row, col) of the world's height grid -> the lift every built place's land.jsonl gives that vertex."""
    from tools.places import variant
    man = json.loads((P.PLUGIN / "land/manifest.json").read_text())["grid"]
    out = {}
    for p in variant.game_places(places):
        f = places / p / "land.jsonl"
        for ln in (f.read_text().splitlines() if f.exists() else []):
            if ln.strip():
                row = json.loads(ln)
                cx, cy = row["cell"]
                for vr, vc, dz in row["verts"]:
                    x, y = (cx * 32 + vc) * 128.0, (cy * 32 + vr) * 128.0
                    out[(round((man["origin_y"] - y) / 128.0), round((x - man["origin_x"]) / 128.0))] = float(dz)
    return out


DAY_CRITTERS = frozenset({"Black Marsh.esm:1E4294"})   # Black Marsh's flesh flies, beside Skyrim.esm's measured spawners


def critter_bases(villages: Path | None = None) -> frozenset:
    """Skyrim.esm's critter spawners and critter activators (measured with its villages)."""
    return frozenset(json.loads(Path(villages or VILLAGES).read_text()).get("critter_bases", []))


def own_critters(places: Path = PLACES, bases: frozenset = frozenset()) -> list:
    """(x, y) of every critter spawner a built place set among its own outdoor things (spaces/exterior/refs.jsonl)."""
    out = []
    for name in built(places):
        f = places / name / "spaces/exterior/refs.jsonl"
        for ln in (f.read_text().splitlines() if f.exists() else []):
            if ln.strip():
                r = json.loads(ln)
                if r.get("base") in bases and r.get("pos"):
                    out.append((float(r["pos"][0]), float(r["pos"][1])))
    return out


def near_ways(pts: list, x: float, y: float, metres: float) -> bool:
    return any(math.hypot(x - a, y - b) <= metres * U for a, b in pts)


class World:
    """The cells round the built places, as the ecology stage sees them (Cellview), the ground lifted where a place
    carries it."""

    def __init__(self, out: Path):
        self.out = out
        man = json.loads((out / "land/manifest.json").read_text())
        self.g = man["grid"]
        self.legend = json.loads((P.LC / "legend.json").read_text())
        self.arr = {k: np.load(RR.lc(P.LC, k), mmap_mode="r") for k in ("habitat", "kind", "flags", "canopy", "slope", "shore", "road")}
        self.hm = np.load(RR.heightmap_of(man), mmap_mode="r")
        self.lift_by_cell: dict = defaultdict(list)   # a vertex on a cell's edge belongs to both cells' 33 samples
        for (r, c), dz in lifts().items():
            for cy in {self.g["cy_top"] - r // 32, self.g["cy_top"] - (r - 1) // 32}:
                for cx in {self.g["cx0"] + c // 32, self.g["cx0"] + (c - 1) // 32}:
                    self.lift_by_cell[(cx, cy)].append(((r, c), dz))
        self.origin = tuple(self.legend["origin_world"])
        self.flora: dict = {}
        self.views: dict = {}

    def _flora(self, cy: int) -> None:
        if cy in self.flora:
            return
        res: dict = defaultdict(lambda: {"bush": [], "tree": [], "hist": []})
        f = self.out / "refs/flora" / f"cy{cy:+04d}.jsonl"
        for line in (f.read_text().splitlines() if f.exists() else []):
            if line:
                o = json.loads(line)
                k = "bush" if o.get("cls") in P.BUSHY else "tree" if o.get("cls") in P.TREES else None
                if k:
                    res[(math.floor(o["x"] / CELL), math.floor(o["y"] / CELL))][k].append((o["x"], o["y"]))
        self.flora[cy] = res

    def view(self, cx: int, cy: int):
        if (cx, cy) in self.views:
            return self.views[(cx, cy)]
        g = self.g
        i = cx - g["cx0"]
        if not (0 <= i < g["cells_x"] and g["cy_bottom"] <= cy <= g["cy_top"]):
            return None
        north = (g["cy_top"] - cy) * 32
        rs, cs = slice(north, north + 33), slice(i * 32, i * 32 + 33)
        sl = {k: np.asarray(self.arr[k][rs, cs]) for k in ("flags", "canopy", "slope", "shore", "road")}
        sl["hab"], sl["kind"] = np.asarray(self.arr["habitat"][rs, cs]), np.asarray(self.arr["kind"][rs, cs])
        hm = np.array(self.hm[rs, cs], dtype=np.float64)
        lifted = np.zeros(hm.shape, bool)
        for (r, c), dz in self.lift_by_cell.get((cx, cy), ()):
            hm[r - north, c - i * 32] += dz
            lifted[r - north, c - i * 32] = True
        # the base's place pad is a footprint guessed before the place was built; round a built place the footprint is
        # what it built (CLEAR_M from each thing), so the pad flag is not read here
        sl["flags"] = sl["flags"] & np.array(0xFF ^ PAD, dtype=sl["flags"].dtype)
        sl["hm"] = hm
        self._flora(cy)
        v = P.Cellview(sl, 0, self.legend, self.flora[cy][(cx, cy)], (self.origin[0] + i * 32 * P.SAMPLE, self.origin[1]), north)
        if lifted.any():
            # the place's own ground holds a walker only where it stands above the water and under the slope limit
            # by its own heights as well as by the world's rasters
            gy, gx = np.gradient(hm, 128.0)
            bad = lifted & ((hm <= self.g["water"]) | (np.degrees(np.arctan(np.hypot(gx, gy))) >= P.MAX_SLOPE))
            v.masks = {k: (mm & ~bad if not k.startswith("water") else mm) for k, mm in v.masks.items()}
        self.views[(cx, cy)] = v
        return v


def _cells_near(pts: list, metres: float) -> set:
    r = metres * U
    return {(cx, cy) for x, y in pts for cx in range(math.floor((x - r) / CELL), math.floor((x + r) / CELL) + 1)
            for cy in range(math.floor((y - r) / CELL), math.floor((y + r) / CELL) + 1)}


def _route_cells(routes: list, ways_in: list, reach_m: float) -> set:
    out = set()
    for rt in routes:
        for a, b in zip(rt, rt[1:]):
            n = max(1, int(math.dist(a, b) / 512))
            for k in range(n + 1):
                x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                if near_ways(ways_in, x, y, reach_m):
                    out.add((math.floor(x / CELL), math.floor(y / CELL)))
    return out


def _route_near(routes: list, metres: float):
    pts = []
    for rt in routes:
        for a, b in zip(rt, rt[1:]):
            n = max(1, int(math.dist(a, b) / 256))
            pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
    return np.array(pts) if pts else np.zeros((0, 2)), metres * U


# Skyrim's own flying bird (FXbirdOPreyNoNestACT) on any ground, for a region whose rows give no bird critter
ANY_BIRD = [{"kind": "crow", "habitat": h, "size_class": "insect", "time": "any", "signature": False}
            for h in ("open", "marsh", "shore", "canopy", "bush", "rock")]


def lay(shards: dict, actors: dict, taken: set, out: Path, log=print, places: Path = PLACES,
        names: list | None = None, villages: Path | None = None) -> dict:
    """Lay the approach rule into the patched shards (relative path -> lines) and actors, in place. -> per place tally."""
    m = measures(villages)
    rows, bind, _, _ = P.load_sources()
    crow = P.critter_rows(bind)
    foe = {r["id"]: r["foe_level"] for r in P.jsonl("danger_band")}
    tough = P.toughness.load()
    cells = {(c["x"], c["y"]): c for c in P.jsonl("cell")}
    clear_pts, carried, by_place = P.place_clear(out, laid=True)
    placed_cells = set().union(*by_place.values()) | carried if by_place else set(carried)
    world = World(out)
    given = {int(f, 16) for f in taken}
    rings = sorted(m["rings"].items())
    reach = max(r for r, _ in rings)
    road_reach = json.loads(Path(villages or VILLAGES).read_text()).get("road_reach_m", 600.0)

    def parse(lines):
        return [json.loads(ln) for ln in lines if ln]
    animals, crits = [], []
    for rel, lines in shards.items():
        if rel.startswith(("critters/",)):
            crits += [(rel, o) for o in parse(lines)]
        elif "/" not in rel:
            animals += [(rel, o) for o in parse(lines)]

    def hostile(o):
        return bool(actors.get(o.get("actor"), {}).get("hostile", o.get("hostile")))
    tallies = {}
    for name in (names if names is not None else built(places)):
        pts, routes = ways(name, places)
        walk = walk_points(name, places)
        t = Counter()
        # 1. hostiles out of reach of every way in
        gone = set()
        for rel, o in animals:
            if hostile(o) and near_ways(pts, o["x"], o["y"], m["nearest_hostile_m"]):
                gone.add(o["id"])
        if gone:
            for rel in [r for r in shards if "/" not in r]:
                keep = []
                for ln in shards[rel]:
                    if ln and json.loads(ln)["id"] in gone:
                        taken.discard(json.loads(ln)["fid"])
                        continue
                    keep.append(ln)
                shards[rel] = keep
            animals = [(r, o) for r, o in animals if o["id"] not in gone]
            t["hostile_removed"] = len(gone)
        calm_pts = [(o["x"], o["y"]) for _, o in animals if not hostile(o) and not o.get("people")]
        foe_pts = [(o["x"], o["y"]) for _, o in animals if hostile(o)]
        # the critters a place set by hand among its own things count as the world's: added only where they fall short
        crit_pts = [(o["x"], o["y"]) for _, o in crits] + own_critters(places, critter_bases(villages))
        per_cell = Counter(tuple(o["cell"]) for _, o in animals)
        crit_cell = Counter(tuple(o["cell"]) for _, o in crits)
        seed = int(hashlib.sha256(name.encode()).hexdigest()[:8], 16)
        rng = np.random.default_rng((0xEC4, seed))
        prepared: dict = {}

        def cell_view(c):
            if c in prepared:
                return prepared[c]
            info = cells.get((c[0] // 2, c[1] // 2))
            v = world.view(*c) if info and not info.get("margin") and info.get("danger_band_id") else None
            if v is not None:
                v = _copy(v)
                v.keep_clear(clear_pts.get(c, []), P.CLEAR_M)
                v.keep_clear([q for q in walk if abs(q[0] - (c[0] + .5) * CELL) < CELL and abs(q[1] - (c[1] + .5) * CELL) < CELL], P.CLEAR_M)
                road_ok = v.road >= P.ROAD_CELL_M
                v.masks = {k: mm & road_ok for k, mm in v.masks.items()}
                v.surface = {k: mm & road_ok for k, mm in v.surface.items()}
            prepared[c] = (v, info)
            return prepared[c]

        def allow(v, c, centre_pts, metres, route=None):
            jj, ii = np.mgrid[0:32, 0:32]
            wx, wy = v.world(jj + 0.5, ii + 0.5)
            ok = np.zeros((32, 32), bool)
            for x, y in centre_pts:
                ok |= np.hypot(wx - x, wy - y) <= metres * U
            if route is not None:
                rp, rr = route
                near = np.zeros((32, 32), bool)
                for x, y in rp:
                    if abs(x - (c[0] + .5) * CELL) < CELL + rr and abs(y - (c[1] + .5) * CELL) < CELL + rr:
                        near |= np.hypot(wx - x, wy - y) <= rr
                ok &= near
            gap = P.PREY_GAP_M * U
            for x, y in foe_pts:
                if abs(x - (c[0] + .5) * CELL) < CELL / 2 + gap and abs(y - (c[1] + .5) * CELL) < CELL / 2 + gap:
                    ok &= np.hypot(wx - x, wy - y) > gap
            return ok

        from tools.newworld.ecology import seen as S
        high = S.stands()

        def add_group(centre_pts, metres, route=None, within=None) -> int:
            """One calm group on ground within metres of centre_pts (and of the route); -> members laid."""
            cands = []
            for c in sorted(within if within is not None else _cells_near(centre_pts, metres)):
                v, info = cell_view(c)
                if v is None or per_cell[c] >= P.CAP[info["danger_band_id"]]:
                    continue
                ok = allow(v, c, centre_pts, metres, route)
                band = info["danger_band_id"]
                for r in rows.get(info["region_id"], []):
                    if r["hostility"] == "hostile" or not P.town_kind(r["kind"], r["size_class"]):
                        continue          # a place's own wild life is its insects and birds, inside it and at its ways in
                    w = P.SIZE_WEIGHT[band][r["size_class"]] * (2 if r.get("signature") else 1)
                    seen_ok = S.prefer(v, r, ok, high)       # a small kind on open ground, where a walker sees it
                    if w > 0 and (v.mask(r) & seen_ok).any():
                        cands.append((c, r, w, seen_ok))
            if not cands:
                return 0
            wts = np.array([w for _, _, w, _ in cands], float)
            c, r, _, ok = cands[int(rng.choice(len(cands), p=wts / wts.sum()))]
            v, info = cell_view(c)
            band, reg = info["danger_band_id"], info["region_id"]
            lo, hi = r["group"]
            n = min(int(lo + round((hi - lo) * rng.beta(1 + P.BANDS.index(band) / 2, 2))), P.CAP[band] - per_cell[c])
            got = P.spot(v, r, max(1, n), band, False, rng, *c, kind=r["kind"], size=r["size_class"],
                         rec=P.pick_record(bind["kinds"][r["kind"]]["records"], band, rng), allow=ok)
            for p in got:
                ident = f"approach/{name}/{_frame.source_key(*c)}/{p['kind']}/{t['ordinal']}"
                t["ordinal"] += 1
                line = _actor_line(p, band, reg, v.cls(), c, ident, actors, foe, tough, given)
                taken.add(json.loads(line)["fid"])
                shards.setdefault(f"cy{c[1]:+04d}.jsonl", []).append(line)
                per_cell[c] += 1
                calm_pts.append((p["x"], p["y"]))
            return len(got)

        def add_critter(centre_pts, metres, route=None, within=None, fn=None) -> int:
            cands = []
            for c in sorted(within if within is not None else _cells_near(centre_pts, metres)):
                v, info = cell_view(c)
                if v is None or crit_cell[c] >= P.CRITTER_CAP:
                    continue
                ok = allow(v, c, centre_pts, metres, route)
                rs = crow.get(info["region_id"], [])
                if fn == "birds" and not any(bind["critter_kinds"][r["kind"]]["function"] == "birds" for r in rs):
                    rs = ANY_BIRD           # a region whose rows give no bird critter takes Skyrim's own flying bird
                for r in rs:
                    if fn and bind["critter_kinds"][r["kind"]]["function"] != fn:
                        continue
                    if (v.mask(r) & ok).any():
                        cands.append((c, r, 2.0 if r.get("signature") else 1.0, ok))
            if not cands:
                return 0
            wts = np.array([w for _, _, w, _ in cands], float)
            c, r, _, ok = cands[int(rng.choice(len(cands), p=wts / wts.sum()))]
            v, info = cell_view(c)
            b = bind["critter_kinds"][r["kind"]]
            ys, xs = np.nonzero(v.mask(r) & ok)
            k = int(rng.integers(len(ys)))
            ry, rx = float(ys[k] + 0.05 + 0.9 * rng.random()), float(xs[k] + 0.05 + 0.9 * rng.random())
            x, y = v.world(ry, rx)
            z = world.g["water"] if r["habitat"].startswith("water") and r["size_class"] != "insect" else P.z_for(v, r, ry, rx)
            ident = f"approach/{name}/{_frame.source_key(*c)}/critter/{r['kind']}/{t['cordinal']}"
            t["cordinal"] += 1
            p = {"base": b["critter"], "kind": r["kind"], "fn": b["function"], "time": b["time"], "row_time": r["time"],
                 "hab": r["habitat"], "x": round(x, 1), "y": round(y, 1), "z": round(z, 1),
                 "rz": round(float(rng.uniform(0, 2 * math.pi)), 3), "region": info["region_id"], "cell": list(c),
                 "cls": v.cls(), "id": ident, "fid": f"{P.fid_of(ident, given):06X}"}
            taken.add(p["fid"])
            shards.setdefault(f"critters/cy{c[1]:+04d}.jsonl", []).append(json.dumps(p, sort_keys=True))
            crit_pts.append((x, y))
            crit_cell[c] += 1
            return 1

        def count(ps, centre_pts, metres):
            return sum(1 for x, y in ps if near_ways(centre_pts, x, y, metres))
        # 2. a place's own wild life is its critters, the insects and birds that spawn from spawners, as Skyrim's round
        # its villages: no actor a place's people would fight (owner, 2026-12-10: insects and birds at places)
        bird_pts = []
        for w in pts:     # every way in shows birds: one of its region's bird critters, the nearest ring it finds ground in
            for metres in (m["nearest_critter_m"] * 2, m["nearest_calm_m"]):
                if count(bird_pts, [w], metres):
                    break
                if add_critter([w], metres, fn="birds"):
                    bird_pts.append(crit_pts[-1])
                    t["critters"] += 1
                    break
        # 3. the rings round the ways in, nearer first: the surrounding country's own density carried in, as Skyrim's
        # villages carry theirs, on the open land of each ring; never under Skyrim's own counts
        dens = local_density(world, pts, animals, crits, hostile, placed_cells)
        built_pts = [q for c in _cells_near(pts, reach + P.CLEAR_M) for q in clear_pts.get(c, [])] + walk
        for metres, (floor_calm, floor_crit) in rings:
            area = open_km2(world, pts, metres, built_pts)
            rc_, rk_ = m["ratio"][metres]
            want_calm = max(floor_calm, math.ceil(dens[0] * rc_ * area))
            want_crit = max(floor_crit, math.ceil(dens[1] * rk_ * area))
            t[f"want_calm_{metres:.0f}"], t[f"want_critters_{metres:.0f}"] = want_calm, want_crit
            for _ in range(4 * want_crit):
                if count(crit_pts, pts, metres) >= want_crit or not add_critter(pts, metres):
                    break
                t["critters"] += 1
        # 4. the roads near the place
        rc = _route_cells(routes, pts, reach + road_reach)
        if rc:
            near = _route_near(routes, reach)
            for want, have, adder, key in ((m["road_critters"], crit_pts, add_critter, "road_critters"),):
                local = dens[0 if key == "road_calm" else 1] * (CELL / U) ** 2 / 1e6 * m["road_ratio"][0 if key == "road_calm" else 1]
                target = math.ceil(max(want, local) * len(rc))
                for _ in range(4 * target):
                    inside = sum(1 for x, y in have if (math.floor(x / CELL), math.floor(y / CELL)) in rc)
                    if inside >= target or not (got := adder(pts, 1e9, near, rc)):
                        break
                    t[key] += got
        t["density_calm_km2"], t["density_critters_km2"] = round(dens[0], 1), round(dens[1], 1)
        t.pop("ordinal", None)
        t.pop("cordinal", None)
        tallies[name] = dict(t)
        log(f"ecology patch: approach {name}: {t['calm'] + t['road_calm']} calm animals "
            f"({t['road_calm']} by its roads), {t['critters'] + t['road_critters']} critter spawners "
            f"({t['road_critters']} by its roads), {t['hostile_removed']} hostiles taken from its ways in")
    return tallies


LOCAL_M = 1000.0      # the surrounding country whose density a place's ways in carry


def local_density(world: World, pts: list, animals: list, crits: list, hostile, placed: set) -> tuple[float, float]:
    """(calm animals, critter spawners) per km2 of land in the country within LOCAL_M of the ways in, the cells a
    place holds or carries left out (the ring the rule fills)."""
    g = world.g
    km2 = (CELL / U) ** 2 / 1e6
    cells = {c for c in _cells_near(pts, LOCAL_M) if c not in placed
             and g["cx0"] <= c[0] < g["cx0"] + g["cells_x"] and g["cy_bottom"] <= c[1] <= g["cy_top"]
             and near_ways(pts, (c[0] + .5) * CELL, (c[1] + .5) * CELL, LOCAL_M)}
    land = 0.0
    for cx, cy in cells:
        north, i = (g["cy_top"] - cy) * 32, cx - g["cx0"]
        blk = np.asarray(world.arr["flags"][north:north + 32, i * 32:i * 32 + 32])
        land += float(((blk & 1) == 0).mean()) * km2
    if land <= 0:
        return 0.0, 0.0
    calm = sum(1 for _, o in animals if tuple(o["cell"]) in cells and not hostile(o) and not o.get("people"))
    crit = sum(1 for _, o in crits if tuple(o["cell"]) in cells)
    return calm / land, crit / land


def open_km2(world: World, pts: list, metres: float, built: list) -> float:
    """The open land within metres of the ways in: dry samples, none within CLEAR_M of what the place built or of its
    walks (the footprint Skyrim's ring lies beyond)."""
    from scipy.spatial import cKDTree
    g = world.g
    r = metres * U
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    c0, c1 = int((min(xs) - r - g["origin_x"]) / 128), int((max(xs) + r - g["origin_x"]) / 128) + 1
    r0, r1 = int((g["origin_y"] - max(ys) - r) / 128), int((g["origin_y"] - min(ys) + r) / 128) + 1
    c0, r0 = max(c0, 0), max(r0, 0)
    blk = np.asarray(world.arr["flags"][r0:r1, c0:c1])
    jj, ii = np.mgrid[r0:r1, c0:c1]
    wx, wy = g["origin_x"] + ii * 128.0, g["origin_y"] - jj * 128.0
    near = np.zeros(blk.shape, bool)
    for x, y in pts:
        near |= np.hypot(wx - x, wy - y) <= r
    ok = near & ((blk & 1) == 0)
    if built and ok.any():
        d, _ = cKDTree(np.asarray(built, float)[:, :2]).query(np.c_[wx[ok], wy[ok]])
        keep = d > P.CLEAR_M * U
        ok[ok] = keep
    return float(ok.sum()) * (128.0 / U) ** 2 / 1e6


def _copy(v):
    c = object.__new__(type(v))
    c.__dict__.update(v.__dict__)
    c.masks, c.surface = dict(v.masks), dict(v.surface)
    return c


def _actor_line(p: dict, band: str, reg: str, cl: str, c: tuple, ident: str, actors: dict, foe: dict, tough, given: set) -> str:
    """The ecology stage's actor row and band actor (place.build, actor_line) for one calm creature."""
    rec = p.pop("rec")
    p.pop("gear", None)
    name = f"{rec}@{band}"
    src = rec
    lvl = P.band_level(band, p["size"], foe)
    if name in actors and actors[name]["level"] != lvl:
        name += f"/{p['size']}"
    if name in actors and actors[name]["hostile"] != p["hostile"]:
        name += ("-" if "/" in name else "/") + ("hostile" if p["hostile"] else "calm")
    if name not in actors:
        actors[name] = {"name": name, "src": src, "band": band, "level": lvl, "edid_suffix": P.edid_suffix(name, band),
                        "health_mult": P.BAND_HEALTH[band], "kind": p["kind"], "size": p["size"], "hostile": False,
                        "damage_bonus": P.toughness.bonus(src, p["size"], band, tough)}
    p.update(actor=name, region=reg, band=band, cell=list(c), cls=cl, id=ident, fid=f"{P.fid_of(ident, given):06X}")
    return json.dumps(p, sort_keys=True)


def hostile_gone(base: Path, places: Path = PLACES, villages: Path | None = None):
    """A predicate on a base row: a hostile the approach rule takes from a built place's ways in."""
    m = measures(villages)
    acts = {a["name"]: a for a in json.loads((Path(base) / "actors.json").read_text())["actors"]}
    pts = [p for name in built(places) for p in ways(name, places)[0]]
    return lambda o: "actor" in o and acts.get(o["actor"], {}).get("hostile", False) and near_ways(pts, o["x"], o["y"], m["nearest_hostile_m"])


def faults(out: Path, places: Path = PLACES, villages: Path | None = None) -> list[str]:
    """Each built place in this build's cells: no hostile within Skyrim's median nearest hostile of its arrival, and
    the place check's small life (day insects and birds along its walks and at its ways in: walk_faults,
    critter_way_faults). A place asks no calm animal of its own (owner, 2026-12-10)."""
    d = out / "ecology"
    if not (d / "actors.json").exists() or not (out / "land/manifest.json").exists() or not Path(villages or VILLAGES).exists():
        return []
    m = measures(villages)
    g = json.loads((out / "land/manifest.json").read_text())["grid"]
    acts = {a["name"]: a for a in json.loads((d / "actors.json").read_text())["actors"]}
    calm, foes = [], []
    for f in sorted(d.glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                (foes if acts.get(o["actor"], {}).get("hostile", True) else calm).append((o["x"], o["y"]))
    res = []
    for name in built(places):
        a = json.loads((places / name / "arrival.json").read_text())
        x, y = float(a["x"]), float(a["y"])
        cx, cy = math.floor(x / CELL), math.floor(y / CELL)
        if not (g["cx0"] <= cx < g["cx0"] + g["cells_x"] and g["cy_bottom"] <= cy <= g["cy_top"]):
            continue
        foe = min((math.hypot(x - p, y - q) for p, q in foes), default=1e12) / U
        if foe < m["nearest_hostile_m"]:
            res.append(f"{name}: a hostile {foe:.0f} m from its arrival, nearer than Skyrim's median {m['nearest_hostile_m']:g} m")
        # the place's own check of its small life (tools/places/check.py check_wildlife), run here over this world so
        # the stage fails what the shared test would: day life along every walk and at every way in
        res += walk_faults(name, places, out, villages) + critter_way_faults(name, places, out, villages)
    return res


def laid(name: str, ecology: Path | None = None) -> bool:
    """Whether the world's ecology as built holds the approach rule's rows of this place: a world file made before the
    rule ran for it (a new place, or the rule not yet run) is not judged by the place's wildlife check, which waits."""
    d = Path(ecology or Path(P.PLUGIN) / "ecology")
    tag = f'"approach/{name}/'
    return any(tag in f.read_text() for f in [*sorted(d.glob("cy*.jsonl")), *sorted((d / "critters").glob("cy*.jsonl"))])


def way_faults(name: str, places: Path = PLACES, plugin: Path | None = None, villages: Path | None = None) -> list[str]:
    """One built place's ways in against the world's ecology as built (out/newworld/plugin/ecology): each way in has a
    calm animal within Skyrim's median nearest calm animal round its villages. A place drafted or moved since the
    `ecology-patch` stage last ran fails here until that stage runs."""
    d = Path(plugin or P.PLUGIN) / "ecology"
    if not (d / "actors.json").exists() or not (places / name / "arrival.json").exists() or not Path(villages or VILLAGES).exists():
        return []
    m = measures(villages)
    acts = {a["name"]: a for a in json.loads((d / "actors.json").read_text())["actors"]}
    pts, _ = ways(name, places)
    # a thing lies anywhere in the 1.8 m sample the rule chose, so the check allows the ecology check's slack
    reach = (m["nearest_calm_m"] + P.CLEAR_SLACK_M) * U
    if not laid(name, d):
        return []
    calm = []
    for f in sorted(d.glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln and '"hostile": false' in ln:
                o = json.loads(ln)
                if not acts.get(o["actor"], {}).get("hostile", True) and near_ways(pts, o["x"], o["y"], m["nearest_calm_m"] + P.CLEAR_SLACK_M):
                    calm.append((o["x"], o["y"]))
    out = []
    for i, (x, y) in enumerate(pts):
        if not any(math.hypot(x - a, y - b) <= reach for a, b in calm):
            what = "its arrival" if i == 0 else f"its way in at {x:.0f},{y:.0f}"
            out.append(f"no calm animal within {m['nearest_calm_m']:g} m of {what} (Skyrim's median round its villages): "
                       f"the ecology-patch stage has not laid this place's ways in (tools/newworld/rebuild.sh run --patch ecology-patch)")
    return out


def bare_walks(name: str, places: Path = PLACES, plugin: Path | None = None, villages: Path | None = None) -> list:
    """(x, y) of each point of a built place's walks with no small life by day within its reach (`walk_faults`)."""
    d = Path(plugin or P.PLUGIN) / "ecology"
    if not (d / "actors.json").exists() or not Path(villages or VILLAGES).exists():
        return []
    walks = walk_points(name, places)
    if not walks:
        return []
    m = measures(villages)
    reach = (m["nearest_calm_m"] + P.CLEAR_SLACK_M) * U
    box = (min(x for x, _ in walks) - reach, max(x for x, _ in walks) + reach,
           min(y for _, y in walks) - reach, max(y for _, y in walks) + reach)
    inside = lambda x, y: box[0] <= x <= box[1] and box[2] <= y <= box[3]   # noqa: E731
    acts = {a["name"]: a for a in json.loads((d / "actors.json").read_text())["actors"]}
    life = []
    for f in sorted(d.glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                if inside(o["x"], o["y"]) and not acts.get(o["actor"], {}).get("hostile", True):
                    life.append((o["x"], o["y"]))
    for f in sorted((d / "critters").glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                if inside(o["x"], o["y"]) and o.get("time") != "night":
                    life.append((o["x"], o["y"]))
    from tools.places.draft import io
    rows = [json.loads(x) for x in (places / name / "spaces/exterior/refs.jsonl").read_text().splitlines() if x.strip()] \
        if (places / name / "spaces/exterior/refs.jsonl").exists() else []
    kinds = critter_bases(villages) | DAY_CRITTERS
    eds = io.catalogue_bases({r["base"] for r in rows if r.get("base") in kinds})
    life += [(r["pos"][0], r["pos"][1]) for r in rows if r.get("base") in kinds and r.get("pos")
             and "nocturnal" not in ((eds.get(r["base"]) or {}).get("edid") or "").lower()]
    return [(x, y) for x, y in walks if not any(math.hypot(x - a, y - b) <= reach for a, b in life)]


def walk_faults(name: str, places: Path = PLACES, plugin: Path | None = None, villages: Path | None = None) -> list[str]:
    """Small life by day along every walk of a built place, not only at its ways in: each point of its walks has a calm
    animal or a day critter spawner (the world's ecology, or one the place set among its own things) within Skyrim's
    median nearest calm animal round its villages. A walled town keeps the approach rule's life outside its walls (it
    lays nothing within CLEAR_M of what the place built), so its streets have only what the place set itself."""
    far = bare_walks(name, places, plugin, villages)
    if not far:
        return []
    return [f"{len(far)} of {len(walk_points(name, places))} points of its walks have no calm animal or day critter within "
            f"{measures(villages)['nearest_calm_m']:g} m (Skyrim's median round its villages), first at {far[0][0]:.0f},{far[0][1]:.0f}: "
            f"set the region's calm kinds beside those walks (place-interiors)"]


CRITTERS_OWED = "critters_owed.jsonl"


def day_spawners(name: str, places: Path = PLACES, plugin: Path | None = None, villages: Path | None = None,
                 box: tuple | None = None) -> list:
    """(x, y) of every day critter spawner of Skyrim's own near a place: the world's ecology rows (never a night-only
    row) and the place's own exterior rows of Skyrim's measured spawners (never a NocturnalOnly one)."""
    d = Path(plugin or P.PLUGIN) / "ecology"
    inside = (lambda x, y: box[0] <= x <= box[1] and box[2] <= y <= box[3]) if box else (lambda x, y: True)
    out = []
    for f in sorted((d / "critters").glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                if inside(o["x"], o["y"]) and o.get("time") != "night" and str(o.get("base", "")).startswith("Skyrim.esm:") \
                        and "nocturnal" not in str(o.get("base", "")).lower():
                    out.append((o["x"], o["y"]))
    f = places / name / "spaces/exterior/refs.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []
    kinds = critter_bases(villages)
    from tools.places.draft import io
    eds = io.catalogue_bases({r["base"] for r in rows if r.get("base") in kinds})
    out += [(r["pos"][0], r["pos"][1]) for r in rows if r.get("base") in kinds and r.get("pos")
            and "nocturnal" not in ((eds.get(r["base"]) or {}).get("edid") or "").lower()]
    return out


def bare_ways(name: str, places: Path = PLACES, plugin: Path | None = None, villages: Path | None = None) -> list:
    """(x, y) of each way in of a built place with no day critter spawner of Skyrim's own within its median distance."""
    m = measures(villages)
    reach = m["nearest_critter_m"] * U
    pts, _ = ways(name, places)
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    crit = day_spawners(name, places, plugin, villages, (min(xs) - reach, max(xs) + reach, min(ys) - reach, max(ys) + reach))
    return [(x, y) for x, y in pts if not any(math.hypot(x - a, y - b) <= reach for a, b in crit)]


def critter_way_faults(name: str, places: Path = PLACES, plugin: Path | None = None, villages: Path | None = None) -> list[str]:
    """Each way in of a built place (its arrival, then each threshold) has a day critter spawner of Skyrim's own within
    Skyrim's median nearest critter spawner round its villages (20.5 m), the place's own rows counting. The calm-animal
    rule alone passes a way in whose only life is a deer 70 m off, so a player arrives to no bees or birds."""
    d = Path(plugin or P.PLUGIN) / "ecology"
    if not (d / "actors.json").exists() or not (places / name / "arrival.json").exists() or not Path(villages or VILLAGES).exists():
        return []
    m = measures(villages)
    if not m.get("nearest_critter_m"):
        return []
    reach = m["nearest_critter_m"] * U
    pts, _ = ways(name, places)
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    crit = day_spawners(name, places, plugin, villages, (min(xs) - reach, max(xs) + reach, min(ys) - reach, max(ys) + reach))
    f = places / name / CRITTERS_OWED     # {key: "<x>,<y>" of the way in, why}: owed to the place's agent
    owed = {json.loads(x)["key"] for x in f.read_text().splitlines() if x.strip()} if f.exists() else set()
    out, bare = [], set()
    for i, (x, y) in enumerate(pts):
        if not any(math.hypot(x - a, y - b) <= reach for a, b in crit):
            key = f"{x:.0f},{y:.0f}"
            bare.add(key)
            if key in owed:
                continue
            what = "its arrival" if i == 0 else f"its way in at {key}"
            out.append(f"no day critter spawner within {m['nearest_critter_m']:g} m of {what} (Skyrim's median round its "
                       f"villages; night torchbugs do not count): set one of the region's day kinds there (place-interiors)")
    from tools.places import owedlist
    return out + owedlist.stale(name, CRITTERS_OWED, sorted(owed - bare))
