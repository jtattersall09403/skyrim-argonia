"""The ecology stage: the creatures and the roaming hostile people between places, placed by hyperlocal ecology.

    python -m tools.newworld.ecology.place run   [--out out/newworld/plugin]
    python -m tools.newworld.ecology.place check [--out out/newworld/plugin]

Reads the region ecology tables (newworld/sources/ecology/regions/*.json: each kind's size class, hostility,
habitat and group), the binding of each kind to real records (bindings.json, weakest record first), Skyrim's
measures (skyrim_measures.json), each cell's region and danger band (the database's cell table and danger_band),
the landcover rasters (habitat, water kind, canopy, slope, shore, road, flags), the heightmap, the placed flora
(refs/flora: bushes and trees), the held cells of built places (newworld/sources/terrain_held.json) and the map's
teleport landings. Writes `<out>/ecology/`: `cy<+NNN>.jsonl` (one actor a line), `actors.json` (each band actor:
the record it copies, its fixed level and health), `manifest.json` (counts), and on `check` `check.json`.

It writes beside `refs/`, not in it: every producer under `refs/` feeds the navmesh and its key, and an actor is
no obstacle. The world writer (NewWorld.cs) reads `ecology/` as ACHR of our own band copies.

How a cell is filled (decision 0034: Skyrim's own numbers; decision 0035: nothing levelled to the player):
- The cell's class, as Skyrim's measure classed its cells: water (most samples water), shore (some water), mountain
  (rock habitats most), forest (canopy), open. Its benign creatures per cell are Skyrim's benign creatures per
  navmeshed cell of that class in every band (the high baseline); its hostile ones Skyrim's hostile per navmeshed
  cell of the class times the band's factor (HOSTILE_DENSITY: none in D0, half in D1, Skyrim's in D2, rising to two
  and a half times in D5). Each is a Poisson count; groups are drawn until it is met, sizes from the row's range,
  larger in high bands. The kind is drawn from the region's rows of that temper whose habitat holds ground in the
  cell, weighted by the region's signature and by the band's weight for the size class (giants from D3).
- Habitat: walkers on dry ground under 35 degrees, never on a road surface or a place pad; marsh kinds on marsh
  habitats; bush kinds within BUSH_M of a placed understorey, fern or reed; canopy kinds under canopy; rock kinds
  on rock habitats; shore kinds on shore habitats or within SHORE_M of water; swimmers in water of their kind
  (fresh, brackish, salt) at least SWIM_DEPTH deep, set mid-depth; insects over water at its surface.
- Hostiles keep HOSTILE_ROAD_M off roads; nothing in the margin or on a place's carried ground (its land layer); a
  held cell (a built place's country) or a landing's cell takes benign creatures and critters only, CLEAR_M from
  every exterior thing, person and marker the place built and from the landing (place_clear).
- The record is chosen by band from the kind's records (weakest first); its band copy has the band's fixed level
  (danger_band.foe_level times the size class's share) and health (BAND_HEALTH).
- Hostile people: the region's lore-backed groups (npc_encounters.json, bound in bindings.json), a roaming group in
  open dry ground with NPC_CHANCE by band, NPC_SIZE members, the band's foe level.
- The walk's promises (walk_spots.json): every kind the owner's walk names at a travel-menu spot stands within its
  distance of the landing; what the draw left short is placed in the nearest cells that hold the kind's ground.
Every draw is seeded by the cell, so a rerun writes the same bytes. A ref's id is ECO_FIRST + its identity's digest
(cell, kind, ordinal) in the ecology range, probed on a collision.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import re
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from tools.newworld import frame as _frame

from tools.newworld.ecology import bodies, toughness
from tools.newworld.world import relief_read as RR

REPO = Path(__file__).resolve().parents[3]
LC = REPO / "out/newworld/landcover"
DB = REPO / "newworld/story/data/db"
SRC = REPO / "newworld/sources/ecology"
HELD = REPO / "newworld/sources/terrain_held.json"
PLUGIN = REPO / "out/newworld/plugin"
MAGIC = REPO / "newworld/sources/magic/magic.json"

ECO_FIRST, ECO_LAST = 0xF00000, 0xFDFFFF   # tools/newworld/idspace.py row `ecology`
SAMPLE = 128.0
BANDS = ("D0", "D1", "D2", "D3", "D4", "D5")
HOSTILE_DENSITY = {"D0": 0.0, "D1": 0.5, "D2": 1.0, "D3": 1.5, "D4": 2.0, "D5": 2.5}   # of Skyrim's hostile per cell
PROMISE_GROUPS = 2       # a promised creature kind short at a spot gets this many groups; a critter kind, spawners
BAND_HEALTH = {"D0": 0.6, "D1": 0.8, "D2": 1.0, "D3": 1.4, "D4": 2.0, "D5": 2.8}
SIZE_LEVEL = {"insect": 0.4, "small": 0.6, "game": 0.8, "predator": 1.0, "giant": 1.25, "npc": 1.0}
SIZE_WEIGHT = {  # band -> size class -> weight of a row of that size
    "D0": {"insect": 3, "small": 3, "game": 1, "predator": 0, "giant": 0},
    "D1": {"insect": 3, "small": 3, "game": 2, "predator": 0, "giant": 0},
    "D2": {"insect": 2, "small": 2, "game": 2, "predator": 1.5, "giant": 0},
    "D3": {"insect": 1.5, "small": 1.5, "game": 2, "predator": 2, "giant": 0.4},
    "D4": {"insect": 1, "small": 1, "game": 1.5, "predator": 2.5, "giant": 1},
    "D5": {"insect": 1, "small": 1, "game": 1, "predator": 3, "giant": 2}}
CAP = {"D0": 4, "D1": 6, "D2": 8, "D3": 10, "D4": 14, "D5": 18}   # actors in one cell
NPC_CHANCE = {"D0": 0.0, "D1": 0.0, "D2": 0.01, "D3": 0.02, "D4": 0.03, "D5": 0.04}   # a land cell's chance
GEAR_TIER = {"D2": "low", "D3": "mid", "D4": "high", "D5": "high"}   # the band's gear tier of a people's own kit
MIN_LOOKS, MIN_GEAR = 4, 2
NPC_SIZE = {"D2": (2, 3), "D3": (2, 4), "D4": (3, 5), "D5": (4, 6)}
SWIM_DEPTH, BUSH_M, SHORE_M, HOSTILE_ROAD_M, MAX_SLOPE = 1.5, 4.0, 15.0, 30.0, 35.0
SCATTER = 300.0          # a group's members within this of its first, units
FRESH = ("pond", "lake", "river", "stream", "green-marsh", "blackwater-swamp")
SALT = ("ocean", "bay", "shallow-coast")
BRACKISH = ("estuary", "bay", "shallow-coast")
MARSH = ("reed_marsh", "cypress_swamp", "swamp_hummock", "drowned_forest", "mangrove_fringe")
CRITTER_FACTOR = 2.1     # critter spawners at this times Skyrim's per class: the walked country then holds at least Skyrim's
                         # country count (0.36 a cell) and no more than three times its road count (0.78); King of the
                         # Murkmire's 9.1 is a hand-dressed town's, a swarm across a province
ROAD_CELL_M = 8.0        # a cell with a road this near a sample is a road cell (country.ROAD_M)
WALKED_KM = 2.0          # the country round a built place a player walks (calm animals at Skyrim's walked density)
MARSH_SHORE = 0.3        # a cell over this share marsh ground is classed shore
ROCK = ("rocky_outcrop", "cliff_face", "upland_scrub")
SHORE = ("beach_shore", "mangrove_fringe")
OPEN = ("coastal_grassland", "upland_scrub", "dry_hammock", "beach_shore")
BUSHY = ("understorey", "fern", "reed")
TREES = ("canopy_tree", "palm")
TOLERANCE = (0.5, 1.6)   # actors placed / Skyrim's measure for the same cells (band density applied)
CRITTER_CAP = 8          # critter spawners in one cell
PREY_NEAR_SHARE = 0.087  # Skyrim.esm: 123 of its 1418 benign creatures on navmeshed Tamriel stand within 30 m of a hostile one
PREY_GAP_M = 30.0        # a hostile kind is placed no nearer than this to the cell's benign animals, so prey is alive when met
CLEAR_M = 20.0           # benign wildlife and critters in a built place's held ground keep this far from what it built
PLACE_BENIGN_SD = 3.0     # a built place's country holds at least Skyrim's benign count for it less this many Poisson deviations
CLEAR_SLACK_M = 3.0      # a spot lies anywhere in its 1.8 m sample, so the check allows this much under CLEAR_M
SHARDS = REPO / "out/places/shards"
# a window run (ecology/patch.py, one place's change): the cells the patch ops may act in, and the places whose ways in
# and legs they may lay round; None: the province
ONLY: set | None = None
ONLY_PLACES: set | None = None
CRITTER_MIN_EXPECT = 3.0  # a region expected to hold at least this many critters holds one
# Torchbugs at night where Skyrim puts them (docs/design/ecology.md, Torchbugs): over and beside inland still water and
# round every Hist, SPOT spawners a spot. Skyrim.esm holds 436 torchbug spawners per km2 of its inland still water (marsh, pools, hot springs)
# within 60 m of it, most within 20 m, a median 1 m from a tree and 115 m from a door; none at sea.
TORCHBUG = "Skyrim.esm:critterSpawnInsects_ManyNocturnalOnly"   # torchbugs and luna moths, 20 to 23 h, three at most
TORCHBUG_BASES = frozenset({"critterSpawnInsects_ManyNocturnalOnly", "critterSpawnInsects_SingleNocturnalOnly",
                            "critterSpawnFirefly24x7", "critterSpawnDragonfliesFireflies24x7", "critterSpawnInsects_Many",
                            "critterSpawnInsects_Single", "critterSpawnInsects_Few"})   # Skyrim's spawners that start torchbugs
STILL = ("pond", "lake", "green-marsh", "blackwater-swamp")   # inland still water; rivers, streams and the sea take none
STILL_PER_KM2 = 500.0    # torchbug spawners per km2 of inland still water: Skyrim's 436, a little above
SKYRIM_STILL_PER_KM2 = 436.0   # Skyrim.esm's measured torchbug spawners per km2 of inland still water: the check's measure
STILL_BAND_M = 20.0      # a spawner stands over the still water or on dry ground this near it
TREE_M = 6.0             # a spot this near a tree is four times as likely (Skyrim's stand by a tree)
HIST_RING_M = (4.0, 12.0)  # each Hist has a spot this far from its trunk
SPOT = 2                 # spawners at one spot, within SPOT_M: Skyrim's spot is one spawner of three bugs (472 of its 486
SPOT_M = 3.0             # torchbug spots); ours doubles it so every spot shows a group of up to six, never a lone bug
HIST_ONE_M = 15.0        # pieces of a Hist this near each other are one tree
TORCHBUG_CAP = 12        # torchbug spawners of spots in one cell (three swarms of four)
SWARM, HIST_SWARM = 4, 5  # a spot's spawners in all, a wild Hist's: 12 and 15 bugs, Skyrim's largest spots (swarm.py)
SWARM_RING = (3.0, 14.0)  # a swarm's added spawners stand this far from the spot's first, within the night spawner's leash


@functools.lru_cache(maxsize=1)
def hostile_spells() -> dict:
    """Each hostile people group's spells (magic.json `hostile_spells`, "<region>|<group>" -> plugin:editor id)."""
    return json.loads(MAGIC.read_text()).get("hostile_spells", {}) if MAGIC.exists() else {}


