"""Build the new world's database from its sources, whole and deterministically.

Sources (all committed):
- `newworld/sources/key.json` — the map key and the lookups;
- the extraction: `out/newworld/symbols.json` (tools/newworld/consolidate.py), `out/newworld/cell_region.json`
  (regions.py), the rasters (raster.py), `out/newworld/roads.json` and `borders.json` (roads.py), the terrain build and
  the classified water; in a clone with no `out/newworld`, their small copies (tools/newworld/made.py);
- the research: `newworld/sources/research/cultures.json`, `regions/*.json` and `places/*.json`
  (written by the research passes; each record names the id it fills);
- the danger bands, derived by tools/newworld/danger.py (cells) and place_danger.py (places, with the owner's
  overrules in `newworld/sources/danger/owner.json`) from all of the above;
- the stocking scale, each place's wealth, its people, goods and stock (`newworld/sources/stock/`,
  `newworld/sources/people/`; tools/newworld/stockdb.py, which also reloads those tables alone);
- what is owed across places (`newworld/sources/ties/ties.jsonl`; tools/newworld/tiesdb.py);
- how each culture, region, ruin kind and overriding place builds (`newworld/sources/styles/building_styles.jsonl`;
  tools/newworld/stylesdb.py);
- how well each town-like place suits a wave function collapse block generator
  (`newworld/sources/wfc/wfc_suitability.jsonl`; tools/newworld/wfcdb.py).

The tables in `newworld/story/data/db/` are this build's output: rerunning rewrites them whole, so a change is made
in a source and rebuilt, never in a table.

    python3 -m tools.newworld.build_db            # build and check (foreign keys, every place filled)
"""
from __future__ import annotations

import glob
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

from tools.argonia_world import db
from tools.newworld import atmosphere
from tools.newworld import build_keep
from tools.newworld import danger
from tools.newworld import discovery
from tools.newworld.made import made
from tools.newworld import flora
from tools.newworld import needsdb
from tools.newworld import frame as f
from tools.newworld import place_danger
from tools.newworld import place_law
from tools.newworld import stockdb
from tools.newworld import place_record, stylesdb
from tools.newworld import tiesdb
from tools.newworld import wealth
from tools.newworld import wfcdb
from tools.newworld.water_db import terrain_and_water
from tools.newworld import travel
from tools.newworld.regions import REGIONS

SRC = f.ROOT / "sources"
RESEARCH = SRC / "research"

# The cultures, by the glyph fill and square tint the map gives their places (measured, tools/newworld/consolidate.py).
# Names and identities come from the research (research/cultures.json); the ids name the colour.
CULTURE_COLOURS = [
    ("forest-green", (15, 79, 17), (119, 139, 97)),
    ("crimson-red", (237, 41, 57), (230, 120, 117)),
    ("rust", (180, 55, 0), (201, 127, 88)),
    ("rose", (255, 142, 151), (239, 171, 164)),
    ("stone-grey", (114, 108, 92), (168, 154, 134)),
    ("pale-green", (172, 225, 175), (197, 212, 176)),
    ("oxblood", (112, 11, 17), (167, 105, 97)),
    ("steel-blue", (123, 152, 196), (173, 176, 186)),
    ("jade", (0, 220, 127), (111, 210, 152)),
    ("plum", (105, 6, 128), (164, 103, 152)),
    ("umber", (67, 45, 45), (145, 122, 111)),
    ("sky-blue", (86, 219, 255), (154, 209, 216)),
    ("lime", (213, 250, 47), (218, 225, 112)),
    ("indigo", (47, 6, 128), (135, 103, 152)),
    ("olive", (94, 107, 0), (158, 156, 110)),
    ("magenta", (207, 37, 213), (215, 118, 195)),
    ("pearl", (233, 234, 236), (155, 148, 154)),
    ("gold", (220, 195, 115), (221, 197, 144)),
]

SHAPE_TIER = {"ringed-octagon": "metropolis", "heptagon": "large-city", "octagon": "large-city",
              "hexagon": "small-city", "pentagon": "town", "square": "village", "concentric-square": "village",
              "triangle": "outpost", "dot": "minor"}
TIER_KIND = {"metropolis": "city", "large-city": "city", "small-city": "city", "town": "town", "village": "village",
             "outpost": "outpost", "minor": "outpost"}
LABEL_KIND = [  # a settlement glyph's label decides its kind before its tier does
    (r"^fort |keep$", "fort"), (r"prison", "prison"), (r"^\[estate\]", "estate"), (r"^\[farm\]", "farm"),
    (r"^\[homestead\]", "homestead"), (r"^\[logging camp\]", "logging-camp"), (r"^\[quarry\]", "quarry"),
    (r"^\[mine\]", "mine"), (r"lighthouse", "lighthouse"), (r"ferry", "ferry"), (r"station$", "station"),
    (r"belvedere", "belvedere"), (r"^\[outpost\]", "outpost"),
]


def hexrgb(c) -> str:
    return "#%02x%02x%02x" % tuple(int(v) for v in c)


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def concentric(s: dict) -> bool:
    t = " ".join(str(s.get(k) or "") for k in ("note", "shape")).lower()
    return any(w in t for w in ("concentric", "ringed", "inner ring", "within square"))


