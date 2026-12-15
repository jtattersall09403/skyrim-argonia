"""Which worldspace a cell, a position or a place of the new world belongs to, and the plan the world file's
worldspaces step reads (docs/design/worldspaces.md).

Every source keeps the mainland's numbering. An isle's offset is applied only where records are written: by the
world file's step (`ArgoniaPlugin newworld worldspaces apply`) from the plan, and by any other writer through
`to_world`, the one function that turns a mainland-numbered position into its worldspace's.

    python -m tools.newworld.worldspaces plan [--root out/newworld] [--config newworld/sources/worldspaces.json]
        -> <root>/plugin/worldspaces.json: each worldspace's edid, owned cells (a box and the limit rule), offset,
           border polygon, scenery box and places; exit 1 naming the first fault (a place beyond the mainland's
           limit in no isle, two isles' boxes overlapping)
    python -m tools.newworld.worldspaces show [--root ...]     the plan in words

The rule: a cell is an isle's when it lies in that isle's box and beyond the mainland's limit, otherwise the
mainland's. An isle's box is the box round its regions' Skyrim cells (or a given `box`), widened by `margin_cells`; the box's
cells inside the mainland's limit stay the mainland's and are copied into the isle as its sea. Its origin is the centre of its owned cells rounded to even, so its offset is minus that. A border is the outline of
the worldspace's owned cells less every cell within `clear_cells` of the other worldspaces' land, so a player meets
the wall in open water.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CONFIG = REPO / "newworld/sources/worldspaces.json"
ROOT = REPO / "out/newworld"
DB = REPO / "newworld/story/data/db"
CELL = 4096
MAINLAND = -1
# Cells the map's pan box reaches south of a worldspace's border. Measured on Skyrim.esm: Tamriel's box (MNAM) south edge
# sits 7.6 cells beyond its border region's south (-40 against -32.4) and 9.4 beyond its southernmost map marker, while on
# the other sides it lies inside the border; the camera looks ahead of its target and the HUD covers the view's bottom, so
# the south needs the target past the land. 8 is 7.6 rounded up (docs/research/world/nw-02-walk5-L.md, owner #128).
SOUTH_MARGIN = 8


def pan_box(box: list[int], bounds: list[int] | None = None) -> list[int]:
    """The map's pan box [x0, y0, x1, y1] (MNAM NW x, SE y; cells) of a worldspace whose border's cells span `box`: the
    border on the north, west and east, SOUTH_MARGIN cells beyond it on the south, cut to `bounds` (the built cells) if given."""
    x0, y0, x1, y1 = box
    out = [x0, y0 - SOUTH_MARGIN, x1, y1]
    if bounds:
        out = [max(out[0], bounds[0]), max(out[1], bounds[1]), min(out[2], bounds[2]), min(out[3], bounds[3])]
    return out


def map_boxes(plan: dict, bounds: list[int] | None = None) -> dict[str, dict]:
    """Each worldspace's pan box of the plan, by editor id: {"nw": [x, y], "se": [x, y]} in cells. The mainland's is its
    limit box (`bounds`: the built cells' [x0, y0, x1, y1]); an isle's is its own border's box. Empty while unsplit."""
    out = {}
    lim = plan["mainland"].get("limit_box")
    if lim:
        b = pan_box(lim, bounds)
        out[plan["mainland"]["edid"]] = {"nw": [b[0], b[3]], "se": [b[2], b[1]]}
    for s in plan.get("isles", []):
        b = s["map_box"]
        out[s["edid"]] = {"nw": [b[0], b[3]], "se": [b[2], b[1]]}
    return out


def _even(v: float) -> int:
    return 2 * round(v / 2)


def land_cells(root: Path) -> set[tuple[int, int]]:
    """Skyrim cells (the world's numbering) holding a height sample above the water, as origin.extent counts them."""
    import numpy as np
    b = json.loads((root / "terrain/build.json").read_text())
    h = np.load(root / "terrain/heightmap.npy", mmap_mode="r")
    ny, nx = (h.shape[0] - 1) // 32, (h.shape[1] - 1) // 32
    dry = np.asarray(h[:ny * 32, :nx * 32]).reshape(ny, 32, nx, 32).max(axis=(1, 3)) > b["water_level_units"]
    cx0, cy0 = int(b["origin_world_x"]) // CELL, int(b["origin_world_y"]) // CELL - 1
    ys, xs = np.nonzero(dry)
    return {(int(x) + cx0, cy0 - int(y)) for x, y in zip(xs, ys)}


def region_cells(root: Path) -> dict[str, set[tuple[int, int]]]:
    """Skyrim cells by region, from the map cells of cell_region.json (two Skyrim cells a side)."""
    out: dict[str, set] = {}
    for k, r in json.loads((root / "cell_region.json").read_text()).items():
        mx, my = map(int, k.split(","))
        out.setdefault(r, set()).update({(2 * mx + i, 2 * my + j) for i in (0, 1) for j in (0, 1)})
    return out


def outline(cells: set[tuple[int, int]]) -> list[list[int]]:
    """The outer boundary of the largest 4-connected group of cells, as cell-corner points counter-clockwise, collinear
    points dropped. A cell (x, y) spans x..x+1, y..y+1."""
    if not cells:
        return []
    left, best = set(cells), set()
    while left:
        seed = left.pop()
        grp, todo = {seed}, [seed]
        while todo:
            x, y = todo.pop()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in left:
                    left.discard(n); grp.add(n); todo.append(n)
        if len(grp) > len(best):
            best = grp
    # the group with its holes filled: the outer boundary is all a border needs
    xs = [c[0] for c in best]; ys = [c[1] for c in best]
    x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1
    outside, todo = {(x0, y0)}, [(x0, y0)]
    while todo:
        x, y = todo.pop()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if x0 <= n[0] <= x1 and y0 <= n[1] <= y1 and n not in best and n not in outside:
                outside.add(n); todo.append(n)
    solid = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) if (x, y) not in outside}
    nxt: dict[tuple[int, int], tuple[int, int]] = {}
    for x, y in solid:   # each boundary edge, the solid on its left (counter-clockwise)
        if (x, y - 1) not in solid: nxt[(x, y)] = (x + 1, y)
        if (x + 1, y) not in solid: nxt[(x + 1, y)] = (x + 1, y + 1)
        if (x, y + 1) not in solid: nxt[(x + 1, y + 1)] = (x, y + 1)
        if (x - 1, y) not in solid: nxt[(x, y + 1)] = (x, y)
    start = min(nxt)
    pts, p = [start], nxt[start]
    while p != start:
        pts.append(p); p = nxt[p]
    out = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        if (p[0] - a[0]) * (b[1] - p[1]) != (p[1] - a[1]) * (b[0] - p[0]):
            out.append([p[0], p[1]])
    return out


