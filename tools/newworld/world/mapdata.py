"""The new world's map and LOD inputs (nw-02 step 11), from the current land build; the LOD stage's off-game checks.

    python3 -m tools.newworld.world.mapdata build [--plugin out/newworld/plugin]
        -> <plugin>/map/markers.json  one map marker per place of place.jsonl: name, kind, its
                                       MapMarker type (marker_type), x, y, z on the limited land
                                       (or the water surface), discovered only for the start place
           <plugin>/map/map.json      the WRLD's map fields: the camera's pan box over the whole province (the
                                       scope less its margin, out/newworld/scope_cells.json and margin_cells.json:
                                       land, sea and islands), kept MAP_MARGIN cells inside the built cells; the
                                       camera's heights scaled from Tamriel's for the box's size; usable size 0,0 as
                                       Tamriel's (map_box, camera)
           <plugin>/map/LODSettings/ArgoniaBlackMarsh.lod   the 16-byte LOD settings the engine and xLODGen read
                                       (Data\\LODSettings\\<world>.lod; lodsettings.py's format and rule)
           <plugin>/map/teleports.json, teleports.md   the named teleport cells (tools/newworld/teleports.py)
           <plugin>/map/locations.json one location per built place (place_locations): its name, its kind's
                                       keywords, its region, its form id and the exterior cells it covers, which
                                       nwmap apply writes as the place's LCTN, sets on those cells and ties to the
                                       place's map marker
           <plugin>/map/lodplan.json   which placed bases get LOD and how (tools/newworld/world/lodplan.py)
    python3 -m tools.newworld.world.mapdata expect [--plugin ...]   the terrain LOD files the world needs, per level
    python3 -m tools.newworld.world.mapdata check <listing.txt> [--plugin ...]   expected vs found per level (a
        listing of the LOD mod's files, one relative path a line, as lod.sh fetches it); exit 1 on any missing
    python3 -m tools.newworld.world.mapdata checkmap [--plugin ...]   the pan box against the province; exit 1 on a fault

The expected set: for each level L in 4, 8, 16, 32, every L x L chunk on the .lod's grid that holds a LAND cell,
as meshes\\terrain\\<W>\\<W>.<L>.<x>.<y>.btr and textures\\terrain\\<W>\\<W>.<L>.<x>.<y>.dds (+ _n.dds), the names
xLODGen writes and the engine reads.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

from tools.newworld import teleports
from tools.newworld.world import units as su

REPO = Path(__file__).resolve().parents[3]
DB = REPO / "newworld/story/data/db"
WORLD = "ArgoniaBlackMarsh"
PLACES = REPO / "newworld/places"
START_PLACE = "outpost-m13-m65"  # teleports.py START_PLACE: a new game starts there, its marker discovered at the start
LEVELS = (4, 8, 16, 32)
SCOPE = REPO / "out/newworld"  # scope_cells.json, margin_cells.json (tools/newworld/tiles.py scope)
MAP_MARGIN = 3  # cells the pan box keeps inside the built cells: Tamriel's least (south: box -40, LAND to -43)
TAMRIEL_BOX = (70, 55)  # Tamriel's MNAM box NW(-30,15) SE(40,-40), measured in Skyrim.esm
# Every place has a map marker. Its type (a Mutagen MapMarker.MarkerType name) is its kind's, as Skyrim.esm gives the
# same sort of place (measured 2026-12-11, docs/research/new-art/map-markers/assignment.md): towns and villages of a
# few houses Town, a lone farm or estate Settlement, bandit and Forsworn camps Camp, forts and keeps Fort, watchtowers
# and beacons ImperialTower, cabins and abandoned lodges Shack, peaks and monuments Landmark, landings Docks. Types
# Skyrim keeps for one place of its own carry a sort of ruin it has no type for (TelMithryn: Velothi ruins).
MARKER_TYPE = {"city": "City", "town": "Town", "village": "Settlement", "hamlet": "Settlement",
               "outpost": "Camp", "belvedere": "Landmark", "tribal-camp": "Camp", "outlaw-camp": "Camp",
               "fort": "Fort", "keep": "Fort", "prison": "Fort", "imperial-ruin": "ImperialTower",
               "velothi-ruin": "TelMithryn", "kothringi-ruin": "NordicTower", "lilmothiit-ruin": "NordicDwelling",
               "ayleid-ruin": "DwemerRuin", "abandoned-village": "Shack", "homestead": "Shack",
               "sunken-ruin": "NordicRuins", "shipwreck": "Shipwreck", "cave": "Cave", "landmark": "Landmark",
               "peak": "Landmark", "farm": "Farm", "estate": "Settlement", "logging-camp": "WoodMill", "mine": "Mine",
               "quarry": "Mine", "lighthouse": "Lighthouse", "ferry": "Docks", "station": "Docks"}
# A place whose record says it is another sort than its kind's usual one takes that sort's type (the why beside it).
MARKER_TYPE_OF = {
    "outpost-2-m68": "Docks",          # Ranvos Landing: a ferry stage and wayhouse
    "outpost-m14-m89": "Docks",        # Ukeel Station: a marsh landing, the fishers' trading station
    "imperial-ruin-14-m109": "Fort",   # Fort Sallowmoth: a ruined Imperial fort, not a tower
    "imperial-ruin-22-m105": "Fort",   # Fort Lowmoth: a burnt Imperial fort
    "imperial-ruin-m23-m103": "Fort",  # Wrackmoth: a ruined fort on the cape
    "proving-ground": "Clearing",      # a clearing with one hut, the quests' proving ground
}
MARKER_TYPES = {"City", "Town", "Settlement", "Cave", "Camp", "Fort", "NordicRuins", "DwemerRuin", "Shipwreck",
                "Landmark", "Farm", "WoodMill", "Mine", "Docks", "Shack", "NordicTower", "NordicDwelling",
                "ImperialTower", "TelMithryn", "Lighthouse", "Clearing"}   # the names NewWorldMap.cs parses


def marker_type(p: dict) -> str:
    """A place's map marker type: its own where its record sets it apart, else its kind's."""
    return MARKER_TYPE_OF.get(p["id"]) or MARKER_TYPE[p["place_kind_id"]]


# A place's location (docs/design/blocks.md, "A place's location") keyed as Skyrim.esm keys its own (measured by
# ArgoniaPlugin `locationstudy`): WhiterunLocation LocTypeCity + LocTypeHabitation, RiverwoodLocation LocTypeTown +
# LocTypeHabitation, HalfmoonMillLocation LocTypeSettlement + LocTypeHabitation + LocTypeLumberMill,
# BleakFallsBarrowLocation LocTypeDungeon + LocTypeClearable. A kind not named here gets none (a landmark, a peak).
SETTLED = ("LocTypeSettlement", "LocTypeHabitation")
RUIN = ("LocTypeDungeon", "LocTypeClearable")
LOC_KEYWORDS = {"city": ("LocTypeCity", "LocTypeHabitation"), "town": ("LocTypeTown", "LocTypeHabitation"),
                "village": SETTLED, "hamlet": SETTLED, "homestead": SETTLED, "estate": SETTLED, "ferry": SETTLED,
                "station": SETTLED, "outpost": SETTLED, "tribal-camp": SETTLED, "abandoned-village": RUIN,
                "farm": (*SETTLED, "LocTypeFarm"), "logging-camp": (*SETTLED, "LocTypeLumberMill"), "mine": ("LocTypeMine",),
                "imperial-ruin": RUIN, "velothi-ruin": RUIN, "lilmothiit-ruin": RUIN, "kothringi-ruin": RUIN,
                "ayleid-ruin": RUIN, "sunken-ruin": RUIN, "cave": (*RUIN, "LocSetCave"),
                "shipwreck": (*RUIN, "LocTypeShipwreck"), "outlaw-camp": (*RUIN, "LocTypeBanditCamp"),
                "fort": ("LocTypeMilitaryFort", "LocSetMilitaryFort"), "keep": ("LocTypeMilitaryFort",),
                "prison": ("LocTypeJail",)}
# what of a built place's exterior rows marks its ground: its buildings, doors and what stands among them, never the
# trees, plants and rocks its carried ground brings from round about
PLACE_KINDS = {"building", "door", "static", "clutter", "light", "furniture", "container", "activator", "marker",
               "other", "sound"}
LOC_FIRST, LOC_LAST = 0x091000, 0x091FFF   # idspace.py `place-locations`


def built_places(places: Path = PLACES) -> list[str]:
    """The built places: each folder with an exterior (<id>/spaces/exterior/refs.jsonl), never a variant (<id>@..)."""
    if not places.is_dir():
        return []
    return sorted(d.name for d in places.iterdir() if "@" not in d.name and (d / "spaces/exterior/refs.jsonl").exists())


def loc_fid(place_id: str, given: set) -> int:
    """A place location's form id: a slot by the place's id, the next free on a clash (in the order of the ids)."""
    span = LOC_LAST - LOC_FIRST + 1
    i = int.from_bytes(hashlib.sha256(place_id.encode()).digest()[:8], "big") % span
    while LOC_FIRST + i in given:
        i = (i + 1) % span
    given.add(LOC_FIRST + i)
    return LOC_FIRST + i


def _d2(p: dict, c: tuple) -> float:
    x, y = (c[0] + 0.5) * su.CELL_UNITS, (c[1] + 0.5) * su.CELL_UNITS
    return (p["world_x"] - x) ** 2 + (p["world_y"] - y) ** 2


def place_locations(rows: dict, places: Path, markers: list, tele: list, music_cells: dict) -> list[dict]:
    """One location per built place: named as its record names it, its kind's keywords, its region, and the exterior
    cells it covers: the cells of its own buildings, doors and what stands among them, its music region's cells
    (music/place_cells.json), its map marker's and its teleport's cell. A cell two places claim is the nearer one's."""
    claim: dict[tuple, str] = {}
    out = []
    given: set = set()
    mk = {m["place"]: m for m in markers}
    tp = {t["id"]: t for t in tele if t.get("kind") == "place"}
    for pid in built_places(places):
        p = rows.get(pid)
        if p is None:
            continue
        cells = {(math.floor(r["pos"][0] / su.CELL_UNITS), math.floor(r["pos"][1] / su.CELL_UNITS))
                 for r in teleports._rows(places / pid / "spaces/exterior/refs.jsonl")
                 if r.get("pos") and r.get("kind") in PLACE_KINDS}
        cells |= {tuple(c) for c in music_cells.get(pid, [])}
        cells |= {tuple(x["cell"]) for x in (mk.get(pid), tp.get(pid)) if x}
        for c in cells:
            o = claim.get(c)
            if o is None or _d2(rows[o], c) > _d2(p, c):
                claim[c] = pid
        out.append({"place": pid, "name": p["name"], "kind": p["place_kind_id"], "region": p["region_id"],
                    "keywords": list(LOC_KEYWORDS.get(p["place_kind_id"], ())), "fid": f"{loc_fid(pid, given):06X}",
                    "marker": "ANW_MapMarker_" + pid.replace("-", "_") if pid in mk else None})
    for o in out:
        o["cells"] = sorted([list(c) for c, q in claim.items() if q == o["place"]])
    return out