def icon_symbol(s: dict) -> str:
    """The icon's family from the reader's name for it; the look-alike ruin families (named Direnni, Aldmer, Breton
    castle, green or brown by different readers) are told apart by the icon's measured colour: white glow is the
    Ayleid tree, dark timber the stilt hall, olive turf the Lilmothiit dome."""
    name = (s.get("icon") or "").lower()
    label = (s.get("label") or "").lower()
    c = s.get("icon_rgb") or [0, 0, 0]
    if name.startswith("mine") or "pick" in name:
        return "icon.mine"
    if name.startswith("camp"):
        return "icon.camp"
    if name.startswith("cave"):
        return "icon.cave"
    if name.startswith("landmark"):
        return "icon.landmark"
    if name.startswith("shipwreck"):
        return "icon.shipwreck"
    if any(w in name for w in ("spired", "spiky")):
        return "icon.sunken-ruin"
    if any(w in name for w in ("purple", "indigo")) and "brown" not in name:
        return "icon.velothi-ruin"
    if label.startswith("fort ") or label.endswith("keep") or "banner" in name:
        return "icon.imperial-keep"
    if any(w in name for w in ("empire", "yellow tower", "brown tower")):
        return "icon.imperial-ruin"
    if any(w in name for w in ("nord fortress", "breton crypt", "other ruin", "grey castle", "grey keep")):
        return "icon.kothringi-ruin"
    if any(w in name for w in ("white tree", "trident", "glowing", "aldmer", "direnni", "green dom", "breton castle",
                               "brown multi", "dark brown", "stilted", "brown castle")):
        if s.get("glow_share", 0) > 0.12:
            return "icon.ayleid-ruin"
        timber = c[0] > c[1] >= c[2] and c[0] - c[2] > 18 and c[0] < 110
        return "icon.abandoned-village" if timber else "icon.lilmothiit-ruin"
    raise ValueError(f"icon not classified: {s.get('icon')!r} at {s.get('cell')}")


def settlement_symbol(s: dict) -> tuple[str, str]:
    tier = SHAPE_TIER[s["shape"]]
    seat = concentric(s) and tier in ("small-city", "town", "village")
    return (f"settlement.{tier}-seat" if seat else f"settlement.{tier}"), tier


def culture_of(s: dict, settled: list[tuple[np.ndarray, str]]) -> str | None:
    """A settlement glyph's culture: the culture whose fill (or square tint, when measured) is nearest. A minor
    location's dot is too small to carry its colour reliably: it takes a colour only on a tight match, else the
    culture of the nearest larger settlement."""
    fill = np.array(s.get("fill_rgb") or [0, 0, 0])
    tint = np.array(s["tint_rgb"]) if s.get("tint_rgb") else None

    def dist(c):
        d = np.abs(np.array(c[1]) - fill).sum()
        if tint is not None:
            d = min(d, np.abs(np.array(c[2]) - tint).sum() + 40)
        return d
    best = min(CULTURE_COLOURS, key=dist)
    if dist(best) < (40 if s.get("shape") == "dot" else 90):
        return best[0]
    p = np.array([s["px"], s["py"]])
    near = min(settled, key=lambda t: np.hypot(*(t[0] - p))) if settled else None
    return near[1] if near else None


def load_json_dir(pattern: str) -> list[dict]:
    out = []
    for p in sorted(glob.glob(str(pattern))):
        d = json.loads(Path(p).read_text())
        out += d if isinstance(d, list) else d.get("records", [d])
    return out


def place_rows(syms: list[dict], places_r: dict[str, dict], key: dict) -> list[dict]:
    """The places' rows before their columns: each map mark with its id, then each research record's `at` (a place
    the map does not mark, or one moved off its mark, which keeps the mark's id and stands at its `at` alone)."""
    rows, seen = [], Counter()
    settled = []
    for s in syms:
        if s.get("glyph") == "settlement" and s.get("shape") != "dot":
            c = culture_of(s, [])
            settled.append((np.array([s["px"], s["py"]]), c))
    for s in syms:
        label = s.get("label")
        if s.get("glyph") == "settlement":
            sym, tier = settlement_symbol(s)
            kind = next((k for pat, k in LABEL_KIND if label and re.search(pat, label.lower())), TIER_KIND[tier])
            if kind == "outpost" and tier == "outpost" and label and not label.startswith("["):
                kind = "hamlet"
            culture = culture_of(s, settled)
        else:
            sym = icon_symbol(s)
            kind = next(k["place_kind_id"] for k in key["symbol"] if k["id"] == sym)
            if sym == "icon.camp" and label and any(w_ in label.lower() for w_ in ("pirate", "smuggler")):
                kind = "outlaw-camp"
            if sym == "icon.landmark" and label == "[Peak]":
                kind = "peak"
            culture = None
        cx, cy = f.px_to_cell(s["px"], s["py"])
        named = label and not label.startswith("[")
        base = slug(label) if named else "{}-{}-{}".format(kind, *f.source_map_cell(cx, cy)).replace("--", "-m")  # the map's own cell
        seen[base] += 1
        pid = base if seen[base] == 1 else f"{base}-{seen[base]}"
        if places_r.get(pid, {}).get("at"):
            continue    # moved off its mark: its record's `at` places it, under the same id (below)
        wx, wy = f.px_to_world(s["px"], s["py"])
        rows.append({"id": pid, "s": s, "sym": sym, "kind": kind, "culture": culture, "cell": (cx, cy),
                     "label": label, "named": named, "world": (wx, wy)})
    # places of ours the map does not mark (research/places/added.json) and places moved off their mark (any research
    # record with an `at`), each at its own `at`, after the map's
    for r in places_r.values():
        at = r.get("at")
        if at:
            rows.append({"id": r["id"], "s": {"px": at["px"], "py": at["py"], "sure": True}, "sym": at["symbol_id"],
                         "kind": at["place_kind_id"], "culture": at.get("culture_id"),
                         "cell": (at["cell_x"], at["cell_y"]), "label": None, "named": True,
                         "world": (at["world_x"], at["world_y"])})
    return rows


