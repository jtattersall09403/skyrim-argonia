"""How much life stands along a street: what a walker sees standing or hung within six metres of each step.

    <kit python> -m tools.places.placing.street_life --skyrim cities|villages    what Skyrim's own hold, into
                                                                          newworld/sources/life/skyrim_streets.json
    python -m tools.places.placing bare <place> [--under N]               a place's streets and open spaces, barest first

A stand is a step of the walked ground, two metres from the next. From each, at a person's eye height, every loose or set
down thing (never a wall, a stair, a lamp, a tree of the wild) within REACH is asked for by a ray against what is built:
only what is seen counts. A street is judged by its stands, all of them, so a heap at one door does not fill the forty
metres past it: `middle` (things seen from the middle stand), `none` (the part of the stands that see nothing), `kinds`,
and `bare_run` (the longest way walked with fewer than two things in sight).

Skyrim's streets are the ground its own walking mesh prefers (flag 0x40: how its people cross a city); its yards and
squares are the rest of that mesh in the city's walls. Markarth's mesh prefers nothing, so all its ground is one.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

UNITS = 70.0
REACH = 6.0          # metres from a stand to what it sees of its own street
STEP = 2.0           # metres between two stands
EYE = 1.6
OUT = Path(__file__).resolve().parents[3] / "newworld/sources/life/skyrim_streets.json"
PREFERRED, WATER = 0x40, 0x200
SETS_DOWN = {"clutter", "container", "furniture", "activator", "plant", "static", "misc", "food", "weapon", "armor", "book", "ingredient"}
NOT_LIFE = re.compile(r"^CW\d|CivilWar|^DB05|critter|attacker|defender|^(Restore|Fortify)|Arrow$|PullChain|Icicle|^Bone|DragonPerch|Gravestone|Invisible|Strike"
                      r"|Water|^BFX|^Mountain|^GenKit|^Ship[A-Z](?!ow)|RWHall|Portcullis|^WR(Stairs|Great|Main|Tree)|BlackPlane|TrapLinker|Mausoleum|MoraTap|Barnacle"
                      r"|Scrub|Marker|Idle|^FX|Light$|Glow|Trigger|^Torch|^Mrk(?!Market)|HayScatter|HangingMoss|BirdsNest|Mercer|Rug$|Rubble|Snow(Drift|Mound)|^Road|Stockade|Ice(Block|Floor)|Lava|Bridge|Dock|^ImpExt|ImpWell|Throne|MossHang|^Groundplant|Pebble|Litter", re.I)
KIT_LIFE = re.compile(r"(Pot(Tall|Round|Low)?|Tub|Trough|Traps?|Rope|Canoe|Crates?|Barrel|Cask|Basket|Bench|Cart|Stall|Rack|Net|Nets|Sacks?|Jar|Shade|Urn|Awning|Table|Bale|Bundle|Creel"
                      r"|Barrow|Washing|Line|Loom|Oar|Ladder|Bucket|Trestle|Banner|Drying|Heap[A-Z]?|CookFire|Headframe|Well"
                      r"|Sledge|Banker(Cap)?|Offcuts|BlockPile|GreatBlock|StoneStack|TimberStack|ReedSheaves|RolledMats|Scaffold|StoneSeat(Ochre|Red)?|(Cook|Wash|Offering)Stone|JarLedge)(_[0-9a-f]+)?\d*$")
KIT_GROWN = re.compile(r"Hedge(?!Bar)|Mangrove|LivingTree")
FAMILY = [("goods and stores", r"barrel|cask|crate|sack|basket|chest|jar|urn|pot|bale|hamper|bundle|jug|vase|strongbox|satchel"),
          ("food out", r"food|salmon|rabbit|pheasant|garlic|egg|cheese|bread|fish|herb|frost|elves|wine|mead|ale\b"),
          ("a trade's things", r"net|trap|smith|wheel|anvil|ingot|leather|hide|cloth|linen|target|dummy|sawhorse|loom|frame|rope|tub|hammer|grind|forge|charcoal|coal|rack"),
          ("wood and tools", r"wood|chopping|axe|shovel|broom|hoe|bucket|pail|saw|pitchfork"),
          ("carts and beasts", r"cart|hay|trough|barrow"), ("seats and tables", r"bench|chair|table|stool"),
          ("stalls and cloths", r"stall|awning|shade|canopy|market"), ("plants set out", r"planter|plant|flower|creeper|tree|shrub"),
          ("table ware", r"tankard|goblet|plate|bowl|cup|kettle|flagon|jewel|candle|lantern|knife|book|ledger")]


def family(name: str) -> str:
    return next((k for k, p in FAMILY if re.search(p, name, re.I)), "other")


def stands(points: np.ndarray, step: float = STEP) -> np.ndarray:
    """Points of walked ground thinned to one a step of the plan and two metres of height."""
    if not len(points):
        return points.reshape(-1, 3)
    key = np.floor(points / [step, step, 2.0]).astype(int)
    mid = (key + 0.5) * [step, step, 2.0]
    order = np.argsort(np.linalg.norm(points[:, :2] - mid[:, :2], axis=1), kind="stable")
    _, first = np.unique(key[order], axis=0, return_index=True)
    return points[order[np.sort(first)]]


def seen(at: np.ndarray, things: list, rays) -> list:
    """For each stand, which things it sees within REACH: a ray to a thing's middle and one to its top, stopped by a wall."""
    if not len(at) or not things:
        return [[] for _ in at]
    mid, half = np.array([t["mid"] for t in things]), np.array([t["size"] for t in things]) / 2
    own = np.linalg.norm(half, axis=1)
    out = []
    for p in at:
        eye = p + [0, 0, EYE]
        d = np.linalg.norm(mid[:, :2] - p[:2], axis=1)
        near = np.flatnonzero((d - np.minimum(half[:, :2].max(1), 1.0) < REACH) & (np.abs(mid[:, 2] - p[2] - 1.0) < 3.0))
        if not len(near):
            out.append([])
            continue
        ends = np.concatenate((mid[near], mid[near] + np.column_stack((np.zeros((len(near), 2)), half[near, 2] * 0.9))))
        v = ends - eye
        far = np.linalg.norm(v, axis=1)
        hit = rays.cast(np.tile(eye, (len(ends), 1)), v / np.maximum(far, 1e-6)[:, None])[0]
        ok = (hit >= far - np.tile(own[near], 2) - 0.15).reshape(2, -1).any(0)
        out.append(near[ok].tolist())
    return out