def grid(plugin: Path) -> tuple[su.Grid, dict]:
    man = json.loads((plugin / "land" / "manifest.json").read_text())
    g = man["grid"]
    return su.Grid(g["build_id"], g["width"], g["height"], g["origin_x"], g["origin_y"], g["water"]), man


def lod_settings(g: su.Grid) -> tuple[int, int, int, int, int]:
    """(south-west cell x, y, stride, lowest level, highest level): the SW corner on the level-32 grid, the stride the
    smallest power of two covering the land's span (Valenwood's own -32,-32,128,4,32 follows the same rule)."""
    x0 = (g.cx0 // 32) * 32
    y0 = (g.cy_bottom // 32) * 32
    span = max(g.cx0 + g.cells_x - x0, g.cy_top + 1 - y0)
    stride = 1
    while stride < span:
        stride *= 2
    return x0, y0, stride, LEVELS[0], LEVELS[-1]


def expected(g: su.Grid) -> dict[int, list[str]]:
    """Per level, the relative paths xLODGen writes for every chunk holding a LAND cell (all grid cells have LAND)."""
    x0, y0, stride, _, _ = lod_settings(g)
    cx1, cy1 = g.cx0 + g.cells_x - 1, g.cy_top
    out = {}
    for lvl in LEVELS:
        files = []
        for cx in range(x0, x0 + stride, lvl):
            if cx + lvl - 1 < g.cx0 or cx > cx1:
                continue
            for cy in range(y0, y0 + stride, lvl):
                if cy + lvl - 1 < g.cy_bottom or cy > cy1:
                    continue
                stem = f"{WORLD}.{lvl}.{cx}.{cy}"
                files += [f"meshes\\terrain\\{WORLD}\\{stem}.btr", f"textures\\terrain\\{WORLD}\\{stem}.dds",
                          f"textures\\terrain\\{WORLD}\\{stem}_n.dds"]
        out[lvl] = files
    return out


def province_cells(scope_dir: Path) -> set[tuple[int, int]]:
    """The province's Skyrim cells: scope_cells.json less margin_cells.json (tools/newworld/tiles.py), whose map
    cells are 2 x 2 Skyrim cells."""
    scope = {tuple(c) for c in json.loads((scope_dir / "scope_cells.json").read_text())}
    margin = {tuple(c) for c in json.loads((scope_dir / "margin_cells.json").read_text())}
    return {(2 * mx + i, 2 * my + j) for mx, my in scope - margin for i in (0, 1) for j in (0, 1)}


def map_box(g: su.Grid, scope_dir: Path) -> dict:
    """The map camera's pan box (MNAM NW/SE cells): the whole province, its sea and islands included, so the camera
    can centre on any of it; held at least MAP_MARGIN cells inside the built cells (Tamriel's box sits 3 cells inside
    its LAND on the south, its least margin), so beyond the box the camera looks over built land and sea."""
    prov = province_cells(scope_dir)
    px0, px1 = min(c[0] for c in prov), max(c[0] for c in prov)
    py0, py1 = min(c[1] for c in prov), max(c[1] for c in prov)
    gx0, gx1 = g.cx0 + MAP_MARGIN, g.cx0 + g.cells_x - 1 - MAP_MARGIN
    gy0, gy1 = g.cy_bottom + MAP_MARGIN, g.cy_top - MAP_MARGIN
    nw = [max(px0, gx0), min(py1, gy1)]
    se = [min(px1, gx1), max(py0, gy0)]
    return {"nw": nw, "se": se, "province": [px0, px1, py0, py1]}


def camera(box: dict) -> dict:
    """The map camera's heights and pitch (MNAM): Tamriel's 50000 / 80000 / 50 for its 70 x 55-cell box; the highest
    point scaled with the box's longer side (a bigger box needs a higher camera to see it whole), at most twice."""
    w = box["se"][0] - box["nw"][0]
    h = box["nw"][1] - box["se"][1]
    k = min(max(max(w / TAMRIEL_BOX[0], h / TAMRIEL_BOX[1]), 1.0), 2.0)
    return {"min_height": 50000.0, "max_height": round(80000.0 * k), "pitch": 50.0}


def wrld_mnam(esm: Path, edid: str = WORLD) -> dict:
    """The written WRLD's MNAM, read from the ESM itself: top-level groups are skipped by size until GRUP WRLD, whose
    records are read until the one with this editor id (MNAM: usable x, y int32; NW x, y, SE x, y int16; camera
    min, max height, initial pitch float)."""
    import zlib
    with open(esm, "rb") as f:
        head = f.read(24)
        f.seek(24 + struct.unpack_from("<I", head, 4)[0])  # past TES4
        while True:
            gh = f.read(24)
            if len(gh) < 24:
                raise ValueError(f"no WRLD {edid} in {esm}")
            size, label = struct.unpack_from("<I4s", gh, 4)
            if gh[:4] != b"GRUP" or label != b"WRLD":
                f.seek(size - 24, 1)
                continue
            end = f.tell() - 24 + size
            while f.tell() < end:
                h = f.read(24)
                n = struct.unpack_from("<I", h, 4)[0]
                if h[:4] == b"GRUP":
                    f.seek(n - 24, 1)
                    continue
                body = f.read(n)
                if struct.unpack_from("<I", h, 8)[0] & 0x40000:
                    body = zlib.decompress(body[4:])
                subs, o = {}, 0
                while o < len(body):
                    sig, ln = body[o:o + 4].decode("latin-1"), struct.unpack_from("<H", body, o + 4)[0]
                    subs.setdefault(sig, body[o + 6:o + 6 + ln])
                    o += 6 + ln
                if subs.get("EDID", b"").rstrip(b"\0").decode("latin-1") == edid:
                    ux, uy, nx, ny, sx, sy, lo, hi, pitch = struct.unpack_from("<2i4h3f", subs["MNAM"])
                    return {"usable": [ux, uy], "nw": [nx, ny], "se": [sx, sy], "min_height": lo, "max_height": hi, "pitch": pitch}
            raise ValueError(f"no WRLD {edid} in {esm}")


def check_map(plugin: Path, scope_dir: Path) -> list[str]:
    """Faults of the written map against the province: the ESM's MNAM (read from the ESM, not the plan) against the
    box and camera the scope gives, a province cell the box leaves out by more than MAP_MARGIN, a box outside the
    built cells."""
    g, _ = grid(plugin)
    esm = plugin / "ArgoniaNewWorld.esm"
    mp = wrld_mnam(esm)
    want = map_box(g, scope_dir)
    cam = camera(want)
    bad = []
    if mp["nw"] != want["nw"] or mp["se"] != want["se"]:
        bad.append(f"the ESM's pan box NW{mp['nw']} SE{mp['se']}, the province gives NW{want['nw']} SE{want['se']}")
    if mp["max_height"] != cam["max_height"] or mp["min_height"] != cam["min_height"]:
        bad.append(f"the ESM's camera {mp['min_height']:.0f}/{mp['max_height']:.0f}, the box gives {cam['min_height']:.0f}/{cam['max_height']}")
    px0, px1, py0, py1 = want["province"]
    if mp["nw"][0] - px0 > MAP_MARGIN or px1 - mp["se"][0] > MAP_MARGIN or py1 - mp["nw"][1] > MAP_MARGIN or mp["se"][1] - py0 > MAP_MARGIN:
        bad.append(f"province x {px0}..{px1} y {py0}..{py1} reaches past the box NW{mp['nw']} SE{mp['se']} by more than {MAP_MARGIN} cells")
    if mp["nw"][0] < g.cx0 or mp["se"][0] > g.cx0 + g.cells_x - 1 or mp["se"][1] < g.cy_bottom or mp["nw"][1] > g.cy_top:
        bad.append("pan box outside the built cells")
    return bad


def marker_z(h, row: int, col: int, water: float) -> float:
    """A marker's height in game units: 64 over the ground (the limited heights are VHGT steps), or over the water."""
    return max(float(h[row, col]) * su.VHGT_STEP_UNITS, water) + 64.0


def marker_xy(p: dict, places: Path | None = None) -> tuple[float, float]:
    """Where a settlement's map marker stands: its designed arrival (newworld/places/<id>/arrival.json, at the
    threshold of its way in, docs/design/town-approaches.md), where the travel power lands too, so fast travel from the
    map and the power arrive at the same gate; else the place record's point."""
    a = teleports.arrival(places or PLACES, p["id"])
    return (a["x"], a["y"]) if a else (p["world_x"], p["world_y"])


def build(plugin: Path, scope_dir: Path = None) -> dict:
    scope_dir = scope_dir or SCOPE
    g, man = grid(plugin)
    h = np.load(plugin / "land" / "limited.npy", mmap_mode="r")
    markers = []
    for ln in (DB / "place.jsonl").read_text().splitlines():
        if not ln.strip():
            continue
        p = json.loads(ln)
        wx, wy = marker_xy(p)
        col = round((wx - g.origin_x) / su.VERTEX_SPACING_UNITS)
        row = round((g.origin_y - wy) / su.VERTEX_SPACING_UNITS)
        if not (0 <= row < g.height and 0 <= col < g.width):
            raise ValueError(f"{p['id']} lies outside the land grid")
        x = g.origin_x + col * su.VERTEX_SPACING_UNITS
        y = g.origin_y - row * su.VERTEX_SPACING_UNITS
        z = marker_z(h, row, col, g.water)
        markers.append({"place": p["id"], "name": p["name"], "kind": p["place_kind_id"],
                        "type": marker_type(p), "x": x, "y": y, "z": z,
                        "cell": [int(x // su.CELL_UNITS), int(y // su.CELL_UNITS)],
                        "discovered": p["id"] == START_PLACE})
    if sum(m["discovered"] for m in markers) != 1:
        raise ValueError(f"start place {START_PLACE} is not one marker")
    # the land: cells with any sample above the water
    dry = np.asarray(h[: g.cells_y * 32 + 1, : g.cells_x * 32 + 1]) > g.water
    q = su.QUADS_PER_CELL
    cell_dry = dry[:-1, :-1].reshape(g.cells_y, q, g.cells_x, q).any(axis=(1, 3))
    rows, cols = np.nonzero(cell_dry)
    lx0, lx1 = g.cx0 + int(cols.min()), g.cx0 + int(cols.max())
    ly1, ly0 = g.cy_top - int(rows.min()), g.cy_top - int(rows.max())
    box = map_box(g, scope_dir)
    lod = lod_settings(g)
    mp = {"build_id": g.build_id, "world": WORLD, "land_cells": [lx0, lx1, ly0, ly1],
          "nw": box["nw"], "se": box["se"], "province_cells": box["province"], "usable": [0, 0], "lod": list(lod),
          "camera": camera(box),
          # NAM0/NAM9 object bounds in cells as Mutagen reads them (Tamriel: land x-57..61 -> -57..62), x4096 on disk
          "bounds": [g.cx0, g.cy_bottom, g.cx0 + g.cells_x, g.cy_top + 1],
          "markers": len(markers)}
    out = plugin / "map"
    (out / "LODSettings").mkdir(parents=True, exist_ok=True)
    (out / "LODSettings" / f"{WORLD}.lod").write_bytes(struct.pack("<hhiii", *lod))
    (out / "map.json").write_text(json.dumps(mp, indent=1))
    # the files nwmap apply reads beside these: the named teleport cells, and which bases get LOD and how
    from tools.newworld import teleports
    from tools.newworld.world import lodplan
    tele = teleports.build(plugin)
    # a built place's marker stands at its way in, facing into it, as Bethesda's town markers stand at the gate or
    # dock: fast travel lands on the marker, so it arrives where the travel power does
    way_in = {t["id"]: t for t in tele["teleports"] if t["kind"] == "place" and t.get("arrival")}
    for m in markers:
        t = way_in.get(m["place"])
        if t:
            m.update(x=t["x"], y=t["y"], z=t["z"], rot_z=t["rot_z"], cell=list(t["cell"]), arrival=t["arrival"])
    (out / "markers.json").write_text(json.dumps({"build_id": g.build_id, "markers": markers}, indent=1))
    rows = {json.loads(ln)["id"]: json.loads(ln) for ln in (DB / "place.jsonl").read_text().splitlines() if ln.strip()}
    mc = REPO / "newworld/sources/music/place_cells.json"
    music_cells = {k: v["cells"] for k, v in json.loads(mc.read_text())["places"].items()} if mc.exists() else {}
    locs = place_locations(rows, PLACES, markers, tele["teleports"], music_cells)
    (out / "locations.json").write_text(json.dumps({"build_id": g.build_id, "locations": locs}, indent=1))
    # the plan over the built places plugin as lod.sh map plans it, so the world file the rebuild writes and the one
    # the LOD reads are one (the small world's cut has none)
    esp = REPO / "out/places/plugin/ArgoniaNWPlaces.esp"
    lodplan.build(plugin, places=esp if plugin.resolve() == (REPO / "out/newworld/plugin").resolve() and esp.exists() else None)
    return mp


def check(plugin: Path, listing: Path) -> int:
    g, _ = grid(plugin)
    have = {ln.strip().replace("/", "\\").lower() for ln in listing.read_text().splitlines() if ln.strip()}
    bad = 0
    for lvl, files in expected(g).items():
        miss = [f for f in files if f.lower() not in have]
        bad += len(miss)
        print(f"level {lvl:2}: expected {len(files)}, found {len(files) - len(miss)}"
              + (f"; missing e.g. {miss[:3]}" if miss else ""))
    from tools.newworld.world import lodplan
    for w in lodplan.worlds(plugin):
        bad += check_world(w, have, terrain=w != WORLD)
    return 1 if bad else 0


def check_world(w: str, have: set[str], terrain: bool) -> int:
    """One worldspace's distant land in the derived listing: its .lod, (for an isle, whose cells the mainland's grid
    does not give) terrain at every level with each mesh's two textures, and its object and tree LOD."""
    bad = 0
    lod = f"lodsettings\\{w}.lod".lower()
    print(f"LODSettings\\{w}.lod: {'found' if lod in have else 'MISSING'}")
    bad += lod not in have
    d = w.lower()
    if terrain:
        for lvl in LEVELS:
            btr = [f for f in have if f.startswith(f"meshes\\terrain\\{d}\\{d}.{lvl}.") and f.endswith(".btr")]
            unpaired = [f for f in btr if not {f"textures\\terrain\\{d}\\{f.rsplit(chr(92), 1)[1][:-4]}{x}.dds" for x in ("", "_n")} <= have]
            print(f"{w} level {lvl:2}: {len(btr)} terrain meshes"
                  + (f", {len(unpaired)} without their textures e.g. {unpaired[:2]}" if unpaired else ""))
            bad += (not btr) + len(unpaired)
    for kind, ext in (("objects", ".bto"), ("trees", ".btt")):
        n = sum(1 for f in have if f.startswith(f"meshes\\terrain\\{d}\\{kind}\\") and f.endswith(ext))
        print(f"{w} {kind} LOD: {n} {ext}" + ("" if n else "  FAIL none"))
        bad += not n
    return bad


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("build", "expect", "check", "checkmap"))
    ap.add_argument("listing", nargs="?")
    ap.add_argument("--plugin", default=str(REPO / "out/newworld/plugin"))
    ap.add_argument("--scope", default=str(SCOPE), help="the folder of scope_cells.json and margin_cells.json")
    a = ap.parse_args(argv)
    plugin = Path(a.plugin)
    if a.cmd == "build":
        print(json.dumps(build(plugin, Path(a.scope))))
        return 0
    if a.cmd == "checkmap":
        bad = check_map(plugin, Path(a.scope))
        mp = wrld_mnam(plugin / "ArgoniaNewWorld.esm")
        print(f"ESM map box NW{mp['nw']} SE{mp['se']} camera {mp['min_height']:.0f}/{mp['max_height']:.0f}: {len(bad)} faults")
        for b in bad:
            print("  FAIL", b)
        return 1 if bad else 0
    if a.cmd == "expect":
        for lvl, files in expected(grid(plugin)[0]).items():
            print(f"level {lvl}: {len(files)} files")
        return 0
    return check(plugin, Path(a.listing))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