def region_hexes(boxes: dict[str, list]) -> dict[str, str]:
    """Each region's tint on the region map: the median over its cells' plain ground, kept by the two maps and the
    cells' boxes."""
    def make():
        # the two maps kept as bytes, each cell's box widened to int when read: whole maps as int were 0.48 GB of the 1.0 GB peak
        g = np.asarray(Image.open(f.REGION_MAP).convert("RGB"))
        a = np.asarray(Image.open(f.BASE_MAP).convert("RGB"))
        out = {}
        for rid, bs in boxes.items():
            cols = []
            for l, t, rr, b in bs:
                A, G = a[t:b, l:rr].astype(int), g[t:b, l:rr].astype(int)
                plain = (np.abs(A - (216, 193, 177)).sum(-1) < 20)
                if plain.any():
                    cols.append(np.median(G[plain], 0))
            if not cols:
                cols = [np.median(g[t:b, l:rr].astype(int).reshape(-1, 3), 0) for l, t, rr, b in bs]
            out[rid] = hexrgb(np.median(cols, 0))
        return out
    plain_boxes = {rid: [[int(v) for v in b] for b in bs] for rid, bs in boxes.items()}
    return build_keep.kept("region-hex", [f.REGION_MAP, f.BASE_MAP, plain_boxes, build_keep.version("numpy"),
                                          build_keep.code("tools.newworld.build_db", "region_hexes")], make, keep=8)


def land_shares(water: np.ndarray, boxes: list) -> list[float]:
    """Each cell box's share of land on the map carried past its edge (terrain_beyond), kept by the water raster and
    the boxes: the raster and the cells are the province's fixed base, and carrying it is most of a whole build."""
    def make():
        from tools.newworld import terrain_beyond as tb
        water_ext, pad = tb.extend_water(water)
        return [round(tb.cell_land_share(water_ext, pad, b), 3) for b in boxes]
    return build_keep.kept("land-share", [hashlib.sha256(np.packbits(water).tobytes()).hexdigest(), list(water.shape),
                                          [[int(v) for v in b] for b in boxes], build_keep.version("numpy"),
                                          build_keep.version("scipy"),
                                          build_keep.code("tools.newworld.terrain_beyond", "extend_water", "cell_land_share")],
                           make, keep=8)