def _near(cells: set, of: set, d: int) -> set:
    return {c for c in cells if any((c[0] + i, c[1] + j) in of for i in range(-d, d + 1) for j in range(-d, d + 1))}


def make(cfg: dict, land: set, regions: dict, places: list[dict]) -> dict:
    """The plan from the config, the land cells, the cells by region and the places (all in the world's numbering)."""
    m = cfg["mainland"]
    if "limit_box" in m:
        lx0, ly0, lx1, ly1 = m["limit_box"]
    else:
        lx0 = ly0 = -m["limit"]; lx1 = ly1 = m["limit"] - 1
    inside = lambda c: lx0 <= c[0] <= lx1 and ly0 <= c[1] <= ly1
    clear, reach = cfg.get("clear_cells", 3), cfg.get("scenery_cells", 32)
    isles, faults = [], []
    for i, s in enumerate(cfg.get("isles", [])):
        if "box" in s:
            x0, y0, x1, y1 = s["box"]
            own_land = {c for c in land if x0 <= c[0] <= x1 and y0 <= c[1] <= y1 and not inside(c)}
        else:
            rc = set().union(*(regions.get(r, set()) for r in s["regions"]))
            if not rc:
                faults.append(f"isle {s['id']}: no cell of {s['regions']}"); continue
            own_land = rc & land
            x0, x1 = min(c[0] for c in rc), max(c[0] for c in rc)
            y0, y1 = min(c[1] for c in rc), max(c[1] for c in rc)
        mg = s.get("margin_cells", 3)
        x0, y0, x1, y1 = x0 - mg, y0 - mg, x1 + mg, y1 + mg
        boxed = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
        owned = {c for c in boxed if not inside(c)}   # its content; the rest of the box is the mainland's, copied
        if not owned:
            faults.append(f"isle {s['id']}: its box lies wholly inside the mainland's limit"); continue
        bx0, bx1, by0, by1 = x0, x1, y0, y1
        cx, cy = _even((bx0 + bx1 + 1) / 2), _even((by0 + by1 + 1) / 2)
        isles.append({"index": i, "id": s["id"], "edid": s["edid"], "name": s["name"], "regions": s.get("regions", []),
                      "box": [bx0, by0, bx1, by1], "offset": [-cx, -cy], "own_land": own_land, "owned": owned, "boxed": boxed,
                      "scenery_box": [bx0 - reach, by0 - reach, bx1 + reach, by1 + reach]})
    if len(isles) > 2:
        faults.append(f"{len(isles)} isles: the id space holds two (idspace.py row worldspaces)")
    for a in range(len(isles)):
        for b in range(a + 1, len(isles)):
            if isles[a]["owned"] & isles[b]["owned"]:
                faults.append(f"isles {isles[a]['id']} and {isles[b]['id']} overlap")
    all_isle_land = set().union(*(s["own_land"] for s in isles)) if isles else set()
    limit = {(x, y) for x in range(lx0, lx1 + 1) for y in range(ly0, ly1 + 1)}
    main_mask = limit - _near(limit, all_isle_land, clear)
    mainland_land = land - all_isle_land
    plan_isles = []
    for s in isles:
        mask = s["boxed"] - _near(s["boxed"], mainland_land | (all_isle_land - s["own_land"]), clear)
        dx, dy = s["offset"]
        poly = [[(p[0] + dx) * CELL, (p[1] + dy) * CELL] for p in outline(mask)]
        bx0, by0, bx1, by1 = s["box"]
        plan_isles.append({k: s[k] for k in ("index", "id", "edid", "name", "regions", "box", "offset", "scenery_box")}
                          | {"border": poly, "map_box": pan_box([bx0 + dx, by0 + dy, bx1 + dx, by1 + dy]),
                             "water_left_cells": _water_left(mask, mainland_land)})
    plan = {"schema": 1, "mainland": {"edid": m["edid"], "name": m.get("name", m["edid"]), "limit_box": [lx0, ly0, lx1, ly1],
                                      "border": [[p[0] * CELL, p[1] * CELL] for p in outline(main_mask)],
                                      "water_left_cells": _water_left(main_mask, all_isle_land)},
            "isles": plan_isles, "places": {}, "clear_cells": clear, "scenery_cells": reach}
    for p in places:
        c = (math.floor(p["world_x"] / CELL), math.floor(p["world_y"] / CELL))
        w = of_cell(plan, *c)
        plan["places"][p["id"]] = MAINLAND if w == MAINLAND else plan_isles[w]["edid"]
        if w == MAINLAND and not inside(c):
            faults.append(f"place {p['id']} at cell {c} lies beyond the mainland's limit and in no isle")
    plan["places"] = {k: (plan["mainland"]["edid"] if v == MAINLAND else v) for k, v in sorted(plan["places"].items())}
    plan["faults"] = faults
    return plan