def cast_tag(key: str, cast: dict) -> str:
    """The suffix a group's actors carry when the group casts: one actor record per group and spell set, so two groups
    drawing the same face never share spells (`+` and the group's slug)."""
    return "+" + re.sub(r"[^a-z0-9]+", "-", key.lower()).strip("-") if cast.get(key) else ""


def edid_suffix(name: str, band: str) -> str:
    """What follows "ANW_Eco_<source's editor id>_" in an actor's record (the world writer, NewWorld.cs): its band, its
    kit (`~tier`), the group it casts for when it has no kit (`+group`, cast_tag) and its second size (`/size`), so no
    two actors share one editor id."""
    head = name.split("/", 1)[0].rsplit("@", 1)[0]
    kit = "_" + head.split("~", 1)[1] if "~" in head else ("+" + head.split("+", 1)[1] if "+" in head else "")
    sized = "_" + name.split("/", 1)[1] if "/" in name else ""
    return f"{band}{kit}{sized}"


def same_record(actors) -> list[str]:
    """Two actors the world writer would name alike (one source, one editor id suffix): the read-back finds a record
    by its editor id, so the second would stand on the first's level and spells."""
    by = defaultdict(list)
    for a in actors:
        by[(a["src"], a.get("edid_suffix") or edid_suffix(a["name"], a["band"]))].append(a["name"])
    return [f"actors {', '.join(v)} would share one editor id" for v in by.values() if len(v) > 1]


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def load_sources() -> tuple[dict, dict, dict, dict]:
    """(region -> rows bound to records, bindings, measures, npc encounters)."""
    bind = json.loads((SRC / "bindings.json").read_text())
    rows = {}
    for f in sorted((SRC / "regions").glob("*.json")):
        d = json.loads(f.read_text())
        rows[d["region"]] = [dict(r) for r in d["creatures"] if bind["kinds"].get(r["kind"], {}).get("records")]
    return rows, bind, json.loads((SRC / "skyrim_measures.json").read_text()), json.loads((SRC / "npc_encounters.json").read_text())


def critter_rows(bind: dict) -> dict:
    """region -> its lore rows whose kind binds to a critter spawner or swarm (bindings.json `critter`), and the
    province's marsh critters (marsh_critters.json) of kinds the region has no row of."""
    res = {}
    for f in sorted((SRC / "regions").glob("*.json")):
        d = json.loads(f.read_text())
        res[d["region"]] = [dict(r) for r in d["creatures"] if bind["critter_kinds"].get(r["kind"], {}).get("critter")]
    for reg, rows in res.items():
        have = {r["kind"] for r in rows}
        rows += [dict(r) for r in json.loads((SRC / "marsh_critters.json").read_text())["rows"] if r["kind"] not in have]
    return res


def critter_rates(bind: dict, meas: dict) -> dict:
    """function -> class -> critter spawners per cell: Skyrim's refs per 100 cells of the function's bases, summed, times
    CRITTER_FACTOR (Black Marsh's swarming small life, held between Skyrim's country floor and three times its count)."""
    bases, factor = meas["critters"]["bases"], CRITTER_FACTOR
    res: dict = {}
    for fn, names in bind["critter_functions"].items():
        rate: Counter = Counter()
        for n in names:
            for cl, v in bases.get(n, {}).get("refs_per_100_cells_by_class", {}).items():
                rate[cl] += v / 100 * factor
        res[fn] = dict(rate)
    return res


def jsonl(name: str) -> list[dict]:
    return [json.loads(l) for l in (DB / f"{name}.jsonl").read_text().splitlines() if l.strip()]


def landings(out: Path) -> dict:
    """Travel-menu spot name -> (x, y) of its landing (map/teleports.json); the creature spots (teleports.py
    CREATURES) are taken among the creatures already placed, so they keep nothing clear."""
    tp = out / "map/teleports.json"
    if not tp.exists():
        return {}
    return {t["coc"]: (t["x"], t["y"]) for t in json.loads(tp.read_text()).get("teleports", [])
            if t["kind"] != "creature"}


def promises() -> tuple[float, dict]:
    """(walking distance in units, spot -> promised kinds) from walk_spots.json."""
    f = SRC / "walk_spots.json"
    if not f.exists():
        return 0.0, {}
    d = json.loads(f.read_text())
    return d["within_m"] * 70.0, d["spots"]


def country_target(owed: Counter, given: Counter, place: str, rate: float) -> int:
    """The benign creatures one held cell of `place` takes: the place's country owed so far (its cells' Skyrim rates
    summed, this cell's added), rounded, less what its earlier cells were given; a cell that could place none hands
    its share on."""
    owed[place] += rate
    return max(0, math.floor(owed[place] + 0.5) - given[place])


def walked_cells(by_place: dict) -> set:
    """The country a player walks round a built place: every cell within WALKED_KM of its held ground's middle."""
    r = WALKED_KM * 1000 * 70.0 / 4096
    out = set()
    for name, cs in by_place.items():
        if not cs or not (SHARDS / name / "plan.json").exists():
            continue
        mx, my = sum(c[0] for c in cs) / len(cs), sum(c[1] for c in cs) / len(cs)
        out |= {(x, y) for x in range(int(mx - r) - 1, int(mx + r) + 2) for y in range(int(my - r) - 1, int(my + r) + 2)
                if math.hypot(x - mx, y - my) <= r}
    return out


@functools.cache
def road_critter_factor() -> float:
    """How much sparser Skyrim places critter spawners in the cells its roads cross than in its country, measured
    (skyrim_country.json): a road cell's critter rates are taken down by it."""
    c = json.loads((SRC / "skyrim_country.json").read_text())["critters"]
    return c["road"]["mean"] / c["country"]["mean"]


@functools.cache
def walked_factor() -> float:
    """How much denser Skyrim places its calm animals where the player walks (cells a road crosses) than in its open
    country, measured (skyrim_country.json): the walked country round a built place takes its class's rate times this."""
    b = json.loads((SRC / "skyrim_country.json").read_text())["benign"]
    return b["road"]["mean"] / b["country"]["mean"]


def laid_places() -> set:
    """The places the world's creatures were laid round: `country_laid` of terrain_held.json. The creatures are a fixed
    base, so a place held since holds its ground alone: it opens no walked country and takes no cell out of a sharing
    row (2026-12-23: the rows of Gideon and Castle Giovesse did, and moved animals 30 cells off). What stands on its
    ground goes by remove rows. Written anew only when the owner has the creatures laid again."""
    doc = json.loads(HELD.read_text())
    return set(doc.get("country_laid", doc["places"]))


MOVED_U = 15.0           # units a place may move the ground under a wild plant before it floats or sinks (21 cm)


def ground_moved(places: Path | None = None):
    """(x, y) -> units by which a place held since the creatures were laid moves the ground there (its land.jsonl; 0
    where no such place's land reaches)."""
    laid, moved = laid_places(), {}
    for name in json.loads(HELD.read_text())["places"]:
        f = Path(places or REPO / "newworld/places") / name / "land.jsonl"
        if name in laid or not f.exists():
            continue
        for ln in f.read_text().splitlines():
            if ln.strip():
                r = json.loads(ln)
                own = tuple(r["cell"])
                for row, col, dz in r["verts"]:      # south to north, then west to east; one cell's rows add up
                    at_ = moved.setdefault((own[0] * 32 + col, own[1] * 32 + row), defaultdict(float))
                    at_[(name, own)] += dz
    by = {k: max(v.values(), key=abs) for k, v in moved.items()}     # an edge written by two cells holds one value

    def at(x: float, y: float) -> float:
        i, j = math.floor(x / 128), math.floor(y / 128)
        u, v = x / 128 - i, y / 128 - j
        a, b, c, d = (by.get(k, 0.0) for k in ((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)))
        return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
    return at


def held_cells(out: Path, laid: bool = False) -> set:
    """The held cells and the landings'; `laid`: of the places the creatures were laid round alone."""
    only = laid_places() if laid else None
    held = {tuple(c) for n, p in json.loads(HELD.read_text())["places"].items() if only is None or n in only for c in p["cells"]}
    tp = out / "map/teleports.json"
    if tp.exists():
        doc = json.loads(tp.read_text())
        mine = {t["coc"] for t in doc.get("teleports", []) if t["kind"] == "creature"}
        held |= {tuple(c["cell"]) for c in doc.get("cells", []) if c["coc"] not in mine}
    return held