def build(derive_wealth: bool = False) -> db.World:
    """`derive_wealth`: each place's wealth derived and written (place_wealth.json) before the tables that read it, so
    one pass leaves tables and wealth level (tools/newworld/refresh.py)."""
    key = json.loads((SRC / "key.json").read_text())
    syms = json.loads(made("symbols.json").read_text())
    cell_region = {tuple(map(int, k.split(","))): v for k, v in json.loads(made("cell_region.json").read_text()).items()}
    water = np.asarray(Image.open(made("raster/water.png")).convert("L")) > 127

    root = f.ROOT
    dbdir = root / "story" / "data" / "db"
    dbdir.mkdir(parents=True, exist_ok=True)
    # begun from no rows at all, the tables on disk left whole until `save` has written every new one beside them: a
    # build that fails, or is still running, deletes nothing (127 tables were left deleted, 2026-12-23)
    w = db.load(root, db_dir=dbdir / "none")

    for table in ("statement_tier", "settlement_tier", "place_kind", "symbol", "road_class", "danger_band",
                  "terrain_need", "note_aspect", "water_kind", "disposition", "law"):
        w.insert_many(table, key[table])
    give_kinds = load_give_kinds()
    w.insert_many("give_kind", give_kinds)
    give_kinds = {k["id"]: k for k in give_kinds}

    sources: dict[str, dict] = {}

    def source(kind: str, title: str, locator: str | None = None, url: str | None = None) -> str:
        sid = slug(f"{kind}-{locator or title}")[:80]
        sources.setdefault(sid, {"id": sid, "kind": kind, "title": title, "locator": locator, "url": url})
        return sid

    source("map", "Project Tamriel: Black Marsh map", "newworld/sources/maps/PT3-map-Black_Marsh.png",
           "https://en.uesp.net/wiki/File:PT3-map-Black_Marsh.png")

    w.insert_many("map_source", [
        {"id": "pt3-black-marsh", "title": "Project Tamriel: Black Marsh (created March 2022)",
         "file": "newworld/sources/maps/PT3-map-Black_Marsh.png",
         "url": "https://en.uesp.net/wiki/File:PT3-map-Black_Marsh.png", "licence": "Public domain",
         "width_px": f.WIDTH_PX, "height_px": f.HEIGHT_PX,
         "about": "Places, roads, water, borders and the cell grid with its rulers."},
        {"id": "pt3-black-marsh-regions", "title": "Project Tamriel: Black Marsh regions",
         "file": "newworld/sources/maps/PT3-map-Black_Marsh_Regions.png",
         "url": "https://en.uesp.net/wiki/File:PT3-map-Black_Marsh_Regions.png", "licence": "Public domain",
         "width_px": f.WIDTH_PX, "height_px": f.HEIGHT_PX,
         "about": "The same map with each region's cells tinted one colour and its name printed."},
        {"id": "pt3-key-hammerfell-high-rock", "title": "Project Tamriel: key of the Hammerfell and High Rock map",
         "file": "newworld/sources/maps/PT3-key-Hammerfell-High-Rock.png",
         "url": "https://en.uesp.net/wiki/Category:Project_Tamriel-Map_Images", "licence": "Public domain",
         "width_px": 590, "height_px": 868,
         "about": "The icon key and settlement tiers the Black Marsh map shares."},
    ])
    w.insert("map_frame", id="pt3", px_per_cell=f.PX_PER_CELL, cell_x0_px=f.X0_PX, cell_y0_px=f.Y0_PX,
             cell_units=f.CELL_UNITS, units_per_metre=f.UNITS_PER_METRE,
             about="Grid lines every 40 px from the image edge; the rulers print the absolute value of negative "
                   "coordinates. One map cell is one Morrowind cell (8192 units, two Skyrim cells a side); one "
                   "pixel is 204.8 units, 2.93 m.")

    # research
    cultures_r = {r["id"]: r for r in load_json_dir(RESEARCH / "cultures.json")}
    regions_r = {r["id"]: r for r in load_json_dir(RESEARCH / "regions" / "*.json")}
    places_r = {r["id"]: r for r in load_json_dir(RESEARCH / "places" / "*.json")}

    for cid, fill, tint in CULTURE_COLOURS:
        r = cultures_r.get(cid, {})
        w.insert("culture", id=cid, name=r.get("name", f"({cid} culture, unresearched)"), tint_hex=hexrgb(tint),
                 glyph_hex=hexrgb(fill), people=r.get("people", "unresearched"), about=r.get("about", "unresearched"),
                 why=r.get("why", "unresearched"), statement_tier_id=r.get("statement_tier_id", "EXTRAPOLATED"))

    # regions
    by_region = defaultdict(list)
    xs_on, ys_on = f.cell_range()
    for c, r in cell_region.items():
        if c[0] in xs_on and c[1] in ys_on:      # a cell past the picture has no map pixels to read a colour from
            by_region[r].append(c)
    region_cols = ("summary", "landform", "elevation_floor_m", "elevation_summit_m", "roughness_m", "cliff_share",
                   "wetness", "biome", "climate", "culture_id", "danger_band_id", "statement_tier_id")
    hexes = region_hexes({rid: [f.cell_px_box(*c) for c in by_region[rid]] for rid, *_ in REGIONS})
    for rid, name, label, px, py, kind in REGIONS:
        r = regions_r.get(rid, {})
        w.insert("region", id=rid, name=name, map_label=label, kind=kind, map_hex=hexes[rid],
                 label_px=px, label_py=py, **{k: r.get(k) for k in region_cols})
        write_notes(w, "region", rid, r, source)

    # cells (their danger bands are set by danger.py once places and roads are in); margin cells are border scenery
    margin = {tuple(c) for c in json.loads(made("margin_cells.json").read_text())}
    # land share on the map carried past its edge (terrain_beyond), so a cell past the picture reads what the
    # terrain build lays there
    cells = sorted(cell_region.items())
    shares = land_shares(water, [f.cell_px_box(x, y) for (x, y), _ in cells])
    for ((x, y), rid), land in zip(cells, shares):
        w.insert("cell", x=x, y=y, region_id=rid, land_share=land, margin=int((x, y) in margin))

    # places
    rows = place_rows(syms, places_r, key)
    place_cols = ("status", "held_by", "population", "footprint_radius_m", "siting", "danger_band_id", "importance",
                  "summary", "lore_page", "statement_tier_id")
    astray: list[str] = []
    for p in rows:  # population is the record's own; a source's people never replace it (0040)
        s, r = p["s"], places_r.get(p["id"], {})
        cx, cy = p["cell"]
        region = cell_region.get((cx, cy)) or nearest_region(cell_region, cx, cy)
        name = r.get("name") or (title(p["label"]) if p["named"] else
                                 f"Unnamed {next(k['label'] for k in key['place_kind'] if k['id'] == p['kind']).lower()}")
        x, y = water_pixel(s["px"], s["py"])
        w.insert("place", id=p["id"], name=name, map_label=p["label"], symbol_id=r.get("symbol_id", p["sym"]),
                 place_kind_id=r.get("place_kind_id", p["kind"]), culture_id=r.get("culture_id", p["culture"]),
                 region_id=region, cell_x=cx, cell_y=cy, px=s["px"], py=s["py"], world_x=round(p["world"][0], 1),
                 world_y=round(p["world"][1], 1), on_water=bool(water[y, x]), read_sure=bool(s.get("sure", True)),
                 **{k: r.get(k) for k in place_cols} | {"held_by": place_record.held_by(r), "population": place_record.population(r)})
        for al in r.get("aliases", []):
            src = al.get("source")
            w.insert("place_alias", place_id=p["id"], alias=al["alias"],
                     source_id=source(src["kind"], src["title"], src.get("locator"), src.get("url")) if src else None)
        write_notes(w, "place", p["id"], r, source)
        w.insert_many("place_influence", place_influences(p["id"], r))
        st, stp = place_state(p["id"], r)
        w.insert_many("place_state", st)
        w.insert_many("place_state_person", stp)
        gives = place_gives(p["id"], r, give_kinds)
        folk = f.ROOT / "places" / p["id"] / "people.jsonl"
        if folk.exists():
            astray += services_astray(p["id"], gives, [json.loads(x) for x in folk.read_text().splitlines() if x.strip()])
        w.insert_many("place_give", gives)
        for need in r.get("terrain_needs", []):
            w.insert("place_terrain_need", place_id=p["id"], terrain_need_id=need["id"], radius_m=need["radius_m"],
                     facing_deg=need.get("facing_deg"), why=need["why"])
        write_record(w, p["id"], r, source)

    w.insert_many("place_role", discovery.rows(places_r, list(w.rows("place"))))

    if astray:
        raise SystemExit("a record's gives and its people disagree\n" + "\n".join(astray))
    roads_and_borders(w)
    danger.assign(w)
    terrain_and_water(w)
    flora.build(w)
    load_travel(w)
    place_danger.assign(w)
    place_law.assign(w)
    atmosphere.load(w)
    w.insert_many("source", sorted(sources.values(), key=lambda r: r["id"]))
    if derive_wealth:
        wealth.write(wealth.derive(w))
    stockdb.load(w)
    needsdb.load(w)
    tiesdb.load(w)
    stylesdb.load(w)
    wfcdb.load(w)
    source_match(w)
    save_whole(w)
    return w