def _water_left(mask: set, other_land: set) -> int | None:
    """The least distance in cells (Chebyshev) from a worldspace's border cells to the other worldspaces' land."""
    if not other_land or not mask:
        return None
    edge = [c for c in mask if any(n not in mask for n in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)))]
    best = None
    for x, y in edge:
        for d in range(0, 40):
            if any((x + i, y + j) in other_land for i in range(-d, d + 1) for j in (-d, d)) or \
               any((x + i, y + j) in other_land for i in (-d, d) for j in range(-d, d + 1)):
                best = d if best is None else min(best, d); break
    return best


def of_cell(plan: dict, cx: int, cy: int) -> int:
    """The index of the isle owning a cell (the world's numbering), or MAINLAND."""
    if not plan.get("split", True):
        return MAINLAND
    lx0, ly0, lx1, ly1 = plan["mainland"]["limit_box"]
    if lx0 <= cx <= lx1 and ly0 <= cy <= ly1:
        return MAINLAND
    for s in plan["isles"]:
        x0, y0, x1, y1 = s["box"]
        if x0 <= cx <= x1 and y0 <= cy <= y1:
            return s["index"] if "index" in s else plan["isles"].index(s)
    return MAINLAND


def to_world(plan: dict, x: float, y: float) -> tuple[str, float, float]:
    """A position in the mainland's numbering -> (its worldspace's edid, x, y in that worldspace's numbering): the one
    rule every writer of records applies."""
    w = of_cell(plan, math.floor(x / CELL), math.floor(y / CELL))
    if w == MAINLAND:
        return plan["mainland"]["edid"], x, y
    s = next(s for s in plan["isles"] if s["index"] == w)
    return s["edid"], x + s["offset"][0] * CELL, y + s["offset"][1] * CELL