def bare_run(at: np.ndarray, count: np.ndarray, under: int = 2) -> float:
    """The longest way of stands that touch, each with fewer than `under` things in sight, across its own length."""
    bad = np.flatnonzero(count < under)
    best, left = 0.0, set(bad.tolist())
    while left:
        group, edge = [], [left.pop()]
        while edge:
            i = edge.pop()
            group.append(i)
            near = [j for j in left if np.linalg.norm(at[j] - at[i]) < STEP * 1.8]
            left -= set(near)
            edge += near
        q = at[group][:, :2]
        far = q[np.argmax(np.linalg.norm(q - q[0], axis=1))]
        best = max(best, float(np.linalg.norm(q - far, axis=1).max()) + STEP)
    return round(best, 1)


def judge(at: np.ndarray, things: list, rays) -> dict:
    """What a walker sees along this ground (the module's words)."""
    got = seen(at, things, rays)
    n = np.array([len(g) for g in got]) if len(got) else np.zeros(0)
    if not len(n):
        return dict(stands=0)
    all_ = sorted({i for g in got for i in g})
    fam, names = Counter(family(things[i]["name"]) for i in all_), Counter(things[i]["name"] for i in all_)
    kinds = np.array([len({things[i]["name"] for i in g}) for g in got])
    c = np.array([things[i]["mid"] for i in all_]).reshape(-1, 3)
    near = [int((np.linalg.norm(c - q, axis=1) < 1.5).sum()) - 1 for q in c]
    return dict(stands=len(n), low=round(float(np.percentile(n, 25)), 1), middle=round(float(np.median(n)), 1), high=round(float(np.percentile(n, 75)), 1),
                mean=round(float(n.mean()), 1), none=round(float((n == 0).mean()), 2), under_two=round(float((n < 2).mean()), 2), kinds=round(float(np.median(kinds)), 1),
                bare_run=bare_run(at, n), things=len(all_), a_hundred_m2=round(len(all_) / (len(n) * STEP * STEP) * 100, 1),
                in_a_heap=round(float(np.mean([k >= 1 for k in near])), 2) if near else None, families=dict(fam.most_common()), what=dict(names.most_common(14)))


FAR = 14.0           # metres a look reaches: past it a thing no longer dresses the street a walker is in
WIDE = 70            # degrees of one look
PITCH = (-33, -24, -17, -12, -8, -4, 2, 8, 15, 23)