def save_whole(w: db.World) -> list[str]:
    """Every table of the schema written back, a table with no rows as its empty file: a table another phase fills later keeps its place in the repository."""
    unsigned_zeros(w)
    names = w.save(sorted(w.tables))
    for p in (w.root / db.DB_DIR).glob("*.jsonl"):   # a table the schema has dropped
        if p.stem not in w.tables:
            p.unlink()
    return names


def unsigned_zeros(w: db.World) -> None:
    """Every -0.0 made 0.0: SQLite 3.45 and 3.53 give a stored -0.0 back as 0.0 and 3.55 gives it back as it was, so
    a source's -0.0 (flora/bases.json holds 22) made another table on another machine."""
    w._begin()
    for t in w.tables.values():
        for c in t.columns:
            if c.type == "REAL":
                w.con.execute(f'UPDATE "{t.name}" SET "{c.name}" = 0.0 WHERE "{c.name}" = 0.0')


GIVE_KINDS = RESEARCH / "give_kinds.json"
SETTINGS = ("interior", "provoked", "nearby")   # where a settlement's fight lives (place-research, keep a settlement to itself)
SPOT = ("spot", "bearing_deg", "distance_m")    # where a nearby fight stands, outside the settlement's extent
REWARD_FOR = {"combat-foes": ("boss-chest", "treasure", "gold-hoard", "unique-item"),
              "combat-boss": ("boss-chest", "gold-hoard", "unique-item"),
              "combat-creature": ("boss-chest", "treasure", "gold-hoard", "unique-item")}


def load_give_kinds(path: Path = GIVE_KINDS) -> list[dict]:
    kinds = json.loads(path.read_text())["kinds"]
    ids = [k["id"] for k in kinds]
    if len(ids) != len(set(ids)):
        raise ValueError("give_kinds.json: duplicate id")
    return kinds


def place_gives(pid: str, r: dict, kinds: dict[str, dict]) -> list[dict]:
    """A place record's gives as place_give rows. Rejects an unknown kind, an empty detail, and a combat give whose
    reward is not a loot give the same place also lists (combat is always paired with its reward)."""
    gives = r.get("gives") or []
    listed = {g.get("kind") for g in gives}
    rows = []
    for i, g in enumerate(gives):
        kind = g.get("kind")
        if kind not in kinds:
            raise ValueError(f"{pid}: give {i}: unknown kind {kind!r}")
        if not (g.get("detail") or "").strip():
            raise ValueError(f"{pid}: give {i} ({kind}): no detail")
        reward = g.get("reward")
        if kinds[kind]["group"] == "combat":
            if reward not in REWARD_FOR.get(kind, ()):
                raise ValueError(f"{pid}: give {i} ({kind}): reward must be one of {REWARD_FOR.get(kind)}, got {reward!r}")
            if reward not in listed:
                raise ValueError(f"{pid}: give {i} ({kind}): its reward {reward!r} is not among the place's gives")
        elif reward is not None:
            raise ValueError(f"{pid}: give {i} ({kind}): only a combat give names a reward")
        count = int(g.get("count", 1))
        if count < 1:
            raise ValueError(f"{pid}: give {i} ({kind}): count must be at least 1")
        setting = g.get("setting")
        group = kinds[kind]["group"]
        if setting is not None and setting not in SETTINGS:
            raise ValueError(f"{pid}: give {i} ({kind}): setting {setting!r} is not one of {SETTINGS}")
        if setting is not None and group != "combat" and not (setting == "nearby" and group == "loot"):
            raise ValueError(f"{pid}: give {i} ({kind}): only a combat give, or the loot of a nearby fight, names a setting")
        spot = {k: g.get(k) for k in SPOT}
        wants = setting == "nearby" and group == "combat"
        if wants and not all(spot.values()):
            raise ValueError(f"{pid}: give {i} ({kind}): a nearby fight names its spot, bearing_deg and distance_m")
        if not wants and any(v is not None for v in spot.values()):
            raise ValueError(f"{pid}: give {i} ({kind}): only a nearby fight names a spot")
        rows.append({"place_id": pid, "seq": i, "give_kind_id": kind, "detail": g["detail"].strip(), "count": count,
                     "reward_kind_id": reward, "setting": setting, **spot})
    return rows