def place_clear(out: Path, laid: bool = False) -> tuple[dict, set, dict]:
    """What wildlife keeps clear of in held and landing cells, as Skyrim keeps its animals out of its towns but not
    off the country round them. -> ((cx, cy) -> [(x, y)] of every built exterior thing, person and marker of a
    place and every landing, bucketed into each cell within CLEAR_M; the cells whose ground a place carries itself
    (its land layer, whose heights the world's heightmap does not hold), which take nothing; place -> its held cells).
    `laid`: of the places the creatures were laid round alone (laid_places), as the patch's sharing rows read it."""
    pts: dict = defaultdict(list)
    r = CLEAR_M * 70.0

    def add(x: float, y: float) -> None:
        for cx in {math.floor((x - r) / 4096), math.floor((x + r) / 4096)}:
            for cy in {math.floor((y - r) / 4096), math.floor((y + r) / 4096)}:
                pts[(cx, cy)].append((x, y))
    land, by_place = set(), {}
    only = laid_places() if laid else None
    for name, row in json.loads(HELD.read_text())["places"].items():
        if only is not None and name not in only:
            continue
        by_place[name] = {tuple(c) for c in row["cells"]}
        plan = SHARDS / name / "plan.json"
        if not plan.exists():   # a held place with no built plan: its whole held ground stays clear
            land |= by_place[name]
            continue
        p = json.loads(plan.read_text())
        land |= {(c["x"], c["y"]) for c in p.get("land", [])}
        ppl = p.get("people") or {}
        for o in [*p.get("refs", []), *ppl.get("actors", []), *ppl.get("markers", [])]:
            if isinstance(o, dict) and o.get("pos") and (o.get("space") or "exterior") == "exterior":
                add(o["pos"][0], o["pos"][1])
    for x, y in landings(out).values():
        add(x, y)
    return pts, land, by_place


def flora_near(out: Path) -> dict:
    """(cx, cy) -> {"bush": [(x, y)], "tree": [(x, y)], "hist": [(x, y)]} from the placed flora (a living Hist's piece
    is a tree and a Hist)."""
    res: dict = defaultdict(lambda: {"bush": [], "tree": [], "hist": []})
    for f in sorted((out / "refs/flora").glob("cy*.jsonl"), key=_frame.source_path_key):
        for line in f.read_text().splitlines():
            if not line:
                continue
            o = json.loads(line)
            k = "bush" if o.get("cls") in BUSHY else "tree" if o.get("cls") in TREES else None
            if k:
                res[(math.floor(o["x"] / 4096), math.floor(o["y"] / 4096))][k].append((o["x"], o["y"]))
            if k == "tree" and living_hist(str(o.get("base", "")).split(":")[-1]):
                res[(math.floor(o["x"] / 4096), math.floor(o["y"] / 4096))]["hist"].append((o["x"], o["y"]))
    return res


HIST = re.compile(r"^(Hist(Tree|Trunk|Gland)|ArgoniaTreeHist)\d+[A-Za-z]*$")   # tools/places/draft/sap.py LIVING


def living_hist(edid: str) -> bool:
    return bool(HIST.match(edid)) and "dead" not in edid.lower() and "roots" not in edid.lower()


def hist_trees(pts: list) -> list:
    """One trunk per Hist: pieces within HIST_ONE_M of a kept one are that tree."""
    out: list = []
    for x, y in pts:
        if all(math.hypot(x - a, y - b) > HIST_ONE_M * 70 for a, b in out):
            out.append((x, y))
    return out


def grow(m: np.ndarray, n: int) -> np.ndarray:
    """m dilated by n samples (four-neighbour steps)."""
    m = m.copy()
    for _ in range(n):
        g = m.copy()
        g[1:] |= m[:-1]
        g[:-1] |= m[1:]
        g[:, 1:] |= m[:, :-1]
        g[:, :-1] |= m[:, 1:]
        m = g
    return m


