"""Hostile encounters along the main quest's ways through the low bands, as Skyrim sets them along its early roads.

The ecology patch row {"op": "foes"} (tools/newworld/ecology/patch.py) lays them over the creatures' fixed base. The
base gives the country round a built place (its held cells) calm life only, so a way between built places close
together runs its whole length with no hostile in reach (owner #128 item 32). Skyrim's numbers come from Skyrim.esm by
`python3 -m tools.newworld.ecology.foes measure` (newworld/sources/ecology/skyrim_roads.json, numbers only): the
placed hostile actors (guards, soldiers, corpses and tame beasts left out) within 100 m of the way between two of its
towns, 250 m clear of each town, over eleven roads; the median a km, and how far off the way its people and its
creatures stand.

Each way of the main quest's routes (tools.questform.routes: every walked leg of MN01 onwards, never a swim) whose
cells are mostly of band D1 or D2 is given encounters until it holds `want`: Skyrim's hostiles a km in groups of two,
at least two, no more than fit APART_M apart on the stretch beyond 69 m of the places (none where that stretch is
shorter). Every encounter is D1's (Skyrim's first animals' blow, level 1 people in the band's lowest kit), as the band
falls along the roads: low difficulty only (owner #128 item 32). Each is a group within its reach of the way:

- a ford: the region's hostile water kind (a leech, a slaughterfish) in water within its record's attack radius of the
  way;
- a nest: a group of the region's other hostile kinds whose record attacks on its own (aggression above
  Unaggressive), within its record's attack radius of the way;
- people or the dead (a pair crossing, one to three undead) only from a lore group whose encounter row names
  `on_ways` with its local reason (`way_groups`); every other group keeps to its own ground (owner #131).

A group's reach is its record's attack radius (AIDT, when its aggro radius behaviour is on), else Skyrim's people
distance off a road (reach x 0.8, at least WAY_OFF_M off the line). Kinds are drawn in that order, the least used on
the leg first, the encounters spread along it, APART_M from any other hostile. Every
member stands at least Skyrim's median nearest hostile to a village edge (skyrim_villages.json, 69 m) from every
exterior thing, person, marker and way in a built place made and from every landing (ruling
C-hostiles-not-in-friendly-places), PREY_GAP_M from calm animals, off road surfaces, within the cell's band cap.
Records and band actors are the ecology stage's: the band's fixed level and blow (toughness.py; decision 0035).

    python3 -m tools.newworld.ecology.foes measure   # Skyrim.esm -> skyrim_roads.json
    python3 -m tools.newworld.ecology.foes report    # each low-band way: km, encounters, heads in reach, nearest place
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import math
import re
import statistics
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from tools.newworld.ecology import place as P

REPO = Path(__file__).resolve().parents[3]
ROADS = REPO / "newworld/sources/ecology/skyrim_roads.json"
VILLAGES = REPO / "newworld/sources/ecology/skyrim_villages.json"
U = 70.0
CELL = 4096.0
LOW = ("D1", "D2")
WAY_BAND = "D1"          # every encounter is D1's: Skyrim's first animals' blow, level 1 people (just low difficulty)
WAY_OFF_M = 3.0           # a group stands at least this far off the way's line and off a road surface
SKY_ROADS = [("riverwood", "whiterun"), ("riverwood", "helgen"), ("riverwood", "falkreath"), ("falkreath", "helgen"),
             ("whiterun", "rorikstead"), ("whiterun", "windhelm"), ("windhelm", "kynesgrove"), ("ivarstead", "riften"),
             ("markarth", "karthwasten"), ("dragonbridge", "solitude"), ("morthal", "dragonbridge")]
NOT_FOE = re.compile(r"Guard|CW|Soldier|Tamed|Corpse|E3Demo|MQ|Hunter|Thalmor|Penitus|Alchemist", re.I)
PEOPLE = re.compile(r"Bandit|Forsworn|Warlock|Witch|Hagraven|Skeleton|Draugr|Necromancer", re.I)


# --- Skyrim's measure ---------------------------------------------------------------------------------------------

def measure(out: Path = ROADS) -> dict:
    from tools.newworld.ecology import measure as M
    o = M.scan(M.data_dir() / "Skyrim.esm")
    towns = {t: [] for t in {t for r in SKY_ROADS for t in r}}
    for xy, c in o["cells"].items():
        for t in towns:
            if c["edid"].lower().startswith(t):
                towns[t].append(xy)
    cen = {t: ((sum(a for a, _ in v) / len(v) + .5) * CELL, (sum(b for _, b in v) / len(v) + .5) * CELL)
           for t, v in towns.items() if v}

    def res(fid, seen=()):
        if fid in o["npc"]:
            n = o["npc"][fid]
            return (res(n["tplt"], seen) if n["tplt"] in o["lvln"] or n["tplt"] in o["npc"] else []) or [fid]
        if fid in o["lvln"] and fid not in seen:
            return [k for f in o["lvln"][fid][1] for k in res(f, seen + (fid,))]
        return []
    foes = []
    for fid, x, y, _, _ in o["achr"]:
        kids = [k for k in res(fid) if k in o["npc"]]
        name = o["lvln"][fid][0] if fid in o["lvln"] else o["npc"].get(fid, {}).get("edid", "")
        if kids and max(o["npc"][k]["aggr"] for k in kids) >= 1 and not NOT_FOE.search(name):
            foes.append((x, y, name))
    per_km, ppl, cre, rows = [], [], [], []
    for a, b in SKY_ROADS:
        A, B = cen[a], cen[b]
        km = math.hypot(B[0] - A[0], B[1] - A[1]) / U / 1000
        n = 0
        for x, y, name in foes:
            d = seg_dist(x, y, A, B) / U
            if d <= 100 and math.hypot(x - A[0], y - A[1]) / U > 250 and math.hypot(x - B[0], y - B[1]) / U > 250:
                n += 1
                (ppl if PEOPLE.search(name) else cre).append(d)
        per_km.append(n / km)
        rows.append({"road": f"{a}-{b}", "km": round(km, 2), "within_100m": n, "per_km": round(n / km, 1)})
    res_ = {"roads": rows, "per_km_100m": {"median": round(statistics.median(per_km), 1), "min": round(min(per_km), 1),
                                           "max": round(max(per_km), 1)},
            "people_off_road_m": {"median": round(statistics.median(ppl)), "q25": round(statistics.quantiles(ppl, n=4)[0])},
            "creatures_off_road_m": {"median": round(statistics.median(cre)), "q25": round(statistics.quantiles(cre, n=4)[0])},
            "how": "placed ACHR of an aggressive NPC_/LVLN (guards, soldiers, corpses, tame beasts left out) within 100 m "
                   "of the line between two towns' cell centroids, 250 m clear of each town"}
    out.write_text(json.dumps(res_, indent=1) + "\n")
    return res_


@functools.cache
def roads() -> dict:
    return json.loads(ROADS.read_text())


@functools.cache
def clear_m() -> float:
    return float(json.loads(VILLAGES.read_text())["nearest_hostile_m"]["median"])


def seg_dist(px: float, py: float, a, b) -> float:
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / L))
    return math.hypot(px - x0 - t * dx, py - y0 - t * dy)


def line_dist(wx: np.ndarray, wy: np.ndarray, pts: list) -> np.ndarray:
    """Units from each (wx, wy) to the polyline."""
    best = np.full(np.shape(wx), np.inf)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        L = dx * dx + dy * dy or 1.0
        t = np.clip(((wx - x0) * dx + (wy - y0) * dy) / L, 0, 1)
        best = np.minimum(best, np.hypot(wx - x0 - t * dx, wy - y0 - t * dy))
    return best


# --- the ways -----------------------------------------------------------------------------------------------------

def legs() -> list[dict]:
    """Every walked leg of the main quest's routes, MN01 on, each pair of places once: {a, b, way, pts, km, mn}."""
    import yaml
    from tools.questform import routes as R
    D, out, seen = R.D, [], set()
    places = D.world()[0]
    prev = None
    for f in sorted((D.VIEWS / "main").glob("mn*.yaml")):
        n = int(f.stem[2:])
        for s in yaml.safe_load(f.read_text(encoding="utf-8"))["stages"]:
            p = s.get("place")
            if not p or p not in places or p == prev:
                continue
            if prev is None:
                prev = p
                continue
            got = R.plan(prev, p)
            ls = [x for x in (got["ways"][0]["legs"] if got["ways"] else []) if x["by"] == "foot"]
            ls += [got["last"]] if got["last"] else []
            for leg in ls:
                key = frozenset((leg["from"], leg["to"]))
                if key in seen or len(key) < 2:
                    continue
                seen.add(key)
                pts = [tuple(map(float, q)) for q in R.polyline(leg["from"], leg["to"], leg["way"])]
                km = sum(math.hypot(x1 - x0, y1 - y0) for (x0, y0), (x1, y1) in zip(pts, pts[1:])) / U / 1000
                if km > 0:
                    out.append({"a": leg["from"], "b": leg["to"], "way": leg["way"], "pts": pts, "km": km, "mn": n})
            prev = p
    return out