INFLUENCE_ROLES = ("state", "governs", "guards", "hall", "presence")


def services_astray(pid: str, gives: list[dict], people: list[dict]) -> list[str]:
    """Each service in a place's people.jsonl whose `seq` points at no give of its own kind in the record: the place
    cannot be planned (its trader has no chest), so a record whose gives are listed anew is refused until its people
    follow it."""
    kinds = {g["seq"]: g["give_kind_id"] for g in gives}
    return [f"{pid}: {p['id']} serves give {s['seq']} as {s['kind']}, but the record's give {s['seq']} is "
            f"{kinds.get(s['seq'], 'not there')}: set `seq` in newworld/places/{pid}/people.jsonl and `give_seq` in "
            f"newworld/sources/stock/places/{pid}.json to the record's order (place-research, step 8)"
            for p in people for s in p.get("services") or [] if "seq" in s and kinds.get(s["seq"]) != s["kind"]]


def place_influences(pid: str, r: dict) -> list[dict]:
    """Rows of `place_influence` from a research record's `influences`: who has a hand in the place, each with its
    role, plain words, the spaces it runs (a hall, a quarter), its tier and its source. 'none' is a body only as the
    one who governs (nobody runs the place)."""
    rows = []
    for i, inf in enumerate(r.get("influences") or []):
        faction, role = (inf.get("faction") or "").strip(), inf.get("role")
        if not faction:
            raise ValueError(f"{pid}: influence {i}: no faction")
        if role not in INFLUENCE_ROLES:
            raise ValueError(f"{pid}: influence {i}: role {role!r} is not one of {INFLUENCE_ROLES}")
        if faction == "none" and role != "governs":
            raise ValueError(f"{pid}: influence {i}: 'none' only governs (nobody runs the place)")
        if not (inf.get("what") or "").strip() or not (inf.get("source") or "").strip():
            raise ValueError(f"{pid}: influence {i} ({faction}): plain words (what) and a source are required")
        spaces = inf.get("spaces") or []
        if role == "hall" and not spaces:
            raise ValueError(f"{pid}: influence {i} ({faction}): a hall names its spaces")
        rows.append({"place_id": pid, "ord": i, "faction": faction, "role": role, "what": inf["what"].strip(),
                     "spaces": " ".join(spaces) or None, "statement_tier_id": inf.get("tier", "EXTRAPOLATED"),
                     "source": inf["source"].strip()})
    return rows


STATE_BODIES = ("xeech-leel", "toh-reel-ka")


def place_state(pid: str, r: dict) -> tuple[list[dict], list[dict]]:
    """Rows of `place_state` and `place_state_person` from a research record's `the_state`: for each of the ruling
    party and its secret order, what it is at the place (prose, hooks, tier, source) and the people it puts there."""
    rows, people = [], []
    for body, e in (r.get("the_state") or {}).items():
        if body not in STATE_BODIES:
            raise ValueError(f"{pid}: the_state {body!r} is not one of {STATE_BODIES}")
        if not (e.get("text") or "").strip() or not (e.get("source") or "").strip():
            raise ValueError(f"{pid}: the_state {body}: text and source are required")
        rows.append({"place_id": pid, "body": body, "text": e["text"].strip(), "hooks": (e.get("hooks") or "").strip()
                     or None, "statement_tier_id": e.get("tier", "EXTRAPOLATED"), "source": e["source"].strip()})
        for who in e.get("people") or []:
            if not all((who.get(k) or "").strip() for k in ("name", "job", "trade")):
                raise ValueError(f"{pid}: the_state {body}: a person needs name, job and trade")
            people.append({"place_id": pid, "body": body, "name": who["name"].strip(), "job": who["job"].strip(),
                           "trade": who["trade"].strip(), "household": who.get("household")})
    return rows, people


def write_record(w: db.World, pid: str, r: dict, source) -> None:
    """The place's lore, its name's origin, its design and what the quests need of it (docs/design/place-record.md)."""
    for i, e in enumerate(r.get("lore") or []):
        s = e.get("source")
        w.insert("place_lore", place_id=pid, seq=i, locator=e.get("section"), rests=e.get("rests"),
                 source_id=source(s["kind"], s["title"], s.get("locator"), s.get("url")) if s else None)
    if nf := r.get("name_from"):
        w.insert("place_name", place_id=pid, origin=nf["from"], given_by=nf.get("by"), pattern=nf.get("like"),
                 **{k: nf.get(k) for k in ("tweak", "source", "language", "means")})
        w.insert_many("place_name_word", [{"place_id": pid, "seq": i, "language": x.get("language"), **{k: x[k] for k in ("word", "means", "source")}}
                                          for i, x in enumerate(nf.get("words") or [])])
    m = r.get("made") or {}
    if m or r.get("what"):
        w.insert("place_design", place_id=pid, what=r.get("what"), under_scale=r.get("under"),
                 give_seq=next((i for i, g in enumerate(r.get("gives") or []) if g.get("sharp")), None),
                 **{k: m.get(k) for k in ("method", "family", "shape", "crown", "outline", "materials", "interiors", "source_note", "brief")})
    w.insert_many("place_kit", [{"place_id": pid, "seq": i, "kit_id": k["kit"], "part": k.get("part")} for i, k in enumerate(m.get("kits") or [])])
    made = [("piece", x, None) for x in m.get("pieces") or []] + [("block", b["what"], b.get("example")) for b in m.get("blocks") or []]
    w.insert_many("place_piece", [{"place_id": pid, "seq": i, "kind": k, "piece": x, "example": e} for i, (k, x, e) in enumerate(made)])
    for i, q in enumerate(r.get("quest_needs") or []):
        w.insert("place_quest_need", place_id=pid, seq=i, needs=q["needs"])
        w.insert_many("place_quest_asker", [{"place_id": pid, "seq": i, "asked_by": a} for a in dict.fromkeys(q["asked_by"])])