def torchbugs(cv, have: list, rng, tally: Counter | None = None) -> list[dict]:
    """Night torchbug spawners the cell adds to its critters: over and beside its inland still water to STILL_PER_KM2
    of it (less the torchbug spawners the cell's draw already holds), near a tree where one stands; and a spot round each Hist without one within the
    ring; every spot SPOT spawners together, and never past the cell's CRITTER_CAP with what it holds; the cell's
    km2 of still water is added to tally["still_km2"]. Never over the sea, a river or a stream, and in a held cell clear of
    what the place built (the cell's masks)."""
    out: list[dict] = []
    still = cv.water[:32, :32] & np.isin(cv.kind[:32, :32], STILL)
    fresh = cv.surface["water-fresh"][:32, :32] & still
    dry = cv.masks["any"][:32, :32]

    def add(ry: float, rx: float, why: str, spot_why: str | None = None) -> None:
        x, y = cv.world(ry, rx)
        wet = bool(fresh[int(ry), int(rx)])
        row = {"habitat": "water-fresh" if wet else "marsh", "size_class": "insect"}
        out.append({"base": TORCHBUG, "kind": "torchbug", "fn": "insects", "time": "night", "row_time": "night",
                    "hab": "water-fresh" if wet else "marsh", "why": why, **({"spot_why": spot_why} if spot_why else {}),
                    "x": round(x, 1), "y": round(y, 1),
                    "z": round(z_for(cv, row, ry, rx), 1), "rz": round(float(rng.uniform(0, 2 * math.pi)), 3)})

    def spot_at(ry: float, rx: float, why: str, allow: np.ndarray) -> None:
        """A group: SPOT spawners within SPOT_M of (ry, rx), each kept in the cell and on a sample `allow` holds
        (the first spot's own sample where no other within SPOT_M is)."""
        for n in range(SPOT):
            py, px = ry, rx
            for _ in range(8 if n else 0):
                a, r = rng.uniform(0, 2 * math.pi), SPOT_M * 70 / SAMPLE
                qy, qx = min(31.95, max(0.05, ry + r * math.sin(a))), min(31.95, max(0.05, rx + r * math.cos(a)))
                if allow[int(qy), int(qx)]:
                    py, px = qy, qx
                    break
            add(py, px, why)
        # the swarm: more spawners round the first, within the leash, never bunched (swarm.py, the patch row `swarm`)
        for _ in range((HIST_SWARM if why == "hist" else SWARM) - SPOT):
            for _ in range(8):
                a, r = rng.uniform(0, 2 * math.pi), rng.uniform(*SWARM_RING) * 70 / SAMPLE
                qy, qx = ry + r * math.sin(a), rx + r * math.cos(a)
                if 0.05 <= qy <= 31.95 and 0.05 <= qx <= 31.95 and allow[int(qy), int(qx)]:
                    add(qy, qx, "swarm", why)
                    break

    km2 = float(still.sum()) * (SAMPLE / 70.0) ** 2 / 1e6
    if tally is not None:
        tally["still_km2"] += km2
    room = TORCHBUG_CAP - sum(1 for p in have if p.get("why") == "still" or p.get("spot_why") == "still")
    owed = km2 * STILL_PER_KM2 - sum(1 for p in have if p["base"].split(":")[-1] in TORCHBUG_BASES)
    if owed > 0:
        cand = fresh | (dry & grow(still, int(STILL_BAND_M * 70 / SAMPLE)))
        ys, xs = np.nonzero(cand)
        if len(ys):
            w = np.where(cv._near(cv.flora["tree"], TREE_M)[:32, :32][ys, xs], 4.0, 1.0)
            for _ in range(min(int(rng.poisson(owed / SPOT)), max(0, room) // SWARM)):
                k = int(rng.choice(len(ys), p=w / w.sum()))
                spot_at(ys[k] + 0.05 + 0.9 * rng.random(), xs[k] + 0.05 + 0.9 * rng.random(), "still", cand)
    ok = dry | (cv.surface["water-fresh"][:32, :32])
    for hx, hy in hist_trees(cv.flora["hist"]):
        if any(math.hypot(p["x"] - hx, p["y"] - hy) <= HIST_RING_M[1] * 70 for p in [*have, *out]
               if p["base"].split(":")[-1] in TORCHBUG_BASES):
            continue
        for _ in range(16):
            r, a = rng.uniform(*HIST_RING_M) * 70, rng.uniform(0, 2 * math.pi)
            x, y = hx + r * math.cos(a), hy + r * math.sin(a)
            rx, ry = (x - cv.ox) / SAMPLE - cv.i * 32, (cv.oy - y) / SAMPLE - cv.north
            if 0 <= rx < 32 and 0 <= ry < 32 and ok[int(ry), int(rx)]:
                spot_at(ry, rx, "hist", ok)
                break
    return out


def band_level(band: str, size: str, foe: dict) -> int:
    return max(1, int(round(foe[band] * SIZE_LEVEL[size])))


def pick_record(recs: list, band: str, rng) -> str:
    """Weakest records in low bands, strongest in high: a window round the band's share of the list."""
    n = len(recs)
    c = BANDS.index(band) / 5 * (n - 1)
    i = int(np.clip(round(c + rng.uniform(-1, 1)), 0, n - 1))
    return recs[i]


def fitting(recs: list, band: str) -> list:
    """The records whose body the band may meet as a foe (bodies.py): Skyrim's own foes of such ground are the measure."""
    return [r for r in recs if bodies.fits(r, band)]


def fid_of(identity: str, given: set) -> int:
    span = ECO_LAST - ECO_FIRST + 1
    i = int.from_bytes(hashlib.sha256(identity.encode()).digest()[:8], "big") % span
    while ECO_FIRST + i in given:
        i = (i + 1) % span
    given.add(ECO_FIRST + i)
    return ECO_FIRST + i


class Cellview:
    """One cell's samples (33 x 33, north row first) and its masks by row habitat."""

    def __init__(self, sl: dict, i: int, legend: dict, flora: dict, origin: tuple, north: int):
        sc = slice(i * 32, i * 32 + 33)
        self.h = sl["hm"][:, sc]
        self.water = (sl["flags"][:, sc] & 1) == 1
        self.flags = sl["flags"][:, sc]
        habs, kinds = legend["habitats"], legend["kinds"]
        self.hab = np.array(habs, dtype=object)[sl["hab"][:, sc]]
        self.kind = np.array(kinds + [""] * (256 - len(kinds)), dtype=object)[sl["kind"][:, sc]]
        self.canopy = sl["canopy"][:, sc]
        self.slope = sl["slope"][:, sc]
        self.shore = sl["shore"][:, sc].astype(np.float32) / 10
        self.road = sl["road"][:, sc].astype(np.float32) / 10
        self.depth = np.where(self.water, -self.h / 70.0, 0.0)
        self.ox, self.oy, self.i, self.north = origin[0], origin[1], i, north
        self.flora = flora
        dry = ~self.water & ((self.flags & (2 | 8)) == 0) & (self.slope < MAX_SLOPE)
        self.dry = dry
        self.masks = {
            "any": dry,
            "marsh": dry & np.isin(self.hab, MARSH) | (self.water & (self.depth < 0.6) & np.isin(self.kind, FRESH)),
            "rock": dry & np.isin(self.hab, ROCK),
            "shore": dry & (np.isin(self.hab, SHORE) | (self.shore < SHORE_M)),
            "open": dry & (np.isin(self.hab, OPEN) | (self.canopy < 40)),
            "canopy": dry & (self.canopy >= 120),
            "bush": dry & self._near(flora["bush"], BUSH_M),
            "water-fresh": self.water & np.isin(self.kind, FRESH) & (self.depth >= SWIM_DEPTH),
            "water-salt": self.water & np.isin(self.kind, SALT) & (self.depth >= SWIM_DEPTH),
            "water-brackish": self.water & np.isin(self.kind, BRACKISH) & (self.depth >= SWIM_DEPTH),
        }
        self.surface = {k: self.water & np.isin(self.kind, v) for k, v in
                        (("water-fresh", FRESH), ("water-salt", SALT), ("water-brackish", BRACKISH))}

    def keep_clear(self, pts: list, metres: float) -> None:
        """Take every sample within metres of any of pts out of every habitat mask."""
        if not pts:
            return
        jj, ii = np.mgrid[0:33, 0:33]
        wx, wy = self.world(jj, ii)
        near = np.zeros(self.h.shape, bool)
        for x, y in pts:
            near |= np.hypot(wx - x, wy - y) <= metres * 70.0
        self.masks = {k: m & ~near for k, m in self.masks.items()}
        self.surface = {k: m & ~near for k, m in self.surface.items()}

    def _near(self, pts: list, metres: float) -> np.ndarray:
        m = np.zeros(self.h.shape, bool)
        r = metres * 70 / SAMPLE
        for x, y in pts:
            sx = (x - self.ox) / SAMPLE - self.i * 32
            sy = (self.oy - y) / SAMPLE - self.north
            j0, j1 = max(0, int(sy - r)), min(32, int(sy + r) + 1)
            i0, i1 = max(0, int(sx - r)), min(32, int(sx + r) + 1)
            m[j0:j1 + 1, i0:i1 + 1] = True
        return m

    def within(self, x: float, y: float, reach: float) -> np.ndarray:
        """The cell's samples (32 x 32) within reach of (x, y)."""
        jj, ii = np.mgrid[0:32, 0:32]
        wx, wy = self.world(jj + 0.5, ii + 0.5)
        return np.hypot(wx - x, wy - y) <= reach

    def cls(self) -> str:
        """The cell's class as Skyrim's measure classed its cells: one with water in it is shore, and so is one mostly of
        marsh ground (waterlogged land, which Skyrim's own marsh cells hold as standing water)."""
        w = self.water.mean()
        if w > 0.5:
            return "water"
        if w > 0 or np.isin(self.hab, MARSH).mean() > MARSH_SHORE:
            return "shore"
        if np.isin(self.hab, ROCK).mean() > 0.5:
            return "mountain"
        if (self.canopy >= 120).mean() > 0.3:
            return "forest"
        return "open"

    def mask(self, row: dict) -> np.ndarray:
        m = self.masks.get(row["habitat"], self.masks["any"])
        if row["size_class"] == "insect" and row["habitat"].startswith("water"):
            m = self.surface[row["habitat"]]
        return m[:32, :32]

    def world(self, ry: float, rx: float) -> tuple[float, float]:
        return self.ox + (self.i * 32 + rx) * SAMPLE, self.oy - (self.north + ry) * SAMPLE

    def ground(self, ry: float, rx: float) -> float:
        h = self.h
        j, i = min(int(ry), h.shape[0] - 2), min(int(rx), h.shape[1] - 2)
        ay, ax = ry - j, rx - i
        return float((h[j, i] * (1 - ax) + h[j, i + 1] * ax) * (1 - ay) + (h[j + 1, i] * (1 - ax) + h[j + 1, i + 1] * ax) * ay)


def z_for(cv: Cellview, row: dict, ry: float, rx: float) -> float:
    g = cv.ground(ry, rx)
    if row["habitat"].startswith("water"):
        return 60.0 if row["size_class"] == "insect" else round(g / 2, 1)   # over the surface, or mid-depth
    return round(max(g, 0.0) + 16, 1)


def build(out: Path) -> dict:
    man = json.loads((out / "land/manifest.json").read_text())
    legend = json.loads((LC / "legend.json").read_text())
    if legend["build_id"] != man["build_id"]:
        raise RuntimeError("landcover is another terrain build: rerun landcover")
    g = man["grid"]
    rows, bind, meas, enc = load_sources()
    wild = meas["wild"]
    benign100, hostile100 = wild["benign_per_100_cells_by_class"], wild["hostile_per_100_cells_by_class"]
    foe = {r["id"]: r["foe_level"] for r in jsonl("danger_band")}
    tough = toughness.load()
    cells = {(c["x"], c["y"]): c for c in jsonl("cell")}
    held = held_cells(out)
    clear_pts, carried, by_place = place_clear(out)
    benign_expect = Counter()   # held cell -> Skyrim's benign creatures for its class
    # a built place's country is filled to Skyrim's count for it, not a fresh Poisson draw a cell: what the place's
    # held cells are owed is summed as the walk goes, and a cell takes what is owed so far less what the place holds,
    # so a cell with no ground for any benign kind (open water, all of it cleared) hands its share to the next
    place_of = {c: name for name, cs in by_place.items() for c in cs}
    walked, walk_k = walked_cells(by_place), walked_factor()
    owed, handed = Counter(), Counter()
    flora = flora_near(out)
    crow, crate = critter_rows(bind), critter_rates(bind, meas)
    cdir = out / "ecology" / "critters"
    cdir.mkdir(parents=True, exist_ok=True)
    for old in cdir.glob("cy*.jsonl"):
        old.unlink()
    ctally, cexpect, ckind_expect = Counter(), Counter(), Counter()
    tb_still = Counter()   # km2 of inland still water the torchbugs were owed over
    groups = {}
    for reg, e in enc["regions"].items():
        groups[reg] = [dict(b, key=f"{reg}|{gr['group']}") for gr in e.get("groups", []) if gr.get("support") != "none"
                       for b in [bind.get("npc_groups", {}).get(f"{reg}|{gr['group']}")] if b and b.get("records")]
    arr = {k: np.load(RR.lc(LC, k), mmap_mode="r") for k in ("habitat", "kind", "flags", "canopy", "slope", "shore", "road")}
    hm = np.load(RR.heightmap_of(man), mmap_mode="r")
    origin = tuple(legend["origin_world"])
    d = out / "ecology"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("cy*.jsonl"):
        old.unlink()
    given: set = set()
    actors: dict = {}
    laid: dict = {}        # cell -> its placed animals, for the prey gap across a cell's edge
    cast = hostile_spells()
    by_tag = {cast_tag(k, cast): v for k, v in cast.items() if v}
    tally = Counter()
    expect = Counter()
    def row_slice(cy: int) -> tuple[dict, int]:
        north = (g["cy_top"] - cy) * 32
        rs = slice(north, north + 33)
        return ({"hm": np.asarray(hm[rs]), "flags": np.asarray(arr["flags"][rs]), "hab": np.asarray(arr["habitat"][rs]),
                 "kind": np.asarray(arr["kind"][rs]), "canopy": np.asarray(arr["canopy"][rs]), "slope": np.asarray(arr["slope"][rs]),
                 "shore": np.asarray(arr["shore"][rs]), "road": np.asarray(arr["road"][rs])}, north)

    def actor_line(p: dict, band: str, reg: str, cl: str, cx: int, cy: int, ident: str) -> str:
        name = f"{p.pop('rec')}@{band}"
        src = name.rsplit("@", 1)[0].split("~")[0].split("+")[0]
        tag = "+" + name.rsplit("@", 1)[0].split("+", 1)[1] if "+" in name.rsplit("@", 1)[0] else ""
        lvl = band_level(band, p["size"], foe)
        if name in actors and actors[name]["level"] != lvl:   # one record serving kinds of two sizes: an actor a size
            name += f"/{p['size']}"
        if name in actors and actors[name]["hostile"] != p["hostile"]:   # one record serving a calm and a hostile kind
            name += ("-" if "/" in name else "/") + ("hostile" if p["hostile"] else "calm")
        gear = p.pop("gear", None)
        actors[name] = {"name": name, "src": src, "band": band, "level": lvl, "edid_suffix": edid_suffix(name, band),
                        "health_mult": BAND_HEALTH[band], "kind": p["kind"], "size": p["size"], "hostile": p["hostile"],
                        "damage_bonus": 0 if p["people"] else toughness.bonus(src, p["size"], band, tough)}
        if gear:
            actors[name]["gear"] = gear
        if shown := (bind["kinds"].get(p["kind"]) or {}).get("shown_name"):
            actors[name]["shown"] = shown      # the name the crosshair shows, ours where the author's does not fit
        if by_tag.get(tag):
            actors[name]["spells"] = by_tag[tag]
        p.update(actor=name, region=reg, band=band, cell=[cx, cy], cls=cl, id=ident, fid=f"{fid_of(ident, given):06X}")
        tally[(reg, band, p["kind"], p["hostile"], cl)] += 1
        return json.dumps(p, sort_keys=True)

    out_lines: dict = defaultdict(list)
    out_clines: dict = defaultdict(list)
    per_cell: Counter = Counter()
    for cy in range(g["cy_top"], g["cy_bottom"] - 1, -1):
        sl, north = row_slice(cy)
        lines, clines = out_lines[cy], out_clines[cy]
        for i in range(g["cells_x"]):
            cx = g["cx0"] + i
            c = cells.get((cx // 2, cy // 2))   # the database cell is a map (Morrowind) cell, two Skyrim cells a side
            if not c or c.get("margin") or not c.get("danger_band_id") or (cx, cy) in carried \
                    or (ONLY is not None and (cx, cy) not in ONLY):     # a window run (ecology/patch.py): its cells
                continue
            # a held or landing cell (a built place's country, a travel landing) takes benign wildlife and critters
            # clear of what is built there, never a hostile one
            inheld = (cx, cy) in held
            band, reg = c["danger_band_id"], c["region_id"]
            rng = np.random.default_rng((0xEC0, *_frame.seed_cell(cx, cy)))
            cv = Cellview(sl, i, legend, flora[(cx, cy)], origin, north)
            cl = cv.cls()
            if inheld:
                cv.keep_clear(clear_pts.get((cx, cy), []), CLEAR_M)
            placed = []
            kept = (dict(cv.masks), dict(cv.surface))    # the prey gap clears the hostile pass's ground only
            for hostile, rate in ((False, benign100[cl] / 100), (True, hostile100[cl] / 100 * HOSTILE_DENSITY[band])):
                if hostile and inheld:
                    continue
                near = [q for dx in (-1, 0, 1) for dy in (-1, 0, 1) for q in laid.get((cx + dx, cy + dy), [])]
                cv.keep_clear([(q["x"], q["y"]) for q in placed + near if q["hostile"] != hostile], PREY_GAP_M)
                if not hostile and not inheld and (cx, cy) in walked:
                    rate *= walk_k
                expect[(reg, band, cl)] += rate
                if inheld and not hostile:
                    benign_expect[(cx, cy)] += rate
                target = int(rng.poisson(rate))   # Skyrim's creatures of the temper for the class; groups until it is met
                home = place_of.get((cx, cy)) if inheld and not hostile else None
                if home:
                    target = country_target(owed, handed, home, rate)
                drawn = 0
                for _ in range(4 * target):
                    if drawn >= target:
                        break
                    cand, wts = [], []
                    for r in rows.get(reg, []):
                        if (r["hostility"] == "hostile") != hostile:
                            continue
                        w = SIZE_WEIGHT[band][r["size_class"]] * (2 if r.get("signature") else 1)
                        if hostile and not fitting(bind["kinds"].get(r["kind"], {}).get("records", []), band):
                            continue
                        if w > 0 and cv.mask(r).any():
                            cand.append(r)
                            wts.append(w)
                    if not cand:
                        break
                    r = cand[int(rng.choice(len(cand), p=np.array(wts) / sum(wts)))]
                    lo, hi = r["group"]
                    n = min(int(lo + round((hi - lo) * rng.beta(1 + BANDS.index(band) / 2, 2))), target - drawn)
                    recs = bind["kinds"][r["kind"]]["records"]
                    got = spot(cv, r, n, band, hostile, rng, cx, cy, kind=r["kind"], size=r["size_class"],
                               rec=pick_record(fitting(recs, band) if hostile else recs, band, rng))
                    placed += got
                    drawn += max(1, len(got))
                if home:
                    handed[home] += sum(1 for q in placed if not q["hostile"])
            if not inheld and groups.get(reg) and band in NPC_SIZE and rng.random() < NPC_CHANCE[band]:
                gb = groups[reg][int(rng.integers(len(groups[reg])))]
                lo, hi = NPC_SIZE[band]
                row = {"habitat": "open", "size_class": "npc"}
                kind = "npc:" + re.sub(r"[^a-z]+", "-", gb.get("race", "people").lower()).strip("-")
                looks = gb.get("looks") or gb["records"]
                tier = (gb.get("gear") or {}).get(GEAR_TIER[band]) or []
                for _ in range(int(rng.integers(lo, hi + 1))):
                    look = looks[int(rng.integers(len(looks)))]          # a flat draw: any face of the people
                    gi = int(rng.integers(len(tier))) if tier else -1      # a flat draw from the band's gear tier
                    placed += spot(cv, row, 1, band, True, rng, cx, cy, kind=kind, size="npc",
                                   rec=look + (f"~{GEAR_TIER[band]}{gi}" if gi >= 0 else "") + cast_tag(gb["key"], hostile_spells()), people=True,
                                   gear=tier[gi] if gi >= 0 else None)
            cv.masks, cv.surface = kept
            laid[(cx, cy)] = [{"x": q["x"], "y": q["y"], "hostile": q["hostile"]} for q in placed[:CAP[band]]]
            got = critters(cv, cl, crow.get(reg, []), crate, bind, np.random.default_rng((0xEC1, *_frame.seed_cell(cx, cy))),
                           g["water"], cexpect, ckind_expect, reg)
            got += torchbugs(cv, got, np.random.default_rng((0xEC3, *_frame.seed_cell(cx, cy))), tb_still)
            for p in got:
                p.update(region=reg, cell=[cx, cy], cls=cl, id=f"{_frame.source_key(cx, cy)}/critter/{p['kind']}/{len(clines)}")
                clines.append(json.dumps(p, sort_keys=True))
                ctally[(reg, p["kind"], cl)] += 1
            ordinal = Counter()
            for p in placed[:CAP[band]]:
                ident = f"{_frame.source_key(cx, cy)}/{p['kind']}/{ordinal[p['kind']]}"
                ordinal[p["kind"]] += 1
                lines.append(actor_line(p, band, reg, cl, cx, cy, ident))
                per_cell[(cx, cy)] += 1
    # the walk's promises: a kind the owner is told to find at a spot, short within its distance, is placed there
    reach, spots = promises()
    land = landings(out)
    have = [(json.loads(x)["kind"], json.loads(x)["x"], json.loads(x)["y"]) for v in (*out_lines.values(), *out_clines.values()) for x in v]
    for name, kinds in sorted(spots.items()):
        if name not in land:
            continue
        sx, sy = land[name]
        for kind in kinds:
            if any(k == kind and math.hypot(x - sx, y - sy) <= reach for k, x, y in have):
                continue
            for p, line, crit in promise_kind(kind, sx, sy, reach, g, cells, held, rows, crow, groups, bind, row_slice,
                                              legend, flora, origin, per_cell, cexpect, ckind_expect):
                cx, cy = p["cell"]
                if crit:
                    out_clines[cy].append(line)
                    ctally[(p["region"], p["kind"], p["cls"])] += 1
                else:
                    c = cells[(cx // 2, cy // 2)]
                    ident = f"{_frame.source_key(cx, cy)}/spot/{p['kind']}/{per_cell[(cx, cy)]}"
                    out_lines[cy].append(actor_line(p, c["danger_band_id"], c["region_id"], p.pop("cls"), cx, cy, ident))
                    per_cell[(cx, cy)] += 1
                have.append((kind, p["x"], p["y"]))
    for cy in range(g["cy_top"], g["cy_bottom"] - 1, -1):
        for folder, src in ((d, out_lines), (cdir, out_clines)):
            ls = src.get(cy, [])
            if folder is cdir:   # a critter's id is given here, in file order, so a promise's spawner takes the next one
                ls = [critter_id(x, given) for x in ls]
            (folder / f"cy{cy:+04d}.jsonl").write_text("\n".join(ls) + ("\n" if ls else ""))
    (d / "actors.json").write_text(json.dumps({"build_id": man["build_id"], "actors": sorted(actors.values(), key=lambda a: a["name"])}, indent=1))
    res = summary(tally, expect, man["build_id"])
    res["critters"] = critter_summary(ctally, cexpect, ckind_expect)
    res["critters"]["still_km2"] = round(tb_still["still_km2"], 4)
    res["place_benign_expected"] = {n: round(sum(benign_expect[c] for c in cs), 1) for n, cs in sorted(by_place.items())}
    h = hashlib.sha256()
    for f in sorted([*d.glob("cy*.jsonl"), *cdir.glob("cy*.jsonl")], key=_frame.source_path_key):
        h.update(f.name.encode() + f.read_bytes())
    res["shard_sha256"] = h.hexdigest()
    (d / "manifest.json").write_text(json.dumps(res, indent=1, sort_keys=True))
    log(f"ecology: {res['refs']} actors, {len(actors)} band actors; by band {res['by_band']}; "
        f"{res['critters']['refs']} critter spawners, by region {res['critters']['by_region']}")
    return res


def critters(cv: Cellview, cl: str, rows: list, rates: dict, bind: dict, rng, water: float, expect: Counter,
             kind_expect: Counter, reg: str) -> list[dict]:
    """The cell's critter spawners (insects, fish, swarms), as Skyrim places its own: per function (insects,
    dragonflies, pond fish) a Poisson draw at Skyrim's spawners per cell of the class; each is of one of the region's
    lore kinds of that function whose ground the cell holds (signature rows twice as likely), on that ground. The
    base carries its hours (a night kind binds a night-only spawner); a swarm has none. No band thins them."""
    out: list[dict] = []
    road_k = road_critter_factor() if float(cv.road.min()) < ROAD_CELL_M else 1.0
    for fn, by_cls in rates.items():
        rate = by_cls.get(cl, 0.0) * road_k
        cand = [r for r in rows if bind["critter_kinds"][r["kind"]]["function"] == fn and cv.mask(r).any()]
        if not rate or not cand:
            continue
        w = np.array([2.0 if r.get("signature") else 1.0 for r in cand])
        w /= w.sum()
        expect[(reg, cl)] += rate
        for r, p in zip(cand, w):
            kind_expect[(reg, r["kind"])] += rate * p
        for _ in range(int(rng.poisson(rate))):
            if len(out) >= CRITTER_CAP:
                break
            r = cand[int(rng.choice(len(cand), p=w))]
            b = bind["critter_kinds"][r["kind"]]
            m = cv.mask(r)
            ys, xs = np.nonzero(m)
            k = int(rng.integers(len(ys)))
            ry, rx = float(ys[k] + 0.05 + 0.9 * rng.random()), float(xs[k] + 0.05 + 0.9 * rng.random())   # off a sample's edge, which rounding may cross
            x, y = cv.world(ry, rx)
            z = water if r["habitat"].startswith("water") and r["size_class"] != "insect" else z_for(cv, r, ry, rx)
            out.append({"base": b["critter"], "kind": r["kind"], "fn": fn, "time": b["time"], "row_time": r["time"],
                        "hab": r["habitat"], "x": round(x, 1), "y": round(y, 1), "z": round(z, 1),
                        "rz": round(float(rng.uniform(0, 2 * math.pi)), 3)})
    return out


def critter_id(line: str, given: set) -> str:
    p = json.loads(line)
    p["fid"] = f"{fid_of(p['id'], given):06X}"
    return json.dumps(p, sort_keys=True)


def promise_kind(kind: str, sx: float, sy: float, reach: float, g: dict, cells: dict, held: set, rows: dict, crow: dict,
                 groups: dict, bind: dict, row_slice, legend: dict, flora: dict, origin: tuple, per_cell: Counter,
                 cexpect: Counter, ckind_expect: Counter) -> list:
    """A promised kind short at a spot: PROMISE_GROUPS groups (or spawners) in the nearest cells within reach that hold
    its ground, by the cell's own region rows and band rules. -> [(ref, line or None, is critter)]."""
    res: list = []
    r_cells = int(reach // 4096) + 1
    c0x, c0y = math.floor(sx / 4096), math.floor(sy / 4096)
    order = sorted(((math.hypot((c0x + dx + 0.5) * 4096 - sx, (c0y + dy + 0.5) * 4096 - sy), c0x + dx, c0y + dy)
                    for dx in range(-r_cells, r_cells + 1) for dy in range(-r_cells, r_cells + 1)))
    for _, cx, cy in order:
        if len(res) >= PROMISE_GROUPS:
            break
        c = cells.get((cx // 2, cy // 2))
        if not c or c.get("margin") or not c.get("danger_band_id") or (cx, cy) in held or not g["cx0"] <= cx < g["cx0"] + g["cells_x"]:
            continue
        band, reg = c["danger_band_id"], c["region_id"]
        crit_row = next((r for r in crow.get(reg, []) if r["kind"] == kind), None)
        row = next((r for r in rows.get(reg, []) if r["kind"] == kind), None)
        sl, north = row_slice(cy)
        cv = Cellview(sl, cx - g["cx0"], legend, flora[(cx, cy)], origin, north)
        near = cv.within(sx, sy, reach)
        rng = np.random.default_rng((0xEC2, *_frame.seed_cell(cx, cy), int(hashlib.sha256(kind.encode()).hexdigest()[:6], 16)))
        cl = cv.cls()
        if kind == "people":
            if not groups.get(reg) or band not in NPC_SIZE or per_cell[(cx, cy)] >= CAP[band]:
                continue
            gb = groups[reg][int(rng.integers(len(groups[reg])))]
            row = {"habitat": "open", "size_class": "npc"}
            pk = "npc:" + re.sub(r"[^a-z]+", "-", gb.get("race", "people").lower()).strip("-")
            looks = gb.get("looks") or gb["records"]
            tier = (gb.get("gear") or {}).get(GEAR_TIER[band]) or []
            got = []
            for _ in range(NPC_SIZE[band][0]):
                look = looks[int(rng.integers(len(looks)))]
                gi = int(rng.integers(len(tier))) if tier else -1
                got += spot(cv, row, 1, band, True, rng, cx, cy, kind=pk, size="npc", allow=near,
                            rec=look + (f"~{GEAR_TIER[band]}{gi}" if gi >= 0 else "") + cast_tag(gb["key"], hostile_spells()), people=True, gear=tier[gi] if gi >= 0 else None)
            if got:
                res += [(dict(p, cell=[cx, cy], cls=cl), None, False) for p in got]
                break
            continue
        if crit_row:
            b = bind["critter_kinds"][kind]
            m = cv.mask(crit_row) & near
            ys, xs = np.nonzero(m)
            for _ in range(min(PROMISE_GROUPS, len(ys))):
                k = int(rng.integers(len(ys)))
                ry, rx = float(ys[k] + rng.random()), float(xs[k] + rng.random())
                x, y = cv.world(ry, rx)
                z = g["water"] if crit_row["habitat"].startswith("water") and crit_row["size_class"] != "insect" else z_for(cv, crit_row, ry, rx)
                p = {"base": b["critter"], "kind": kind, "fn": b["function"], "time": b["time"], "row_time": crit_row["time"],
                     "hab": crit_row["habitat"], "x": round(x, 1), "y": round(y, 1), "z": round(z, 1),
                     "rz": round(float(rng.uniform(0, 2 * math.pi)), 3), "region": reg, "cell": [cx, cy], "cls": cl,
                     "id": f"{_frame.source_key(cx, cy)}/spot-critter/{kind}/{len(res)}"}
                res.append((p, json.dumps(p, sort_keys=True), True))
            continue
        if not row or per_cell[(cx, cy)] >= CAP[band] or not SIZE_WEIGHT[band][row["size_class"]]:
            continue   # a promise never puts a size class where its band holds none (no giant below D3)
        hostile = row["hostility"] == "hostile"
        recs = bind["kinds"][kind]["records"]
        recs = fitting(recs, band) if hostile else recs
        if hostile and band == "D0" or not recs:
            continue
        n = row["group"][0]
        got = spot(cv, row, n, band, hostile, rng, cx, cy, kind=kind, size=row["size_class"], allow=near,
                   rec=pick_record(recs, band, rng))
        res += [(dict(p, cell=[cx, cy], cls=cl), None, False) for p in got[:CAP[band] - per_cell[(cx, cy)]]]
    return res


def critter_summary(tally: Counter, expect: Counter, kind_expect: Counter) -> dict:
    by_region, by_kind, by_cls, kinds = Counter(), Counter(), Counter(), defaultdict(Counter)
    for (reg, kind, cl), n in tally.items():
        by_region[reg] += n
        by_kind[kind] += n
        by_cls[cl] += n
        kinds[reg][kind] += n
    exp_cls, exp_reg = Counter(), Counter()
    for (reg, cl), e in expect.items():
        exp_cls[cl] += e
        exp_reg[reg] += e
    return {"refs": int(sum(tally.values())), "by_region": dict(sorted(by_region.items())), "by_kind": dict(sorted(by_kind.items())),
            "by_class": dict(sorted(by_cls.items())), "kinds_by_region": {r: dict(sorted(v.items())) for r, v in sorted(kinds.items())},
            "expected_by_class": {k: round(v, 1) for k, v in sorted(exp_cls.items())},
            "expected_by_region": {k: round(v, 1) for k, v in sorted(exp_reg.items())},
            "expected_by_kind": {f"{r}|{k}": round(v, 1) for (r, k), v in sorted(kind_expect.items())}}


def spot(cv: Cellview, row: dict, n: int, band: str, hostile: bool, rng, cx: int, cy: int, *, kind: str, size: str,
         rec: str, people: bool = False, gear: dict | None = None, allow: np.ndarray | None = None) -> list[dict]:
    """n members of one group on the row's ground in the cell (and in `allow`), the first at a random sample of it."""
    m = cv.mask(row).copy()
    if allow is not None:
        m &= allow
    if hostile:
        m &= cv.road[:32, :32] >= HOSTILE_ROAD_M
    ys, xs = np.nonzero(m)
    if not len(ys):
        return []
    k = int(rng.integers(len(ys)))
    y0, x0 = ys[k] + rng.random(), xs[k] + rng.random()
    out = []
    for j in range(max(1, n)):
        for _ in range(6):
            ry = float(np.clip(y0 + (rng.uniform(-1, 1) * SCATTER / SAMPLE if j else 0), 0, 31.99))
            rx = float(np.clip(x0 + (rng.uniform(-1, 1) * SCATTER / SAMPLE if j else 0), 0, 31.99))
            if m[int(ry), int(rx)]:
                x, y = cv.world(ry, rx)
                out.append({"rec": rec, "gear": gear, "kind": kind, "size": size, "hostile": hostile, "people": people,
                            "hab": row["habitat"], "x": round(x, 1), "y": round(y, 1), "z": z_for(cv, row, ry, rx),
                            "rz": round(float(rng.uniform(0, 2 * math.pi)), 3)})
                break
    return out


def summary(tally: Counter, expect: Counter, build_id: str) -> dict:
    by_band, by_region, by_kind, by_cls, hostile = Counter(), Counter(), Counter(), Counter(), Counter()
    kinds = defaultdict(set)
    for (reg, band, kind, h, cl), n in tally.items():
        by_band[band] += n
        by_region[reg] += n
        by_kind[kind] += n
        by_cls[cl] += 0 if kind.startswith("npc:") else n
        hostile[band] += n if h else 0
        kinds[reg].add(kind)
    exp_cls = Counter()
    for (reg, band, cl), e in expect.items():
        exp_cls[cl] += e
    return {"build_id": build_id, "refs": int(sum(tally.values())), "by_band": dict(sorted(by_band.items())),
            "hostile_by_band": dict(sorted(hostile.items())), "by_region": dict(sorted(by_region.items())),
            "by_kind": dict(sorted(by_kind.items())), "by_class": dict(sorted(by_cls.items())),
            "expected_by_class": {k: round(v, 1) for k, v in sorted(exp_cls.items())},
            "kinds_by_region": {k: sorted(v) for k, v in sorted(kinds.items())}}


def row_faults(o: dict, cells: dict, acts: dict, foe: dict, g: dict, arr: dict, kinds: list) -> list[str]:
    """One placed creature's own faults: its band its cell's, its actor's level its band's, a swimmer in its water
    and a walker off water, roads, place pads and slopes. The check's test, and the one a patch op tries a spot by."""
    out = []
    cx, cy = o["cell"]
    c = cells.get((cx // 2, cy // 2), {})
    if c.get("danger_band_id") != o["band"] and not (str(o["id"]).startswith("foes/") and o["band"] == "D1"
                                                      and c.get("danger_band_id") in ("D1", "D2")):
        # a way's encounter in D1 and D2 takes D1's strength, as a band is lower along the roads (foes.py)
        out.append(f"{o['id']}: band {o['band']} is not its cell's {c.get('danger_band_id')}")
    if o["hostile"] and o["band"] == "D0":
        out.append(f"{o['id']}: hostile in D0")
    if o["hostile"] and not o.get("people") and not bodies.fits(o["actor"], o["band"]):
        out.append(f"{o['id']}: a foe {bodies.metres(o['actor']):g} m long in {o['band']}, where none is over {bodies.LONGEST[o['band']]:g} m")
    a = acts.get(o["actor"])
    if not a or a["level"] != band_level(o["band"], o["size"], foe):
        out.append(f"{o['id']}: its actor's level is not its band's")
    sy, sx = int((g["origin_y"] - o["y"]) / SAMPLE), int((o["x"] - g["origin_x"]) / SAMPLE)
    wet = bool(arr["flags"][sy, sx] & 1)
    fl = int(arr["flags"][sy, sx])
    if o["hab"].startswith("water"):
        k = kinds[arr["kind"][sy, sx]] if arr["kind"][sy, sx] < len(kinds) else ""
        ok = {"water-fresh": FRESH, "water-salt": SALT, "water-brackish": BRACKISH}[o["hab"]]
        if not wet or k not in ok:
            out.append(f"{o['id']}: a swimmer of {o['hab']} on {'land' if not wet else k}")
    elif o["hab"] != "marsh" and (wet or fl & pad_flags(o) or arr["slope"][sy, sx] >= MAX_SLOPE):
        out.append(f"{o['id']}: a walker on water, a road, a place pad or a slope")
    return out


class RowJudge:
    """row_faults with its world read once, for a patch op trying spots (thicken, unhide)."""

    def __init__(self, out: Path):
        self.g = json.loads((out / "land/manifest.json").read_text())["grid"]
        self.kinds = json.loads((LC / "legend.json").read_text())["kinds"]
        self.arr = {k: np.load(RR.lc(LC, k), mmap_mode="r") for k in ("flags", "kind", "slope")}
        self.cells = {(c["x"], c["y"]): c for c in jsonl("cell")}
        self.foe = {r["id"]: r["foe_level"] for r in jsonl("danger_band")}

    def band(self, c: tuple):
        return self.cells.get((c[0] // 2, c[1] // 2), {}).get("danger_band_id")

    def __call__(self, o: dict, acts: dict) -> list[str]:
        return row_faults(o, self.cells, acts, self.foe, self.g, self.arr, self.kinds)


def check(out: Path) -> int:
    """Every actor on valid ground or water for its kind, in its cell's band caps, outside held cells, its id in the
    ecology range and given once; the band actors' levels as their band's; regions told apart; density against
    Skyrim's measure. Writes check.json; exit 1 on a fault."""
    d = out / "ecology"
    man = json.loads((out / "land/manifest.json").read_text())
    res = json.loads((d / "manifest.json").read_text())
    legend = json.loads((LC / "legend.json").read_text())
    g = man["grid"]
    foe = {r["id"]: r["foe_level"] for r in jsonl("danger_band")}
    cells = {(c["x"], c["y"]): c for c in jsonl("cell")}
    held = held_cells(out)
    clear_pts, carried, by_place = place_clear(out)
    benign_at, benign_region = Counter(), Counter()
    prey, foes = [], []
    acts = {a["name"]: a for a in json.loads((d / "actors.json").read_text())["actors"]}
    arr = {k: np.load(RR.lc(LC, k), mmap_mode="r") for k in ("flags", "kind", "slope")}
    kinds = legend["kinds"]
    faults, seen, per_cell = [], set(), Counter()
    faults += same_record(acts.values())
    found: list = []
    n = 0
    for f in sorted(d.glob("cy*.jsonl"), key=_frame.source_path_key):
        for line in f.read_text().splitlines():
            if not line:
                continue
            o = json.loads(line)
            n += 1
            found.append(("people" if o["people"] else o["kind"], o["x"], o["y"]))
            cx, cy = o["cell"]
            per_cell[(cx, cy)] += 1
            fid = int(o["fid"], 16)
            if not ECO_FIRST <= fid <= ECO_LAST or fid in seen:
                faults.append(f"{o['id']}: id {o['fid']} outside the ecology range or given twice")
            seen.add(fid)
            faults += clear_faults(o, held, carried, clear_pts)
            if not o["hostile"] and not o["people"]:
                benign_region[o["region"]] += 1
                benign_at[(cx, cy)] += 1
            (foes if o["hostile"] else prey).append((cx, cy, o["x"], o["y"]))
            faults += row_faults(o, cells, acts, foe, g, arr, kinds)
    for (cx, cy), k in per_cell.items():
        b = cells.get((cx // 2, cy // 2), {}).get("danger_band_id")
        if b and k > CAP[b]:
            faults.append(f"cell {cx},{cy}: {k} actors over the cap {CAP[b]} of {b}")
    kr = {r: set(k for k in v if not k.startswith("npc:")) for r, v in res["kinds_by_region"].items()}
    # neighbours only, as the roster check and the identity sheets judge them: walking from one region into the next
    # must change what lives there; two seas on opposite coasts may share the open sea's few kinds
    from tools.newworld.ecology import roster_check
    nbr = roster_check.neighbours(json.loads(roster_check.CELL_REGION.read_text())) if roster_check.CELL_REGION.exists() else {}
    jac = {f"{a}~{b}": round(len(kr[a] & kr[b]) / len(kr[a] | kr[b]), 2) for a in kr for b in kr
           if a < b and kr[a] | kr[b] and (not nbr or b in nbr.get(a, ()))}
    worst = max(jac.values(), default=0.0)
    if worst > 0.5:
        faults.append(f"regions too alike: {max(jac, key=jac.get)} share {worst} of their kinds")
    bind = json.loads((SRC / "bindings.json").read_text())
    variety = {}
    for gk, gb in bind.get("npc_groups", {}).items():
        if not gb.get("records"):
            continue
        looks = gb.get("looks") or gb["records"]
        tiers = gb.get("gear") or {}
        mean = {t: (sum(e["value"] for e in tiers[t]) / len(tiers[t]) if tiers.get(t) else None) for t in ("low", "mid", "high")}
        variety[gk] = {"looks": len(set(looks)), "gear": {t: len(tiers.get(t, [])) for t in ("low", "mid", "high")}, "mean_value": mean}
        if len(set(looks)) < MIN_LOOKS:
            faults.append(f"{gk}: {len(set(looks))} looks, fewer than {MIN_LOOKS}")
        for ref, v in (gb.get("look_voices") or {}).items():
            if toughness.NORD_VOICE.search(v):
                faults.append(f"{gk}: look {ref} speaks with a Nord voice {v}")
        for t, sets in tiers.items():
            for e in sets:
                bad = [i for i in e.get("items", []) + e.get("weapons", []) if toughness.NORDIC_GEAR.search(i.split(":")[1])]
                if bad or toughness.NORDIC_GEAR.search(e.get("outfit", "").split(":")[-1]):
                    faults.append(f"{gk}: {t} kit with Nordic gear {bad or e['outfit']}")
        if not gb.get("gear_note"):
            if any(len(tiers.get(t, [])) < MIN_GEAR for t in ("low", "mid", "high")):
                faults.append(f"{gk}: a gear tier with fewer than {MIN_GEAR} sets")
            elif not mean["low"] < mean["mid"] < mean["high"]:
                faults.append(f"{gk}: mean gear value does not rise with the band {mean}")
    worn = defaultdict(list)
    for a in acts.values():
        if a.get("gear"):
            worn[a["band"]].append(a["gear"]["value"])
    worn_mean = {b: round(sum(v) / len(v)) for b, v in sorted(worn.items())}
    wield = defaultdict(list)
    for a in acts.values():
        if (a.get("gear") or {}).get("weapon_value"):
            wield[a["band"]].append(a["gear"]["weapon_value"])
    tfaults, tough_doc = toughness.check(acts, bind, toughness.load(), wield)
    faults += tfaults
    density = {}
    for cl, e in res["expected_by_class"].items():
        got = res["by_class"].get(cl, 0)
        density[cl] = {"expected": e, "placed": got, "ratio": round(got / e, 2) if e else None}
        if e >= 20 and not TOLERANCE[0] <= got / e <= TOLERANCE[1]:
            faults.append(f"density of {cl}: {got} placed against {e} by Skyrim's measure, outside {TOLERANCE}")
    faults += prey_faults(prey, foes)
    from tools.newworld.ecology.country import country_faults
    faults += country_faults(out)
    wildlife = check_wildlife(res, in_grid(cells, g), by_place, carried, benign_at, benign_region, faults)
    cres = check_critters(d, res, bind, seen, held, cells, arr, kinds, g, faults, carried, clear_pts)
    # each critter base placed as Skyrim places its own, so it spawns (critter_audit.py)
    from tools.newworld.ecology import critter_audit
    audit_rows, audit_faults = critter_audit.run(d.parent)
    faults += audit_faults
    cres["audit"] = audit_rows
    for f in sorted((d / "critters").glob("cy*.jsonl"), key=_frame.source_path_key):
        found += [(o["kind"], o["x"], o["y"]) for o in map(json.loads, filter(None, f.read_text().splitlines()))]
    walk = check_promises(out, cells, found, faults)
    out_doc = {"build_id": res["build_id"], "refs": n, "critters": cres, "faults": faults[:3000], "fault_count": len(faults),
               "max_region_overlap": worst, "density": density, "people_variety": variety, "gear_value_by_band": worn_mean, "toughness": tough_doc, "by_band": res["by_band"], "walk_spots": walk, "wildlife": wildlife}
    (d / "check.json").write_text(json.dumps(out_doc, indent=1, sort_keys=True))
    print(f"ecology check: {n} actors, {len(faults)} faults; worst region overlap {worst}; density {density}")
    print(f"  critters: {cres['refs']} spawners; by region {cres['by_region']}; by class {cres['by_class']} against {cres['expected_by_class']}")
    for x in faults[:300]:      # each on a line of its own, so an edit is told the faults that stood before it (edit.py, stood)
        print("  FAIL " + x)
    return 1 if faults else 0


def pad_flags(o: dict) -> int:
    """The landcover flags a walker may not stand on: a road surface (8) and a place pad (2); the approach rule's calm
    life round a built place (ids `approach/...`) and the ways' encounters (ids `foes/...`, 69 m off) are held off what
    the place built instead of the pad guessed for it."""
    return 8 if str(o["id"]).startswith(("approach/", "foes/")) else 10


# what of the wild may stand inside a place, on its own carried ground: its insects and birds (owner, 2026-12-10: "there
# aren't supposed to be wild animals inside towns and cities"; "Insects and birds yes fine")
TOWN_BIRDS = frozenset({"marsh-bird", "hummingbird"})


def town_kind(kind: str, size: str) -> bool:
    """A wild kind that may live inside a place: an insect or a bird."""
    return size == "insect" or kind in TOWN_BIRDS


def clear_faults(o: dict, held: set, carried: set, clear_pts: dict) -> list:
    """A ref in a held or landing cell must be benign, off a place's carried ground and CLEAR_M from what is built. The
    approach rule's calm life (tools/newworld/ecology/approach.py, ids `approach/...`) may stand on a place's carried
    ground at the place's own heights only when it is an insect or a bird (town_kind), held to the same clearance."""
    cell = tuple(o["cell"])
    if "actor" in o and str(o["id"]).startswith("approach/"):
        return [f"{o['id']}: a place's approach lays critter spawners only (insects and birds no person fights), "
                f"not a {o.get('kind')} actor"]
    if str(o["id"]).startswith("foes/"):   # a way's encounter: foes.py holds it Skyrim's 69 m off all a place built
        return []
    if cell in carried and not str(o["id"]).startswith("approach/"):
        return [f"{o['id']}: a wild {o.get('kind')} inside a place, on its carried ground"]
    if cell not in held and cell not in carried:
        return []
    if o["hostile"]:
        return [f"{o['id']}: hostile in a held or landing cell"]
    near = min((math.hypot(o["x"] - x, o["y"] - y) for x, y in clear_pts.get(cell, [])), default=1e9)
    return [f"{o['id']}: {near / 70:.0f} m from a built thing or landing, under {CLEAR_M:.0f} m"] if near < (CLEAR_M - CLEAR_SLACK_M) * 70 else []


def in_grid(cells: dict, g: dict) -> dict:
    """The cells this build holds (its land manifest's grid: the whole province, or the small world's block)."""
    return {k: c for k, c in cells.items()
            if g["cx0"] <= k[0] < g["cx0"] + g["cells_x"] and g["cy_bottom"] <= k[1] <= g["cy_top"]}


def prey_faults(prey: list, foes: list) -> list[str]:
    """The share of benign animals within PREY_GAP_M of a hostile one, above Skyrim's PREY_NEAR_SHARE: prey placed
    beside a predator is dead before the player arrives (the stage keeps the gap within a cell)."""
    by_cell: dict = {}
    for cx, cy, x, y in foes:
        by_cell.setdefault((cx, cy), []).append((x, y))
    out, near = [], 0
    for cx, cy, x, y in prey:
        if any(math.dist((x, y), f) < PREY_GAP_M * 70.0 for dx in (-1, 0, 1) for dy in (-1, 0, 1)
               for f in by_cell.get((cx + dx, cy + dy), [])):
            near += 1
    if prey and near / len(prey) > PREY_NEAR_SHARE:
        out.append(f"{near / len(prey):.1%} of benign animals within {PREY_GAP_M:.0f} m of a hostile (Skyrim {PREY_NEAR_SHARE:.1%})")
    return out


def check_wildlife(res: dict, cells: dict, by_place: dict, carried: set, benign_at: Counter, benign_region: Counter,
                   faults: list) -> dict:
    """The benign wildlife a walker meets: every region holding banded land in this build's cells holds some, and the country of every
    built place (its held cells off its carried ground) at least Skyrim's benign creatures for
    as many cells of the same classes (the build's place_benign_expected). -> {"by_region": n, "by_place": {place: {cells, benign, expected}}}."""
    expected = res.get("place_benign_expected", {})
    regions = {c.get("region_id") for c in cells.values() if c.get("danger_band_id") and not c.get("margin")}
    for reg in sorted(r for r in regions if r):
        if not benign_region.get(reg):
            faults.append(f"{reg}: no benign wildlife placed")
    places = {}
    for name, held in sorted(by_place.items()):
        open_cells = [c for c in held if c not in carried]
        got = sum(benign_at[c] for c in open_cells)
        want = expected.get(name, 0.0)
        if name not in expected:
            faults.append(f"{name}: the build gave no expectation for its country (an older ecology build: rerun it)")
        places[name] = {"cells": len(open_cells), "benign": got, "expected": want}
        floor = max(1.0, want - PLACE_BENIGN_SD * math.sqrt(want))
        if want >= 4 and got < floor:
            faults.append(f"{name}: {got} benign creatures in its country of {len(open_cells)} cells, "
                          f"under {floor:.0f} (Skyrim's {want} less {PLACE_BENIGN_SD:.0f} deviations)")
    return {"by_region": dict(sorted(benign_region.items())), "by_place": places}


def check_promises(out: Path, cells: dict, found: list, faults: list) -> dict:
    """Every kind the walk promises at a spot stands within the promised distance of the spot's landing, and every
    spot lands in a cell the stage fills (banded, not the margin). -> spot -> kind -> metres to the nearest."""
    reach, spots = promises()
    land = landings(out)
    res: dict = {}
    for name, want in sorted(spots.items()):
        if name not in land:   # a spot outside this build (the small world); the teleports' own check holds the province
            continue
        sx, sy = land[name]
        c = cells.get((math.floor(sx / 4096) // 2, math.floor(sy / 4096) // 2), {})
        if c.get("margin") or not c.get("danger_band_id"):
            faults.append(f"walk spot {name}: lands in a cell with no band (margin or past the map), where nothing lives")
        res[name] = {}
        for kind in want:
            d = min((math.hypot(x - sx, y - sy) for k, x, y in found if k == kind), default=None)
            res[name][kind] = None if d is None else round(d / 70.0)
            if d is None or d > reach:
                faults.append(f"walk spot {name}: no {kind} within {reach / 70:.0f} m (nearest {res[name][kind]} m)")
    return res


def check_critters(d: Path, res: dict, bind: dict, seen: set, held: set, cells: dict, arr: dict, kinds: list, g: dict,
                   faults: list, carried: set = frozenset(), clear_pts: dict | None = None) -> dict:
    """Every critter spawner on the ground or water of its kind, outside held and landing cells, of the base its kind
    binds (a night kind on a night-only spawner), its id in the ecology range and given once, at most CRITTER_CAP a
    cell, no class over 1.6 times Skyrim's spawners per cell, and every region expected to hold critters holding some."""
    n, per_cell, per_kind, torch, spot_cell = 0, Counter(), Counter(), Counter(), Counter()
    by_region, by_class = Counter(), Counter()
    for f in sorted((d / "critters").glob("cy*.jsonl"), key=_frame.source_path_key):
        for line in f.read_text().splitlines():
            if not line:
                continue
            o = json.loads(line)
            n += 1
            cx, cy = o["cell"]
            by_region[o["region"]] += 1
            if o["kind"] == "torchbug" and o.get("why") in ("still", "hist", "swarm"):
                torch[o["why"]] += 1   # measured by still water's km2 and by Hist, not by the class's cells; a swarm's
                if o.get("why") == "still" or (o.get("why") == "swarm" and o.get("spot_why") != "hist"):
                    spot_cell[(cx, cy)] += 1   # added spawners by its spot (swarm.py), within TORCHBUG_CAP a cell
            else:
                per_cell[(cx, cy)] += 1
                by_class[o["cls"]] += 1
            per_kind[(o["region"], o["kind"])] += 1
            fid = int(o["fid"], 16)
            if not ECO_FIRST <= fid <= ECO_LAST or fid in seen:
                faults.append(f"{o['id']}: id {o['fid']} outside the ecology range or given twice")
            seen.add(fid)
            faults += clear_faults(dict(o, hostile=False), held, carried, clear_pts or {})
            b = bind["critter_kinds"].get(o["kind"], {})
            if o["base"] != b.get("critter"):
                faults.append(f"{o['id']}: base {o['base']} is not the one {o['kind']} binds")
            if o["row_time"] in ("day", "night") and b.get("time") not in (o["row_time"], "none"):
                faults.append(f"{o['id']}: a {o['row_time']} kind on a {b.get('time')} spawner")
            sy, sx = int((g["origin_y"] - o["y"]) / SAMPLE), int((o["x"] - g["origin_x"]) / SAMPLE)
            fl = int(arr["flags"][sy, sx])
            if o["hab"].startswith("water"):
                k = kinds[arr["kind"][sy, sx]] if arr["kind"][sy, sx] < len(kinds) else ""
                ok = {"water-fresh": FRESH, "water-salt": SALT, "water-brackish": BRACKISH}[o["hab"]]
                if not fl & 1 or k not in ok:
                    faults.append(f"{o['id']}: a water critter of {o['hab']} on {'land' if not fl & 1 else k}")
            elif o["hab"] != "marsh" and (fl & 1 or fl & pad_flags(o) or arr["slope"][sy, sx] >= MAX_SLOPE):
                faults.append(f"{o['id']}: a land critter on water, a road, a place pad or a slope")
    for (cx, cy), k in per_cell.items():
        if k > CRITTER_CAP:
            faults.append(f"cell {cx},{cy}: {k} critter spawners over the cap {CRITTER_CAP}")
    for (cx, cy), k in spot_cell.items():   # still-water spots and their swarms; a Hist's swarm is its own (swarm.py)
        if k > max(TORCHBUG_CAP, CRITTER_CAP):
            faults.append(f"cell {cx},{cy}: {k} torchbug spawners of spots over the cap {max(TORCHBUG_CAP, CRITTER_CAP)}")
    cr = res["critters"]
    for cl, e in cr["expected_by_class"].items():
        if e >= 20 and by_class.get(cl, 0) > TOLERANCE[1] * e:
            faults.append(f"critters of {cl}: {by_class.get(cl, 0)} placed against {e} by Skyrim's measure, over {TOLERANCE[1]} times")
    e = SKYRIM_STILL_PER_KM2 * cr.get("still_km2", 0.0)
    if e >= 20 and torch["still"] > TOLERANCE[1] * e:
        faults.append(f"torchbugs of still water: {torch['still']} placed against {e:.1f} by Skyrim's measure, over {TOLERANCE[1]} times")
    for reg, e in cr["expected_by_region"].items():
        if e >= CRITTER_MIN_EXPECT and not by_region.get(reg):
            faults.append(f"{reg}: expected {e} critters, none placed")
    for key, e in cr["expected_by_kind"].items():
        reg, kind = key.split("|")
        if e >= 4 * CRITTER_MIN_EXPECT and not per_kind.get((reg, kind)):
            faults.append(f"{reg}: expected {e} {kind} spawners, none placed")
    for kind, b in bind["critter_kinds"].items():
        if b.get("critter"):
            fn = bind["critter_functions"].get(b.get("function"))
            if not fn or b.get("time") not in ("day", "night", "any", "none"):
                faults.append(f"{kind}: a critter binding without a function or a time")
    return {"refs": n, "by_region": dict(sorted(by_region.items())), "by_class": dict(sorted(by_class.items())),
            "expected_by_class": cr["expected_by_class"], "by_kind": dict(sorted(Counter(k for (_, k) in per_kind.elements()).items()))}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools.newworld.ecology.place")
    ap.add_argument("cmd", choices=("run", "check"))
    ap.add_argument("--out", default=str(PLUGIN))
    a = ap.parse_args(argv)
    out = Path(a.out)
    if not out.is_absolute():
        out = REPO / out
    if a.cmd == "run":
        build(out)
        return 0
    return check(out)


if __name__ == "__main__":
    sys.exit(main())