def of_place(plan: dict, place_id: str) -> str | None:
    """The edid of the worldspace a place of the plan belongs to (None for a place the plan does not know)."""
    return plan["places"].get(place_id)


WORLD_SIGS = {"WRLD", "CELL", "REFR", "ACHR", "PGRE", "PHZD", "LAND", "NAVM", "NAVI"}


AREA_SIGS = {"RPLI", "RPLD"}   # a region's areas: the step draws each region again on the cells it keeps (RegionAreas.cs)


def _kept(r) -> list:
    """A record's subrecords the step must leave as they were: all of them, but a region's areas."""
    return [x for x in r.subs if r.sig != "REGN" or x[0] not in AREA_SIGS]


def others_same(before: Path, after: Path) -> list[str]:
    """Every record of the file before the worldspaces step that is not of a world (its cells, references, land,
    navmesh), byte for byte the same subrecords after it; and after it, no other record but the regions the step adds
    (the isles' region copies in the region block and the borders in the worldspaces' range). A region's areas
    (RPLI, RPLD) are drawn again on its cells by the step, so they alone may differ."""
    from tools.argonia_world import esm

    def top_sigs(path: Path) -> set[str]:   # the file's top groups, read by their headers alone (the world's skipped)
        import struct
        out, data = set(), path.read_bytes()
        off = 24 + struct.unpack_from("<I", data, 4)[0]
        while off < len(data):
            size = struct.unpack_from("<I", data, off + 4)[0]
            out.add(data[off + 8:off + 12].decode("ascii"))
            off += size
        return out - WORLD_SIGS

    a = {r.formid: r for r in esm.Plugin.read(before, top_sigs(before)).records()}
    b = {r.formid: r for r in esm.Plugin.read(after, top_sigs(after)).records()}
    out = [f"{fid:08X} {r.sig} {r.edid}: subrecords differ" for fid, r in a.items() if fid in b and _kept(b[fid]) != _kept(r)]
    out += [f"{fid:08X} {r.sig} {r.edid}: gone" for fid, r in a.items() if fid not in b]
    out += [f"{fid:08X} {r.sig} {r.edid}: added, and not a region" for fid, r in b.items() if fid not in a and r.sig != "REGN"]
    return out


