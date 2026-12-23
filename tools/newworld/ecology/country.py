"""Benign wildlife per cell between places and in the open country, ours against Skyrim's.

    python3 -m tools.newworld.ecology.country skyrim        measure Skyrim.esm: writes newworld/sources/ecology/skyrim_country.json
    python3 -m tools.newworld.ecology.country ours [--plugin DIR]   the same table for the built world's ecology
    python3 -m tools.newworld.ecology.country spots [--plugin DIR]  write the proof spots (newworld/sources/ecology/proof_spots.json)
    python3 -m tools.newworld.ecology.country proof [--dry]         read every proof spot in the game, judged against Skyrim

Skyrim: every Tamriel exterior cell with a navmesh (the land a player walks). A cell is a road cell when one of its
ground textures is a road's (an LTEX named for a road, a path or cobbles: Skyrim paints its roads LDirtPath01, LDirtSnowPath01 and LSnowCobble01), else country. Per cell: its benign creatures (an
ACHR whose base or levelled list resolves only to creatures that never start a fight: aggression unaggressive and
either no aggro ring or a cowardly temper, which makes the ring a flight) and its critter references (REFR of a critter
spawner or critter activator). Median and quartiles of each, road and country apart.

Ours: the ecology stage's placements (out/newworld/plugin/ecology: benign actors of actors.json and critter shards) in
the cells a road crosses within ROAD_KM of a built place's arrival (the landcover road raster under ROAD_M), and in
COUNTRY_N country cells drawn (seeded) within COUNTRY_KM of the places. The same statistics.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "newworld" / "sources" / "ecology"
SKYRIM_OUT = SRC / "skyrim_country.json"
SPOTS = SRC / "proof_spots.json"
PLUGIN = REPO / "out" / "newworld" / "plugin"
PLACES = REPO / "newworld" / "places"
CELL = 4096
UNITS_PER_M = 70.0
ROAD_M = 8.0        # a cell holding landcover within this of a road is a road cell
ROAD_KM = 6.0
COUNTRY_KM = 2.0
COUNTRY_N = 300
CRITTER_CEILING = 3.0   # critter spawners a cell at most this times Skyrim's
LIFE_CEILING = 2.0      # calm life within SPOT_M: our upper quartile at most this times Skyrim's
TORCH_SPOT_UNITS = 3.5 * 70   # a torchbug spot's spawners stand within place.SPOT_M (3 m) of its first
SPOT_M = 80.0       # the in-game proof's reading range (tools.ingame.wildlife --range)
ROAD_TEX = re.compile(r"road|path|cobble", re.I)   # Skyrim paints its roads LDirtPath01, LDirtSnowPath01, LSnowCobble01


def quartiles(v: list[int]) -> dict:
    if not v:
        return {"cells": 0}
    a = np.array(v, dtype=float)
    return {"cells": len(v), "q1": float(np.percentile(a, 25)), "median": float(np.percentile(a, 50)),
            "q3": float(np.percentile(a, 75)), "mean": round(float(a.mean()), 2), "zero_share": round(float((a == 0).mean()), 2)}


def calm(n: dict) -> bool:
    """A creature that never starts a fight: unaggressive, and its aggro ring (if any) a cowardly one, a flight."""
    return n["aggr"] == 0 and (not n.get("ring") or n["conf"] == 0)


def skyrim(o: dict) -> dict:
    """The per-cell table from measure.scan's read of Skyrim.esm."""
    from tools.newworld.ecology import measure as M
    nav = {xy for xy in o["navm"] if xy in o["cells"]}
    road_tex = {fid for fid, e in o["ltex"].items() if ROAD_TEX.search(e or "")}
    road = {xy for xy in nav if o["cells"][xy].get("tex", set()) & road_tex}

    def creature(fid):
        r = o["race"].get(o["npc"][fid]["race"], "")
        return bool(r) and not any(h.lower() in r.lower() for h in M.HUMANOID)

    def resolve(fid, seen=()):
        if fid in o["npc"]:
            t = o["npc"][fid]["tplt"]
            if (t in o["lvln"] or t in o["npc"]) and t not in seen:
                return resolve(t, seen + (fid,)) or [fid]
            return [fid]
        if fid in o["lvln"] and fid not in seen:
            return [k for f in o["lvln"][fid][1] for k in resolve(f, seen + (fid,))]
        return []
    benign, crit, kinds = Counter(), Counter(), Counter()
    pts, cpts = [], []
    for fid, x, y, _, _ in o["achr"]:
        kids = [k for k in resolve(fid) if k in o["npc"]]
        xy = M.cell_of(x, y)
        if xy in nav and kids and all(creature(k) for k in kids) and all(calm(o["npc"][k]) for k in kids):
            benign[xy] += 1
            pts.append((x, y))
            kinds[o["race"].get(o["npc"][kids[0]]["race"], "?")] += 1
    for fid, x, y, _, _ in o["refr"]:
        xy = M.cell_of(x, y)
        if fid in o["acti"] and xy in nav:
            crit[xy] += 1
            cpts.append((x, y))
    country = nav - road
    p = np.array(pts)
    lp = np.concatenate([p, np.array(cpts)])
    return {"benign_within_spot": {"range_m": SPOT_M, "road": ring(road, p), "country": ring(country, p)},
            "life_within_spot": {"range_m": SPOT_M, "road": ring(road, lp), "country": ring(country, lp)},
            "cells": {"navmesh": len(nav), "road": len(road), "country": len(country)},
            "road_textures": sorted(o["ltex"][f] for f in road_tex),
            "benign": {"road": quartiles([benign[c] for c in road]), "country": quartiles([benign[c] for c in country])},
            "critters": {"road": quartiles([crit[c] for c in road]), "country": quartiles([crit[c] for c in country])},
            "both": {"road": quartiles([benign[c] + crit[c] for c in road]),
                     "country": quartiles([benign[c] + crit[c] for c in country])},
            "benign_races": dict(kinds.most_common(25)),
            "method": __doc__.split("\n\n")[2].replace("\n", " ")}