def along(pts: list, step_u: float = 5 * U) -> list[tuple[float, float]]:
    res = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        k = max(1, int(math.hypot(x1 - x0, y1 - y0) / step_u))
        res += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k)]
    return res + [pts[-1]]


def leg_band(leg: dict, cells: dict) -> tuple[str | None, str | None]:
    """The band and region most of the leg runs through."""
    bands, regs = Counter(), Counter()
    for x, y in along(leg["pts"]):
        c = cells.get((math.floor(x / CELL) // 2, math.floor(y / CELL) // 2))
        if c and c.get("danger_band_id"):
            bands[c["danger_band_id"]] += 1
            regs[c["region_id"]] += 1
    return (bands.most_common(1)[0][0] if bands else None, regs.most_common(1)[0][0] if regs else None)


# --- records' reach -----------------------------------------------------------------------------------------------

# The load order's plugins that hold people and creatures, the winner of a record the last of them to override it
# (Update.esm overrides Skyrim.esm's records; never Skyrim.esm alone).
LOAD = ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm", "ccBGSSSE001-Fish.esm",
        "Black Marsh.esm", "Black Marsh North.esp", "Here There Be Monsters.esp",
        "Here There Be Monsters - Curse of Cipactli.esp", "King of the Murkmire.esp", "Tropical Skyrim.esp",
        "BirbWalker21_Leeches.esp", "LamiaEnemies.esp", "Medusas ENG.esp", "mihailnixcreatures.esp")


@functools.cache
def _recs(plugins: tuple) -> dict:
    from tools.newworld.ecology import toughness as T
    return T._plugins(list(plugins))


def ai_of(rec: str) -> tuple[int, float | None]:
    """(aggression, attack radius in metres or None when its aggro radius behaviour is off) of plugin:EditorID,
    following its template when it inherits AI data (ACBS template flag 0x8)."""
    edid = rec.split(":", 1)[1]
    recs, by = _recs(LOAD), _by_edid(LOAD)
    r = by.get(edid)
    for _ in range(8):
        if r is None:
            return 0, None
        acbs = r.sub("ACBS") or b"\0" * 24
        tf = struct.unpack_from("<H", acbs, 18)[0] if len(acbs) >= 20 else 0
        if tf & 0x8 and r.ref("TPLT") and recs.get(r.ref("TPLT")) is not None and recs[r.ref("TPLT")].sig == "NPC_":
            r = recs[r.ref("TPLT")]
            continue
        break
    if r is None or r.sig != "NPC_":
        return 2, None      # a levelled list's members: Skyrim's bandit lists, aggressive, no radius
    a = r.sub("AIDT") or b""
    if len(a) < 20:
        return 0, None
    return a[0], (struct.unpack_from("<I", a, 16)[0] / U if a[6] else None)


@functools.cache
def _by_edid(plugins: tuple) -> dict:
    by = {}
    for r in _recs(plugins).values():
        if r.sig == "NPC_":
            e = r.sub("EDID")
            by[e.rstrip(b"\0").decode("latin-1") if e else ""] = r
    return by


def reach_m(rec: str) -> float | None:
    """How far off the way a group of this record may stand and still be met: its attack radius whenever its aggro
    radius behaviour is on, whatever its aggression (Skyrim's EncWolf is aggression 0 with a 21.4 m attack radius,
    and attacks inside it); else, for a record that attacks on sight, Skyrim's people distance off a road (lower
    quartile); None for a record that never attacks on its own."""
    ag, rad = ai_of(rec)
    if rad is not None:
        return rad
    return None if ag < 1 else float(roads()["people_off_road_m"]["q25"])


# --- laying -------------------------------------------------------------------------------------------------------

def _foe_points(shards: dict, actors: dict) -> tuple[dict, dict, list]:
    every, calm, foes = Counter(), defaultdict(list), []
    for rel, lines in shards.items():
        if "/" in rel:
            continue
        for ln in lines:
            if ln:
                o = json.loads(ln)
                c = tuple(o["cell"])
                every[c] += 1
                if actors.get(o.get("actor"), {}).get("hostile", o.get("hostile")):
                    foes.append(o)
                elif not o.get("people"):
                    calm[c].append((o["x"], o["y"]))
    return every, calm, foes


WAY_SIZES = ("insect", "small", "game", "predator")   # an animal or a minor monster; a giant is never a way's
UNDEAD = re.compile(r"dead|undead|skeleton|draugr|ghost|wraith", re.I)


@functools.cache
def calmed() -> frozenset[str]:
    """Kinds a `relabel` row of the ecology patches makes calm: never a way's encounter, whatever their records' ring."""
    rows = [json.loads(x) for x in (P.SRC.parent / "ecology_patches.jsonl").read_text().splitlines() if x.strip()]
    return frozenset(r["kind"] for r in rows if r.get("op") == "relabel" and r.get("hostile") is False)


def way_kind(r: dict) -> bool:
    """A region's hostile kind a way's nest or ford may draw: an animal or a minor monster of the region's ecology,
    never a giant and never the dead (the dead meet a way only from a group with its local reason, `way_groups`).
    Its size class is the kind's; its blow is D1's band actor whatever that class, as Skyrim's first roads give wolves
    (owner #131: "I would expect these to all be animals and minor monsters")."""
    return r["size_class"] in WAY_SIZES and not UNDEAD.search(r["kind"]) and r["kind"] not in calmed()


def way_groups(enc: dict, bind: dict) -> dict[str, list[dict]]:
    """The people and undead groups a way may meet, by region: only a group whose encounter row gives `on_ways`, the
    local reason it is met on the open way (owner #131: "I would expect these to all be animals and minor monsters, not
    raiders and skeletons, unless there's a good local reason for them"). A group without it keeps to its own ground."""
    return {reg: [dict(b, key=f"{reg}|{gr['group']}") for gr in e.get("groups", [])
                  if gr.get("support") != "none" and (gr.get("on_ways") or {}).get("why")
                  for b in [bind.get("npc_groups", {}).get(f"{reg}|{gr['group']}")] if b and b.get("records")]
            for reg, e in enc["regions"].items()}


def friendly_points(out: Path) -> list[tuple[float, float]]:
    """Every exterior thing, person and marker a built place made, every way in and every landing."""
    from tools.newworld.ecology import approach as A
    clear, _, _ = P.place_clear(out)
    pts = {p for v in clear.values() for p in v}
    for name in A.built():
        pts |= {tuple(p) for p in A.ways(name)[0]}
    return list(pts)


class Near:
    """Nearest-point queries over many points, bucketed by cell."""

    def __init__(self, pts: list):
        self.b = defaultdict(list)
        for x, y in pts:
            self.b[(math.floor(x / CELL), math.floor(y / CELL))].append((x, y))

    def within(self, x: float, y: float, r_u: float) -> bool:
        cx, cy, k = math.floor(x / CELL), math.floor(y / CELL), int(r_u // CELL) + 1
        for dx in range(-k, k + 1):
            for dy in range(-k, k + 1):
                for px, py in self.b.get((cx + dx, cy + dy), ()):
                    if math.hypot(px - x, py - y) < r_u:
                        return True
        return False

    def nearest(self, x: float, y: float, r_u: float) -> float:
        cx, cy, k = math.floor(x / CELL), math.floor(y / CELL), int(r_u // CELL) + 1
        return min((math.hypot(px - x, py - y) for dx in range(-k, k + 1) for dy in range(-k, k + 1)
                    for px, py in self.b.get((cx + dx, cy + dy), ())), default=1e12)


def encounters_of(leg: dict, foes: list, actors: dict) -> list[list[dict]]:
    """The hostile groups met on a leg: hostiles whose reach covers the way, grouped by GROUP_M."""
    met = []
    for o in foes:
        a = actors.get(o.get("actor"), {})
        r = reach_m(a.get("src", o.get("actor", "").rsplit("@", 1)[0]).split("~")[0].split("+")[0])
        if r is None:
            continue
        d = min(seg_dist(o["x"], o["y"], p, q) for p, q in zip(leg["pts"], leg["pts"][1:])) / U
        if d <= r:
            met.append(o)
    groups: list[list[dict]] = []
    for o in met:
        for g in groups:
            if any(math.hypot(o["x"] - q["x"], o["y"] - q["y"]) < GROUP_M * U for q in g):
                g.append(o)
                break
        else:
            groups.append([o])
    return groups


GROUP_M = 30.0            # hostiles this near one another are one encounter (encounters_of)
BANDS = ("D1", "D2", "D3", "D4", "D5")   # the bands the spacing row reaches (D0 is inside a town: guards keep it)
BLOCK = 4                 # the open land is filled in squares of this many game cells a side
SPACING = P.SRC / "encounter_spacing.json"


@functools.cache
def spacing() -> dict:
    """The spacing row's numbers: on a way one encounter every lay_gap_m of wild way, by way and band; on open land
    open_groups_per_km2 hostile groups (owner #131 item 41; docs/design/ecology.md, Encounter spacing)."""
    return json.loads(SPACING.read_text())


def world_legs() -> list[dict]:
    """Every road of the world as a leg: {a: road:<id>, way: road|path (a major road is a road, a minor one a path), pts}."""
    from tools.questform import routes as R
    roads, poly = R.D.world()[6]
    out = []
    for rid, r in sorted(roads.items()):
        pts = [tuple(map(float, q)) for q in poly[rid]]
        if len(pts) > 1:
            out.append({"a": f"road:{rid}", "b": "", "way": "road" if r["road_class_id"] == "major" else "path",
                        "pts": pts, "km": r["length_m"] / 1000, "mn": None})
    return out


def free_m(leg: dict, friends: "Near", bands: tuple = LOW) -> float:
    """Metres of the leg in those bands beyond Skyrim's 69 m of anything a place built."""
    return 5.0 * sum(1 for x, y in along(leg["pts"]) if not friends.within(x, y, clear_m() * U)
                     and _cells().get((math.floor(x / CELL) // 2, math.floor(y / CELL) // 2), {}).get("danger_band_id") in bands)
APART_M = 60.0            # two encounters of a leg stand at least this far apart, so each is met on its own


@functools.cache
def _cells() -> dict:
    return {(c["x"], c["y"]): c for c in P.jsonl("cell")}


def want(leg: dict, friends: "Near") -> int:
    """Skyrim's hostiles a km within 100 m of its roads over the leg, in groups of two, at least two; never more than
    fit, APART_M apart, on the stretch of the way in D1 and D2 beyond Skyrim's 69 m of anything a place built; none on
    a swim."""
    free = free_m(leg, friends)
    if leg["way"] == "water" or free < APART_M:   # a swim (Skyrim's measure is of roads), or no room off the places
        return 0
    return max(1, min(max(2, round(roads()["per_km_100m"]["median"] * leg["km"] / 2)), int(free // APART_M) + 1))


def lay(shards: dict, actors: dict, taken: set, out: Path, log=print, mode: str = "main",
        sunk=None) -> dict:
    """Encounters on every low-band leg of the main quest short of its number (mode "main"), or, mode "spacing", on
    every road and path of the world and over its open land at the band's spacing (`spacing()`); `sunk(row)` refuses a spot more than a body under the world's ground (the
    patch check's rule). -> {leg: added heads}."""
    from tools.newworld import frame as _frame
    from tools.newworld.ecology import approach as A
    rows, bind, _, enc = P.load_sources()
    foe_lvl = {r["id"]: r["foe_level"] for r in P.jsonl("danger_band")}
    tough = P.toughness.load()
    cells = {(c["x"], c["y"]): c for c in P.jsonl("cell")}
    world = A.World(out)
    judge = P.RowJudge(out)
    given = {int(f, 16) for f in taken}
    every, calm, foes = _foe_points(shards, actors)
    friends = Near(friendly_points(out))
    keep_u = clear_m() * U
    cast = P.hostile_spells()
    by_tag = {P.cast_tag(k, cast): v for k, v in cast.items() if v}
    groups = way_groups(enc, bind)
    added: dict = {}
    jj, ii = np.mgrid[0:32, 0:32]
    bands_ok = LOW if mode == "main" else BANDS
    fb: dict = defaultdict(list)          # the hostiles by game cell, for the spacing checks

    def fb_add(o: dict) -> None:
        fb[(math.floor(o["x"] / CELL), math.floor(o["y"] / CELL))].append(o)
    for o in foes:
        fb_add(o)

    def actor_line(p: dict, band: str, reg: str, cl: str, c: tuple, ident: str) -> str:
        rec = p.pop("rec")
        name = f"{rec}@{band}"
        src = rec.split("~")[0].split("+")[0]
        tag = "+" + rec.split("+", 1)[1] if "+" in rec else ""
        lvl = P.band_level(band, p["size"], foe_lvl)
        if name in actors and actors[name]["level"] != lvl:
            name += f"/{p['size']}"
        if name in actors and actors[name]["hostile"] is not True:
            name += ("-" if "/" in name else "/") + "hostile"
        gear = p.pop("gear", None)
        if name not in actors:
            actors[name] = {"name": name, "src": src, "band": band, "level": lvl, "edid_suffix": P.edid_suffix(name, band),
                            "health_mult": P.BAND_HEALTH[band], "kind": p["kind"], "size": p["size"], "hostile": True,
                            "damage_bonus": 0 if p["people"] else P.toughness.bonus(src, p["size"], band, tough)}
            if gear:
                actors[name]["gear"] = gear
            if shown := (bind["kinds"].get(p["kind"]) or {}).get("shown_name"):
                actors[name]["shown"] = shown
            if by_tag.get(tag):
                actors[name]["spells"] = by_tag[tag]
        p.update(actor=name, region=reg, band=band, cell=list(c), cls=cl, id=ident,
                 fid=f"{P.fid_of(ident, given):06X}")
        return json.dumps(p, sort_keys=True)

    def kinds_for(reg: str, band: str) -> list[tuple[str, dict]]:
        """(what, row) in the order a leg takes them: fords, people, the dead, nests."""
        out_ = []
        hostile = [r for r in rows.get(reg, []) if r["hostility"] == "hostile" and r["kind"] in bind["kinds"]
                   and way_kind(r)]
        hostile = [r for r in hostile if any(reach_m(x) for x in bind["kinds"][r["kind"]]["records"])]
        out_ += [("ford", r) for r in hostile if r["habitat"].startswith("water")]
        out_ += [("nest", r) for r in hostile if not r["habitat"].startswith("water")]
        for g in groups.get(reg, []):
            undead = re.search(r"undead|skeleton|dead", (g.get("race", "") + g["key"]).lower()) is not None
            out_.append(("dead" if undead else "pair", {"npc": g, "habitat": "open", "size_class": "npc"}))
        return out_

    def try_lay(leg: dict, what: str, r: dict, at: tuple, band: str, reg: str, seed: int) -> int:
        rng = np.random.default_rng((0xF0E5, seed))
        people = "npc" in r
        if people:
            g = r["npc"]
            looks = [x for x in (g.get("looks") or g["records"]) if reach_m(x)]   # an Unaggressive look never attacks
            if not looks:
                return 0
            tier_key = P.GEAR_TIER.get(band, "low")
            tier = (g.get("gear") or {}).get(tier_key) if isinstance(g.get("gear"), dict) else None
            n = 2 if what == "pair" else int(rng.integers(1, 4))
            recs = []
            for _ in range(n):
                look = looks[int(rng.integers(len(looks)))]
                gi = int(rng.integers(len(tier))) if tier else -1
                # no group spell: its strongest (Firebolt, Ice Spike: 25) are over D1's 15; a caster keeps its record's own
                recs.append((look + (f"~{tier_key}{gi}" if gi >= 0 else ""),
                             tier[gi] if gi >= 0 else None))
            reach = min(reach_m(x.split("~")[0].split("+")[0]) or 0 for x, _ in recs)
            kind = "npc:" + re.sub(r"[^a-z]+", "-", g.get("race", "people").lower()).strip("-")
            size = "npc"
        else:
            rec = P.pick_record([x for x in bind["kinds"][r["kind"]]["records"] if reach_m(x)], band, rng)
            reach = reach_m(rec) or 0
            lo, hi = r["group"]
            n = int(lo + round((hi - lo) * rng.beta(2, 2)))
            recs = [(rec, None)] * max(1, n)
            kind, size = r["kind"], r["size_class"]
        if reach <= WAY_OFF_M:
            return 0
        # the cells round the spot on the way, nearest first
        cx0, cy0 = math.floor(at[0] / CELL), math.floor(at[1] / CELL)
        for c in sorted({(cx0 + dx, cy0 + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)},
                        key=lambda c: math.hypot((c[0] + .5) * CELL - at[0], (c[1] + .5) * CELL - at[1])):
            info = cells.get((c[0] // 2, c[1] // 2))
            if not info or info.get("margin") or info.get("danger_band_id") not in bands_ok:
                continue
            if every[c] + len(recs) > P.CAP[info["danger_band_id"]]:   # the cell's own cap
                continue
            v = world.view(*c)
            if v is None:
                continue
            wx, wy = v.world(jj + 0.5, ii + 0.5)
            d = line_dist(wx, wy, leg["pts"]) / U
            near_at = np.hypot(wx - at[0], wy - at[1]) / U
            ok = (d >= WAY_OFF_M) & (d <= reach * 0.8) & (near_at <= 60)
            ok &= v.road[:32, :32] >= WAY_OFF_M
            for x, y in [q for dx in (-1, 0, 1) for dy in (-1, 0, 1) for q in calm.get((c[0] + dx, c[1] + dy), [])]:
                ok &= np.hypot(wx - x, wy - y) > P.PREY_GAP_M * U
            for o in (q for dx in range(-3, 4) for dy in range(-3, 4) for q in fb.get((cx0 + dx, cy0 + dy), ())):
                if abs(o["x"] - at[0]) < 3 * CELL and abs(o["y"] - at[1]) < 3 * CELL:   # another encounter APART_M off,
                    gap = APART_M if str(o.get("id", "")).startswith("foes/") else GROUP_M   # a base hostile out of its group
                    ok &= np.hypot(wx - o["x"], wy - o["y"]) > gap * U
            if not ok.any():
                continue
            fy, fx = np.nonzero(ok)
            for k in range(len(fy)):
                if friends.within(*v.world(fy[k] + .5, fx[k] + .5), keep_u):
                    ok[fy[k], fx[k]] = False
            row = r
            if people:   # open ground first, else any dry ground a walker stands on
                row = {"habitat": "open", "size_class": "npc"}
                if not (v.mask(row) & ok).any():
                    row = {"habitat": "any", "size_class": "npc"}
            m = v.mask(row) & ok
            if not m.any():
                continue
            got = []
            for i, (rec, gear) in enumerate(recs):
                one = P.spot(v, row, 1, band, False, rng, *c, kind=kind, size=size, rec=rec,
                             people=people, gear=gear, allow=m if not got else _ring(v, got[0], m))
                got += one
            lines = []
            for i, p in enumerate(got):
                p["hostile"] = True
                ident = f"foes/{_frame.source_key(*c)}/{what}/{kind}/{seed % 100000}/{i}"
                ln = actor_line(p, band, info["region_id"], v.cls(), c, ident)
                o = json.loads(ln)
                if judge(o, actors) or friends.within(o["x"], o["y"], keep_u) or (sunk and sunk(o)):
                    given.discard(int(o["fid"], 16))
                    continue
                lines.append(ln)
            if not lines:
                continue
            for ln in lines:
                o = json.loads(ln)
                taken.add(o["fid"])
                shards.setdefault(f"cy{c[1]:+04d}.jsonl", []).append(ln)
                foes.append(o)
                fb_add(o)
                every[c] += 1
            return len(lines)
        return 0

    def near_foes(pts: list, pad_u: float = 2 * CELL) -> list[dict]:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, x1 = math.floor((min(xs) - pad_u) / CELL), math.floor((max(xs) + pad_u) / CELL)
        y0, y1 = math.floor((min(ys) - pad_u) / CELL), math.floor((max(ys) + pad_u) / CELL)
        return [o for cx in range(x0, x1 + 1) for cy in range(y0, y1 + 1) for o in fb.get((cx, cy), ())]

    def lay_along(leg: dict, need: int, band: str, reg: str, name: str) -> tuple[int, int]:
        """`need` encounters spread along a leg, the least used kind first. -> (encounters, heads)."""
        options = kinds_for(reg, band)
        heads, made = 0, 0
        stops = [k / (need + 1) for k in range(1, need + 1)]
        path = along(leg["pts"])
        uses = Counter()
        for f in stops:
            for what, r in sorted(options, key=lambda w: uses[w[1]["npc"]["key"] if "npc" in w[1] else w[1]["kind"]]):
                key = r["npc"]["key"] if "npc" in r else r["kind"]
                done = False
                for shift in sorted({round(k * 0.04, 2) for k in range(-25, 26)}, key=abs):   # its stop first, then along
                    at = path[int(min(max(f + shift, 0.02), 0.98) * (len(path) - 1))]
                    if friends.within(*at, keep_u * 0.5):
                        continue
                    seed = int(hashlib.sha256(f"{name}/{what}/{key}/{f:.2f}/{shift}".encode()).hexdigest()[:8], 16)
                    got = try_lay(leg, what, r, at, band, reg, seed)
                    if got:
                        heads += got
                        made += 1
                        uses[key] += 1
                        done = True
                        break
                if done:
                    break
        return made, heads

    if mode == "spacing":
        sp = spacing()
        for leg in world_legs():
            band, reg = leg_band(leg, cells)
            if band not in BANDS or not reg:
                continue
            if P.ONLY is not None and not {(math.floor(x / CELL), math.floor(y / CELL)) for x, y in leg["pts"]} & P.ONLY:
                continue        # a window run: only the ways through its cells
            have = encounters_of(leg, near_foes(leg["pts"]), actors)
            need = int(free_m(leg, friends, BANDS) // sp["lay_gap_m"][leg["way"]][band]) - len(have)
            if need <= 0:
                continue
            made, heads = lay_along(leg, need, band, reg, leg["a"])
            added[leg["a"]] = heads
        log(f"ecology patch: foes spacing: ways: {sum(added.values())} hostiles added on {len(added)} ways")
        from tools.newworld.ecology import spacing as S
        side = BLOCK * CELL
        blocks = defaultdict(list)
        for (x, y), info in cells.items():
            if info.get("margin") or info.get("danger_band_id") not in BANDS:
                continue
            for gx in (2 * x, 2 * x + 1):
                for gy in (2 * y, 2 * y + 1):
                    blocks[(gx // BLOCK, gy // BLOCK)].append((gx, gy))
        open_heads = 0
        for (bx, by), gcs in sorted(blocks.items()):
            if P.ONLY is not None and not set(gcs) & P.ONLY:
                continue
            pts = [((bx * BLOCK) * CELL + (i + .5) * side / 8, (by * BLOCK) * CELL + (j + .5) * side / 8)
                   for i in range(8) for j in range(8)]
            wild = []
            for x, y in pts:
                info = cells.get((math.floor(x / CELL) // 2, math.floor(y / CELL) // 2))
                if info and not info.get("margin") and info.get("danger_band_id") in BANDS \
                        and not friends.within(x, y, keep_u):
                    wild.append((x, y, info["danger_band_id"], info["region_id"]))
            if not wild:
                continue
            band = Counter(w[2] for w in wild).most_common(1)[0][0]
            km2 = (side / U / 1000) ** 2 * len(wild) / len(pts)
            inside = [o for cx in range(bx * BLOCK, (bx + 1) * BLOCK) for cy in range(by * BLOCK, (by + 1) * BLOCK)
                      for o in fb.get((cx, cy), ())]
            have = len(S.groups_of([{"x": o["x"], "y": o["y"], "reach_m": 0} for o in inside])) if inside else 0
            need = int(sp["open_groups_per_km2"][band] * km2 + 0.5) - have
            rng = np.random.default_rng((0x0BE7, bx & 0xFFFF, by & 0xFFFF))
            order = rng.permutation(len(wild))
            k = 0
            for i in order:
                if need <= 0:
                    break
                x, y, b, reg = wild[int(i)]
                leg = {"pts": [(x - U, y), (x + U, y)], "a": f"open/{bx},{by}", "way": "open"}
                options = kinds_for(reg, b)
                if not options:
                    continue
                what, r = options[(k + int(i)) % len(options)]
                seed = int(hashlib.sha256(f"open/{bx},{by}/{i}".encode()).hexdigest()[:8], 16)
                got = try_lay(leg, what, r, (x, y), b, reg, seed)
                k += 1
                if got:
                    open_heads += got
                    need -= 1
        added["open"] = open_heads
        log(f"ecology patch: foes spacing: open land: {open_heads} hostiles added")
        return added
    for leg in legs():
        if P.ONLY_PLACES is not None and not {leg["a"], leg["b"]} & P.ONLY_PLACES:
            continue        # a window run: only the legs of the places it redoes
        band, reg = leg_band(leg, cells)
        if band not in LOW or not reg:
            continue
        band = WAY_BAND
        have = encounters_of(leg, foes, actors)
        need = want(leg, friends) - len(have)
        name = f"{leg['a']}->{leg['b']}"
        if need <= 0 or not want(leg, friends):
            continue
        options = kinds_for(reg, band)
        heads, made = 0, 0
        stops = [k / (need + 1) for k in range(1, need + 1)]
        path = along(leg["pts"])
        uses = Counter()
        for f in stops:
            for what, r in sorted(options, key=lambda w: uses[w[1]["npc"]["key"] if "npc" in w[1] else w[1]["kind"]]):
                key = r["npc"]["key"] if "npc" in r else r["kind"]
                for shift in sorted({round(k * 0.04, 2) for k in range(-25, 26)}, key=abs):   # its stop first, then along
                    at = path[int(min(max(f + shift, 0.02), 0.98) * (len(path) - 1))]
                    if friends.within(*at, keep_u * 0.5):
                        continue
                    seed = int(hashlib.sha256(f"{name}/{what}/{key}/{f:.2f}/{shift}".encode()).hexdigest()[:8], 16)
                    got = try_lay(leg, what, r, at, band, reg, seed)
                    if got:
                        heads += got
                        made += 1
                        uses[key] += 1
                        break
                if made == stops.index(f) + 1:
                    break
        added[name] = heads
        log(f"ecology patch: foes: {name} ({band}, {leg['km']:.2f} km): {made} encounters, {heads} hostiles added "
            f"(had {len(have)}, wants {want(leg, friends)})")
    return added


def _ring(v, first: dict, m: np.ndarray, r_m: float = 6.0) -> np.ndarray:
    """A group's later members within r_m of its first."""
    jj, ii = np.mgrid[0:32, 0:32]
    wx, wy = v.world(jj + 0.5, ii + 0.5)
    near = (np.hypot(wx - first["x"], wy - first["y"]) / U) <= r_m
    return (m & near) if (m & near).any() else m


# --- the check ----------------------------------------------------------------------------------------------------

from tools.newworld.ecology.people import TEST_ACTOR  # noqa: E402


def look_faults(bindings: dict, actors: dict | None = None) -> list[str]:
    """A hostile people group holds only looks whose winning record (the load order's last override, its template
    followed) attacks (aggression above Unaggressive) and is no test actor of Skyrim's; each fault names the group,
    the look and its measured aggression. `actors` (the patched actors.json by name) is read too: a placed hostile
    person drawn from such a look is a fault."""
    res, seen = [], {}

    def bad(rec: str) -> str | None:
        if rec not in seen:
            edid = rec.split(":", 1)[1]
            ag = ai_of(rec)[0]
            seen[rec] = (f"a test actor of Skyrim's (aggression {ag})" if TEST_ACTOR.search(edid)
                         else f"aggression {ag}, Unaggressive: it never attacks" if ag < 1 else None)
        return seen[rec]

    for key, g in bindings.get("npc_groups", {}).items():
        for rec in dict.fromkeys(g.get("looks", []) + g.get("records", [])):
            if (why := bad(rec)):
                res.append(f"hostile group {key}: look {rec} is {why}")
    for a in (actors or {}).values():
        if a.get("kind", "").startswith("npc:") and a.get("hostile") and (why := bad(a["src"])):
            res.append(f"placed hostile person {a['name']}: its record {a['src']} is {why}")
    return res


def faults(out_eco: Path, plugin: Path) -> list[str]:
    """Each low-band leg of the main quest's routes holds its number of encounters within reach of the way; no hostile
    stands within Skyrim's median nearest hostile of anything a built place made, a way in or a landing."""
    acts = {a["name"]: a for a in json.loads((out_eco / "actors.json").read_text())["actors"]}
    shards = {f.name: f.read_text().splitlines() for f in sorted(out_eco.glob("cy*.jsonl"))}
    _, _, foes = _foe_points(shards, acts)
    cells = {(c["x"], c["y"]): c for c in P.jsonl("cell")}
    friends = Near(friendly_points(plugin))
    res = look_faults(json.loads((P.SRC / "bindings.json").read_text()), acts)
    for leg in legs():
        band, _ = leg_band(leg, cells)
        if band not in LOW:
            continue
        got = encounters_of(leg, foes, acts)
        if len(got) < want(leg, friends):
            near = sorted(min(seg_dist(o["x"], o["y"], p, q) for p, q in zip(leg["pts"], leg["pts"][1:])) / U
                          for o in foes if abs(o["x"] - leg["pts"][0][0]) < 60 * CELL)[:3]
            res.append(f"foes: {leg['a']} -> {leg['b']} ({band}, {leg['km']:.2f} km): {len(got)} encounters in reach "
                       f"of the way, wants {want(leg, friends)}; nearest hostiles {', '.join(f'{d:.0f} m' for d in near)}")
    keep_u = clear_m() * U
    for o in foes:
        if str(o.get("id", "")).startswith("foes/") and friends.within(o["x"], o["y"], keep_u):
            res.append(f"foes: {o['id']}: {friends.nearest(o['x'], o['y'], keep_u) / U:.0f} m from a built place's "
                       f"thing, way in or landing, under {clear_m():g} m")
    return res


def report(out_eco: Path, plugin: Path | None = None) -> None:
    friends = Near(friendly_points(plugin or out_eco.parent))
    acts = {a["name"]: a for a in json.loads((out_eco / "actors.json").read_text())["actors"]}
    shards = {f.name: f.read_text().splitlines() for f in sorted(out_eco.glob("cy*.jsonl"))}
    _, _, foes = _foe_points(shards, acts)
    cells = {(c["x"], c["y"]): c for c in P.jsonl("cell")}
    for leg in legs():
        band, reg = leg_band(leg, cells)
        if band not in LOW:
            continue
        g = encounters_of(leg, foes, acts)
        desc = "; ".join(f"{len(x)} {x[0]['kind']} ({x[0]['actor'].split('@')[1]})" for x in g)
        print(f"MN{leg['mn']:02} {leg['a']} -> {leg['b']} {leg['way']} {band} {reg} {leg['km']:.2f} km: "
              f"{len(g)}/{want(leg, friends)} encounters: {desc}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools.newworld.ecology.foes")
    ap.add_argument("step", choices=("measure", "report", "check", "looks", "tests"))
    ap.add_argument("--eco", default=str(P.REPO / "out/newworld/plugin/ecology"))
    a = ap.parse_args(argv)
    if a.step == "measure":
        print(json.dumps(measure(), indent=1))
        return 0
    if a.step == "report":
        report(Path(a.eco))
        return 0
    if a.step == "looks":     # every hostile group's looks with the winning record's measured aggression
        for key, g in json.loads((P.SRC / "bindings.json").read_text())["npc_groups"].items():
            print(key, "|", "; ".join(f"{r.split(':', 1)[1]}={ai_of(r)[0]}" for r in g.get("looks", [])))
        return 0
    if a.step == "tests":     # the load order's NPC_ records whose editor id is a test actor's
        for e, r in sorted(_by_edid(LOAD).items()):
            if TEST_ACTOR.search(e):
                print(e, ai_of("Skyrim.esm:" + e)[0])
        return 0
    f = faults(Path(a.eco), Path(a.eco).parent)
    for x in f:
        print(f"FAIL {x}")
    print(f"foes check: {'FAIL' if f else 'PASS'} ({len(f)})")
    return 1 if f else 0


if __name__ == "__main__":
    sys.exit(main())