def lod_settings(isle: dict) -> tuple[int, int, int, int, int]:
    """An isle's LODSettings (mapdata.lod_settings' rule on its worldspace's cells, in its own numbering): the south-west
    corner on the level-32 grid, the stride the smallest power of two covering the scenery box."""
    from tools.newworld.world import mapdata
    sx0, sy0, sx1, sy1 = isle["scenery_box"]
    dx, dy = isle["offset"]
    x0, y0 = ((sx0 + dx) // 32) * 32, ((sy0 + dy) // 32) * 32
    span, stride = max(sx1 + dx + 1 - x0, sy1 + dy + 1 - y0), 1
    while stride < span:
        stride *= 2
    return x0, y0, stride, mapdata.LEVELS[0], mapdata.LEVELS[-1]


def write_lod(path: Path, isle: dict) -> None:
    import struct
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(struct.pack("<hhiii", *lod_settings(isle)))


NETWORK = REPO / "newworld/sources/travel/network.json"
MENU = REPO / "newworld/sources/travel/menu.json"


def crossings(plan: dict, network: dict) -> list[dict]:
    """The network's routes whose two ends lie in different worldspaces: a crossing, made by a boat's move to the far
    end's marker with a loading screen."""
    out = []
    for r in network.get("routes", []):
        a, b = of_place(plan, r["a"]), of_place(plan, r["b"])
        if a and b and a != b:
            out.append({"a": r["a"], "b": r["b"], "mode": r["mode"], "worlds": [a, b]})
    return out


def readback_rows(plugin: Path, header: dict, network: Path = NETWORK, menu: Path = MENU) -> list[tuple]:
    """The read-back's worldspaces rows from the dump's header (NewWorldVerify.cs `worlds`) and the plan beside the file."""
    plan_p = plugin / "worldspaces.json"
    if not plan_p.exists():
        return [("the world file's worldspaces plan (worldspaces.json)", "none", True, "one worldspace: the step has not run")]
    plan = json.loads(plan_p.read_text())
    worlds = {w["edid"]: w for w in header.get("worlds", [])}
    if not plan.get("split", True):
        return [("one worldspace while the origin is the map's own (the split follows the origin's move)", sorted(worlds),
                 sorted(worlds) == [plan["mainland"]["edid"]], "")]
    want = [plan["mainland"]["edid"]] + [s["edid"] for s in plan["isles"]]
    rows = [("the file holds the plan's worldspaces", sorted(worlds), all(e in worlds for e in want),
             ", ".join(e for e in want if e not in worlds))]
    for e in want:
        w = worlds.get(e, {})
        b = w.get("borders", [])
        rows.append((f"{e}: one border region of one polygon", b, len(b) == 1 and b[0] >= 4,
                     f"{w.get('own_cells', 0)} cells of its own, {w.get('scenery_cells', 0)} scenery, {w.get('map_markers', 0)} map markers"))
    tp = plugin / "map/teleports.json"
    if tp.exists():
        bad, n = [], 0
        for t in json.loads(tp.read_text()).get("teleports", []):
            if t.get("coc") in (None, "ArgoniaNWStart"):
                continue
            i = of_cell(plan, *t["cell"])
            home = plan["mainland"]["edid"] if i == MAINLAND else plan["isles"][i]["edid"]
            n += 1
            if t["coc"] not in worlds.get(home, {}).get("named", []):
                bad.append(f"{t['coc']} not in {home}")
        rows.append(("every teleport cell (`coc`, the travel power's buttons) is named in its own worldspace", f"{n - len(bad)}/{n}",
                     not bad, "; ".join(bad[:4])))
    if network.exists():
        cx = crossings(plan, json.loads(network.read_text()))
        isles = {s["edid"] for s in plan["isles"] if s["regions"]}   # a test isle by box (the small world) has no route
        reached = {w for c in cx for w in c["worlds"]}
        rows.append(("every isle is reached by a crossing of the travel network", [f"{c['a']}-{c['b']}" for c in cx],
                     isles <= reached, ", ".join(sorted(isles - reached))))
    if menu.exists():
        doc = json.loads(menu.read_text())
        root = doc["pages"][doc["root"]]["buttons"]
        pages = {b.get("page") for b in root}
        miss = [s["edid"] for s in plan["isles"] if s["regions"] and f"isle-{s['id']}" not in pages]
        rows.append(("the travel power's first page has a button for each isle", sorted(p for p in pages if p and p.startswith("isle-")),
                     not miss, ", ".join(miss)))
    return rows


def homes(root: Path = ROOT, db: Path = DB, config: Path = CONFIG) -> dict[str, str]:
    """Every place's worldspace edid: the world file's plan's when it is made, else from the config, the cells by
    region and the database (no land: the borders are not needed for membership)."""
    plan = load(root)
    if plan:
        return plan["places"]
    if not (root / "cell_region.json").exists() or not split_now():
        return {}
    places = [json.loads(ln) for ln in (db / "place.jsonl").read_text().splitlines() if ln.strip()]
    return make(json.loads(config.read_text()), set(), region_cells(root), places)["places"]


ESM = "ArgoniaNewWorld.esm"
ID_ISLE_WORLD = 0xE00010   # NewWorldWorldspaces.cs IdIsleWorld: isle i's WRLD 0xE00010 + 4i
_PLAN: dict = {}


def form_key(plan: dict, edid: str) -> str:
    """The WRLD form key of a worldspace of the plan, as the quest forms and the place layer name it."""
    if edid == plan["mainland"]["edid"]:
        return f"000800:{ESM}"
    s = next(s for s in plan["isles"] if s["edid"] == edid)
    return f"{ID_ISLE_WORLD + 4 * s['index']:06X}:{ESM}"


def exterior(x: float, y: float, root: Path = ROOT) -> tuple[str, float, float]:
    """An exterior position in the mainland's numbering -> (its worldspace's form key, x, y in that worldspace): the
    world file's plan when it is made, else the plan the sources give (membership needs no land)."""
    if root not in _PLAN:
        plan = load(root)
        if plan is None and (root / "cell_region.json").exists() and split_now():
            plan = make(json.loads(CONFIG.read_text()), set(), region_cells(root), [])
        _PLAN[root] = plan
    plan = _PLAN[root]
    if plan is None:
        return f"000800:{ESM}", x, y
    edid, wx, wy = to_world(plan, x, y)
    return form_key(plan, edid), wx, wy


def mainland(config: Path = CONFIG) -> str:
    return json.loads(config.read_text())["mainland"]["edid"]


def load(root: Path = ROOT) -> dict | None:
    p = root / "plugin/worldspaces.json"
    return json.loads(p.read_text()) if p.exists() else None


def split_now(config: Path = CONFIG) -> bool:
    """The split follows the origin: none while the origin is the map's own (frame.SHIFT 0, 0)."""
    from tools.newworld import frame
    return tuple(frame.SHIFT) != (0, 0) or "limit_box" in json.loads(config.read_text())["mainland"]


def unsplit(cfg: dict) -> dict:
    """The plan while the origin is the map's own (frame.SHIFT 0, 0): the province lies wholly beyond any limit, so the
    split waits for the origin's move and the world is one worldspace. The step leaves the file as it is."""
    return {"schema": 1, "split": False, "mainland": {"edid": cfg["mainland"]["edid"], "name": cfg["mainland"].get("name", ""),
            "limit_box": None, "border": [], "water_left_cells": None}, "isles": [], "places": {}, "faults": []}


def _boxes_in_world(cfg: dict, shift: tuple[int, int]) -> dict:
    """A box a config writes out (the small world's limit and test isle) is in the map's own numbering, as every
    source is; the plan is made in the world's, so each box takes the origin's shift."""
    dx, dy = int(shift[0]), int(shift[1])
    move = lambda b: [b[0] + dx, b[1] + dy, b[2] + dx, b[3] + dy]
    out = json.loads(json.dumps(cfg))
    if "limit_box" in out["mainland"]:
        out["mainland"]["limit_box"] = move(out["mainland"]["limit_box"])
    for s in out.get("isles", []):
        if "box" in s:
            s["box"] = move(s["box"])
    return out


def build(root: Path = ROOT, config: Path = CONFIG, db: Path = DB, shift: tuple[int, int] | None = None) -> dict:
    """The plan. The split follows the origin: at the map's own origin (and no limit given as a box, as the small
    world gives one) it is the unsplit plan."""
    cfg = json.loads(config.read_text())
    if shift is None:
        from tools.newworld import frame
        shift = frame.SHIFT
    if tuple(shift) == (0, 0) and "limit_box" not in cfg["mainland"]:
        return unsplit(cfg)
    places = [json.loads(ln) for ln in (db / "place.jsonl").read_text().splitlines() if ln.strip()]
    return make(_boxes_in_world(cfg, shift), land_cells(root), region_cells(root), places) | {"split": True}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.newworld.worldspaces")
    ap.add_argument("cmd", choices=("plan", "show", "others"))
    ap.add_argument("files", nargs="*", help="others: <before esm> <after esm>")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--config", default=str(CONFIG))
    ap.add_argument("--db", default=str(DB))
    a = ap.parse_args(argv)
    root = Path(a.root)
    if a.cmd == "others":
        bad = others_same(Path(a.files[0]), Path(a.files[1]))
        print(f"  {'PASS' if not bad else 'FAIL'} every record that is not a world's is unchanged by the worldspaces step: {len(bad)} faults")
        for f in bad[:10]:
            print("    " + f)
        return 1 if bad else 0
    plan = build(root, Path(a.config), Path(a.db))
    if a.cmd == "plan":
        if plan["faults"]:
            for f in plan["faults"]:
                print("FAULT " + f, file=sys.stderr)
            return 1
        out = root / "plugin/worldspaces.json"
        tmp = out.with_suffix(".tmp")
        tmp.write_text(json.dumps(plan, indent=1) + "\n")
        tmp.replace(out)
        for s in plan["isles"]:
            write_lod(root / "plugin/map/LODSettings" / f"{s['edid']}.lod", s)
    m = plan["mainland"]
    if not plan.get("split", True):
        print(f"one worldspace, {m['edid']}: the origin is the map's own, and the isles are split after its move")
        return 0
    print(f"mainland {m['edid']}: limit {m['limit_box']}, border {len(m['border'])} points, open water left before an isle's land: {m['water_left_cells']} cells")
    for s in plan["isles"]:
        n = sum(1 for v in plan["places"].values() if v == s["edid"])
        print(f"isle {s['edid']}: box {s['box']}, offset {s['offset']}, border {len(s['border'])} points, {n} places, "
              f"scenery {s['scenery_box']}, open water left before the mainland: {s['water_left_cells']} cells")
    for f in plan["faults"]:
        print("FAULT " + f)
    return 1 if plan["faults"] else 0


if __name__ == "__main__":
    sys.exit(main())
