"""The new world's interactive map (nw-01 step 5): one self-contained page, `out/newworld/map/index.html`, built from
the database and the terrain, for a reader who knows nothing of the map. Published as a Claude Artifact.

Layers: the terrain (hillshade over the heightmap, water at the one water level; the water and land masks when no
terrain is built yet), Project Tamriel's original map for comparison, regions, danger bands per cell, roads, borders,
places (coloured by culture, shaped by kind). Tapping a place or a region opens everything researched about it, in
words: ids and codes are turned into names.

    python3 -m tools.newworld.map_page        # out/newworld/map/index.html
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from collections import defaultdict

import numpy as np
from PIL import Image

from tools.argonia_world import db
from tools.newworld import atlas_state, frame as f, outlines, place_record
from tools.newworld.design_pages import dungeon_pages

OUT = f.OUT / "map"
TEMPLATE = f.REPO / "tools" / "newworld" / "map_page.html"
STATE_BODY = {"xeech-leel": "The Xeech-Leel here", "toh-reel-ka": "The Toh-Reel-Ka here"}
SCALE = 0.5         # image layers at half the map's resolution (1760 x 1420 px): 5.9 m a pixel


def terrain_image(scale: float = SCALE) -> tuple[Image.Image, str]:
    """The terrain layer at map pixels: shaded relief and water depth from the built heightmap, resampled onto the
    map frame; the masks alone when no terrain is built."""
    SCALE = scale  # noqa: N806 (the module default, overridden for the tile pyramid)
    w, h = int(f.WIDTH_PX * SCALE), int(f.HEIGHT_PX * SCALE)
    tb = f.OUT / "terrain" / "build.json"
    water = np.asarray(Image.open(f.OUT / "raster" / "water.png").convert("L").resize((w, h))) > 127
    foreign = np.asarray(Image.open(f.OUT / "raster" / "foreign.png").convert("L").resize((w, h))) > 127
    if tb.exists():
        b = json.loads(tb.read_text())
        hm = np.load(f.OUT / "terrain" / "heightmap.npy", mmap_mode="r")     # game units
        out = np.empty((h, w, 3), np.uint8)
        for y0 in range(0, h, BAND):      # a band of rows at a time: the whole map's arrays at once were 3.5 GB
            out[y0:y0 + BAND] = terrain_band(hm, b, water, foreign, scale, y0, min(h, y0 + BAND))
        return Image.fromarray(out), "terrain"
    return Image.fromarray(masks_rgb(water, foreign)), "masks"


BAND = 256            # the rows of terrain drawn at once


def terrain_band(hm: np.ndarray, b: dict, water: np.ndarray, foreign: np.ndarray, scale: float, y0: int, y1: int) -> np.ndarray:
    """The terrain layer's rows y0 to y1. The slope at a row is read from the rows beside it, so one more is taken each
    side and the bands meet as if drawn whole."""
    top, end = max(0, y0 - 1), min(water.shape[0], y1 + 1)
    level = b["water_level_units"] / f.UNITS_PER_METRE
    # map pixel centres -> world -> heightmap sample
    ys, xs = np.mgrid[top:end, 0:water.shape[1]]
    wx, wy = f.px_to_world((xs + 0.5) / scale, (ys + 0.5) / scale)
    col = np.round((wx - b["origin_world_x"]) / b["sample_units"]).astype(int)
    row = np.round((b["origin_world_y"] - wy) / b["sample_units"]).astype(int)
    built = (col >= 0) & (col < hm.shape[1]) & (row >= 0) & (row < hm.shape[0])
    col = np.clip(col, 0, hm.shape[1] - 1)
    row = np.clip(row, 0, hm.shape[0] - 1)
    zz = hm[row, col].astype(np.float32) / f.UNITS_PER_METRE - level
    gy, gx = np.gradient(zz)
    mine = slice(y0 - top, y1 - top)
    zz, gy, gx, built, water, foreign = zz[mine], gy[mine], gx[mine], built[mine], water[y0:y1], foreign[y0:y1]
    px_m = 1 / scale * f.UNITS_PER_PX / f.UNITS_PER_METRE
    nx, ny = -gx / px_m, -gy / px_m
    shade = np.clip((nx * -0.6 + ny * 0.6 + 1) / np.sqrt(nx * nx + ny * ny + 1), 0, 1.4)
    hi = np.clip(zz / 120, 0, 1)
    land = np.stack([110 + 100 * hi, 128 + 70 * hi, 84 + 90 * hi], -1)
    deep = np.clip(-zz / 25, 0, 1)
    sea = np.stack([92 - 50 * deep, 132 - 60 * deep, 140 - 40 * deep], -1)
    rgb = np.where((zz > 0)[..., None], land * shade[..., None], sea)
    rgb[foreign & (zz > 0)] = rgb[foreign & (zz > 0)] * 0.55 + 70
    # beyond the built heightmap (the map's margins, the north past the terrain's scope) the ground is read
    # from the map's own masks, never stretched from the heightmap's edge
    rgb[~built] = masks_rgb(water, foreign)[~built]
    return np.clip(rgb, 0, 255).astype(np.uint8)


RELIEF_STEP = 8      # the height read-out's grid: every 8th heightmap sample (1024 units, a quarter of a game cell)


def relief_data() -> dict | None:
    """The relief the page shows, named: the terrain build's id and date, its heightmap's checksum (refused when the
    heightmap on disk is not the build's own), and a coarse height grid in metres for the pointer's read-out."""
    import base64
    import hashlib
    tb = f.OUT / "terrain" / "build.json"
    if not tb.exists():
        return None
    b = json.loads(tb.read_text())
    npy = f.OUT / "terrain" / "heightmap.npy"
    h = hashlib.sha256()
    with npy.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 24), b""):
            h.update(chunk)
    if h.hexdigest() != b["sha256"]:
        raise SystemExit(f"map_page: {npy} is not terrain build {b['id']}'s heightmap (checksum differs): rebuild the terrain stage first")
    hm = np.load(npy, mmap_mode="r")[::RELIEF_STEP, ::RELIEF_STEP]
    m = np.round((np.asarray(hm, np.float32) - b["water_level_units"]) / f.UNITS_PER_METRE).astype("<i2")
    i = b["id"]
    return {"id": i, "date": f"{i[0:4]}-{i[4:6]}-{i[6:8]} {i[9:11]}:{i[11:13]} UTC", "sha": b["sha256"][:12],
            "x0": b["origin_world_x"], "y0": b["origin_world_y"], "step": b["sample_units"] * RELIEF_STEP,
            "w": int(m.shape[1]), "h": int(m.shape[0]), "m": base64.b64encode(m.tobytes()).decode(),
            "px": {"x0": f.X0_PX, "y0": f.Y0_PX, "upp": f.UNITS_PER_PX, "scale": SCALE}}


KIND_LABEL = {"ocean": "Open sea", "shallow-coast": "Shallow coast", "bay": "Bay", "estuary": "Estuary",
              "river": "River", "stream": "Stream", "lake": "Lake", "pond": "Pond", "green-marsh": "Green marsh",
              "blackwater-swamp": "Blackwater swamp"}


LIMIT_RECOMMENDED = (10, -166)   # on the source map's own numbering: the agent's recommended origin (#111)


def limit_data() -> dict:
    """The worldspace-limit layer's data (docs/design/world-origin.md): the limit in Skyrim cells, the recommended
    origin and the origin as it stands (both in the world's present numbering), and the province's dry land as
    [map cell x, map cell y, dry Skyrim cells of its four], so the page can count what a position holds."""
    from tools.newworld import origin as org
    rec = [LIMIT_RECOMMENDED[0] + f.SHIFT[0], LIMIT_RECOMMENDED[1] + f.SHIFT[1]]
    out = {"half": org.LIMIT, "rec": rec, "now": [0, 0], "src": [-f.SHIFT[0], -f.SHIFT[1]], "land": []}
    hm, scope, margin = f.OUT / "terrain/heightmap.npy", f.OUT / "scope_cells.json", f.OUT / "margin_cells.json"
    if not (hm.exists() and scope.exists() and margin.exists()):
        return out
    b = json.loads((f.OUT / "terrain/build.json").read_text())
    h = np.load(hm, mmap_mode="r")
    ny, nx = (h.shape[0] - 1) // 32, (h.shape[1] - 1) // 32
    dry = np.asarray(h[:ny * 32, :nx * 32]).reshape(ny, 32, nx, 32).max(axis=(1, 3)) > b["water_level_units"]
    cx0, cy0 = int(b["origin_world_x"]) // org.CELL, int(b["origin_world_y"]) // org.CELL - 1
    province = {tuple(c) for c in json.loads(scope.read_text())} - {tuple(c) for c in json.loads(margin.read_text())}
    n: dict = defaultdict(int)
    for y, x in zip(*np.nonzero(dry)):
        m = ((int(x) + cx0) // 2, (cy0 - int(y)) // 2)
        if m in province:
            n[m] += 1
    out["land"] = [[mx, my, k] for (mx, my), k in sorted(n.items())]
    return out


def worldspace_data() -> dict:
    """The worldspaces layer (docs/design/worldspaces.md): each worldspace's name and border, in map pixels at SCALE,
    and each place's worldspace; the world file's plan when it is made, else the plan as the sources give it."""
    from tools.newworld import worldspaces as W
    try:
        plan = W.load(f.OUT) or W.build(f.OUT)
    except (FileNotFoundError, KeyError, ValueError):
        return {"worlds": [], "places": {}}
    worlds = [{"edid": plan["mainland"]["edid"], "name": plan["mainland"].get("name", "Mainland"), "off": [0, 0],
               "border": plan["mainland"]["border"]}]
    worlds += [{"edid": s["edid"], "name": s["name"], "off": s["offset"], "border": s["border"]} for s in plan["isles"]]
    out = []
    for w in worlds:
        dx, dy = w["off"]
        pts = [f.world_to_px(x - dx * W.CELL, y - dy * W.CELL) for x, y in w["border"]]
        out.append({"edid": w["edid"], "name": w["name"], "off": w["off"],
                    "p": [round(v * SCALE, 1) for xy in pts for v in xy]})
    names = {w["edid"]: w["name"] for w in out}
    return {"worlds": out, "places": {k: names.get(v, v) for k, v in plan["places"].items()}}


def water_layer(region_names: dict) -> list:
    """The classified water bodies (tools/newworld/water_kinds.py) for the water editor, indexed by their number in
    the body raster (published beside the page as water_index.png at full resolution, for tapping)."""
    js = f.OUT / "water_classified.json"
    if not js.exists():
        return []
    rows = json.loads(js.read_text())
    by_id = {b["id"]: b["raster_index"] for b in rows}
    out = [None] * (len(rows) + 1)
    for b in rows:
        out[b["raster_index"]] = [b["id"], b["water_kind_id"], int(bool(b["flows"])), b.get("flow_deg"), b["speed"],
                                  round(b["label_px"] * SCALE, 1), round(b["label_py"] * SCALE, 1),
                                  round(b["area_m2"] / 1e4, 2), region_names.get(b.get("region_id"), "the margin"),
                                  b["why"], by_id.get(b.get("downstream_id")), b.get("name"), b.get("set_by"),
                                  b.get("width_m")]
    return out


def masks_rgb(water: np.ndarray, foreign: np.ndarray) -> np.ndarray:
    """Land, foreign land and water from the raster masks alone, flat colours."""
    rgb = np.zeros(water.shape + (3,), np.uint8)
    rgb[~water] = (150, 156, 112)
    rgb[foreign & ~water] = (128, 126, 118)
    rgb[water] = (70, 108, 122)
    return rgb


def travel_data(w: db.World) -> dict:
    """The fast travel network as the database holds it, built each time from newworld/sources/travel/network.json
    (tools/newworld/travel.py measures each link's way, fare and hours): stops by place and mode, links by pair."""
    ops = {o.id: o for o in w.rows("travel_operator")}
    links = {}  # the table holds each link both ways at the same fare and hours; the page draws it once
    for r in w.rows("travel_route"):
        links.setdefault((min(r.from_place_id, r.to_place_id), max(r.from_place_id, r.to_place_id), r.travel_mode_id), r)
    return {
        "modes": {m.id: {"n": m.name, "by": m.operated_by} for m in w.rows("travel_mode")},
        "stops": [{"p": s.place_id, "m": s.travel_mode_id, "op": ops[s.travel_operator_id].name if s.travel_operator_id
                   in ops else None, "rank": s.rank, "why": s.why} for s in w.rows("travel_stop")],
        "links": [{"a": r.from_place_id, "b": r.to_place_id, "m": r.travel_mode_id, "d": r.distance_m,
                   "sea": r.open_sea_m, "fare": r.fare, "h": r.hours, "why": r.why} for r in links.values()],
    }


def signpost_data() -> list:
    """The signposts the road network asks for (tools/newworld/signposts.py plan): each junction's mark and the
    settlements its arms name, farthest first, as the post carries them top down."""
    from tools.newworld import signposts
    fp = signposts.footprints()   # a junction inside a place's built area has no post: the place's streets sign it
    out = []
    for p in signposts.plan():
        if signposts.inside(fp, p["x"], p["y"]):
            continue
        px, py = (p["px"], p["py"]) if p["px"] is not None else f.world_to_px(p["x"], p["y"])   # a patched post has no pixel
        out.append({"x": round(px * SCALE, 1), "y": round(py * SCALE, 1), "arms": [a["name"] for a in p["arms"]]})
    return out


def data(w: db.World) -> dict:
    kinds = {k.id: k for k in w.rows("place_kind")}
    tiers = {t.id: t for t in w.rows("statement_tier")}
    aspects = {a.id: a.about for a in w.rows("note_aspect")}
    bands = {b.id: b for b in w.rows("danger_band")}
    sources = {s.id: s for s in w.rows("source")}
    cultures = {c.id: c for c in w.rows("culture")}
    regions = {r.id: r for r in w.rows("region")}
    symbols = {s.id: s for s in w.rows("symbol")}
    needs = {n.id: n.about for n in w.rows("terrain_need")}
    give_kinds = {g.id: g for g in w.rows("give_kind")}

    def notes(rid: str) -> list:                # a region's notes, each with its sources
        srcs = defaultdict(list)
        for s in w.rows("region_note_source", region_id=rid):
            src = sources[s.source_id]
            srcs[s.aspect_id].append({"t": src.title, "u": src.url, "k": src.kind, "s": s.locator})
        order = list(aspects)
        return [{"a": n.aspect_id.capitalize(), "t": n.text, "tier": n.statement_tier_id, "src": srcs.get(n.aspect_id, [])}
                for n in sorted(w.rows("region_note", region_id=rid), key=lambda n: order.index(n.aspect_id))]

    said = defaultdict(dict)
    for n in w.rows("place_note"):
        said[n.place_id][n.aspect_id] = n.text
    kit_names = {k["id"]: k["name"] for k in map(json.loads, filter(str.strip, place_record.KITS.read_text(encoding="utf-8").splitlines()))}
    titles = quest_titles()
    design = {r.place_id: r for r in w.rows("place_design")}
    role = {r.place_id: r for r in w.rows("place_role")}
    asked = defaultdict(list)
    for r in w.rows("place_quest_asker"):
        asked[r.place_id, r.seq].append(titles.get(r.asked_by, r.asked_by))

    def record(pid: str) -> dict:
        """The place's record as the page shows it (docs/design/place-record.md): each fact from its one table."""
        d, n = design.get(pid), said[pid]
        by_seq = lambda t: sorted(w.rows(t, place_id=pid), key=lambda r: r.seq)
        out = {"what": d.what if d else None, "best": d.give_seq if d else None,
               "role": [role[pid].role, role[pid].role_why] if pid in role else None,
               "secs": [[a, head, n.get(a)] for a, (head, _) in place_record.SECTIONS.items() if n.get(a)],
               **{a: n.get(a) for a in place_record.CHARACTER}, "under": d.under_scale if d else None,
               "asks": [[asked[pid, q.seq], q.needs] for q in by_seq("place_quest_need")],
               "rests": [{"t": sources[r.source_id].title, "u": sources[r.source_id].url, "s": r.locator, "r": r.rests} if r.source_id
                         else {"r": r.rests} for r in by_seq("place_lore")],
               "hands": [[i.faction, i.what] for i in sorted(w.rows("place_influence", place_id=pid), key=lambda i: i.ord)
                         if i.faction != "none"],
               "state": [[STATE_BODY[x.body], " ".join(filter(None, (x.text, x.hooks)))] for x in w.rows("place_state", place_id=pid)],
               "named": named(w.get("place_name", pid), by_seq("place_name_word"))}
        if d:
            out |= drawn(d.outline)
            out["made"] = {"kits": [kit_names.get(k.kit_id, k.kit_id) + (f" ({k.part})" if k.part else "") for k in by_seq("place_kit")],
                           "materials": d.materials, "rooms": d.interiors, "brief": d.brief, "from": d.source_note,
                           "new": [x.piece + (f" (as {x.example})" if x.example else "") for x in by_seq("place_piece")]}
        return out

    def band(b):
        return f"{b} · {bands[b].label}" if b else None

    danger = {r.place_id: r for r in w.rows("place_danger")}
    dispositions = {d.id: d for d in w.rows("disposition")}
    laws = {r.id: r for r in w.rows("law")}
    law = {r.place_id: r for r in w.rows("place_law")}
    names = {p.id: p.name for p in w.rows("place")}
    src_place = {s.id: s for s in w.rows("source_place")}
    src_of = {r.place_id: src_place[r.source_place_id] for r in w.rows("place_source") if r.rank == 0}
    enc = defaultdict(list)
    for e in w.rows("place_encounter"):
        enc[e.place_id].append(e)
    ground = {(c.x, c.y): c for c in w.rows("cell")}
    places = []
    for p in w.rows("place"):
        pd, c = danger[p.id], ground[(p.cell_x, p.cell_y)]
        places.append({
            "id": p.id, "n": p.name, "label": p.map_label, "x": round(p.px * SCALE, 1), "y": round(p.py * SCALE, 1),
            "type": kinds[p.place_kind_id].label, **record(p.id), "fam": kinds[p.place_kind_id].family, "kid": p.place_kind_id,
            "sym": symbols[p.symbol_id].label, "symid": p.symbol_id,
            "cul": p.culture_id, "reg": p.region_id, "cell": [p.cell_x, p.cell_y],
            "skyrim_cell": [int(p.world_x // f.SKYRIM_CELL_UNITS), int(p.world_y // f.SKYRIM_CELL_UNITS)],
            "world": [round(p.world_x), round(p.world_y)], "water": p.on_water, "sure": p.read_sure,
            "status": p.status, "held": None if any(i.role == "governs" and i.faction != "none" for i in w.rows("place_influence", place_id=p.id)) else p.held_by, "pop": p.population, "radius": p.footprint_radius_m,
            "siting": p.siting, "band": band(p.danger_band_id),
            "src": (f"{src_of[p.id].name} ({src_of[p.id].kind}, {src_of[p.id].plugin}; source {src_of[p.id].id})"
                    if p.id in src_of else None), "bandid": p.danger_band_id, "imp": p.importance,
            "disp": pd.disposition_id, "danger": [
                ["Disposition", dispositions[pd.disposition_id].label, None, pd.disposition_why],
                ["Ground", band(c.danger_band_id), c.danger_band_id, c.danger_why],
                ["Strength inside", band(pd.strength_band_id), pd.strength_band_id, pd.strength_why],
                ["Way in", band(pd.reach_band_id), pd.reach_band_id, pd.reach_why],
                ["Reward", band(pd.reward_band_id), pd.reward_band_id, pd.reward_why
                 + (" (the owner's call)" if pd.by == "owner" else "")]],
            "rew": pd.reward_band_id,
            "law": [laws[law[p.id].law_id].label, laws[law[p.id].law_id].about,
                    law[p.id].why + (f"; sentences are served at {names[law[p.id].jail_place_id]}"
                                     if law[p.id].jail_place_id and law[p.id].jail_place_id != p.id else "")],
            "enc": [{"d": g.detail, "k": give_kinds[g.give_kind_id].name, "spot": g.spot,
                     "at": f"{round(g.bearing_deg)}°, {round(g.distance_m)} m", "s": e.strength_band_id,
                     "sl": band(e.strength_band_id), "sw": e.strength_why, "r": e.reward_band_id,
                     "rl": band(e.reward_band_id), "rw": e.reward_why}
                    for e in enc[p.id] for g in [w.get("place_give", p.id, e.give_seq)]],
            "sum": p.summary, "lore": p.lore_page, "tier": p.statement_tier_id,
            "alias": [a.alias for a in w.rows("place_alias", place_id=p.id)],
            "needs": [{"n": needs[t.terrain_need_id], "r": t.radius_m, "why": t.why}
                      for t in w.rows("place_terrain_need", place_id=p.id)],
            "gives": [{"k": give_kinds[g.give_kind_id].name, "g": give_kinds[g.give_kind_id].group, "d": g.detail,
                       "c": g.count, "r": give_kinds[g.reward_kind_id].name if g.reward_kind_id else None,
                       "seq": g.seq, "near": g.setting == "nearby"}
                      for g in sorted(w.rows("place_give", place_id=p.id), key=lambda g: g.seq)],
        })
    regs = []
    for r in w.rows("region"):
        regs.append({"id": r.id, "n": r.name, "kind": r.kind, "hex": r.map_hex, "x": r.label_px * SCALE,
                     "y": r.label_py * SCALE, "sum": r.summary, "landform": r.landform,
                     "elev": [r.elevation_floor_m, r.elevation_summit_m], "biome": r.biome, "climate": r.climate,
                     "cul": r.culture_id, "band": band(r.danger_band_id), "tier": r.statement_tier_id,
                     "notes": notes(r.id)})
    cells = [[c.x, c.y, c.region_id, c.danger_band_id, round(c.land_share, 2), c.danger_why]
             for c in w.rows("cell")]
    roads = []
    for r in w.rows("road"):
        pts = [(v.px * SCALE, v.py * SCALE) for v in w.rows("road_vertex", road_id=r.id)]
        roads.append({"c": r.road_class_id, "p": [round(v, 1) for xy in simplify(pts, 0.6) for v in xy],
                      "len": r.length_m})
    borders = defaultdict(list)
    for v in w.rows("border_vertex"):
        borders[(v.border_id, v.part)].append((v.px * SCALE, v.py * SCALE))
    bl = [{"k": k[0], "p": [round(v, 1) for xy in simplify(pts, 0.8) for v in xy]} for k, pts in borders.items()]
    frame = {"x0": f.X0_PX * SCALE, "y0": f.Y0_PX * SCALE, "cell": f.PX_PER_CELL * SCALE}
    return {
        "limit": limit_data(), "worldspaces": worldspace_data(),
        "places": places, "regions": regs, "cells": cells, "roads": roads, "borders": bl, "frame": frame,
        "identities": json.loads((f.REPO / "newworld/sources/styles/identities.json").read_text()),
            "cultures": {c.id: {"n": c.name, "hex": c.glyph_hex, "tint": c.tint_hex, "people": c.people,
                            "about": c.about, "why": c.why, "tier": c.statement_tier_id} for c in cultures.values()},
        "bands": {b.id: {"label": b.label, "about": b.about, "level": b.foe_level} for b in bands.values()},
        "dispositions": {d.id: {"label": d.label, "about": d.about} for d in dispositions.values()},
        "tiers": {t.id: t.about for t in tiers.values()},
        "kinds": {k.id: {"label": k.label, "about": k.about, "fam": k.family} for k in kinds.values()},
        "symbols": [{"id": s.id, "label": s.label, "glyph": s.glyph, "pt": s.pt_key_name, "meaning": s.meaning,
                     "why": s.why, "tier": s.statement_tier_id} for s in symbols.values()],
        "regionNames": {r.id: r.name for r in regions.values()},
        "travel": travel_data(w),
        "signposts": signpost_data(),
    }


def simplify(pts: list, tol: float) -> list:
    """Douglas-Peucker."""
    if len(pts) < 3:
        return pts
    a, b = np.array(pts[0]), np.array(pts[-1])
    ab = b - a
    n = np.hypot(*ab) or 1e-9
    d = [abs(ab[0] * (p[1] - a[1]) - ab[1] * (p[0] - a[0])) / n for p in pts[1:-1]]
    i = int(np.argmax(d))
    if d[i] > tol:
        return simplify(pts[:i + 2], tol)[:-1] + simplify(pts[i + 1:], tol)
    return [pts[0], pts[-1]]


TILE = 512
TERRAIN_SCALE = 1.6        # the heightmap's own resolution: 128 units a sample against 204.8 a map pixel


def pyramid(img: Image.Image, native: float, name: str, q: int = 80) -> dict:
    """A tile pyramid of `img` (map pixels x `native`): 512 px WebP tiles at native, native/2, ... down to a level
    that fits in two tiles; out/newworld/map/tiles/<name>/<level>/<col>_<row>.webp. Returns the level table the page
    reads (scale = image px per page unit, the page working at SCALE map px a unit)."""
    levels, cur, z = [], img, 0
    while True:
        levels.append(cur)
        if max(cur.size) <= 2 * TILE:
            break
        cur = cur.resize((max(1, cur.width // 2), max(1, cur.height // 2)), Image.LANCZOS)
    levels.reverse()
    meta = []
    for z, im in enumerate(levels):
        d = OUT / "tiles" / name / str(z)
        d.mkdir(parents=True, exist_ok=True)
        cols, rows = -(-im.width // TILE), -(-im.height // TILE)
        for c in range(cols):
            for r in range(rows):
                im.crop((c * TILE, r * TILE, min(im.width, (c + 1) * TILE), min(im.height, (r + 1) * TILE))) \
                    .save(d / f"{c}_{r}.webp", "WEBP", quality=q, method=5)
        sc = native / (2 ** (len(levels) - 1 - z)) / SCALE
        meta.append({"z": z, "s": round(sc, 6), "c": cols, "r": rows, "w": im.width, "h": im.height})
    return {"name": name, "tile": TILE, "levels": meta}


def water_shapes(rows: list) -> dict:
    """Every water body's outline traced from the full-resolution body raster (sub-pixel, lightly smoothed), in page
    units, so the water stays crisp at any zoom: {raster index: [ring, ...]} with each ring a flat [x, y, ...]."""
    from skimage.measure import approximate_polygon, find_contours
    from scipy import ndimage as ndi
    r = np.asarray(Image.open(f.OUT / "water_classified.png")).astype(np.int32)
    out = {}
    for k, sl in enumerate(ndi.find_objects(r), 1):
        if sl is None:
            continue
        # padded with dry ground on every side, so a body touching the raster's edge still traces as closed rings
        # (an open contour closed by the page joins its two far ends: one straight edge across the map)
        y0, x0 = sl[0].start - 2, sl[1].start - 2
        m = np.pad((r[sl] == k).astype(np.float32), 2)
        m = ndi.gaussian_filter(m, 1.2)
        rings = []
        for c in find_contours(m, 0.5):
            c = approximate_polygon(c, 0.25)
            if len(c) < 3:
                continue
            xy = np.empty(2 * len(c))
            xy[0::2] = (c[:, 1] + x0 + 0.5) * SCALE
            xy[1::2] = (c[:, 0] + y0 + 0.5) * SCALE
            rings.append(np.round(xy, 2).tolist())
        if rings:
            out[k] = rings
    return out


def shape_faults(shapes: dict, w: float, h: float) -> list:
    """What is wrong with the traced water rings: a ring not closed or a point outside the map. The page fills each
    ring, so an open one is closed by a straight edge between its two far ends: a huge wedge of water across the map.
    (A long straight edge in itself is fine: the simplified outline of a straight shore.)"""
    bad = []
    for k, rings in shapes.items():
        for r in rings:
            xs, ys = r[0::2], r[1::2]
            if (xs[0], ys[0]) != (xs[-1], ys[-1]):
                bad.append(f"body {k}: a ring not closed")
            if min(xs) < 0 or min(ys) < 0 or max(xs) > w or max(ys) > h:
                bad.append(f"body {k}: a ring outside the map")
    return bad


def place_maps() -> dict:
    """Each drafted place's map (tools/places/placemap.py: drawn again only where something it shows has changed) and the
    studio's code that draws it, copied beside the page: places/<id>.json, js/placemap.js, css/placemap.css. The page loads a map only
    when it is opened. {place_id: {file, built, key}}."""
    import shutil
    from tools.places import draft_bundle, placemap
    out = {}
    for d in ("places", "js", "css", "stills"):
        shutil.rmtree(OUT / d, ignore_errors=True)
        (OUT / d).mkdir(parents=True)
    web = f.REPO / "tools" / "places" / "studio" / "web"
    shutil.copy(web / "js" / "placemap.js", OUT / "js" / "placemap.js")
    shutil.copy(web / "css" / "placemap.css", OUT / "css" / "placemap.css")
    # the drafted places as committed (a place with its draft ledger), never what out/ happens to hold a bundle for
    places = f.REPO / "newworld" / "places"
    from tools.newworld import stills   # each place's recent stills: pins on its map, its view from the air
    shots = {e["place"]: e for e in stills.build(OUT / "stills", f.REPO)["places"]}
    from tools.ingame import walkfilm   # each place's latest walk film, copied only once it reads whole
    films = walkfilm.copy_latest(OUT / "films")
    for pid in sorted(p.name for p in places.iterdir() if (p / "place.json").exists() and (p / "ledger.jsonl").exists()):
        if "@" in pid:
            continue
        draft_bundle.build(pid)   # the draft bundle of the place as committed (keyed on its committed tree)
        got = placemap.ensure(pid)   # the map out/ holds only while its key stands: the key reads all the map is drawn from
        if not got.get("path"):
            continue
        m = json.loads(Path(got["path"]).read_text())
        # the same committed inputs give the same bytes: the map is dated by the last commit of what it is drawn from
        m["built"] = committed_at(f.REPO, atlas_state.map_pathspecs(pid))
        sh = shots.get(pid) or {}
        m["stills"] = [{**x, "file": f"stills/{x['file']}", "role": role} for role in ("bad", "good")
                       for x in sh.get(role, []) if x["outside"] and x["pos"]]
        (OUT / "places" / f"{pid}.json").write_text(json.dumps(m, separators=(",", ":"), sort_keys=True))
        out[pid] = {"file": f"places/{pid}.json", "built": m["built"][:16].replace("T", " ") + " UTC", "key": m["key"],
                    "stills": len(m["stills"])}
        if pid in films:
            out[pid]["film"] = {**films[pid], "file": f"films/{films[pid]['file']}"}
        qf = [{**e, "title": walkfilm.quest_title(e["quest"]), "file": f"films/{e['file']}"}
              for e in films.values() if e.get("quest") and e.get("starts_in") == pid]
        if qf:                                  # a quest's walk is shown on the page of the place it starts in
            out[pid]["questFilms"] = qf
        if sh.get("aerial"):
            out[pid]["aerial"] = {**sh["aerial"], "file": f"stills/{sh['aerial']['file']}"}
        from tools.places.studio import held   # the owner's work the committed files do not hold yet
        said = held.unfinalised(pid, places, placemap.tree_root(""))
        if said:
            out[pid]["studio"] = said
    return out


DESIGN = "design.md"   # a place's design, in its own folder (the skill place-design): shown on its Atlas page


def _inline(t: str) -> str:
    """One line of a design's markdown as safe HTML: escaped, **bold**, `code`, and a link kept as its words alone
    (a repo path does not open from the page)."""
    import html
    import re
    t = html.escape(t, quote=False)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"`([^`]+)`", r'<span class="mono">\1</span>', t)


def design_html(md: str) -> str:
    """A place's design.md as the HTML of its section on the place's page: headings (the page's own title left out,
    since the panel names the place), paragraphs, lists and tables; any other markdown is shown as its words."""
    out, para, items, rows = [], [], [], []

    def flush():
        if para:
            out.append(f"<p>{_inline(' '.join(para))}</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{_inline(i)}</li>" for i in items) + "</ul>")
            items.clear()
        if rows:
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows
                     if not set(r.replace("|", "").strip()) <= set("-: ")]
            head, body = cells[0], cells[1:]
            out.append('<div class="dz-wrap"><table class="dz"><thead><tr>' + "".join(f"<th>{_inline(c)}</th>" for c in head)
                       + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>"
                                                         for r in body) + "</tbody></table></div>")
            rows.clear()

    for ln in md.splitlines():
        s = ln.strip()
        if s.startswith("|"):
            if para or items:
                flush()
            rows.append(s)
            continue
        if rows:
            flush()
        if not s:
            flush()
        elif s.startswith("#"):
            flush()
            level = len(s) - len(s.lstrip("#"))
            if level > 1:
                out.append(f"<h{min(level + 2, 6)}>{_inline(s.lstrip('#').strip())}</h{min(level + 2, 6)}>")
        elif s[:2] in ("- ", "* "):
            if para:
                flush()
            items.append(s[2:])
        elif items and ln.startswith("  "):
            items[-1] += " " + s
        else:
            if items:
                flush()
            para.append(s)
    flush()
    return "".join(out)


def quest_titles() -> dict[str, str]:
    """{quest id: "Main quest 7, The Pale Harvest"} for each quest written, by its file's name."""
    out = {}
    for p in sorted(place_record.QUESTS.glob("*/*.yaml")):
        t = re.search(r"^title: *(.+)$", p.read_text(encoding="utf-8"), re.M)
        n = re.fullmatch(r"mn(\d\d)", p.stem)
        out[p.stem] = (f"Main quest {int(n[1])}, " if n else "") + (t[1].strip("\"' ") if t else p.stem)
    return out


def named(r, words: list) -> str | None:
    """Where a place's name comes from, in a sentence."""
    if r is None:
        return None
    if r.origin == "map":
        return "It stands on Project Tamriel's map" + (f", changed a little: {r.tweak}" if r.tweak else "") + "."
    if r.origin == "lore":
        return f"The lore has it ({r.source})."
    return (f"{r.given_by}: \"{r.means}\". " + "; ".join(f"{x.word}, {x.means} ({x.source})" for x in words)
            + (f". Like {r.pattern}" if r.pattern else "") + ".")


def drawn(outline: str | None) -> dict:
    """A place's outline as the page draws it."""
    if not outline:
        return {}
    polys = [(cut, [(round(x, 1), round(-y, 1)) for x, y in p]) for cut, p in outlines.polygons(outline)]
    xs, ys = zip(*(q for cut, p in polys if not cut for q in p))
    return {"box": [round(min(xs) - 1, 1), round(min(ys) - 1, 1), round(max(xs) - min(xs) + 2, 1), round(max(ys) - min(ys) + 1, 1)],
            "shape": [[int(cut), " ".join(f"{x:g},{y:g}" for x, y in p)] for cut, p in polys]}


def place_designs() -> dict:
    """{place_id: the HTML of its design} for every place folder with a design.md, as committed."""
    places = f.REPO / "newworld" / "places"
    return {d.name: design_html((d / DESIGN).read_text(encoding="utf-8"))
            for d in sorted(places.iterdir()) if "@" not in d.name and (d / DESIGN).is_file()}


def committed_at(repo: Path, paths: list[str]) -> str:
    """The UTC time of the last commit that touched any of the paths, as 2026-12-04T05:06:07Z ("" when none)."""
    import subprocess
    t = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%ct", "--", *paths], capture_output=True,
                       text=True).stdout.strip()
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(int(t))) if t else ""


def main() -> None:
    import shutil
    Image.MAX_IMAGE_PIXELS = None
    w = db.open(f.ROOT, cache=False)
    if (OUT / "tiles").exists():
        shutil.rmtree(OUT / "tiles")
    terr, kind = terrain_image(TERRAIN_SCALE)
    tiles = {"terrain": pyramid(terr, TERRAIN_SCALE, "terrain")}
    pt = Image.open(f.BASE_MAP).convert("RGB")
    tiles["pt"] = pyramid(pt, 1.0, "pt", 78)
    d = data(w)
    d["terrainKind"] = kind
    d["relief"] = relief_data() if kind == "terrain" else None
    d["size"] = [int(f.WIDTH_PX * SCALE), int(f.HEIGHT_PX * SCALE)]
    d["tiles"] = tiles
    html = TEMPLATE.read_text()
    wb = water_layer(d["regionNames"])
    d["water"] = {"bodies": wb, "kinds": KIND_LABEL, "scale": SCALE}
    OUT.mkdir(parents=True, exist_ok=True)
    if wb:
        rows = json.loads((f.OUT / "water_classified.json").read_text())
        r = np.asarray(Image.open(f.OUT / "water_classified.png")).astype(np.int32)
        shapes = water_shapes(rows)
        bad = shape_faults(shapes, r.shape[1] * SCALE, r.shape[0] * SCALE)
        if bad:
            raise SystemExit("water shapes: " + "; ".join(bad[:5]))
        (OUT / "water_shapes.json").write_text(json.dumps(shapes, separators=(",", ":")))
        rgb = np.zeros(r.shape + (3,), np.uint8)
        rgb[..., 0], rgb[..., 1] = r % 256, r // 256          # body number = red + 256 * green, for tapping
        Image.fromarray(rgb).save(OUT / "water_index_rgb.png", optimize=True)
        arrows = json.loads((f.OUT / "water_arrows.json").read_text()) if (f.OUT / "water_arrows.json").exists() else []
        (OUT / "water_arrows.json").write_text(json.dumps(
            [[round(x * SCALE, 1), round(y * SCALE, 1), deg, k] + [round(c * SCALE, 1) for c in pts]
             for x, y, deg, k, *pts in arrows], separators=(",", ":")))
    d["placeMaps"] = place_maps()
    d["designs"] = place_designs()
    dungeon_pages.atlas(OUT / "designs")
    html = html.replace("/*__DATA__*/null", json.dumps(d, separators=(",", ":")))
    (OUT / "index.html").write_text(html)
    atlas_state.record_build()   # what this build was made from: mark-published refuses it once its sources move
    files = sorted(p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file() and p.name != "index.html")
    rel = f"terrain build {d['relief']['id']}" if d["relief"] else kind
    print(f"{OUT / 'index.html'}: {len(html) / 1e6:.1f} MB; terrain layer from {rel}; {len(files)} supporting files")


if __name__ == "__main__":
    main()