VILLAGES_OUT = SRC / "skyrim_villages.json"
# Skyrim's villages and towns whose exterior cells carry their name (CELL EDID <Name>Exterior01, <Name>Edge, ...)
VILLAGES = ("Riverwood", "Rorikstead", "DragonBridge", "Ivarstead", "Karthwasten", "ShorsStone", "DarkwaterCrossing",
            "Stonehills", "Kynesgrove", "Morthal", "Dawnstar", "Falkreath")
TAME = re.compile(r"^(Chicken|Cow|Horse|CartHorse|Dog|Giant|Mammoth)", re.I)   # the village's own beasts, and the giants'
RINGS_M = (100.0, 200.0)   # the rings measured beyond a village's edge
VILLAGE_ROAD_M = 600.0     # the road cells near a village: within this of its edge


def villages(o: dict) -> dict:
    """The calm life round Skyrim's villages, from measure.scan's read of Skyrim.esm. A village is the exterior doors
    of its named cells; its middle their mean and its edge the 90th percentile of their distance from it. Per village:
    the wild calm animals (calm creatures not of TAME) and critter spawners within each ring beyond the edge, the
    nearest of each beyond the edge, the nearest wild hostile creature beyond the edge, and the calm animals and
    critter spawners a road cell within VILLAGE_ROAD_M of the edge. Medians and extremes over the villages. Each ring's
    density (its count over the ring's area) over the density of Skyrim's navmeshed country away from roads is how much
    a village thins or thickens its surroundings' life (`ratio_*`), and the road cells' life over the country's per cell
    likewise (`road_ratio_*`): the approach rule carries the surrounding country's own density in by these ratios."""
    from tools.newworld.ecology import measure as M

    def creature(fid):
        r = o["race"].get(o["npc"][fid]["race"], "")
        return bool(r) and not any(h.lower() in r.lower() for h in M.HUMANOID)

    def resolve(fid, seen=()):
        if fid in o["npc"]:
            t = o["npc"][fid]["tplt"]
            if (t in o["lvln"] or t in o["npc"]) and t not in seen:
                return resolve(t, seen + (fid,)) or [fid]
            return [fid]
        if fid in o["lvln"] and fid not in seen:
            return [k for f in o["lvln"][fid][1] for k in resolve(f, seen + (fid,))]
        return []
    wild, foe = [], []
    for fid, x, y, _, _ in o["achr"]:
        kids = [k for k in resolve(fid) if k in o["npc"]]
        if not kids or not all(creature(k) for k in kids):
            continue
        if any(TAME.match(o["race"].get(o["npc"][k]["race"], "")) for k in kids):
            continue
        (wild if all(calm(o["npc"][k]) for k in kids) else foe).append((x, y))
    wild_a, foe_a = np.array(wild), np.array(foe)
    crit = np.array([(x, y) for fid, x, y, _, _ in o["refr"] if fid in o["acti"]])
    doors = [(x, y) for _, x, y, door, _ in o["refr"] if door]
    nav = {xy for xy in o["navm"] if xy in o["cells"]}
    road_tex = {fid for fid, e in o["ltex"].items() if ROAD_TEX.search(e or "")}
    road = {xy for xy in nav if o["cells"][xy].get("tex", set()) & road_tex}
    U = UNITS_PER_M
    km2 = (CELL / U) ** 2 / 1e6
    country = nav - road
    cc_calm = Counter((math.floor(x / CELL), math.floor(y / CELL)) for x, y in wild)
    cc_crit = Counter((math.floor(x / CELL), math.floor(y / CELL)) for x, y in crit.tolist())
    dens = {"calm": sum(cc_calm[c] for c in country) / max(1, len(country)) / km2,
            "critters": sum(cc_crit[c] for c in country) / max(1, len(country)) / km2}
    per = {}
    for v in VILLAGES:
        cells = {xy for xy, c in o["cells"].items() if re.match(rf"^{v}(Exterior\d*|Edge\d*|Path|Bridge|\d+)?$", c["edid"] or "")}
        d = np.array([(x, y) for x, y in doors if M.cell_of(x, y) in cells])
        if not len(d):
            continue
        mid = d.mean(0)
        edge = float(np.percentile(np.hypot(*(d - mid).T), 90))

        def beyond(p):
            r = np.hypot(*(p - mid).T)
            return (r[r > edge] - edge) / U
        w, k, h = beyond(wild_a), beyond(crit), beyond(foe_a)
        rc = [xy for xy in road if edge < math.hypot((xy[0] + .5) * CELL - mid[0], (xy[1] + .5) * CELL - mid[1]) <= edge + VILLAGE_ROAD_M * U]

        def in_cells(p):
            cs = Counter((math.floor(x / CELL), math.floor(y / CELL)) for x, y in p)
            return round(float(np.mean([cs[c] for c in rc])), 2) if rc else None
        ring_km2 = {r: math.pi * ((edge / U + r) ** 2 - (edge / U) ** 2) / 1e6 for r in RINGS_M}
        per[v] = {"doors": len(d), "edge_m": round(edge / U), "middle": [round(float(mid[0])), round(float(mid[1]))],
                  "ratio_calm": {f"{r:.0f}": round(int((w <= r).sum()) / ring_km2[r] / max(dens["calm"], 1e-9), 3) for r in RINGS_M},
                  "ratio_critters": {f"{r:.0f}": round(int((k <= r).sum()) / ring_km2[r] / max(dens["critters"], 1e-9), 3) for r in RINGS_M},
                  "wild_calm": {f"{r:.0f}": int((w <= r).sum()) for r in RINGS_M},
                  "critters": {f"{r:.0f}": int((k <= r).sum()) for r in RINGS_M},
                  "nearest_calm_m": round(float(w.min())), "nearest_critter_m": round(float(k.min())),
                  "nearest_hostile_m": round(float(h.min())), "road_cells": len(rc),
                  "road_calm_a_cell": in_cells(wild), "road_critters_a_cell": in_cells(crit.tolist())}

    def stat(f):
        a = np.array([f(p) for p in per.values()], dtype=float)
        return {"median": float(np.median(a)), "min": float(a.min()), "max": float(a.max())}
    return {"villages": per,
            "wild_calm": {f"{r:.0f}": stat(lambda p, r=r: p["wild_calm"][f"{r:.0f}"]) for r in RINGS_M},
            "critters": {f"{r:.0f}": stat(lambda p, r=r: p["critters"][f"{r:.0f}"]) for r in RINGS_M},
            "nearest_calm_m": stat(lambda p: p["nearest_calm_m"]),
            "nearest_critter_m": stat(lambda p: p["nearest_critter_m"]),
            "nearest_hostile_m": stat(lambda p: p["nearest_hostile_m"]),
            "road_calm_a_cell": stat(lambda p: p["road_calm_a_cell"]),
            "road_critters_a_cell": stat(lambda p: p["road_critters_a_cell"]),
            "road_reach_m": VILLAGE_ROAD_M, "rings_m": list(RINGS_M),
            "country_per_km2": {k: round(x, 1) for k, x in dens.items()},
            "ratio_calm": {f"{r:.0f}": stat(lambda p, r=r: p["ratio_calm"][f"{r:.0f}"]) for r in RINGS_M},
            "ratio_critters": {f"{r:.0f}": stat(lambda p, r=r: p["ratio_critters"][f"{r:.0f}"]) for r in RINGS_M},
            "road_ratio_calm": round(float(np.median([p["road_calm_a_cell"] for p in per.values()])) / max(dens["calm"] * km2, 1e-9), 3),
            "road_ratio_critters": round(float(np.median([p["road_critters_a_cell"] for p in per.values()])) / max(dens["critters"] * km2, 1e-9), 3),
            "critter_bases": sorted(f"Skyrim.esm:{fid & 0xFFFFFF:06X}" for fid in o["acti"] if fid >> 24 == 0),
            "method": " ".join(villages.__doc__.split())}