def write_notes(w: db.World, kind: str, rid: str, r: dict, source) -> None:
    for n in r.get("notes", []):
        a = w.get("note_aspect", n["aspect"])
        if a is None or a.applies_to not in (kind, "both"):
            raise ValueError(f"{rid}: note aspect {n['aspect']!r} does not apply to a {kind}")
        w.insert(f"{kind}_note", **{f"{kind}_id": rid}, aspect_id=n["aspect"], text=n["text"],
                 statement_tier_id=n["tier"])
        for s in n.get("sources", []):
            sid = source(s["kind"], s["title"], s.get("locator"), s.get("url"))
            key = (rid, n["aspect"], sid)
            if key in _note_sources:
                continue
            _note_sources.add(key)
            w.insert(f"{kind}_note_source", **{f"{kind}_id": rid}, aspect_id=n["aspect"], source_id=sid,
                     locator=s.get("section"))


_note_sources: set = set()


def title(label: str) -> str:
    return label if label != label.upper() else "-".join(p.capitalize() for p in label.split("-")).title() \
        if " " in label else "-".join(p.capitalize() for p in label.lower().split("-"))


def nearest_region(cell_region: dict, cx: int, cy: int) -> str:
    return min(cell_region.items(), key=lambda kv: math.dist(kv[0], (cx, cy)))[1]


def load_travel(w: db.World) -> None:
    """The travel network, measured on the classified water. `travel` opens the raster and its rows under `frame.OUT`,
    and the cells by region (which isle a place is on) under `worldspaces.ROOT`, so for this one call each is the folder
    `made` finds them in. The rows and the database's bodies number the raster: all are of one making or none is read."""
    from tools.newworld import worldspaces      # read here alone, as travel reads it
    png, rows, cells = made("water_classified.png"), made("water_classified.json"), made("cell_region.json")
    if png.parent != rows.parent or (png.parent != f.OUT and (f.OUT / "water_bodies.json").exists()):
        raise SystemExit(f"{f.OUT} holds a part of this machine's water and not all of it (water_bodies.json, "
                         "water_classified.png, water_classified.json): the travel routes are never measured on a small "
                         "copy beside it; finish the water step (`python -m tools.newworld.water_kinds --png`)")
    was = f.OUT, worldspaces.ROOT
    f.OUT, worldspaces.ROOT = png.parent, cells.parent
    try:
        travel.load(w)
    finally:
        f.OUT, worldspaces.ROOT = was


def roads_and_borders(w: db.World) -> None:
    """Roads and borders from roads.py's output."""
    water = np.asarray(Image.open(made("raster/water.png")).convert("L")) > 127
    rd = json.loads(made("roads.json").read_text())
    places = {(round(r.px), round(r.py)): r.id for r in w.rows("place")}
    syms = json.loads(made("symbols.json").read_text())
    join_dead_ends(w, rd, syms)
    links(w, rd, syms)
    for n in rd["nodes"]:
        pid = None
        if n.get("place_index") is not None:
            s = syms[n["place_index"]]
            pid = places.get((round(s["px"]), round(s["py"])))
        wx, wy = f.px_to_world(n["px"], n["py"])
        w.insert("road_node", id=str(n["id"]), kind=n["kind"] if pid or n["kind"] != "place" else "end",
                 place_id=pid, px=n["px"], py=n["py"], world_x=round(wx, 1), world_y=round(wy, 1))
    for e in rd["edges"]:
        pts = e["points"]
        length = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) * f.UNITS_PER_PX / f.UNITS_PER_METRE
        wet = [bool(water[min(max(int(round(y)), 0), f.HEIGHT_PX - 1), min(max(int(round(x)), 0), f.WIDTH_PX - 1)])
               for x, y in pts]
        wet_m = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1) if wet[i] and wet[i + 1]) \
            * f.UNITS_PER_PX / f.UNITS_PER_METRE
        w.insert("road", id=str(e["id"]), road_class_id=e["class"], from_node_id=str(e["from"]),
                 to_node_id=str(e["to"]), length_m=round(length, 1), crosses_water_m=round(wet_m, 1))
        for i, (x, y) in enumerate(pts):
            wx, wy = f.px_to_world(x, y)
            w.insert("road_vertex", road_id=str(e["id"]), seq=i, px=round(x, 2), py=round(y, 2),
                     world_x=round(wx, 1), world_y=round(wy, 1), on_water=wet[i])
    bd = json.loads(made("borders.json").read_text())
    w.insert("border", id="province", kind="province", about="The province border: the map's thick red dash-dot line.")
    w.insert("border", id="regions", kind="region", about="The region borders: the map's navy dash-dot lines.")
    for bid, parts in (("province", bd.get("province", [])), ("regions", bd.get("region", []))):
        for k, part in enumerate(parts):
            for i, (x, y) in enumerate(part):
                wx, wy = f.px_to_world(x, y)
                w.insert("border_vertex", border_id=bid, part=k, seq=i, px=round(x, 2), py=round(y, 2),
                         world_x=round(wx, 1), world_y=round(wy, 1))