def looks(at: np.ndarray, rays, dressing: np.ndarray, turns: int = 36) -> dict:
    """The streets as pictures: from each stand a look every ten degrees round. `dressed`: the middle look's share of the near
    view (ground and walls within FAR) that is dressing and not bare wall or paving; `blank`: the part of the looks with
    next to nothing in them (under one part in a hundred). `dressing`
    gives each of `rays`' triangles its class (CLASSES); `of_it`: how the dressing seen divides among them."""
    if not len(at):
        return {}
    az, pt = np.radians(np.arange(turns) * 360 / turns), np.radians(PITCH)
    d = np.array([[np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)] for a in az for b in pt])
    floor = np.tile([EYE / -np.sin(b) <= FAR if b < 0 else False for b in pt], turns)
    area = np.tile(np.cos(pt), turns)          # a ray's part of the sphere
    share, mine = [], np.zeros(len(CLASSES))
    for k in range(0, len(at), 400):
        q = at[k:k + 400]
        o = np.repeat(q + [0, 0, EYE], len(d), axis=0)
        _t, prim, _n = rays.cast(o, np.tile(d, (len(q), 1)), FAR)
        prim = prim.reshape(len(q), -1)
        cls = np.where(prim >= 0, dressing[prim], 0)
        good = cls > 0
        mine += [float((area * (cls == c)).sum()) for c in range(len(CLASSES))]
        near = (prim >= 0) | floor
        g, n = ((v * area).reshape(len(q), turns, -1).sum(2) for v in (good, near))
        w = range(-(WIDE // 20), WIDE // 20 + 1)
        g, n = (sum(np.roll(v, i, axis=1) for i in w) for v in (g, n))
        share.append(g / np.maximum(n, 1e-6))
    share = np.concatenate(share)
    of = {CLASSES[c]: round(float(mine[c] / max(mine[1:].sum(), 1e-6)), 2) for c in (1, 2, 3)}
    return dict(of_it=of, dressed=round(float(np.median(share)), 3), dressed_mean=round(float(share.mean()), 3), blank=round(float((share < 0.01).mean()), 2))


# What dresses a street though the game files it with the buildings, and what stands there as part of the wall or the ground.
HUNG = re.compile(r"brazier|banner|oldflag|lamp|lightpost|sighpost|signpost|^sign|lantern|sconce|shutter|leaves|rope(?!walk)|awning|rack|displayshelf|planter|creeper"
                  r"|ivy|marchrose|lily|standard\d*$|guildboard|reedsign|spicepot|moss|candle|scarecrow|totem|hay|cage|gallows|barrel|bench|cart(?!h)|wagon|crate", re.I)
FABRIC = re.compile(r"collision|occlu|portal|trigger|marker|^fx|smoke|splash|rapids|glow|icicle|snowdrift|water|rock|cliff", re.I)


CLASSES = ("fabric", "plants and leaves", "goods and seats", "lamps, cloth and signs")
GROWN = re.compile(r"leaves|planter|creeper|ivy|marchrose|lily|moss|streetpot|streettub|streettrough|shrub|fern|groundplant|grass", re.I)
FITTED = re.compile(r"brazier|banner|oldflag|lamp|lightpost|sighpost|signpost|^sign|lantern|sconce|shutter|rope|awning|shade|standard|guildboard|reedsign|candle|totem|stall|marketstand", re.I)


def class_of(name: str, kind: str) -> int:
    """Which of CLASSES a piece of dressing is."""
    return 1 if kind in ("tree", "plant") and not re.search(r"salmon|rabbit|pheasant|garlic|elves", name, re.I) or GROWN.search(name) or KIT_GROWN.search(name) else 3 if FITTED.search(name) else 2


def by_class(at: np.ndarray, pieces: list) -> dict:
    """How many pieces of each class stand within three metres of this ground, to a hundred square metres of it: ten metres
    of a street ten wide. `pieces`: (class, middle)."""
    if not len(at) or not pieces:
        return {}
    k, mid = np.array([p[0] for p in pieces]), np.array([p[1] for p in pieces], float)
    near = np.array([bool(((np.linalg.norm(at[:, :2] - q[:2], axis=1) < 3.0) & (np.abs(at[:, 2] - q[2]) < 5.0)).any()) for q in mid])
    return {CLASSES[c]: round(float((near & (k == c)).sum()) / (len(at) * STEP * STEP) * 100, 1) for c in (1, 2, 3)}


def is_built(row: dict, name: str) -> bool:
    """A kit's piece is a kit's, whoever set it down; our own ware is made to be set down, all of it, and counts as Skyrim's clutter does."""
    return bool(row.get("kit")) or name.startswith("ArgoniaKit") and not name.startswith("ArgoniaKitTownware_")


def dresses(name: str, kind: str, span: float, kit: bool = False) -> bool:
    """Whether a piece is dressing: a thing set down, a plant, a lamp or cloth, or one of the street's own fittings."""
    if FABRIC.search(name):
        return False
    if kit and KIT_GROWN.search(name):
        return True             # a living hedge or a tree the kit modelled is a plant, however long, as a tree of the wild is
    if kit:
        return bool(KIT_LIFE.search(name) or HUNG.search(name)) and span < 9
    return kind in ("tree", "plant") or bool(HUNG.search(name)) and span < 12 or (kind in SETS_DOWN and not NOT_LIFE.search(name) and span < 4.5)


def on_ground(tri: np.ndarray, step: float = 0.5) -> np.ndarray:
    from .geom import in_parts
    return np.concatenate([q.reshape(-1, 3) for _, q in in_parts(np.asarray(tri, "f"), step=step)]) if len(tri) else np.zeros((0, 3))


# ---------------------------------------------------------------- Skyrim
def meshes(blob: bytes, names: dict) -> dict:
    """{city: (preferred triangles, the rest)} in metres, of every walking mesh of the named worlds, water left out."""
    from tools.navmesh import nvnm

    from .markets import _subs
    out: dict = {v: ([], []) for v in names.values()}

    def body(at):
        size, flags = struct.unpack_from("<II", blob, at + 4)
        b = blob[at + 24:at + 24 + size]
        return zlib.decompress(b[4:]) if flags & 0x40000 else b

    def walk(a, end, city):
        while a < end:
            sig, size = blob[a:a + 4], struct.unpack_from("<I", blob, a + 4)[0]
            if sig == b"GRUP":
                if struct.unpack_from("<i", blob, a + 12)[0] != 0 or blob[a + 8:a + 12] == b"WRLD":
                    walk(a + 24, a + size, city)
                a += size
                continue
            if sig == b"WRLD":
                city = names.get(next((v[:-1].decode() for s, v in _subs(body(a)) if s == b"EDID"), ""))
            elif sig == b"NAVM" and city and not struct.unpack_from("<I", blob, a + 8)[0] & 0x20:
                n = nvnm.decode(next(v for s, v in _subs(body(a)) if s == b"NVNM"))
                t = n.verts[n.tris["v"]] / UNITS
                pref, wet = (n.tris["flags"] & PREFERRED) > 0, (n.tris["flags"] & WATER) > 0
                out[city][0].append(t[pref & ~wet])
                out[city][1].append(t[~pref & ~wet])
            a += 24 + size
    walk(0, len(blob), None)
    return {k: tuple(np.concatenate(x) if x else np.zeros((0, 3, 3)) for x in v) for k, v in out.items()}


def laid_over(blob: bytes, worlds: dict, ok, over: str = "") -> dict:
    """The worlds' references; with `over`, a plugin's file laid over the game's, as the game loads it."""
    from . import markets
    if not over:
        return markets.worlds(blob, worlds, ok)
    f = Path(over)
    top = markets.worlds(f.read_bytes(), worlds, own=f.name, ids=True)
    out = {}
    for city, rows in markets.worlds(blob, worlds, ok, ids=True).items():
        q = {r[5]: r for r in rows}
        q.update({r[5]: r for r in top.get(city, [])})
        out[city] = [r[:5] for r in q.values() if r[0]]
    return out


def skyrim(villages: bool = False, over: str = "") -> list:
    """The cities' grounds, or the villages': one at a time, so neither is held beside the other. `over`: a mod's plugin laid
    over the game."""
    from tools.places import xform
    from tools.places.draft_bundle import catalogue
    from tools.places.look import outline

    from . import markets
    from .geom import Rays
    files = ("Skyrim.esm", "Update.esm", "Dragonborn.esm", Path(over).name) if over else ("Skyrim.esm",)
    cat = {k: b for k, b in catalogue().items() if k.split(":")[0] in files}
    blob = markets.ESM.read_bytes()
    worlds = {"Tamriel": "villages"} if villages else markets.WORLDS
    ground = meshes(blob, worlds)
    ok = {int(k[-6:], 16) for k, b in cat.items() if b.get("model") and b.get("kind") not in ("actor", "sound", "marker", "water", None)}
    rows = []
    for city, refs in laid_over(blob, worlds, ok, over).items():
        street, rest = ground[city]
        if city == "villages":       # the ground of a village: within 30 m of a house door that has four others within 60 m
            doors = np.array([r[1] for r in refs if r[4] and (cat.get(r[0]) or {}).get("kind") == "door"]) / UNITS
            doors = doors[[int((np.linalg.norm(doors[:, :2] - d[:2], axis=1) < 60).sum()) > 4 for d in doors]]
        parts = dict(street=stands(on_ground(street)), other=stands(on_ground(rest))) if city != "villages" else {}
        if city == "villages":
            for k, t in (("street", street), ("other", rest)):
                c = t.mean(1)
                t = t[[bool((np.linalg.norm(doors - q, axis=1) < 30).any()) for q in c]] if len(t) else t
                parts[k] = stands(on_ground(t))
            parts["other"] = parts["other"][::5]
        near = np.concatenate([v for v in parts.values() if len(v)])
        cells = {tuple(q) for q in np.floor(near[:, :2] / 12).astype(int)}
        about = {(a + i, b + j) for a, b in cells for i in (-1, 0, 1) for j in (-1, 0, 1)}
        things, walls, mark, held = [], [], [], 0
        names, pieces = Counter(), []
        for base, pos, rot, scale, _leads in refs:
            b, at = cat.get(base) or {}, np.array(pos) / UNITS
            if not b.get("model") or tuple(np.floor(at[:2] / 12).astype(int)) not in about or markets.NO_BODY.search(str(b.get("edid"))):
                continue
            t = outline.model_tris(b["model"])
            if t is None or not len(t):
                continue
            M = np.asarray(xform.matrix(list(pos), list(rot), scale), float)
            w = ((np.asarray(t, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / UNITS)
            lo, hi = w.min(0), w.max(0)
            name = re.sub(r"\d+$", "", str(b.get("edid")))
            if b["kind"] in SETS_DOWN and not NOT_LIFE.search(name) and 0.08 < (hi - lo).max() < 4.5:
                things.append(dict(name=name, mid=(lo + hi) / 2, size=hi - lo, stall=False))
            elif markets.STALL.search("/" + b["model"]):
                things.append(dict(name=name, mid=(lo + hi) / 2, size=hi - lo))
            is_, wall = dresses(name, b["kind"], (hi - lo).max()) or bool(markets.STALL.search("/" + b["model"])), b["kind"] in ("building", "static", "rock") and (hi - lo).max() > 1.5
            if is_ or wall:
                walls.append(w.reshape(-1, 3, 3).astype("f"))
                mark.append(np.full(len(walls[-1]), class_of(name, b["kind"]) if is_ else 0, np.int8))
                if is_:
                    pieces.append((int(mark[-1][0]), (lo + hi) / 2))
                held += len(walls[-1])
                names[name] += is_
        mark = np.concatenate(mark)
        tri = np.concatenate(walls)
        rays, all_ = Rays(tri[mark == 0]), Rays(tri)
        print(city, "dressing:", dict(names.most_common(60)), flush=True)
        for k, at in parts.items():
            if len(at):
                rows.append(dict(city=city, ground="all of it" if city == "Markarth" else "streets" if k == "street" else "yards and squares", **judge(at, things, rays), **looks(at[::1 + len(at) // 1200], all_, mark), a_hundred=by_class(at, pieces)))
                print(json.dumps(rows[-1]), f"walls {held}", flush=True)
    return rows


# ---------------------------------------------------------------- a place of ours
def grounds(place: str, lines: dict | None = None) -> dict:
    """{name: (what kind, its outline in the world's metres, its height)}: a place's streets, stretch by stretch with their
    pavements, and every open space its builder names. `lines`: filled with each street's own line, for one that climbs."""
    import shapely as sh

    from tools.places import layout
    out: dict = {}
    site = layout.kit_site(place)
    if site and site["dir"]:
        from . import outdoors, stretches
        zones = outdoors.zones_of(Path(site["dir"]))
        p0 = np.asarray(site["project"], float) / UNITS
        mine = _own_ground(place)

        def world(g):
            return sh.transform(g, lambda q: q + p0[:2])
        for name, z in zones.items():
            out[name] = ("space", world(sh.geometry.shape(z["geometry"]).buffer(0)), float(z["centre"][2] + p0[2]))
        for name, road in zones.roads.items():
            for row in stretches.cut(name, road):
                g = outdoors.stretch(road, *row["between"], PAVED)
                line = np.asarray(road["line"], float)
                if lines is not None:
                    lines[row["space"]] = line[:, :3] + p0
                mid = g.centroid
                out[row["space"]] = ("street", world(g), float(line[np.argmin(np.linalg.norm(line[:, :2] - [mid.x, mid.y], axis=1)), 2] + p0[2]))
        out = on_own(out, mine, _beside(place))
    named = {}
    for s in drafted_spaces(place):
        if len(s.get("outline") or []) > 2 and s.get("use") != "water":        # nobody walks on water, and nothing is set down on it
            g = sh.Polygon(np.asarray(s["outline"], float)[:, :2] / UNITS).buffer(0)
            named[s["id"]] = ("street" if s.get("use") in ("street", "gate") else "space", g, float(s["ground"]) / UNITS)
    return with_named(out, on_own(named, _own_ground(place), _beside(place)))


def with_named(surveyed: dict, named: dict) -> dict:
    """The survey's grounds, and each its builder names that the survey has not: under half of it in theirs."""
    import shapely as sh
    held = sh.union_all([g for _k, g, _z in surveyed.values()])
    return {**surveyed, **{k: v for k, v in named.items() if v[1].intersection(held).area < v[1].area / 2}}


def on_own(spaces: dict, mine, others=()) -> dict:
    """One survey or one builder's list may name several places' grounds: this place's are those on its own built ground and
    not more on another's; all of them where no kit built it."""
    return spaces if mine.is_empty else {k: v for k, v in spaces.items() if (a := mine.intersection(v[1]).area) > 0
                                         and all(o.intersection(v[1]).area <= a for o in others)}


def _beside(place: str) -> list:
    """The built grounds of the other places taken from the same commit of the kit."""
    home = Path(__file__).resolve().parents[3] / "newworld/places"

    def of(d):
        k = json.loads((d / "place.json").read_text()).get("kit") or {}
        return k.get("branch"), k.get("namespace")
    me = of(home / place)
    return [_own_ground(d.name) for d in sorted(home.iterdir()) if me[0] and d.name != place and (d / "place.json").exists()
            and (d / "spaces/exterior/refs.jsonl").exists() and of(d) == me]


PAVED = 2.0        # metres of pavement judged with a street's cartway, each side


def _own_ground(place: str):
    """The place's own ground among a survey that holds several places: round its own built pieces."""
    import shapely as sh
    f = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces/exterior/refs.jsonl"
    q = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    at = [[r["pos"][0] / UNITS, r["pos"][1] / UNITS] for r in q if r.get("kit")]
    return sh.union_all(sh.points(at).tolist()).buffer(4.0) if at else sh.Polygon()


def drafted_spaces(place: str) -> list:
    """The spaces the place's builder names (drafted.named)."""
    from . import drafted
    return drafted.named(place)[0]


GROWS = {"tree", "plant", "groundcover"}


def grown_round(place: str, wide, folder: Path | None = None) -> list:
    """The world's own trees and plants on this ground, as rows, the ones the place's clear rows switch off left out: a
    walker in a country yard sees them as in Skyrim's, where every plant of a city is counted."""
    from tools.places import seat
    from tools.places.look.scene import cleared_ids
    f = (folder or seat.BUNDLES / f"ground.{place}") / "spaces/exterior/refs.jsonl"
    if not f.exists():
        return []
    x0, y0, x1, y1 = (v * UNITS for v in wide.bounds)
    near = [r for r in (json.loads(q) for q in f.open()) if r.get("layer") == "world" and r.get("kind") in GROWS and r.get("pos")
            and x0 <= r["pos"][0] <= x1 and y0 <= r["pos"][1] <= y1]
    c = Path(__file__).resolve().parents[3] / "newworld/places" / place / "clear.jsonl"
    off = cleared_ids(near, [json.loads(q) for q in c.read_text().splitlines() if q.strip()]) if c.exists() else set()
    return [dict(r, rot=[float(np.radians(v)) for v in r.get("rot") or (0, 0, 0)]) for r in near if r["id"] not in off]


def stood(place: str, area, ops=None, whose: list | None = None) -> tuple[list, np.ndarray, np.ndarray, list]:
    """What stands in and about a place: (the things set down, every triangle in sight, the class of each, each piece of dressing), in the world's metres.
    `ops`: a layout run's strokes not yet applied. `whose`: filled with (id, how many triangles) for each run of the triangles."""
    import shapely as sh

    from tools.places import xform
    from tools.places.draft_bundle import catalogue
    from tools.places.look import outline
    f = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces/exterior/refs.jsonl"
    rows = {r["id"]: r for r in (json.loads(x) for x in f.read_text().splitlines() if x.strip())}
    for o in ops or []:
        if o.get("op") in ("delete", "ref.remove"):
            rows.pop(o.get("id"), None)
        elif o.get("ref"):
            rows[o["ref"]["id"]] = o["ref"]
    cat, wide = catalogue(), area.buffer(REACH + 34)
    near = area.buffer(REACH + 2)
    sh.prepare(wide)
    things, walls, mark, pieces = [], [], [], []
    for r in [*rows.values(), *grown_round(place, wide)]:
        at = np.asarray(r["pos"], float) / UNITS
        if not sh.contains_xy(wide, at[0], at[1]):
            continue
        b = cat.get(r["base"]) or {}
        t = outline.model_tris(b.get("model"))
        if t is None or not len(t):
            continue
        M = np.asarray(xform.matrix(list(r["pos"]), list(r["rot"]), r.get("scale") or 1.0), float)
        w = (np.asarray(t, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / UNITS
        lo, hi = w.min(0), w.max(0)
        name, kind = re.sub(r"(_[0-9a-f]{6,})?\d*$", "", str(b.get("edid"))), b.get("kind") or r.get("kind")
        made = is_built(r, name)
        loose = (KIT_LIFE.search(name) or kind == "container") if made and kind not in ("tree", "plant") else kind in SETS_DOWN | {"tree"} and not NOT_LIFE.search(name)
        if loose and 0.08 < (hi - lo).max() < 4.5 and sh.contains_xy(near, at[0], at[1]):
            things.append(dict(name=re.sub(r"^ArgoniaKit\w+?_ARG[A-Z][a-z]{2}", "", name), mid=(lo + hi) / 2, size=hi - lo, id=r["id"], opens=kind == "container"))
        is_ = dresses(re.sub(r"^ArgoniaKit\w+?_ARG[A-Z][a-z]{2}", "", name), str(kind), (hi - lo).max(), made and kind not in ("tree", "plant"))
        if r.get("kit") and not is_ and (split := outline.leaf_split(str(b.get("model"))))[1] is not None:      # moss joined into a wall or a figure
            for n, q in enumerate(split):
                if q is not None:
                    walls.append(((q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / UNITS).reshape(-1, 3, 3).astype("f"))
                    mark.append(np.full(len(walls[-1]), n, np.int8))          # 1: plants and leaves
                    if whose is not None:
                        whose.append((r["id"], len(walls[-1])))
            continue
        if is_ or (hi - lo).max() > 0.8:
            walls.append(w.reshape(-1, 3, 3).astype("f"))
            mark.append(np.full(len(walls[-1]), class_of(name, str(kind)) if is_ else 0, np.int8))
            if whose is not None:
                whose.append((r["id"], len(walls[-1])))
            if is_:
                pieces.append((int(mark[-1][0]), (lo + hi) / 2))
    return things, np.concatenate(walls) if walls else np.zeros((0, 3, 3), "f"), np.concatenate(mark) if mark else np.zeros(0, np.int8), pieces


BAR = "Skyrim"        # whose streets ours are held to: Bethesda's own


def bar(of: str = BAR) -> dict:
    """What a ground is judged by: the middle one of the walled cities, streets and yards apart."""
    rows = [r for r in json.loads(OUT.read_text())["grounds"] if r.get("of") == of and r["city"] != "villages"]
    out = {}
    for kind, word in (("street", "streets"), ("space", "yards and squares")):
        q = [r for r in rows if r["ground"] in (word, "all of it")]
        if q:
            out[kind] = {k: round(float(np.median([r[k] for r in q])), 3) for k in ("dressed", "blank", "middle", "kinds")}
    return out


def changed(was: dict, now: dict) -> set:
    """The grounds whose filling a branch changed: the zones and the stretches of each row of outdoors.json that differs."""
    def rows(d):
        return {json.dumps(r.get("space") or r.get("zones"), sort_keys=True): r for r in d.get("spaces") or []}
    a, b = rows(was), rows(now)
    return {n for k, r in b.items() if a.get(k) != r for n in [*(r.get("zones") or []), *([r["space"]] if r.get("space") else [])]}


def changed_since(place: str, base: str) -> set:
    import subprocess
    root, f = Path(__file__).resolve().parents[3], f"newworld/places/{place}/outdoors.json"
    old = subprocess.run(["git", "-C", str(root), "show", f"{base}:{f}"], capture_output=True, text=True).stdout
    return changed(json.loads(old or "{}"), json.loads((root / f).read_text()))


# Things set down within three metres of the walked ground by doors, to 100 m2 of it, in Skyrim's five walled cities (plants
# and lamps left out), and those of them a player opens.
STOOD = {"street": dict(things=7.64, opens=1.39), "space": dict(things=8.56, opens=1.74)}


def stock_of(area, things: list) -> dict:
    """The ids that stand within three metres of a ground, and those that open."""
    import shapely as sh
    near = area.buffer(3.0)
    got = [t for t in things if sh.contains_xy(near, t["mid"][0], t["mid"][1])]
    return dict(set_down=[t["id"] for t in got], opens=[t["id"] for t in got if t.get("opens")])


def country(place: str) -> set:
    """The stretches of road through open country, by their rows: nobody's goods stand there, and Skyrim's count is its cities' streets."""
    f = Path(__file__).resolve().parents[3] / "newworld/places" / place / "outdoors.json"
    return {str(r.get("space")).lower() for r in json.loads(f.read_text()).get("spaces") or [] if r.get("country")} if f.exists() else set()


def rates(rows: list) -> dict:
    """{street, space: the things set down and the containers to 100 m2 of all of the place's ground of that kind}."""
    out = {}
    for kind in STOOD:
        q = [r for r in rows if r["kind"] == kind]
        m2 = sum(r["area"] for r in q)
        if m2:
            out[kind] = {w: round(len({i for r in q for i in r[k]}) / m2 * 100, 2) for w, k in (("things", "set_down"), ("opens", "opens"))}
    return out


BODY, FINE, ROOM = 0.3, 0.5, 6.0     # metres: a person's half width, the steps free ground is looked for by, the least ground (m2) one walks about on


def level(line: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """How high a street is beside each of these points: its line's height at the nearest of it. A stair of twelve metres
    has no one height, and a stand put at its middle's was inside the steps above or over the air below."""
    a, b = line[:-1], line[1:]
    p = np.column_stack((x, y))[:, None]
    along = b[:, :2] - a[:, :2]
    t = np.clip(((p - a[:, :2]) * along).sum(2) / np.maximum((along ** 2).sum(1), 1e-9), 0, 1)
    k = np.linalg.norm(a[:, :2] + t[..., None] * along - p, axis=2).argmin(1)
    n = np.arange(len(k))
    return a[k, 2] + t[n, k] * (b[k, 2] - a[k, 2])


def climbed(xy: np.ndarray, floor: np.ndarray, z: np.ndarray, rays) -> np.ndarray:
    """The floor under each cell, followed step by step from the middle of the ground, where its one height was taken: a great stair
    seen from that height alone was the earth beneath its upper steps (Thorn's Claims Stair, 2026-12-26)."""
    from scipy.spatial import cKDTree
    mid = np.linalg.norm(xy - xy.mean(0), axis=1)
    known = (np.abs(floor - z) < 0.6) & (mid < max(1.5, mid.min() + 0.5))
    out, tree, edge = floor.copy(), cKDTree(xy), np.flatnonzero(known)
    while len(edge):
        near = tree.query_ball_point(xy[edge], FINE * 1.5)
        frm = np.repeat(edge, [len(n) for n in near])
        to = np.concatenate([np.asarray(n, int) for n in near])
        new = ~known[to]
        to, first = np.unique(to[new], return_index=True)
        if not len(to):
            break
        frm = frm[new][first]
        eye = np.column_stack((xy[to], out[frm] + 1.0))
        d = rays.cast(eye, (0.0, 0.0, -1.0), 2.0)[0]
        ok = np.abs(d - 1.0) < 0.5          # a step up or down a person takes; a NaN or a miss is none
        out[to[ok]] = eye[ok, 2] - d[ok]
        known[to[ok]] = True
        edge = to[ok]
    return out


def look_along(at: np.ndarray) -> list | None:
    """A walker's look down a ground: from the stand at its one end to the stand at its other."""
    if len(at) < 2:
        return None
    a = at[np.linalg.norm(at - at.mean(0), axis=1).argmax()]
    b = at[np.linalg.norm(at - a, axis=1).argmax()]
    return [np.round((q + [0, 0, up]) * UNITS, 1).tolist() for q, up in ((a, 1.7), (b, 1.2))]


def walked(area, z, rays, goods) -> np.ndarray:
    """The stands of a ground, as a walking mesh has them (which is where Skyrim's are read from): where a person fits
    between the walls and goods, on ground joined to enough more of it to walk about on. The hollow of a wall, a parapet's
    top and the gap behind a stack are nobody's stand. The ground's height is what is built there, or its land. `z`: the
    ground's height, or the line of a street (level)."""
    import shapely as sh
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    x0, y0, x1, y1 = area.bounds
    x, y = (v.ravel() for v in np.meshgrid(np.arange(x0 + FINE / 2, x1, FINE), np.arange(y0 + FINE / 2, y1, FINE)))
    m = sh.contains_xy(area, x, y)
    z = level(z, x[m], y[m]) if np.ndim(z) else np.full(int(m.sum()), float(z))
    o = np.column_stack((x[m], y[m], z + 1.9))
    if not len(o):
        return o
    d = rays.cast(o, (0.0, 0.0, -1.0), 7.0)[0]
    at = np.column_stack((o[:, :2], climbed(o[:, :2], np.where(np.isfinite(d), o[:, 2] - d, z), z, rays)))
    a = np.arange(8) * np.pi / 4
    way = np.column_stack((np.cos(a), np.sin(a), np.zeros(8)))
    free = np.ones(len(at), bool)
    for h in (0.6, 1.3):
        for solid in (rays, goods):
            hit = solid.cast(np.repeat(at + [0, 0, h], 8, axis=0), np.tile(way, (len(at), 1)), BODY)[0]
            free &= ~np.isfinite(hit).reshape(-1, 8).any(1)
    at = at[free]
    if not len(at):
        return at
    pairs = np.array(sorted(cKDTree(at[:, :2]).query_pairs(FINE * 1.5)), int).reshape(-1, 2)
    pairs = pairs[np.abs(at[pairs[:, 0], 2] - at[pairs[:, 1], 2]) < 0.5]      # a step up or down a person takes
    _n, part = connected_components(coo_matrix((np.ones(len(pairs)), pairs.T), (len(at), len(at))), directed=False)
    size = np.bincount(part)
    held = size * FINE * FINE >= min(ROOM, size.max() * FINE * FINE)          # a ground that has less in all is its largest piece
    return stands(at[held[part]])


def measured(place: str, ops=None, only=None) -> list:
    """Each street stretch and open space of a place judged as Skyrim's are, barest first. `only`: these grounds alone."""
    import shapely as sh

    from tools.places.look import outline

    from .geom import Rays
    lines: dict = {}
    got = {k: v for k, v in grounds(place, lines).items() if only is None or k in only}
    if not got:
        return []
    things, tri, mark, pieces = stood(place, sh.union_all([g for _k, g, _z in got.values()]), ops)
    outline._TRIS.clear()       # what stands is in `tri` now: the models themselves are read no more
    rays, goods, first, rows = Rays(tri[mark == 0]), Rays(tri[mark > 1]), [], []
    for name, (kind, g, z) in got.items():
        at = walked(g, lines.get(name, z), rays, goods)
        first.append((name, kind, g, at, judge(at, things, rays)))
    del rays, goods         # one tree of the place at a time: the two together were half of a city's memory
    all_ = Rays(tri)
    for name, kind, g, at, said in first:
        rows.append(dict(name=name, kind=kind, area=round(g.area), look=look_along(at), **said, **looks(at, all_, mark), a_hundred=by_class(at, pieces), **stock_of(g, things)))
    return sorted((r for r in rows if r["stands"]), key=lambda r: (-r["blank"], r["dressed"]))


def place_main(argv: list) -> int:
    """The check: every street and space beside Skyrim's, and red while one is barer. `--changed <commit>`: only those
    whose row this branch changed since it, which is what a landing is held to."""
    ops = json.loads(Path(argv[argv.index("--ops") + 1]).read_text()) if "--ops" in argv else None
    rows = measured(argv[0], ops, changed_since(argv[0], argv[argv.index("--changed") + 1]) if "--changed" in argv else None)
    if not rows and "--changed" not in argv:
        raise SystemExit(f"bare: no street or space of {argv[0]} was found to measure (its kit's survey, or the draft it was taken in from, is not on this machine)")
    b = bar() if OUT.exists() else None
    if "--out" in argv:
        Path(argv[argv.index("--out") + 1]).write_text(json.dumps(rows, indent=1))
    under = []
    for r in rows:
        bad = bool(b) and (r["dressed"] < b[r["kind"]]["dressed"] or r["blank"] > b[r["kind"]]["blank"])
        under += [r["name"]] * bad
        print(f"{'BARE ' if bad else '     '}{r['name']:<24}{r['kind']:<7}{r['area']:>5} m2  blank looks {r['blank']:.0%}  dressed {r['dressed']:.1%}  things {r['low']}/{r['middle']}/{r['high']}  "
              f"kinds {r['kinds']}  bare way {r['bare_run']} m  things {r['things']} ({r['a_hundred_m2']} per 100 m2)")
    print(f"{place_said(rows, under)}; {BAR}'s: {b}")
    got = rates([r for r in rows if r["name"].lower() not in country(argv[0])])
    print("set down, to 100 m2: " + "; ".join(f"{k} {v['things']} things (Skyrim {STOOD[k]['things']}), {v['opens']} that open (Skyrim {STOOD[k]['opens']})" for k, v in got.items()))
    if "--changed" not in argv:
        standing(argv[0], len(rows) - len(under), len(rows), "with the strokes of " + argv[argv.index("--ops") + 1] if "--ops" in argv else "as the place's files stand", got)
    return 1 if under else 0


def standing(place: str, ok: int, of: int, what: str, rate: dict | None = None, f: Path | None = None) -> None:
    """The place's count of spaces at the bar, where the work page's chart reads it: ~/.argonia/state/outdoor-spaces.json."""
    import os
    import time
    f = f or Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / "outdoor-spaces.json"
    had = json.loads(f.read_text()) if f.exists() else {}
    had[place] = {"place": place, "at_the_bar": ok, "total": of, "what": what, "to_100_m2": rate or {}, "when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    new = f.with_suffix(f".{os.getpid()}")
    new.write_text(json.dumps(had, indent=1) + "\n")
    new.replace(f)


def place_said(rows: list, under: list) -> str:
    ok = sum(r["area"] for r in rows if r["name"] not in under)
    return f"{len(under)} of {len(rows)} barer than the bar; {ok / max(sum(r['area'] for r in rows), 1):.0%} of the ground is dressed"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skyrim", choices=("cities", "villages"))
    ap.add_argument("--over", default="", help="a mod's plugin laid over the game's file; its rows are written under its own name")
    a = ap.parse_args()
    if a.skyrim:
        had = json.loads(OUT.read_text())["grounds"] if OUT.exists() else []
        what = Path(a.over).stem if a.over else "Skyrim"
        new = [dict(of=what, **r) for r in skyrim(a.skyrim == "villages", a.over)]
        rows = [r for r in had if r.get("of") and (r["of"], r["city"] == "villages") != (what, a.skyrim == "villages")] + new
        OUT.write_text(json.dumps(dict(unit=f"things a walker sees within {REACH:.0f} m of each step; dressed, blank: looks {WIDE} degrees wide, {FAR:.0f} m deep", grounds=rows), indent=1) + "\n")
    sys.exit(0)