def arrivals(places: Path = PLACES) -> dict[str, tuple[float, float]]:
    out = {}
    for a in sorted(places.glob("*/arrival.json")):
        d = json.loads(a.read_text())
        out[a.parent.name] = (float(d["x"]), float(d["y"]))
    return out


def ours_cells(plugin: Path) -> tuple[Counter, Counter, dict]:
    """(benign actors per cell, critter refs per cell, cell -> kinds) of the ecology build."""
    eco = plugin / "ecology"
    temper = {a["name"]: a for a in json.loads((eco / "actors.json").read_text())["actors"]}
    benign, crit, kinds = Counter(), Counter(), {}
    for f in sorted(eco.glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                if not temper.get(o["actor"], {}).get("hostile", True):
                    c = (math.floor(o["x"] / CELL), math.floor(o["y"] / CELL))
                    benign[c] += 1
                    kinds.setdefault(c, Counter())[o["kind"]] += 1
    for f in sorted((eco / "critters").glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                if o.get("why") == "swarm":   # a swarm is its spot's (swarm.py): Skyrim's spot is one spawner
                    continue
                crit[(math.floor(o["x"] / CELL), math.floor(o["y"] / CELL))] += 1
    return benign, crit, kinds


def road_cells(plugin: Path) -> tuple[set, set]:
    """(road cells, land cells) of the built world from the landcover road raster and the land manifest's grid."""
    man = json.loads((plugin / "land" / "manifest.json").read_text())
    g = man["grid"]
    from tools.newworld.ecology.place import LC
    lc = plugin.parent / "landcover" if (plugin.parent / "landcover").exists() else LC
    road = np.load(lc / "road.npy", mmap_mode="r")
    hab = np.load(lc / "habitat.npy", mmap_mode="r")
    roads, land = set(), set()
    for j in range(g["cy_top"] - g["cy_bottom"] + 1):
        cy = g["cy_top"] - j
        rr, hh = np.asarray(road[j * 32:j * 32 + 32]), np.asarray(hab[j * 32:j * 32 + 32])
        for i in range(g["cells_x"]):
            blk = rr[:, i * 32:i * 32 + 32]
            if not blk.size:
                continue
            c = (g["cx0"] + i, cy)
            if (hh[:, i * 32:i * 32 + 32] > 0).any():
                land.add(c)
            if float(blk.min()) / 10 < ROAD_M:
                roads.add(c)
    return roads, land


def walked(plugin: Path, places: Path = PLACES) -> dict:
    """Every cell a walker crosses round the built places: road cells within ROAD_KM of an arrival and country land
    cells within COUNTRY_KM of one, none of them a place's own held ground (the pool `pick` draws from)."""
    from tools.newworld.ecology.place import held_cells
    arr = arrivals(places)
    roads, land = road_cells(plugin)
    held = held_cells(plugin, laid=True)

    def near(c, km):
        cx, cy = (c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL
        return min(math.dist((cx, cy), a) for a in arr.values()) <= km * 1000 * UNITS_PER_M
    r = sorted(c for c in roads if near(c, ROAD_KM) and c not in held)
    pool = sorted(c for c in land - roads if near(c, COUNTRY_KM) and c not in held)
    return {"road": r, "country": pool}


def pick(plugin: Path, places: Path = PLACES, seed: int = 7) -> dict:
    """The cells the comparison reads: every walked road cell, and COUNTRY_N of the walked country cells (walked)."""
    w = walked(plugin, places)
    r, pool = w["road"], w["country"]
    rng = np.random.default_rng(seed)
    country = [pool[i] for i in sorted(rng.choice(len(pool), size=min(COUNTRY_N, len(pool)), replace=False))] if pool else []
    return {"road": r, "country": country}


def benign_pts(plugin: Path) -> np.ndarray:
    eco = plugin / "ecology"
    temper = {a["name"]: a for a in json.loads((eco / "actors.json").read_text())["actors"]}
    return np.array([(o["x"], o["y"]) for f in sorted(eco.glob("cy*.jsonl")) for ln in f.read_text().splitlines() if ln
                     for o in [json.loads(ln)] if not temper.get(o["actor"], {}).get("hostile", True)])


def life_pts(plugin: Path) -> np.ndarray:
    """Benign animals and critter spawners of the ecology build: the calm life a walker meets. A torchbug spot is one
    life however many spawners make it, as Skyrim's spot is one spawner (tools.newworld.ecology.place SPOT)."""
    c, bugs = [], []
    for f in sorted((plugin / "ecology" / "critters").glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if not ln:
                continue
            o = json.loads(ln)
            if o.get("why") == "swarm":   # a swarm is its spot's (swarm.py): one life
                continue
            if o["kind"] == "torchbug" and o.get("why") in ("still", "hist"):
                if any(math.dist(q, (o["x"], o["y"])) <= TORCH_SPOT_UNITS for q in bugs[-8:]):
                    continue
                bugs.append((o["x"], o["y"]))
            c.append((o["x"], o["y"]))
    return np.concatenate([benign_pts(plugin), np.array(c).reshape(-1, 2)])


def ring(cells, p: np.ndarray) -> dict:
    """Benign animals within SPOT_M of each cell's centre."""
    return quartiles([int((np.hypot(p[:, 0] - (c[0] + 0.5) * CELL, p[:, 1] - (c[1] + 0.5) * CELL)
                           <= SPOT_M * UNITS_PER_M).sum()) for c in sorted(cells)])


def ours(plugin: Path = PLUGIN, places: Path = PLACES) -> dict:
    cells = pick(plugin, places)
    benign, crit, kinds = ours_cells(plugin)
    return {"cells": {k: len(v) for k, v in cells.items()},
            "benign": {k: quartiles([benign[c] for c in v]) for k, v in cells.items()},
            "critters": {k: quartiles([crit[c] for c in v]) for k, v in cells.items()},
            "both": {k: quartiles([benign[c] + crit[c] for c in v]) for k, v in cells.items()},
            "benign_within_spot": {k: ring(v, benign_pts(plugin)) for k, v in cells.items()},
            "life_within_spot": {k: ring(v, life_pts(plugin)) for k, v in cells.items()},
            "kinds": dict(sum((kinds.get(c, Counter()) for v in cells.values() for c in v), Counter()).most_common(20))}


def spots(plugin: Path = PLUGIN, places: Path = PLACES, n: int = 6) -> list[dict]:
    """Six road spots and six country spots for the in-game proof: of the compared cells, those with the most benign
    animals placed, the spot the cell's benign animals' middle."""
    cells = pick(plugin, places)
    eco = plugin / "ecology"
    temper = {a["name"]: a for a in json.loads((eco / "actors.json").read_text())["actors"]}
    pts: dict = {}
    for f in sorted(eco.glob("cy*.jsonl")):
        for ln in f.read_text().splitlines():
            if ln:
                o = json.loads(ln)
                if not temper.get(o["actor"], {}).get("hostile", True):
                    pts.setdefault((math.floor(o["x"] / CELL), math.floor(o["y"] / CELL)), []).append((o["x"], o["y"]))
    arr = arrivals(places)
    out = []
    for kind in ("road", "country"):
        ranked = sorted(cells[kind], key=lambda c: (-len(pts.get(c, [])), c))
        step = max(1, len(ranked) // n)
        for c in ranked[::step][:n]:
            p = pts.get(c) or [((c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL)]
            x, y = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
            place = min(arr, key=lambda k: math.dist(arr[k], (x, y)))
            out.append({"kind": kind, "cell": list(c), "x": round(x), "y": round(y), "place": place})
    return out


def small_world(plugin: Path) -> bool:
    """The rehearsal's block (tools.newworld.small): a few dozen road cells round one place, no sample of the
    province's walked country, so its floor and ceiling are judged on the full build alone."""
    from tools.newworld import small
    return Path(plugin).resolve().is_relative_to(small.ROOT.resolve())


def country_faults(plugin: Path = PLUGIN, places: Path = PLACES) -> list[str]:
    """The walked country round the built places against Skyrim: its critter spawners a cell no fewer on average, and
    its calm animals, and its calm life (animals and critter spawners), within SPOT_M of a cell no fewer at the median,
    on the roads and in the country; and no swarm: spawners a cell at most CRITTER_CEILING times Skyrim's, the upper
    quartile of calm life within SPOT_M at most LIFE_CEILING times Skyrim's."""
    if not arrivals(places) or not (plugin / "ecology" / "actors.json").exists() or small_world(plugin):
        return []
    sky, o = json.loads(SKYRIM_OUT.read_text()), ours(plugin, places)
    out = []
    for k in ("road", "country"):
        if not o["cells"].get(k):
            continue
        if o["critters"][k]["mean"] < sky["critters"][k]["mean"]:
            out.append(f"{k} cells round the built places hold {o['critters'][k]['mean']} critter spawners a cell, "
                       f"under Skyrim's {sky['critters'][k]['mean']}")
        if o["critters"][k]["mean"] > CRITTER_CEILING * sky["critters"][k]["mean"]:
            out.append(f"{k} cells round the built places hold {o['critters'][k]['mean']} critter spawners a cell, "
                       f"over {CRITTER_CEILING} times Skyrim's {sky['critters'][k]['mean']}: a swarm")
        if o["life_within_spot"][k]["q3"] > LIFE_CEILING * sky["life_within_spot"][k]["q3"]:
            out.append(f"{k} cells round the built places: upper quartile {o['life_within_spot'][k]['q3']:g} of life within "
                       f"{SPOT_M:.0f} m, over {LIFE_CEILING} times Skyrim's {sky['life_within_spot'][k]['q3']:g}: a swarm")
        for m in ("benign_within_spot", "life_within_spot"):
            if o[m][k]["median"] < sky[m][k]["median"]:
                out.append(f"{k} cells round the built places: median {o[m][k]['median']:g} of {m.split('_')[0]} within "
                           f"{SPOT_M:.0f} m, under Skyrim's {sky[m][k]['median']:g}")
    return out


def proof(dry: bool = False, run=None) -> int:
    """Read the calm life in the game at each proof spot (benign animals and critter spawners, tools.ingame.wildlife at
    SPOT_M, the bench loaded): each spot fails under one or Skyrim's lower quartile for its kind, whichever is more, and
    the six spots of a kind fail together under Skyrim's median."""
    import subprocess
    sky = json.loads(SKYRIM_OUT.read_text())["life_within_spot"]
    run = run or (lambda cmd: subprocess.run(cmd, capture_output=True, text=True))
    read: dict = {"road": [], "country": []}
    bad = 0
    for s in json.loads(SPOTS.read_text()):
        q = sky[s["kind"]]
        cmd = [sys.executable, "-m", "tools.ingame.wildlife", s["place"], "--spot", f"{s['x']},{s['y']}",
               "--range", str(SPOT_M), "--at-least", str(max(1, int(q["q1"])))] + (["--dry"] if dry else [])
        r = run(cmd)
        m = re.search(r"^life read: (\d+)", r.stdout, re.M)
        n = int(m.group(1)) if m else None
        ok = r.returncode == 0 and n is not None
        bad += not ok
        if n is not None:
            read[s["kind"]].append(n)
        print(f"{'PASS' if ok else 'FAIL'} {s['kind']:7} {s['place']} {s['x']},{s['y']}: {n} calm animals and critter spawners read "
              f"(Skyrim quartiles {q['q1']:g}/{q['median']:g}/{q['q3']:g}){'' if ok else ' ' + (r.stdout + r.stderr).strip().splitlines()[-1:][0] if (r.stdout + r.stderr).strip() else ''}")
    for k, v in read.items():
        if v:
            med = float(np.median(v))
            ok = med >= sky[k]["median"]
            bad += not ok
            print(f"{'PASS' if ok else 'FAIL'} {k} median {med:g} against Skyrim's {sky[k]['median']:g}")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.newworld.ecology.country")
    ap.add_argument("what", choices=("skyrim", "villages", "ours", "spots", "proof"))
    ap.add_argument("--plugin", type=Path, default=PLUGIN)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    if a.what == "proof":
        return proof(a.dry)
    if a.what in ("skyrim", "villages"):
        from tools.newworld.ecology import measure as M
        o = M.scan(M.data_dir() / "Skyrim.esm")
        res = skyrim(o) if a.what == "skyrim" else villages(o)
        (SKYRIM_OUT if a.what == "skyrim" else VILLAGES_OUT).write_text(json.dumps(res, indent=1) + "\n")
    elif a.what == "ours":
        res = ours(a.plugin)
    else:
        res = spots(a.plugin)
        SPOTS.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