def join_dead_ends(w: db.World, rd: dict, syms: list) -> None:
    """Apply newworld/sources/road_corrections.json: each listed dead end is joined by a straight road of its own
    class to the place it was checked to reach, and becomes a junction."""
    cp = SRC / "road_corrections.json"
    if not cp.exists():
        return
    sym_index = {(round(s["px"]), round(s["py"])): i for i, s in enumerate(syms)}
    for j in json.loads(cp.read_text())["join"]:
        node = min(rd["nodes"], key=lambda n: math.dist((n["px"], n["py"]), j["end"]))
        if math.dist((node["px"], node["py"]), j["end"]) > 8:
            raise ValueError(f"road correction: no node within 8 px of {j['end']}")
        p = w.get("place", j["place"])
        target = next((n for n in rd["nodes"] if n.get("place_index") is not None
                       and math.dist((n["px"], n["py"]), (p.px, p.py)) < 3), None)
        if target is None:
            target = {"id": f"n-{j['place']}", "kind": "place", "px": p.px, "py": p.py,
                      "place_index": sym_index.get((round(p.px), round(p.py)))}
            rd["nodes"].append(target)
        cls = next(e["class"] for e in rd["edges"] if node["id"] in (e["from"], e["to"]))
        n = max(2, int(math.dist((node["px"], node["py"]), (p.px, p.py)) / 3))
        pts = [[node["px"] + (p.px - node["px"]) * k / n, node["py"] + (p.py - node["py"]) * k / n] for k in range(n + 1)]
        rd["edges"].append({"id": f"join-{j['place']}", "class": cls, "from": node["id"], "to": target["id"],
                            "points": pts})
        node["kind"] = "junction"


def links(w: db.World, rd: dict, syms: list) -> None:
    """The roads the map leaves out and the records tell of: the `link` rows of road_corrections.json. Each runs from the
    place `from` through its `via` points (map px) to the place `to`, or to a vertex of a standing road (`to_road`, at the
    point `at`), which keeps its id and its line: the end is a junction `on-<road>@<link>`, where
    `tools/newworld/roadnet.py` cuts the road for every reader of the network."""
    cp = SRC / "road_corrections.json"
    if not cp.exists():
        return
    sym_index = {(round(s["px"]), round(s["py"])): i for i, s in enumerate(syms)}
    edges = {str(e["id"]): e for e in rd["edges"]}

    def pin(pid: str) -> dict:
        p = w.get("place", pid)
        n = next((n for n in rd["nodes"] if n.get("place_index") is not None
                  and math.dist((n["px"], n["py"]), (p.px, p.py)) < 3), None)
        if n is None:
            n = {"id": f"n-{pid}", "kind": "place", "px": p.px, "py": p.py, "place_index": sym_index.get((round(p.px), round(p.py)))}
            rd["nodes"].append(n)
        return n
    for ln in json.loads(cp.read_text()).get("link", []):
        a = pin(ln["from"])
        if "to_road" in ln:
            on = min(edges[ln["to_road"]]["points"], key=lambda q: math.dist(q, ln["at"]))
            if math.dist(on, ln["at"]) > 1.5:
                raise ValueError(f"road link {ln['id']}: no vertex of road {ln['to_road']} at {ln['at']}")
            b = {"id": f"on-{ln['to_road']}@{ln['id']}", "kind": "junction", "px": on[0], "py": on[1]}
            rd["nodes"].append(b)
        else:
            b = pin(ln["to"])
        way = [(a["px"], a["py"]), *map(tuple, ln.get("via", [])), (b["px"], b["py"])]
        pts = [list(way[0])]
        for p, q in zip(way, way[1:]):
            n = max(1, round(math.dist(p, q) / 3))
            pts += [[p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n] for k in range(1, n + 1)]
        rd["edges"].append({"id": ln["id"], "class": ln["class"], "from": a["id"], "to": b["id"], "points": pts})


SOURCE_MATCH = SRC / "source_match"   # each place's source place (tools/places/sources_match.py)


def water_pixel(px: float, py: float) -> tuple[int, int]:
    """The raster pixel a map point lies in: floor, never round (rounding reads a neighbour pixel)."""
    return int(math.floor(px)), int(math.floor(py))


def source_match(w: db.World) -> None:
    for table, name in (("source_place", "source_place.jsonl"), ("place_source", "place_source.jsonl")):
        p = SOURCE_MATCH / name
        if p.exists():
            w.insert_many(table, [json.loads(line) for line in p.read_text().splitlines() if line.strip()])


def main() -> None:
    w = build(derive_wealth="--wealth" in sys.argv[1:])
    n = {t: len(w.rows(t)) for t in ("region", "cell", "place", "culture", "symbol", "road", "road_vertex",
                                     "place_note", "region_note")}
    print(n)
    unfilled = [p.id for p in w.rows("place") if not p.summary]
    print(len(unfilled), "places without research yet")
    given = {g.place_id for g in w.rows("place_give")}
    print(sum(p.id not in given for p in w.rows("place")), "places without gives yet")


if __name__ == "__main__":
    from tools.places.heavy_lock import heavy_lock
    with heavy_lock("build_db"):
        main()
