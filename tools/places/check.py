"""Read the built place layer back and fail on each item of the contract's check list (place-studio.md, Build).

    python -m tools.places check <place_id> [--out DIR] [--json]

Reads out/places/plugin/ArgoniaNWPlaces.esp (records by tools/ArgoniaPlaces/Build `dump`, navmesh by its bytes),
the place's shard plan (which records are this place's, and its place files' rows), the world ESM's facts round the
place (ground, refs) and the world's own navmesh beside ours. Exit 1 when any check fails; every check is a
function of one context dict, so tools/tests can feed it a small broken fixture each.

Checks: seat, overlap, doors, people, population (people against Skyrim's for the kind), navmesh, land, clear, services, nordic, rooms, levelled, plugin (masters, links),
jail, primitives, stock and promises (a stocked place: tools/places/stock/verify.py), and parity (the game shows
what the studio shows: enabled at the start, models and textures laid, load doors with teleports, sane scales), and
takeable (a thing to take or open is named; nothing laid as clutter rolls yet cannot be taken).
"""
from __future__ import annotations

import copy
import sys
import argparse
import base64
import gzip
import hashlib
import json
import math
import os
import re
import struct
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from tools.places import build as B
from tools.places import formids, service_gates
from tools.places.people import TRAVEL_STOP
from tools.game_units import say

SEAT_TOL = 8.0  # units: one VHGT step
REPORT_MAX = 2000  # a check's findings kept in the shard's report: every one a fixer needs, not the first fifty
XMARKER = "Skyrim.esm:00003B"   # the plain marker: an enable parent or a handle, walked to only when a package names it
STOP_PLAN_TOL, STOP_Z_TOL = 96.0, 128.0  # a routine stop or arrival point is on navmesh within these
STOP_LEVEL = 48.0   # a stop stands on mesh within this of its own height when any is within reach (a step)
DECK_TOL = 48.0  # a line's point over a deck stands on a triangle within this of the deck's own surface
WATER = 0x200  # NVNM triangle flag: water (the triangle lies on the bed under it)
WADE = 64.0  # water up to the waist (half the CK's 128 agent height) is waded; deeper, one swims
OVERLAP_SHRINK = 0.8  # a ref is inside another's collision when its origin is within this share of the other's box
PLANT_DOOR_CLEAR = 128.0
# the markers that are statics by their record (the plain one, the one with a heading, a critter's landing): points nobody
# sees or bumps into, so a bench over a hall's middle marker stands in nothing
POINTS = {"Skyrim.esm:00003B", "Skyrim.esm:000034", "Skyrim.esm:022201"}
SOLID = {"building", "static", "furniture", "container", "door", "activator", "rock"}
PLANT_TYPES = {"TREE", "FLOR"}
# Nordic: a base whose model or editor id is of Skyrim's Nordic culture (decision 0006). Paths are Skyrim.esm's own
# folders for the hold cities, Nordic farms and ruins; editor-id prefixes are the CK's for the same kits.
NORDIC_MODEL = re.compile(r"(^|/)(architecture/(whiterun|windhelm|solitude|markarth|riften|farmhouse|winterhold|dawnstar|"
                          r"falkreath|morthal|riverwood|nordic|nordichall)|dungeons/nordic|clutter/nordic|furniture/nordic|"
                          r"(?:armor|weapons)/(?:[^/]+/)*(?:ancientnord|nordiccarved|draugr)/|"
                          r"clutter/(?:[a-z]*/)?(?:talos|shrineoftalos)|/nord[a-z]*\d|/wr[a-z]+\d|/wh[a-z]+\d)", re.I)
NORDIC_EDID = re.compile(r"^(Nor[A-Z]|Nord|WR[A-Z]|WH[A-Z]|Whiterun|Windhelm|Solitude|Markarth|Riften|Farmhouse|Talos)", re.U)
CRAFT_KEYWORD = {"forge": "CraftingSmithingForge", "anvil": "CraftingSmithingForge", "armour-workbench": "CraftingSmithingArmorTable",
                 "grindstone": "CraftingSmithingSharpeningWheel", "smelter": "CraftingSmelter", "tanning-rack": "CraftingTanningRack",
                 "alchemy-lab": "WICraftingAlchemy", "arcane-enchanter": "WICraftingEnchanting", "cooking-pot": "CraftingCookpot",
                 "oven": "BYOHCraftingOven", "staff-enchanter": "DLC2StaffEnchanter"}
TRADE_JOB = {"trader-general": "JobMerchantFaction", "trader-blacksmith": "JobBlacksmithFaction", "trader-apothecary": "JobApothecaryFaction",
             "trader-spells": "JobSpellFaction", "trader-innkeeper": "JobInnkeeperFaction", "trader-fletcher": "JobFletcherFaction",
             "trader-jeweller": "JobJewelerFaction", "trader-clothier": "JobTailorFaction", "trader-hunter": "JobMiscFaction",
             "trader-bookseller": "JobMiscFaction", "fence": "JobFenceFaction"}
NOT_A_PLACE_SERVICE = {"combat-foes", "combat-boss", "combat-creature", "treasure", "boss-chest", "gold-hoard", "unique-item",
                       "harvest-common", "harvest-rare", "fishing", "ore-vein", "skill-book", "spell-tome", "word-wall",
                       "standing-stone", "free-bed", "follower", "player-home", "altar-power",
                       "communion"}   # a Hist's communion is learnt in its deed's quest (learn_power), not served at the place


# ---- geometry -------------------------------------------------------------------------------------------------------

def obb_contains(ref: dict, p, shrink: float = 1.0, pad: float = 0.0, z: bool = True) -> bool:
    """Whether point p stands inside ref's record box (bounds [x0, y0, z0, x1, y1, z1]) under its full three-axis
    rotation and scale: shrunk in plan by `shrink`, widened in plan by `pad` units; the full height (origins sit on
    the floor), or any height when z is False. The one overlap geometry: the drafter's `overlap.inside` calls it."""
    b = ref.get("bounds")
    if not b:
        return False
    s = float(ref.get("scale") or 1.0)
    R = B.rotation(*(ref.get("rot") or [0, 0, 0]))
    q = list(p) + [ref["pos"][2]] * (3 - len(p))
    local = R.T @ (np.asarray(q[:3], float) - np.asarray(ref["pos"], float)) / s
    lo, hi = np.array(b[:3], float), np.array(b[3:], float)
    c, h = (lo + hi) / 2, (hi - lo) / 2 * np.array([shrink, shrink, 1.0]) + np.array([pad, pad, 0.0]) / s
    ok = np.abs(local - c) <= h + np.array([0.0, 0.0, 1.0])
    return bool(ok[0] and ok[1] and (ok[2] or not z or len(p) < 3))


BIG_IRREGULAR = ("rock", "cliff", "boulder", "tree", "hist", "trunk")   # models whose box is mostly air


def stands_in_solid(ref: dict, p) -> bool:
    """Whether point p is inside ref's solid, not only its box: a rock, cliff, tree or Hist is judged by the vertical
    profile of its collision (`seat.solid_profile`), so open ground in the box of a cliff, or beside a trunk, is
    outside; every other piece, and a model with no readable collision, is its box."""
    name = f"{ref.get('kind')} {ref.get('edid') or ''} {ref.get('model') or ''}".lower()
    if not ref.get("model") or not any(w in name for w in BIG_IRREGULAR):
        return True
    from tools.places import seat
    prof = ref.get("profile") or seat.solid_profile(ref["model"])
    if prof is None:
        return True
    s = float(ref.get("scale") or 1.0)
    q = list(p) + [ref["pos"][2]] * (3 - len(p))
    local = B.rotation(*(ref.get("rot") or [0, 0, 0])).T @ (np.asarray(q[:3], float) - np.asarray(ref["pos"], float)) / s
    return seat.in_profile(prof, local)


ON_TOP = 16.0  # units: a point this near a thing's top stands on it, not in it


def stands_inside(ref: dict, p, shrink: float = OVERLAP_SHRINK) -> bool:
    """Whether a standing point (an arrival, a stop) is inside ref's body: within `shrink` of its box in plan and
    below its top by more than ON_TOP (one standing on a deck or a roof is on it, not in it). The drafter's
    `geom.stands_in` calls this."""
    b = ref.get("bounds")
    if not b or not obb_contains(ref, p, shrink, 0.0, False):
        return False
    s = float(ref.get("scale") or 1.0)
    local = B.rotation(*(ref.get("rot") or [0, 0, 0])).T @ (np.asarray(p[:3], float) - np.asarray(ref["pos"], float)) / s
    top = b[5] if ref.get("walk") is None else float(ref["walk"])   # a walkway's deck, under its rails and posts
    # a rock, cliff, tree or Hist is its collision's profile, not its box (the overlap rule's own test)
    return bool(b[2] - 1.0 <= local[2] < top - ON_TOP / s) and stands_in_solid(ref, p)


def point_seg(p, a, b) -> float:
    return float(B.seg_dist(p[0], p[1], a[0], a[1], b[0], b[1]))


def _seg_d(px: float, py: float, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """A point's distance in plan to each segment a[i]..b[i]."""
    dx, dy = b[:, 0] - a[:, 0], b[:, 1] - a[:, 1]
    L = dx * dx + dy * dy
    t = np.clip(((px - a[:, 0]) * dx + (py - a[:, 1]) * dy) / np.where(L > 0, L, 1.0), 0.0, 1.0)
    return np.hypot(px - (a[:, 0] + t * dx), py - (a[:, 1] + t * dy))


class Nav:
    """One navmesh decoded: verts, triangles, internal neighbours, edge links and door triangles."""

    def __init__(self, fk: str, space: str, cell, nv, key_of_raw):
        self.fk, self.space, self.cell = fk, space, cell
        self.verts = np.asarray(nv.verts, float)
        self.tri = nv.tris["v"].astype(int)
        self.flags = nv.tris["flags"].astype(int)
        self.edge = nv.tris["e"].astype(int)
        self.links = [(int(ln["type"]), key_of_raw(int(ln["navm"])), int(ln["tri"])) for ln in nv.links]
        self.doors = [(int(d["tri"]), key_of_raw(int(d["door"]))) for d in nv.doors]

    def _geom(self):
        """The triangles' corners, mean heights and plan bounds, as arrays (made at the first lookup)."""
        g = self.__dict__.get("_g")
        if g is None:
            v = np.asarray(self.verts, float).reshape(-1, 3)
            t = np.asarray(self.tri, int).reshape(-1, 3)
            a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
            box = (v[:, :2].min(axis=0), v[:, :2].max(axis=0)) if len(t) else (np.zeros(2), np.zeros(2))
            g = self._g = (a, b, c, (a[:, 2] + b[:, 2] + c[:, 2]) / 3, box)
        return g

    def near(self, p, plan_tol=STOP_PLAN_TOL, z_tol=STOP_Z_TOL) -> tuple[int, float]:
        """The triangle a standing point is on, and how well: within plan_tol of it in plan and z_tol of its mean height,
        the one under the point (else the nearest in plan) at the nearest height. (-1, inf) when none is."""
        a, b, c, zc, (lo, hi) = self._geom()
        px, py = float(p[0]), float(p[1])
        if not len(zc) or px < lo[0] - plan_tol or py < lo[1] - plan_tol or px > hi[0] + plan_tol or py > hi[1] + plan_tol:
            return -1, float("inf")
        dz = np.abs(zc - float(p[2]))
        idx = np.flatnonzero(dz <= z_tol)
        if not len(idx):
            return -1, float("inf")
        a, b, c, dz = a[idx], b[idx], c[idx], dz[idx]
        d1 = (px - b[:, 0]) * (a[:, 1] - b[:, 1]) - (a[:, 0] - b[:, 0]) * (py - b[:, 1])
        d2 = (px - c[:, 0]) * (b[:, 1] - c[:, 1]) - (b[:, 0] - c[:, 0]) * (py - c[:, 1])
        d3 = (px - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (py - a[:, 1])
        inside = ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))
        dp = np.minimum(np.minimum(_seg_d(px, py, a, b), _seg_d(px, py, b, c)), _seg_d(px, py, c, a))
        dp = np.where(inside, 0.0, dp)
        score = np.where(dp <= plan_tol, dp + dz * 0.01, np.inf)
        # a point stands at its own level: a scrap of mesh a step or more over it (atop a bedroll in a tent) is taken
        # only where nothing at its level is within reach
        level = np.isfinite(score) & (dz <= STOP_LEVEL)
        if level.any():
            score = np.where(level, score, np.inf)
        i = int(np.argmin(score))
        return (int(idx[i]), float(score[i])) if np.isfinite(score[i]) else (-1, float("inf"))

    def tri_at(self, p, plan_tol=STOP_PLAN_TOL, z_tol=STOP_Z_TOL) -> int:
        return self.near(p, plan_tol, z_tol)[0]

    def seam_edges(self) -> dict:
        """Every triangle edge lying on a cell line, by (the axis the line fixes, the line's cell index): rows of
        [lo, hi along the line, the two ends' place along it and height]. Made at the first asking."""
        got = self.__dict__.get("_seams")
        if got is None:
            a, b, c, _, _ = self._geom()
            got = self._seams = {}
            for p, q in ((a, b), (b, c), (c, a)):
                for ax in (0, 1):
                    line = np.round(p[:, ax] / B.CELL)
                    on = (np.abs(p[:, ax] - line * B.CELL) < 1) & (np.abs(q[:, ax] - line * B.CELL) < 1)
                    for i in np.flatnonzero(on):
                        u, w = float(p[i, 1 - ax]), float(q[i, 1 - ax])
                        got.setdefault((ax, int(line[i])), []).append((min(u, w), max(u, w), u, float(p[i, 2]), w, float(q[i, 2])))
            for k in got:
                got[k] = np.asarray(got[k], float)
        return got


class NavIndex:
    """Every navmesh by where it is, so a point is looked up in the meshes that can hold it: an exterior mesh by its
    cell, an interior's by its space."""

    def __init__(self, navs: dict):
        self.by_cell: dict = defaultdict(list)
        self.by_space: dict = defaultdict(list)
        for n in navs.values():
            if n.space == "exterior" and n.cell is not None:
                self.by_cell[tuple(n.cell)].append(n)
            else:
                self.by_space[n.space].append(n)

    def around(self, space: str, p, tol: float = STOP_PLAN_TOL) -> list:
        if space != "exterior":
            return self.by_space.get(space, [])
        cells = {B.cell_of(p[0] + dx, p[1] + dy) for dx in (-tol, tol) for dy in (-tol, tol)}
        return [n for c in sorted(cells) for n in self.by_cell.get(c, ())] + self.by_space.get("exterior", [])

    def at(self, space: str, p, plan_tol=STOP_PLAN_TOL, z_tol=STOP_Z_TOL):
        """(navmesh key, triangle) a standing point of `space` is on: the best of every mesh round it; None when off."""
        best, bs = None, float("inf")
        for n in self.around(space, p, plan_tol):
            t, sc = n.near(p, plan_tol, z_tol)
            if t >= 0 and sc < bs:
                best, bs = (n.fk, t), sc
        return best


def walked(n: Nav, water=None) -> np.ndarray:
    """Each triangle of a navmesh a street or a patrol may be laid on: dry, or water no deeper than WADE over it (a
    ford; `water(x, y)`, the water's level; without it, no water triangle)."""
    out = (np.asarray(n.flags, int) & WATER) == 0
    if water is not None and n.space == "exterior" and not out.all():
        v = np.asarray(n.verts, float).reshape(-1, 3)
        for i in np.flatnonzero(~out):
            c = v[np.asarray(n.tri[i], int)].mean(axis=0)
            w = water(float(c[0]), float(c[1]))
            out[i] = w is not None and w - c[2] <= WADE
    return out


def water_level(ctx: dict):
    """The water's level over a plan point (its cell's), or None where the cell has none."""
    water = {(c["x"], c["y"]): c.get("water") for c in ctx["facts"]["cells"]}

    def w(x: float, y: float) -> float | None:
        v = water.get(B.cell_of(x, y))
        return float(v) if v is not None and abs(v) < 1e8 else None
    return w


def nav_index(ctx: dict) -> NavIndex:
    if ctx.get("_nav_index_of") is not ctx["navs"]:
        ctx["_nav_index"], ctx["_nav_index_of"] = NavIndex(ctx["navs"]), ctx["navs"]
    return ctx["_nav_index"]


def components(navs: dict[str, Nav], door_pairs: dict[str, str], wade=None) -> dict[tuple[str, int], int]:
    """Connected components over every triangle: shared edges, edge links, and door triangles of paired doors. Water
    triangles join as any other, as Skyrim.esm's do (in Tamriel 16,729 water-dry shared edges and 1,670 water-dry
    edge links, measured): actors wade and swim them. `wade` (the water's level over a plan point): what joins without
    swimming (water deeper than a ford, `walked`, joins nothing), the drafter's test that a deck reaches its bank.
    Without `wade`, answered once a run for each content of what it reads (the checks ask the same question often)."""
    if wade is not None:
        return _components(navs, door_pairs, wade)
    h = hashlib.sha256(repr(sorted(door_pairs.items())).encode())
    for fk, n in navs.items():
        h.update(f"{fk}|{n.fk}|{len(n.tri)}|{n.links}|{n.doors}".encode())
        h.update(np.ascontiguousarray(n.edge).tobytes() + np.ascontiguousarray(n.flags).tobytes())
    k = h.hexdigest()
    if k not in _COMPONENTS:
        _COMPONENTS.clear()
        _COMPONENTS[k] = _components(navs, door_pairs, None)
    return dict(_COMPONENTS[k])


_COMPONENTS: dict = {}


def _components(navs: dict[str, Nav], door_pairs: dict[str, str], wade=None) -> dict[tuple[str, int], int]:
    parent: dict = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    door_tris: dict[str, list] = defaultdict(list)
    swum = {fk: ~walked(n, wade) for fk, n in navs.items()} if wade is not None else None

    def wet(n, i):
        return swum is not None and 0 <= i < len(swum[n.fk]) and bool(swum[n.fk][i])
    for n in navs.values():
        for i in range(len(n.tri)):
            find((n.fk, i))
            if wet(n, i):
                continue
            for k in range(3):
                e = int(n.edge[i][k])
                if n.flags[i] & (1 << k):
                    if 0 <= e < len(n.links):
                        _, tgt, tt = n.links[e]
                        if tgt in navs and not wet(navs[tgt], tt):
                            union((n.fk, i), (tgt, tt))
                elif e >= 0 and not wet(n, e):
                    union((n.fk, i), (n.fk, e))
        for ti, door in n.doors:
            door_tris[door].append((n.fk, ti))
    for d, partner in door_pairs.items():
        for a in door_tris.get(d, []):
            for b in door_tris.get(partner, []):
                union(a, b)
    return {k: find(k) for k in list(parent)}


# ---- loading --------------------------------------------------------------------------------------------------------

def plugin_navs(esp: Path) -> dict[str, Nav]:
    """Every navmesh the places plugin holds, decoded (the plugin's whole read, shared by the places of one check)."""
    from tools.navmesh import esm, nvnm
    masters = esm.masters(esp)
    names = masters + [B.PLUGIN]

    def key_of_raw(raw: int) -> str:
        i = raw >> 24
        return B.key_of(names[i] if i < len(names) else "?", raw & 0xFFFFFF)

    out = {}
    for rec in esm.records(esp, {b"NAVM", b"CELL"}):
        if rec.sig == b"CELL":
            continue
        nv = nvnm.decode(next(p for s, p in esm.subrecords(rec.data) if s == b"NVNM"))
        fk = key_of_raw(rec.fid)
        space = "exterior" if nv.world else key_of_raw(nv.cell)
        out[fk] = Nav(fk, space, nv.grid_xy, nv, key_of_raw)
    return out


def load_navs(esp: Path, world_rows: dict, plan: dict | None = None, own: dict | None = None) -> dict[str, Nav]:
    """`own` is `plugin_navs(esp)` already read (several places checked in one call); each place gets its own copies,
    as the checks set `space` and `world` on them."""
    from tools.navmesh import esm, nvnm
    out = {k: copy.copy(n) for k, n in (plugin_navs(esp) if own is None else own).items()}
    # the world's navmesh round ours (for links out of ours, and stops outside our cells)
    for (x, y), e in world_rows.items():
        rec = base64.b64decode(e["navm"])
        fid = struct.unpack_from("<I", rec, 12)[0]
        fk = B.key_of(B.WORLD, fid & 0xFFFFFF)
        if fk in out:
            continue
        nv = nvnm.decode(next(p for s, p in esm.subrecords(rec[24:]) if s == b"NVNM"))
        wn = ["Skyrim.esm", B.WORLD]
        out[fk] = Nav(fk, "exterior", (x, y), nv, lambda r, wn=wn: B.key_of(wn[r >> 24] if (r >> 24) < 2 else "?", r & 0xFFFFFF))
        out[fk].world = True
    return out if plan is None else this_place(out, plan, set(world_rows))


def this_place(navs: dict, plan: dict, around: set) -> dict:
    """The plugin holds every built place; the place's own navmeshes are those its plan wrote (its exterior cells, its
    rooms). Another place's exterior navmesh in the cells round ours is the world as built there (a neighbour, never
    judged as ours); one farther off, and another place's rooms, are left out."""
    nm = plan.get("navmesh") or {}
    cells = {tuple(e["cell"]) for e in nm.get("navm", []) if isinstance(e.get("cell"), list)}
    rooms = {i["fk"] for i in plan.get("interiors", [])}
    keep = {}
    for fk, n in navs.items():
        if getattr(n, "world", False) or (n.space in rooms if n.space != "exterior" else tuple(n.cell) in cells):
            keep[fk] = n
        elif n.space == "exterior" and tuple(n.cell) in around:
            n.world = True
            keep[fk] = n
    return keep


def world_nav_rows(box) -> dict:
    rows = {}
    for p in sorted((B.WORLD_NAV / "navm").glob("cy*.jsonl.gz")):
        cy = int(p.name[2:6])
        if box[1] <= cy <= box[3]:
            for ln in gzip.open(p, "rt"):
                e = json.loads(ln)
                if box[0] <= e["x"] <= box[2]:
                    rows[(e["x"], e["y"])] = e
    return rows


def own_tmp(out: Path, place_id: str) -> Path:
    """A scratch folder of this run's own: two checks of one place at once never share, or delete, each other's."""
    (out / "tmp").mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=f"check_{place_id}_", dir=out / "tmp"))


def load(place_id: str, out: Path, shared: dict | None = None) -> dict:
    """`shared` is one dict kept across the places of a call: it holds what does not depend on the place (the plugin's
    dump, its decoded navmeshes), read at the first place and reused for the rest."""
    shared = {} if shared is None else shared
    plan = json.loads((out / "shards" / place_id / "plan.json").read_text())
    esp = out / "plugin" / B.PLUGIN
    tmp = own_tmp(out, place_id)
    B.build_tool()
    # the dump is a function of the plugin, the world file and the tool: kept by their sha256
    kept = B.tool_cache("dump", [B.file_sha(esp), B.file_sha(B.WORLD_ESM)])
    if not kept.exists():
        B.tool("dump", str(esp), str(B.WORLD_ESM), str(tmp / "dump.json"))
        B.kept_answer(tmp / "dump.json", kept)
    if "dump" not in shared or shared.get("dump_key") != kept:
        shared["dump"], shared["dump_key"] = json.loads(kept.read_text()), kept
        shared.pop("navs", None)
    dump = shared["dump"]
    cells = {(c["x"], c["y"]) for c in plan["cells"]}
    facts = B.world_facts(cells, tmp)
    tmp.rmdir()
    xs, ys = [c[0] for c in cells] or [0], [c[1] for c in cells] or [0]
    r = B.NAV_RING + 4  # every world mesh a shipped one can link into
    world_rows = world_nav_rows((min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r))
    if "navs" not in shared:
        shared["navs"] = plugin_navs(esp)
    navs = load_navs(esp, world_rows, plan, shared["navs"])
    edid = {c["fk"]: c["edid"] for c in dump["cells"]}
    for n in navs.values():
        n.space = edid.get(n.space, n.space) if n.space != "exterior" else n.space
    from tools.places.stock import verify as stock_verify
    return {"place_id": place_id, "plan": plan, "dump": dump, "facts": facts, "navs": navs, "gives": gives_of(place_id),
            "place_dir": B.PLACES / place_id, "shard": out / "shards" / place_id, "stock": stock_verify.load(place_id, plan, dump, esp), "esp": esp}


def gives_of(place_id: str) -> list[dict]:
    return [r for r in B.jsonl(B.DB / "place_give.jsonl") if r["place_id"] == place_id]


# ---- the context --------------------------------------------------------------------------------------------------

def mine(ctx: dict) -> dict:
    """This place's records in the read-back, by key: the things that stand there, never a kit's street blocks, which
    only draw them (kit_blocks.drawing)."""
    from tools.places import kit_blocks
    plan, dump = ctx["plan"], ctx["dump"]
    rows = [r for r in plan["refs"] if not kit_blocks.drawing(r)]
    keys = {r["fk"] for r in rows}
    ppl = plan.get("people") or {}
    keys |= {m["fk"] for m in ppl.get("markers", [])}
    refs = {r["fk"]: r for r in dump["refs"] if r["fk"] in keys}
    actors = {a["fk"]: a for a in dump["actors"] if a["fk"] in {x["fk"] for x in ppl.get("actors", [])}}
    npcs = {n["fk"]: n for n in dump["npcs"] if n["fk"] in {x["fk"] for x in ppl.get("npcs", [])}}
    return {"refs": refs, "actors": actors, "npcs": npcs, "rows": {r["fk"]: r for r in rows}}


def ground(ctx: dict):
    """Ground height at (x, y) from the BUILT land: our LAND override where there is one, else the world's."""
    from tools.newworld.world import quantize
    steps = {}
    for c in ctx["facts"]["cells"]:
        if c.get("deltas"):
            steps[(c["x"], c["y"])] = B.cell_steps(c)
    for L in ctx["dump"]["land"]:
        if L.get("x") is not None:
            d = np.frombuffer(base64.b64decode(L["deltas"]), np.int8).reshape(33, 33)
            steps[(L["x"], L["y"])] = quantize.decode(float(L["offset"]), d)

    def z(x, y):
        cx, cy = B.cell_of(x, y)
        s = steps.get((cx, cy))
        if s is None:
            return None
        fx, fy = (x - cx * B.CELL) / B.QUAD, (y - cy * B.CELL) / B.QUAD
        i, j = min(int(fx), 31), min(int(fy), 31)
        u, v = fx - i, fy - j
        h = (s[j, i] * (1 - u) * (1 - v) + s[j, i + 1] * u * (1 - v) + s[j + 1, i] * (1 - u) * v + s[j + 1, i + 1] * u * v)
        return float(h) * 8.0
    return z, steps


DECK_SEAM = [(24.0, 0.0), (-24.0, 0.0), (0.0, 24.0), (0.0, -24.0)]  # a gap in a deck's faces narrower than this span is a seam
STAND_AREA = 1024.0  # square units: an upward surface smaller than a person's footprint (a post's or a rail's top) is not stood on


def _up_faces(model: str, bounds) -> np.ndarray:
    """A walkway model's upward faces one stands on (the deck, steps' treads: upward faces joined at their corners
    into a surface of at least STAND_AREA, so a post's or a rail's cap is left out), in model units; its record box's
    top when its collision cannot be read."""
    from tools.places import seat
    m = str(model or "").lower()
    if m not in _UP:
        try:
            t = seat._collision_tris(m)
        except Exception:
            t = None
        if t is None or not len(t):
            lo, hi = np.array(bounds[:3], float), np.array(bounds[3:], float)
            t = np.array([[[lo[0], lo[1], hi[2]], [hi[0], lo[1], hi[2]], [hi[0], hi[1], hi[2]]],
                          [[lo[0], lo[1], hi[2]], [hi[0], hi[1], hi[2]], [lo[0], hi[1], hi[2]]]], float)
        t = np.asarray(t, float).reshape(-1, 3, 3)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        ln = np.linalg.norm(n, axis=1)
        up = t[(ln > 0) & (n[:, 2] >= 0.7 * ln)]
        area = np.linalg.norm(np.cross(up[:, 1] - up[:, 0], up[:, 2] - up[:, 0]), axis=1) / 2
        parent = list(range(len(up)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        first: dict = {}
        for i, tri in enumerate(up):
            for v in tri:
                j = first.setdefault(tuple(np.round(v).astype(int)), i)
                a, b = find(i), find(j)
                if a != b:
                    parent[a] = b
        root = [find(i) for i in range(len(up))]
        size: dict = defaultdict(float)
        for i, r in enumerate(root):
            size[r] += area[i]
        _UP[m] = up[np.array([size[r] >= STAND_AREA for r in root], bool)] if len(up) else up
    return _UP[m]


_UP: dict = {}


def surfaces(ctx: dict):
    """(ground, deck, wet): the height of a plan point on the built land; the walked surface of the place's walkway
    pieces over it (their collision's upward faces under the deck's own top, `walk`, so rails and posts are not
    stood on), or None where no deck stands; and the water's level where the ground is under it, else None."""
    z, _ = ground(ctx)
    m = mine(ctx)
    water = water_level(ctx)
    faces, boxes = [], []
    for fk, row in m["rows"].items():
        r = m["refs"].get(fk)
        if row.get("walk") is None or r is None or r.get("space") != "exterior" or not r.get("bounds"):
            continue
        s = float(r.get("scale") or 1.0)
        up = _up_faces(r.get("model"), r["bounds"])
        up = up[up.mean(axis=1)[:, 2] <= float(row["walk"]) + ON_TOP]
        if not len(up):
            continue
        w = up.reshape(-1, 3) * s @ B.rotation(*(r.get("rot") or [0, 0, 0])).T + np.asarray(r["pos"], float)
        w = w.reshape(-1, 3, 3)
        faces.append(w)
        boxes.append((w[:, :, :2].min(axis=(0, 1)), w[:, :, :2].max(axis=(0, 1))))

    def deck(x: float, y: float) -> float | None:
        h = deck_at(x, y)
        if h is None:   # a seam between two treads or two boards is still the deck: the surface just round the point
            near = [v for v in (deck_at(x + dx, y + dy) for dx, dy in DECK_SEAM) if v is not None]
            h = max(near) if len(near) >= 2 else None
        return h

    def deck_at(x: float, y: float) -> float | None:
        best = None
        for (lo, hi), T in zip(boxes, faces):
            if not (lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1]):
                continue
            a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
            den = e1[:, 0] * e2[:, 1] - e2[:, 0] * e1[:, 1]
            dd = np.where(den == 0, 1.0, den)
            vx, vy = x - a[:, 0], y - a[:, 1]
            u = (vx * e2[:, 1] - e2[:, 0] * vy) / dd
            v = (e1[:, 0] * vy - vx * e1[:, 1]) / dd
            ok = (den != 0) & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
            if ok.any():
                h = float((a[:, 2] + u * e1[:, 2] + v * e2[:, 2])[ok].max())
                best = h if best is None else max(best, h)
        return best

    def wet(x: float, y: float) -> float | None:
        w, g = water(x, y), z(x, y)
        return w if w is not None and g is not None and g < w - 8 else None
    return z, deck, wet


# ---- the checks -----------------------------------------------------------------------------------------------------

def anothers_links(links: list[str], place: str | None, root=None) -> list[str]:
    """Of the unresolved links, those written by another place's record: a neighbour's plan is in this plugin for its
    seams, and what is wrong inside it is judged by its own check, never here."""
    ours = f"{B.PLUGIN}:"
    asked = {u.split(" ", 1)[0].removeprefix(ours) for u in links if u.startswith(ours)}
    if not place or not asked:
        return []
    from tools.places import formids
    root, theirs = Path(root or B.PLACES), set()
    asked -= {f"{v:06X}" for v in formids.read(root / place).values()}
    for d in sorted(root.iterdir()) if asked else []:
        if d.name != place and (d / "formids.json").exists():
            theirs |= asked & {f"{v:06X}" for v in formids.read(d).values()}
    return [u for u in links if u.split(" ", 1)[0].removeprefix(ours) in theirs]


def check_plugin(ctx) -> list[str]:
    d = ctx["dump"]
    if theirs := anothers_links(d["unresolved"], ctx["plan"].get("place_id")):
        print(f"plugin: {len(theirs)} unresolved links are written by another place's records, judged by its own check: {theirs[0]}", flush=True)
        d = dict(d, unresolved=[u for u in d["unresolved"] if u not in theirs])
    bad = [f"unresolved link: {u}" for u in d["unresolved"]]
    own = [u for u in d["unresolved"] if f"-> {B.PLUGIN}:" in u and "> is a " not in u]
    typed = [u for u in d["unresolved"] if "> is a " in u]
    if typed:   # the record is there, of a type the link cannot take (a ref placing a GRAS): the place's row is wrong
        kinds = sorted({u.rsplit("> is a ", 1)[1] for u in typed})
        bad.append(f"{len(typed)} of the links name a record of the wrong kind ({', '.join(kinds)}), e.g. {typed[0]}: "
                   f"a ref's base must be a placeable record; swap the rows' base for a held placeable one")
    if own:   # a record of our own plugin a link names but the plugin lacks: the shards' plans are newer than the writer that wrote it
        bad.append(f"{len(own)} of the links name a record of {B.PLUGIN} it does not hold: the plugin was written by a build "
                   f"older than its shards' plans; write it again with this tree's tool (`python -m tools.places build`)")
    if B.WORLD not in d["masters"]:
        bad.append(f"not mastered on {B.WORLD}: masters {d['masters']}")
    if ctx.get("esp"):
        bad += own_texture_paths(ctx["plan"].get("own") or [], ctx["esp"])
        bad += copy_textures_cleared(ctx["plan"].get("own") or [], ctx["esp"])
        bad += own_model_paths(ctx["plan"].get("own") or [], ctx["esp"])
        bad += refs_absent(ctx["plan"].get("refs") or [], ctx["esp"])
        bad += own_models_unloadable(ctx["plan"].get("own") or [])
        from tools.places import room_music
        mine_rooms = {i.get("edid") for i in ctx["plan"].get("interiors") or []}
        bad += [f for f in room_music.faults(Path(ctx["esp"]).read_bytes()) if f.split(":", 1)[0] in mine_rooms]
        kinds = {i.get("edid"): (i["music"], ctx["plan"].get("place_id")) for i in ctx["plan"].get("interiors") or []
                 if i.get("music") in room_music.KIND_IDS}
        if kinds:
            bad += room_music.kind_faults(Path(ctx["esp"]).read_bytes(), kinds)
        from tools.places import portals
        bad += [f for f in portals.faults(Path(ctx["esp"]).read_bytes()) if f.split(":", 1)[0] in mine_rooms]
    return bad


def texture_rel(p: str) -> str:
    """A texture set's path as the game stores it: under textures\\, the leading `textures\\` dropped (only that one)."""
    q = p.replace("/", "\\")
    return q[len("textures\\"):] if q.lower().startswith("textures\\") else q


def own_texture_paths(own: list[dict], esp) -> list[str]:
    """Each texture set of ours the plan asked for, read back from the built plugin: its diffuse (TX00) and normal (TX01)
    are the plan's paths under textures\\, so a writer that mangles a path (a `textures\\` inside a folder's name) is
    caught at the build, never in the game."""
    want = {r["edid"]: r for r in own if r.get("kind") == "txst"}
    if not want:
        return []
    from tools.argonia_world.esm import Plugin
    got = {r.edid: r for r in Plugin.read(esp, {"TXST"}).records("TXST") if r.edid in want}
    bad = []
    for edid, r in sorted(want.items()):
        rec = got.get(edid)
        if rec is None:
            bad.append(f"texture set {edid}: not in the plugin")
            continue
        for sig, field in (("TX00", "diffuse"), ("TX01", "normal")):
            exp = texture_rel(r[field]) if r.get(field) else None
            if (rec.zstr(sig) or None) != exp:
                bad.append(f"texture set {edid}: {sig} is {rec.zstr(sig)!r}, the plan asked {exp!r}")
    return bad


def mods_rows(data: bytes) -> list[tuple[str, int, int]]:
    """A record's alternate textures (MODS) as (shape, 3D index, texture set form id)."""
    import struct
    n, o, out = struct.unpack_from("<I", data, 0)[0], 4, []
    for _ in range(n):
        ln = struct.unpack_from("<I", data, o)[0]
        name = data[o + 4:o + 4 + ln].decode("cp1252", "replace")
        o += 4 + ln
        tx, ix = struct.unpack_from("<Ii", data, o)
        o += 8
        out.append((name, ix, tx))
    return out


def copy_textures_cleared(own: list[dict], esp, maker=None) -> list[str]:
    """Each copy of a carried base (a plan row with `copy` and `clear`), read back from the built plugin: a row of its
    alternate textures may name our clear set only where the maker's own row names no texture set; a real set of the
    maker's taken for the clear one draws the shape flat, with no texture (F031: the 13 reindexed copies drew flat
    black, every row cleared). `maker(copy key) -> alternate texture rows` reads the catalogue."""
    want = {r["edid"]: r for r in own if r.get("kind") == "static" and r.get("copy") and r.get("clear")}
    if not want:
        return []
    from tools.argonia_world.esm import Plugin
    if maker is None:
        from tools.places.draft import io

        def maker(k):
            return (io.catalogue_bases({k}).get(k) or {}).get("alt_tex") or []
    pl = Plugin.read(esp, {"STAT", "MSTT", "FURN", "TXST"})
    clear_ids = {r.formid for r in pl.records("TXST") if (r.edid or "").startswith("ArgoniaClearTextureSet")}
    bad = []
    for r in pl.records():
        row = want.get(r.edid or "")
        if row is None or r.sig == "TXST":
            continue
        null = {a.get("shape") for a in maker(row["copy"]) if not a.get("textures") or a.get("null_set")}
        for d in r.all("MODS"):
            for name, ix, tx in mods_rows(d):
                if tx in clear_ids and name not in null:
                    bad.append(f"copy {r.edid} (of {row['copy']}): shape {name} #{ix} names our clear set where its "
                               f"maker names a texture set: it draws with no texture")
    return bad


def mesh_rel(p: str) -> str:
    """A model's path as a record stores it: under meshes\\, the leading `meshes\\` dropped (only that one)."""
    q = p.replace("/", "\\")
    return q[len("meshes\\"):] if q.lower().startswith("meshes\\") else q


MODEL_KINDS = {"modelstatic": "STAT", "modelactivator": "ACTI"}


def own_model_paths(own: list[dict], esp) -> list[str]:
    """Each static or activator of ours that the plan gives a model, read back from the built plugin: its model (MODL)
    is the plan's path with only a leading `meshes\\` dropped, so a writer that mangles a path (a `meshes\\` inside a
    folder's name, as gv_meshes) is caught at the build, never in the game."""
    want = {r["edid"]: r for r in own if r.get("kind") in MODEL_KINDS and r.get("model")}
    if not want:
        return []
    from tools.argonia_world.esm import Plugin
    sigs = set(MODEL_KINDS.values())
    pl = Plugin.read(esp, sigs)
    got = {r.edid: r for s in sigs for r in pl.records(s) if r.edid in want}
    bad = []
    for edid, r in sorted(want.items()):
        rec = got.get(edid)
        if rec is None:
            bad.append(f"{edid}: not in the plugin")
        elif (rec.zstr("MODL") or "").lower() != mesh_rel(r["model"]).lower():
            bad.append(f"{edid}: its model is {rec.zstr('MODL')!r}, the plan asked {mesh_rel(r['model'])!r}")
    return bad


def refs_absent(refs: list[dict], esp) -> list[str]:
    """Each ref the plan places (its form key `fk`), read back from the built plugin's cells: a planned ref the plugin
    does not hold (a write that dropped it, a plugin older than its plan) is named, so a placed thing missing from the
    game fails the build's check, never the walk."""
    want = {r["fk"]: r for r in refs if r.get("fk")}
    if not want:
        return []
    from tools.argonia_world.esm import Plugin
    pl = Plugin.read(esp, {"WRLD", "CELL"})
    have = {pl.form_key(r.formid) for r in pl.records() if r.sig in ("REFR", "ACHR")}
    def as_read(fk: str) -> str:              # "Plugin.esp:01ABCD" as the reader names it: "01ABCD:Plugin.esp"
        plugin, fid = fk.rsplit(":", 1)
        return f"{fid.upper()}:{plugin}"
    miss = [r for fk, r in want.items() if as_read(fk) not in have]
    return [f"ref {r['id']} ({r.get('base')}, in {r.get('space') or 'exterior'}): planned but not in the built plugin"
            for r in miss[:20]] + ([f"... and {len(miss) - 20} more planned refs not in the built plugin"]
                                    if len(miss) > 20 else [])


def own_models_unloadable(own: list[dict], resolver=None) -> list[str]:
    """Each base of ours that the plan gives a model whose mesh no data file the game loads holds (a loose file of a
    mod in the load order or a BSA): the game draws nothing for it, so its refs stand invisible."""
    want = sorted({r["model"] for r in own if r.get("kind") in MODEL_KINDS and r.get("model")})
    if not want:
        return []
    from tools.places.assets.resolve import default, norm
    res = resolver or default()
    return [f"model {m}: no mesh of that path in the game's data (an own base's refs would draw nothing)"
            for m in want if res.ident(norm(m, "meshes")) is None]


def built_ground(ctx):
    """lane D's seat.Ground (the one seating function's view of land and water) over the BUILT land heights."""
    from tools.places import seat as S
    pid = ctx.get("place_id")
    g = S.ground_for(pid) if pid and (S.BUNDLES / f"ground.{pid}").exists() else S.Ground({}, {})  # water: the ground bundle
    _, steps = ground(ctx)
    for (cx, cy), st in steps.items():
        g.cells[(cx, cy)] = [float(v) * 8.0 for v in np.asarray(st, np.float64).reshape(-1)]
    return g


def check_seat(ctx) -> list[str]:
    """Every exterior ref's BUILT z is what seat.seat_z gives at its BUILT x, y, yaw on the built land."""
    from tools.places import seat as S
    g = built_ground(ctx)
    m = mine(ctx)
    built = []
    for r in ctx["plan"]["refs"]:
        if r["space"] != "exterior":
            continue
        got = m["refs"].get(r["fk"])
        if got is None:
            if (r.get("seat") or {}).get("mode", "free") != "free":
                ctx.setdefault("_seat_missing", []).append(f"{r['id']}: not in the plugin")
            continue
        built.append({"id": r["id"], "seat": r.get("seat") or {"mode": "free"}, "pos": list(got["pos"]),
                      "rot": list(r.get("rot") or [0, 0, 0])})
    want = {x["id"]: x["pos"][2] for x in built}
    trial = [dict(x, pos=list(x["pos"])) for x in built]
    S.seat_all(trial, g)
    bad = list(ctx.pop("_seat_missing", []))
    for x in trial:
        if abs(x["pos"][2] - want[x["id"]]) > SEAT_TOL:
            s = x["seat"]
            bad.append(f"{x['id']}: built z {want[x['id']]:.0f}, seat {s.get('mode')}+{s.get('dz', 0)} gives {x['pos'][2]:.0f}")
    return bad


FLAT_HIGH = 12.0   # units: a thing no taller than this lies on the floor (a rug, an ash scatter), never stands in one


def flat(t: dict) -> bool:
    """Whether a thing lies flat on the floor: its record box no taller than FLAT_HIGH at its scale."""
    b = t.get("bounds")
    return bool(b) and (b[5] - b[2]) * float(t.get("scale") or 1.0) <= FLAT_HIGH


def overlap_pairs(things: list[dict], pad: float = 0.0, z: bool = True,
                  states: list[dict] | None = None) -> list[tuple[dict, dict]]:
    """Every (a, b) of solids in one space where a's origin stands inside b's box and the source did not have them so.
    Each thing: {id, kind, space, pos, rot, scale, bounds, src?, cluster?, seat?}. The one overlap rule: `check` runs it
    on the plugin's read-back, the drafter on its rows (bounds from its bundle) while fitting and in `draft check`."""
    grid: dict = defaultdict(list)
    solid = [t for t in things if t.get("kind") in SOLID and t.get("base") not in POINTS]
    for b in solid:
        bb = b.get("bounds")
        if not bb:
            continue
        rad = math.sqrt(sum(max(abs(bb[i]), abs(bb[i + 3])) ** 2 for i in range(3))) * float(b.get("scale") or 1.0) + pad
        x, y = b["pos"][0], b["pos"][1]
        for i in range(math.floor((x - rad) / 1024), math.floor((x + rad) / 1024) + 1):
            for j in range(math.floor((y - rad) / 1024), math.floor((y + rad) / 1024) + 1):
                grid[(b["space"], i, j)].append(b)
    out = []
    for a in solid:
        if flat(a):
            continue  # a rug or scatter lying on the floor stands inside nothing: a bed or table is set on it
        for b in grid.get((a["space"], math.floor(a["pos"][0] / 1024), math.floor(a["pos"][1] / 1024)), ()):
            if a is b or a.get("id") == b.get("id"):
                continue
            if a["space"] != "exterior" and b.get("kind") in ("building", "static"):
                continue  # an interior's shell and walls hold the room
            if obb_contains(b, a["pos"], OVERLAP_SHRINK, pad, z) and not _source_had(a, b, states) \
                    and stands_in_solid(b, a["pos"]):
                out.append((a, b))
    return out


def check_overlap(ctx) -> list[str]:
    m = mine(ctx)
    rows = m["rows"]
    from tools.places import joined, kit_blocks
    from tools.places import states as ST
    things = [{**rows[r["fk"]], "space": r["space"], "pos": r["pos"], "rot": r["rot"], "scale": r.get("scale"),
               "bounds": r.get("bounds"), "model": kit_blocks.drawn_model(str(r.get("model") or "")) or None}
              for r in m["refs"].values() if r["fk"] in rows]
    if ctx.get("place_dir"):
        joined.own_models(things, ctx["place_dir"])
    sts = ST.load(ctx["place_dir"]) if ctx.get("place_dir") else []
    for t in things:   # a build row names its enable parent by form key: as the place's id, as the states name it
        ep = t.get("enable_parent")
        if ep and not isinstance(ep, dict):
            t["enable_parent"] = {"ref": rows.get(ep, {}).get("id", ep), "flags": str(t.get("enable_parent_flags") or "0")}
    return overlap_lines(things, sts)


FOOTING = re.compile(r"a footing course under the water, from the foot of")   # kit_ends' courses, laid one on the next under a pier
SEAM = re.compile(r"seam dressing: rock at the foot of|.{0,60}mud chunk against a narrow foot")


def overlap_lines(things: list[dict], sts: list[dict]) -> list[str]:
    """The one overlap rule's findings, worded once: the build's check runs it on the read-back, `draft check` on the
    place rows (tools/places/draft/overlap.thing), and both split off the same `draft.accepted_checks` rows."""
    from tools.places import rooms_rest
    from tools.places import outline_overlap as OO   # large things on their traced outlines, never their boxes
    from tools.newworld.place.openpad import BANKS   # the country's own mix, as thick as the world plants it
    from tools.places.draft.fires import POTS, STONES
    from tools.places.draft.doors import body_free   # what stands in a kit's open hall stands in no wall of it
    wild = {t["id"] for t in things if t.get("layout") == BANKS}
    # a rock or a mud chunk pressed against a wall's foot to close its seam stands in that foot by design
    seam = {t["id"] for t in things if SEAM.match(str(t.get("why") or "")) or FOOTING.match(str(t.get("why") or ""))
            or t.get("space") != "exterior" and rooms_rest.hangs(t)}   # a pot hangs in its frame
    # what the placer set out of doors, in a tent or an open hall, it proved free of everything by the real triangles
    posed = {t["id"] for t in things if t.get("layout") and str(t["id"]).startswith("LAY") and t["id"] not in wild}
    return [f"{a['id']} stands inside {b['id']}" for a, b in overlap_pairs(things, states=sts)
            if b["id"] not in wild   # a wild tree over a wall or a rock is judged by its boughs' real mesh (OO.branches)
            and not (a["id"] in seam or b["id"] in seam)
            and not (a.get("base") == STONES and b.get("base") in POTS)   # the cooking stone lies under its hung pot
            and not (a.get("space") == "exterior" and (a["id"] in posed or b["id"] in posed))
            and not (a.get("space") != "exterior" and a.get("kit") and a.get("kind") in ("building", "static") and not b.get("kit"))   # a
            # room's wall has its origin at its middle: what stands against it is judged by its triangles (rooms_rest)
            and not (b.get("kit") and not a.get("kit") and b.get("kind") in ("building", "static") and body_free(b, a["pos"]))] \
        + OO.lines(OO.pairs(things, lambda t: t.get("model"), sts)) \
        + OO.branch_lines(OO.branches(things, lambda t: t.get("model"), sts))


def rests(a: dict, b: dict) -> bool:
    """One of the pair rests on the other: its seat names the other as what it stands `on` (a barrel on a deck, a
    flight of steps hung on its pier, a walkway piece on the one it continues) or as its `carrier` (the ship whose
    gangway it is; a ship of several pieces is named as the list of them), or both are set on one thing (a door and the
    walkway off its porch, laid on their building as the source lays them). The one carrier rule, the drafter's and
    the build's."""
    def by(seat):
        c = seat.get("carrier")
        return {seat.get("on"), *(c if isinstance(c, list) else [c])} - {None}
    sa, sb = a.get("seat") or {}, b.get("seat") or {}
    return (b.get("id") in by(sa) or a.get("id") in by(sb)
            or (sa.get("mode") == sb.get("mode") == "on" and sa.get("on") is not None and sa.get("on") == sb.get("on")))


def sap_of(pool: dict, hist: dict) -> bool:
    """`pool` is the sap pool the draft's sap stage set at the roots of the Hist `hist` (its id is the Hist's with
    `.sap.` after the place: draft.sap.pool_for). The pool holds the trunk (on it or offset beside it), so each stands
    in the other."""
    pid, _, rest = str(hist.get("id") or "").partition(".")
    if bool(rest) and pool.get("id") == f"{pid}.sap.{rest}":
        return True
    # a pool of Hist sap placed by hand on the trunk (a travel stop's root pool), which the sap stage keeps as the
    # tree's own (draft.sap.plan)
    from tools.places.draft import sap
    if pool.get("base") not in sap.POOLS or not pool.get("pos") or not hist.get("pos"):
        return False
    return sap.holds(pool, hist)


def in_pool(a: dict, b: dict) -> bool:
    """`a` lies in `b`, a pool of Hist sap: the pool is water, not a solid, so what is laid in it (eggs in the sap's
    shallow edge, a root) stands in it as things stand in any water."""
    from tools.places.draft import sap
    from tools.places.own_bases import FOUL_POOL

    def pool(t):   # the sap stage's pool by its id (the plugin's read-back keeps the row's id), a hand pool by its base,
        # and a sick Hist's fouled pool, which holds the same eggs in its edge (built, its base is the places plugin's
        # copy: known by the pools' puddle model)
        return (t.get("base") in (*sap.POOLS, FOUL_POOL) or ".sap." in str(t.get("id") or "")
                or POOL_MODEL in str(t.get("model") or "").replace("\\", "/").lower())

    def small(t):  # a thing laid in it (an egg, a jar), never a tree or a building: another Hist under a pool still faults
        bb = t.get("bounds")
        return bool(bb) and max(abs(v) for v in bb) * float(t.get("scale") or 1.0) <= POOL_SMALL
    return (pool(b) and small(a)) or (pool(a) and small(b))


POOL_SMALL = 64.0   # units: the largest half-extent of a thing that lies in a sap pool
POOL_MODEL = "water/waterpuddle01.nif"   # the sap pools' model, the amber and the fouled (own_bases)


FRAME_WORDS = ("door", "entrance", "pillar", "arch", "frame", "gate", "portal", "jamb")
FRAME_RING = 0.5  # a door whose origin is outside this share of a building's box stands in its wall


def door_frame(d: dict, f: dict) -> bool:
    """A door and its own frame stand in each other: `d` a door, `f` a building or static that frames it, either by
    what it is (an entrance, a door surround, the pillars or arch round it) or by where the door stands (in the wall
    ring of its box, not in its middle)."""
    if d.get("kind") != "door" or f.get("kind") not in ("building", "static"):
        return False
    words = f"{f.get('edid') or f.get('base_edid') or ''} {f.get('model') or ''}".lower()
    return any(w in words for w in FRAME_WORDS) or not obb_contains(f, d["pos"], FRAME_RING)


def never_together(a: dict, b: dict, states: list[dict] | None = None) -> bool:
    """The pair are two states of one thing the game never shows together, so they may stand in each other: on one
    enable parent, one shown while it is enabled and the other while it is not (a living Hist and its dead twin), or
    on the place's quest-state parents with no state of the place (`states`, its states.jsonl) showing both (the sick
    Hist's fouled pool and the healed one's amber pool)."""
    def parent(r):   # a place row's {ref, flags}, or a build row's enable_parent key with enable_parent_flags beside it
        ep = r.get("enable_parent")
        if isinstance(ep, dict):
            return ep.get("ref"), str(ep.get("flags") or "")
        return ep, str(r.get("enable_parent_flags") or "")
    (ra, fa), (rb, fb) = parent(a), parent(b)
    opp = "SetEnableStateToOppositeOfParent"
    if bool(ra) and ra == rb and ((opp in fa) != (opp in fb)):
        return True
    if not (states and ra and rb and isinstance(a.get("enable_parent"), dict) and isinstance(b.get("enable_parent"), dict)):
        return False
    from tools.places import states as ST
    return not any(ST.enabled(a, s, ST.named_parents(states)) and ST.enabled(b, s, ST.named_parents(states)) for s in states)


def _source_had(a: dict, b: dict, states: list[dict] | None = None) -> bool:
    """The pair may stand in each other: one rests on the other (`rests`), they are never shown together
    (`never_together`), or the source had them in this relative pose: both copied, and either inside one copied
    interior (it keeps its frame) or in one exterior cluster (the fit moves a cluster as one rigid piece), or the
    owner's city kit placed both (`kit`), or one layout of the placing tool laid both (`layout`)."""
    if rests(a, b) or sap_of(a, b) or sap_of(b, a) or door_frame(a, b) or door_frame(b, a) or in_pool(a, b) \
            or never_together(a, b, states):
        return True
    if a.get("kit") and b.get("kit") and a["space"] == b["space"]:
        return True   # the owner's city kit placed both so, as built (place-kit-intake)
    if a.get("layout") and a.get("layout") == b.get("layout") and a["space"] == b["space"]:
        return True   # one layout laid both, each on the other's real triangles (a stool under its table's edge), which a box cannot tell
    if not (a.get("src") and b.get("src") and a["space"] == b["space"]):
        return False
    return a["space"] != "exterior" or (a.get("cluster") is not None and a.get("cluster") == b.get("cluster"))


def door_pairs(ctx) -> dict[str, str]:
    return {r["fk"]: r["door"]["to_ref"] for r in mine(ctx)["refs"].values() if r.get("door")}


def lock_list_problems(cell: dict, refs: dict, npcs: dict) -> list[str]:
    """A room's Lock List as Skyrim keeps it (docs/research/skyrim/routines-and-locks.md): a public room has none; a
    private room with an owner, a locked way-in door and people of the owner (its household or its shop's workers) has
    one holding each of them; its locked way-in doors are owned by the room's owner and its unlocked ones by no one
    (21 of Skyrim.esm's 25 open private homes, Korir's and Lemkil's among them). A lock with no people is lock-only."""
    name = cell.get("edid") or cell["fk"]
    members = set(cell.get("lock_members") or [])
    if cell.get("public"):
        return [f"room {name}: public, yet it carries a Lock List {cell['lock_list']}"] if cell.get("lock_list") else []
    owner = cell.get("owner")
    if not owner:
        return []
    ways = [r for r in refs.values() if r.get("space") == cell["space"] and r.get("door")
            and (refs.get(r["door"]["to_ref"]) or {}).get("space") == "exterior" and not (r.get("base_edid") or "").endswith("Marker")]
    people = {fk for fk, n in npcs.items() if fk == owner or owner in (n.get("faction_keys") or [])}
    bad = []
    if any(r.get("lock") is not None for r in ways) and people and not cell.get("lock_list"):
        bad.append(f"room {name}: locked and owned by {owner} with people of its own, but no Lock List: its door never relocks")
    if cell.get("lock_list"):
        if missing := sorted(people - members):
            bad.append(f"room {name}: its Lock List lacks {', '.join(missing)} of its owner {owner}")
        for r in ways:
            if r.get("lock") is not None and r.get("owner") != owner:
                bad.append(f"room {name}: locked way-in door {r['fk']} owned by {r.get('owner') or 'nobody'}, not the room's owner {owner}")
            elif r.get("lock") is None and r.get("owner"):
                bad.append(f"room {name}: unlocked way-in door {r['fk']} owned by {r['owner']}: an open home's door is no one's")
    return bad


def check_doors(ctx) -> list[str]:
    """The built game files' half of the one door check (tools/places/draft/doors.py, the skill place-doors)."""
    from tools.places.draft import doors
    return doors.built_faults(ctx)


def unlock_problems(plan_packages: list[dict], built: dict, refs: dict) -> list[str]:
    """A work, wander, eat or sandbox stop inside a room opens its keeper's door on arrival (the template's Unlock On
    Arrival input set true in the read-back); without it a shop's door stays locked by day."""
    bad = []
    for p in plan_packages:
        b = built.get(p["fk"])
        if p.get("kind") not in ("work", "wander", "eat", "sandbox") or b is None or "unlock_on_arrival" not in b:
            continue
        space = (refs.get(b.get("location")) or {}).get("space", "exterior")
        if space != "exterior" and not b["unlock_on_arrival"]:
            bad.append(f"package {b.get('edid') or p['fk']}: a {p['kind']} stop in {space} that does not unlock its door on arrival")
        if p.get("unlock_at_start") and "unlock_at_start" in b and not b["unlock_at_start"]:
            bad.append(f"package {b.get('edid') or p['fk']}: a service-giver's work in {space} without Unlock doors at "
                       f"package start: the shop stays locked through its hours when its room is not loaded")
    return bad


IS_GUARD_FACTION = "Skyrim.esm:086EEE"
SKYRIM_MASTERS = ("Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm")


def hostility_problems(n: dict, got: dict) -> list[str]:
    """A person is hostile to the player only where the place's record says so (the person row's aggression
    "aggressive", a hostile place's people): everyone else is built Unaggressive, as Skyrim.esm's residents and guards,
    with their AI data their own (never a template's) and no faction of the source mod they were built from."""
    who, bad = n["id"], []
    if n.get("aggression") == "aggressive":
        # built as Skyrim's bandits: VeryAggressive (Aggressive alone spares a stranger the faction is neutral to),
        # no crime faction and no guard's faction, else they keep the peace with a player who owes nothing
        if got.get("aggression") not in ("VeryAggressive", "Frenzied"):
            bad.append(f"{who}: hostile by the place's record but built {got.get('aggression')}, which attacks only "
                       f"enemies, so they never fall on a stranger (Skyrim's bandits are VeryAggressive)")
        if got.get("crime_faction") not in (None, "", "Null"):
            bad.append(f"{who}: hostile by the place's record but in crime faction {got['crime_faction']}, whose members "
                       f"keep the peace with a player who owes it nothing (Skyrim's bandits have none)")
        if IS_GUARD_FACTION in (got.get("faction_keys") or []):
            bad.append(f"{who}: hostile by the place's record but in IsGuardFaction, a keeper of the peace")
        if got.get("ai_from_template"):
            bad.append(f"{who}: takes their AI data from a template, so their aggression is the template's, not ours")
        if n.get("aggro_radius") and (not got.get("aggro_radius") or list(got.get("aggro") or []) != list(n["aggro_radius"])):
            bad.append(f"{who}: should challenge at range {n['aggro_radius']} (warn, warn or attack, attack) but is built "
                       f"{'with ' + str(got.get('aggro')) if got.get('aggro_radius') else 'with no aggro radius'}")
    elif n.get("fights") is False:
        # a hostile place's worker who does not fight: Skyrim's captive's settings, and no crime faction
        if (got.get("aggression"), got.get("confidence"), got.get("assistance")) != ("Unaggressive", "Cowardly", "HelpsNobody"):
            bad.append(f"{who}: a worker of a hostile place who does not fight, but built {got.get('aggression')}, "
                       f"{got.get('confidence')}, {got.get('assistance')} (Unaggressive, Cowardly, HelpsNobody: they flee)")
        if got.get("crime_faction") not in (None, "", "Null"):
            bad.append(f"{who}: a worker of a hostile place in crime faction {got['crime_faction']}: they would report crimes")
        if got.get("ai_from_template"):
            bad.append(f"{who}: takes their AI data from a template, so their aggression is the template's, not ours")
    else:
        if got.get("aggression") not in (None, "Unaggressive"):
            bad.append(f"{who}: built {got['aggression']}, so hostile to the player, but the place's record does not make "
                       f"them hostile (a source base's AI data carried over)")
        if got.get("aggro_radius"):
            bad.append(f"{who}: built with an aggro radius (warn, then attack), which the game counts as hostile to the player")
        if got.get("ai_from_template"):
            bad.append(f"{who}: takes their AI data from a template, so their aggression is the template's, not ours")
    cf = str(got.get("crime_faction") or "")
    if cf not in ("", "Null") and not any(x.lower().startswith("argonia") for x in cf.split(":")):   # Plugin:ID or ID:Plugin
        bad.append(f"{who}: crime faction {cf} is not ours: a crime against them is charged to a Skyrim hold, not the "
                   f"place's own law")
    src = str(n.get("from") or "").split(":")[0]
    if src and src not in SKYRIM_MASTERS:
        for f in got.get("faction_keys") or []:
            if f.split(":")[0] == src:
                bad.append(f"{who}: in faction {f} of their source mod {src}, which may set them against the player")
    return bad


def name_problems(n: dict, got: dict) -> list[str]:
    """A person is shown by our name: the built base carries the person row's name and takes no Base Data from a
    template (which would show the template's name in the game, whatever the base's own name)."""
    who, bad = n["id"], []
    if n.get("name") and got.get("name") != n["name"]:
        bad.append(f"{who}: built name {got.get('name')!r}, not the person's name {n['name']!r}")
    if got.get("unkillable"):
        bad.append(f"{who}: built Essential or Protected: nobody of ours is unkillable, or a quest's death ending never comes")
    if got.get("short_name") and not (n.get("name") or "").endswith(" " + got["short_name"]):
        bad.append(f"{who}: built short name {got['short_name']!r}, which the game shows in subtitles and talk, is not part "
                   f"of the person's name {n.get('name')!r}")
    if got.get("name_from_template"):
        bad.append(f"{who}: takes Base Data from template {got.get('template')}, so the game shows the template's name, "
                   f"not {n.get('name')!r}")
    return bad


def standing_post(n: dict, minutes: dict) -> bool:
    """A guard whose day is one round-the-clock post or patrol: they have no bed, as half of Skyrim's city guards.
    `minutes`: each planned package's length by its form key."""
    return n.get("role") == "guard" and any(minutes.get(k, 0) >= 1440 for k in n.get("packages") or [])


def check_people(ctx) -> list[str]:
    m = mine(ctx)
    ppl = ctx["plan"].get("people") or {}
    allrefs = {r["fk"]: r for r in ctx["dump"]["refs"]}
    pk = {p["fk"]: p for p in ctx["dump"]["packages"]}
    comp = components(ctx["navs"], door_pairs(ctx))
    node = nav_index(ctx).at
    fac_edid = {f["fk"]: f.get("edid") for f in ctx["dump"].get("factions") or []}
    bad = unlock_problems(ppl.get("packages") or [], pk, allrefs)
    minutes = {p["fk"]: float(p.get("minutes") or 0) for p in ppl.get("packages") or []}

    def where(fk):
        r = allrefs.get(fk)
        if r is None:
            return None
        return r["space"], r["pos"]

    for n in ppl.get("npcs", []):
        got = m["npcs"].get(n["fk"])
        who = n["id"]
        if got is None:
            bad.append(f"{who}: no actor base in the plugin")
            continue
        # every person speaks (town-life.md rule 32: a voice by race and sex, never a quest-only one), else they never bark
        if not got.get("voice") or got.get("voice") == "Null" or str(got.get("voice_edid") or "").startswith("000"):
            bad.append(f"{who}: voice {got.get('voice_edid') or got.get('voice') or 'none'}: a person needs a voice type "
                       f"of their race and sex")
        bad += hostility_problems(n, got)
        bad += name_problems(n, got)
        # a couple's bed is owned by their household's faction (never the vendor faction an inn's rented bed has)
        mine_ = {n["fk"], *(f for f in got.get("faction_keys") or [] if "_Household_" in (fac_edid.get(f) or ""))}
        beds = [r for r in m["refs"].values() if r.get("owner") in mine_ and r.get("base_type") == "FURN"]
        # vanilla's innkeepers keep the inn all day (one 24-hour package), as half of its city guards keep a standing post
        # (place-npcs, "Beds decide the people"); a hostile band keeps its post with no bed
        if not beds and n.get("role") != "innkeeper" and n.get("aggression") != "aggressive" and not standing_post(n, minutes):
            bad.append(f"{who}: no bed owned")
        prev = None
        for k in got["packages"]:
            p = pk.get(k)
            if p is None:
                bad.append(f"{who}: package {k} missing")
                continue
            tgt = p.get("location") or p.get("target")
            if p.get("target_linked"):  # a patrol, the vanilla way: the actor's own linked ref starts the chain (a drawn
                # way's leg: the linked ref under the leg's keyword)
                act = next((a for a in ctx["dump"]["actors"] if a.get("base") == n["fk"]), {})
                kw = p.get("link_keyword") or ""
                tgt = next((ln["ref"] for ln in act.get("linked") or [] if (ln.get("keyword") or "") == kw), None)
                if tgt is None:
                    bad.append(f"{who}: {p['edid']} walks its linked ref, but the actor has no linked ref {('under ' + kw) if kw else 'without a keyword'}")
                    continue
                chain, cur = [], tgt
                while cur and cur not in chain:  # the chain of markers must be ours and resolve
                    r = allrefs.get(cur)
                    if r is None:
                        bad.append(f"{who}: {p['edid']} patrol chain reaches {cur}, which is not a ref of ours")
                        break
                    chain.append(cur)
                    cur = next((ln["ref"] for ln in r.get("linked") or [] if not ln.get("keyword")), None)
                if len(chain) < 2:
                    bad.append(f"{who}: {p['edid']} patrol chain has fewer than two markers")
                # every marker stands on the walking mesh, on the island of the marker before it (a loop's first
                # after its last): the game walks marker to marker, and stops at one it cannot path to
                on = [node(*where(k)) for k in chain]
                for j, k in enumerate(chain):
                    if on[j] is None:
                        sp, at = where(k)
                        bad.append(f"{who}: {p['edid']} patrol marker {j + 1} of {len(chain)} at {[round(v) for v in at]} in {sp} "
                                   f"is off the navmesh")
                legs = list(zip(range(len(chain)), range(1, len(chain)))) + ([(len(chain) - 1, chain.index(cur))] if cur in chain else [])
                for i, j in legs:
                    if on[i] is not None and on[j] is not None and comp.get(on[i]) != comp.get(on[j]):
                        bad.append(f"{who}: {p['edid']} patrol marker {j + 1} of {len(chain)} is not reachable from marker {i + 1}")
                if chain and on[0] is not None:
                    if prev is not None and comp.get(prev) != comp.get(on[0]):
                        bad.append(f"{who}: {p['edid']} is not reachable from the stop before")
                    prev = on[0]
                continue
            w = where(tgt) if tgt else None
            if w is None:
                bad.append(f"{who}: {p['edid']} has no place of ours")
                continue
            nd = node(*w)
            if nd is None:
                bad.append(f"{who}: {p['edid']} stop {[round(v) for v in w[1]]} in {w[0]} is off the navmesh")
                continue
            if (allrefs.get(tgt) or {}).get("base_type") != "FURN":
                bad += stop_on_main(ctx, comp, who, p, *w)
            if prev is not None and comp.get(prev) != comp.get(nd):
                bad.append(f"{who}: {p['edid']} is not reachable from the stop before")
            prev = nd
    if kit_place(ctx):   # a kit's city has no maker's spots that were ever walked: each is judged a body close
        from tools.places import people_mesh
        bad += people_mesh.faults(ctx, comp)
    return bad


def kit_place(ctx) -> bool:
    from tools.places import navgroup
    return bool(ctx.get("place_dir")) and navgroup.is_kit(Path(ctx["place_dir"]))




_MAIN: dict = {}


def _main_comp(comp: dict):
    """The main island: the component with the most triangles (answered once for each components map)."""
    got = _MAIN.get(id(comp))
    if got is None or got[0] is not comp:
        n = Counter(comp.values())
        got = _MAIN[id(comp)] = (comp, n.most_common(1)[0][0] if n else None)
    return got[1]


def stop_on_main(ctx, comp: dict, who: str, pkg: dict, space: str, pos) -> list[str]:
    """A person's stop (a marker or a scene's mark, at the height the build gave it) stands on the main walking-mesh
    island within a step's height (STOP_LEVEL), on the triangle under it: one built at the land's height under a deck
    is matched by the deck a step or more over it, and the game's person stands off it all the hours of the package."""
    main = _main_comp(comp)
    for n in nav_index(ctx).around(space, pos):
        t, _ = n.near(pos, STOP_PLAN_TOL, STOP_LEVEL)
        if t >= 0 and comp.get((n.fk, t)) == main:
            return []
    best, bd = None, float("inf")
    for n in nav_index(ctx).around(space, pos, 2048.0):
        a, b, c, _, _ = n._geom()
        if not len(a):
            continue
        cen = (a + b + c) / 3
        on = np.array([comp.get((n.fk, i)) == main for i in range(len(cen))])
        if not on.any():
            continue
        d = np.linalg.norm(cen[on] - np.asarray(pos[:3], float), axis=1)
        i = int(np.argmin(d))
        if d[i] < bd:
            best, bd = cen[on][i], float(d[i])
    h = pkg.get("hour")
    when = f"from {int(h):02d}:00 for {round((pkg.get('minutes') or 0) / 60, 1)} h" if h is not None and h >= 0 else "at any hour"
    near = f"; the nearest main mesh point is {[round(v) for v in best]}, {round(bd)} units off" if best is not None else ""
    return [f"{who}: {pkg['edid']} ({when}) stop {[round(v) for v in pos[:3]]} in {space} does not stand on the main "
            f"walking mesh within a step ({STOP_LEVEL:g} units) of its height{near}"]


def held_triangles(ctx, navs: dict) -> dict:
    """{mesh key: triangles something of the place stands on}: its markers (people's stops and patrol points among
    them), furniture and door arrivals, each by the stop lookup at its own height. Streets and walks are judged by the
    streets check, which fails a point off the town's main network."""
    from tools.places import occlusion       # a plane stands inside a wall: nobody walks to it
    plan = ctx["plan"]
    # a plain XMarker no package goes to (a quest state's enable parent, a source's own enable or map marker) is a
    # handle in the record, not a spot anyone walks to
    went = {p.get(k) for p in (ctx.get("dump") or {}).get("packages", []) for k in ("location", "target")}
    def name(r, what):
        return f"{what} {r.get('id') or r.get('fk')} at {[round(v) for v in r['pos'][:2]]}"
    pts = [(r["space"], r["pos"], name(r, r.get("base_edid") or r.get("kind"))) for r in plan["refs"]
           if r.get("kind") in ("marker", "furniture") and r.get("pos")
           and not (r.get("base") == XMARKER and r.get("fk") not in went) and r.get("base") != occlusion.PLANE
           and r.get("base") != B.LANDING_MARKER]      # where torchbugs settle: nobody walks to it
    pts += [(r["space"], r["teleport"]["pos"], f"the arrival of door {r.get('id') or r.get('fk')}") for r in plan["refs"]
            if r.get("teleport")]
    pts += [("exterior", m["pos"], name(m, "stop")) for m in (plan.get("people") or {}).get("markers", []) if m.get("pos")]
    idx = nav_index(ctx)
    out: dict = defaultdict(dict)   # {mesh key: {triangle: what stands on it}}
    for space, p, what in pts:
        hit = idx.at(space, p)
        if hit and hit[0] in navs:
            out[hit[0]].setdefault(hit[1], what)
    return out


def check_navmesh(ctx) -> list[str]:
    navs = ctx["navs"]
    mine_navs = {k: n for k, n in navs.items() if not getattr(n, "world", False)}
    bad = []
    # every edge link is answered from the other side (joined edge for edge)
    for n in mine_navs.values():
        for i in range(len(n.tri)):
            for k in range(3):
                if not n.flags[i] & (1 << k):
                    continue
                e = int(n.edge[i][k])
                if not 0 <= e < len(n.links):
                    bad.append(f"{n.fk}: tri {i} names edge link {e}, which the mesh does not have ({len(n.links)} links)")
                    continue
                _, tgt, tt = n.links[e]
                o = navs.get(tgt)
                if o is None:
                    bad.append(f"{n.fk}: tri {i} links into {tgt}, which is not loaded")
                    continue
                if not 0 <= tt < len(o.tri):
                    bad.append(f"{n.fk}: tri {i} links {tgt} tri {tt}, which {tgt} does not have ({len(o.tri)} triangles)")
                    continue
                if not any(o.flags[tt] & (1 << q) and 0 <= int(o.edge[tt][q]) < len(o.links) and o.links[int(o.edge[tt][q])][1] == n.fk
                           and o.links[int(o.edge[tt][q])][2] == i for q in range(3)):
                    bad.append(f"{n.fk}: tri {i} links {tgt} tri {tt}, which does not link back (unjoined edge)")
    # open edges of ours on a seam with a neighbour's navmesh across: unjoined
    idx = nav_index(ctx)
    for n in mine_navs.values():
        if n.space != "exterior" or n.cell is None:
            continue
        x0, y0 = n.cell[0] * B.CELL, n.cell[1] * B.CELL
        joined = _joined_spans(n)
        for i in range(len(n.tri)):
            for k in range(3):
                if n.flags[i] & (1 << k) or n.edge[i][k] >= 0:
                    continue
                a, b = n.verts[n.tri[i][k]], n.verts[n.tri[i][(k + 1) % 3]]
                on = (abs(a[0] - x0) < 1 and abs(b[0] - x0) < 1) or (abs(a[0] - x0 - B.CELL) < 1 and abs(b[0] - x0 - B.CELL) < 1) or \
                     (abs(a[1] - y0) < 1 and abs(b[1] - y0) < 1) or (abs(a[1] - y0 - B.CELL) < 1 and abs(b[1] - y0 - B.CELL) < 1)
                if on and not _twin_joined(joined, a, b) and _across(idx, n, (a + b) / 2, a, b):
                    bad.append(f"{n.fk}: open seam edge at {[round(v) for v in (a + b) / 2]} with navmesh across it (unjoined)")
    # the contract: one connected piece per record, linked edges meeting end to end, no walkable triangles stacked too close
    from tools.navmesh import contract
    held = held_triangles(ctx, mine_navs)
    for fk, n in mine_navs.items():
        b, notes = contract.split_and_stack(fk, n, held.get(fk))
        bad += b
        NOTES.extend(notes)
    bad += contract.size_limit(mine_navs)
    # islands that hold a door or a routine stop of the place
    comp = components(navs, door_pairs(ctx))
    if kit_place(ctx):
        from tools.places import shut_in
        bad += shut_in.left(mine_navs, comp, shut_in.solids(ctx),
                            [r["teleport"]["pos"] for r in ctx["plan"]["refs"] if r.get("teleport") and r["teleport"].get("pos")])
    sizes = defaultdict(int)
    for k, c in comp.items():
        sizes[c] += 1
    main = max(sizes, key=sizes.get) if sizes else None
    m = mine(ctx)
    for r in m["refs"].values():
        if not r.get("door"):
            continue
        for n in mine_navs.values():
            for ti, d in n.doors:
                if d == r["fk"] and comp.get((n.fk, ti)) != main:
                    bad.append(f"door {m['rows'].get(r['fk'], {}).get('id', r['fk'])}: its navmesh is an island ({sizes[comp[(n.fk, ti)]]} triangles)")
    return bad


def check_streets(ctx) -> list[str]:
    """Every street, path and walkway (its line sampled every 64 units) and every guard's patrol point stands on the
    town's main network at its own level, never laid along water: over a deck, on a dry triangle within DECK_TOL of
    the deck's own surface (never the seabed under it); on land or in a ford (water no deeper than WADE), on the
    triangle the stop lookup finds; over deeper water with no deck, only on a dry triangle right over it; and a line's
    point reached from the one before without a drop or climb steeper than a walked slope (`walk.Walkable.line_ok`)."""
    from tools.places.draft import walk
    pdir = ctx.get("place_dir")
    paths = ctx["paths"] if "paths" in ctx else (B.jsonl(pdir / "paths.jsonl") if pdir else [])
    folk = ctx["folk"] if "folk" in ctx else (B.jsonl(pdir / "people.jsonl") if pdir else [])
    if not paths and not folk:
        return []
    W = walk.Walkable(ctx, *surfaces(ctx))
    st, pa = walk.off_network(paths, folk, W)
    ctx["streets"] = {"street_points": sum(len(walk.samples(p["points"])) for p in paths), "street_off": len(st),
                      "patrol_points": sum(len((p.get("patrol") or {}).get("points") or []) for p in folk),
                      "patrol_off": len(pa)}
    ways = []
    if pdir and ctx.get("place_id") and (pdir / "place.json").exists():   # every walk clear of solid things (tools/places/ways.py)
        from tools.places import ways as W_
        W_.KEEP[0] = os.environ.get("ARGONIA_DRAFT_NOCACHE") != "1"   # each piece's blockers kept by what it read
        try:
            found = W_.place_blockers(ctx["place_id"], Path(pdir).parent, mesh=W_.WalkableMesh(W))
        finally:
            W_.KEEP[0] = False
        fail, owed, bad = W_.split_owed(ctx["place_id"], found, Path(pdir).parent)
        for b in owed:      # staged: a blocker owed since the check came in is reported, not failed
            NOTES.append(f"owed (ways_owed.jsonl): {W_.line(b)}")
        ways = [W_.line(b) for b in fail] + bad
        ctx["streets"]["blocked"] = len(fail)
        ctx["streets"]["owed"] = len(owed)
        from tools.places import townplan   # no house on the road; a city's ways in met and every porch on a walk
        plan = townplan.faults(ctx["place_id"])
        ways += plan
        ctx["streets"]["town_plan"] = len(plan)
        from tools.places import approach   # each way into a town designed, seen and lit (docs/design/town-approaches.md)
        try:
            appr = approach.faults(ctx["place_id"])
        except FileNotFoundError as e:   # no draft or ground bundle yet: the build makes them before this check runs
            appr = [f"A0 approach: not read ({e})"]
        ways += appr
        ctx["streets"]["approach"] = len(appr)
    gz = ground(ctx)[0]

    def why(q):
        if W.on(q):   # on the network itself: the line reaches it from the point before too steeply
            return " (on the main walkable mesh, but reached from the point before by a climb or drop steeper than a walk)"
        return W.why(q) + W.cause(q, gz)
    return ([f"street {s} point {[round(v) for v in q]} is off the built walkable network{why(q)}" for s, q in st]
            + [f"{who}: patrol point {[round(v) for v in q]} is off the built walkable network{why(q)}" for who, q in pa]
            + ways)


def _line_span(a, b):
    """(the axis a cell line fixes, the line's cell index, the span along it rounded) of an edge lying on a cell line
    (both ends within a unit of it), else None."""
    for ax in (0, 1):
        ln = round(float(a[ax]) / B.CELL)
        if abs(a[ax] - ln * B.CELL) < 1 and abs(b[ax] - ln * B.CELL) < 1:
            lo, hi = sorted((float(a[1 - ax]), float(b[1 - ax])))
            return ax, ln, round(lo), round(hi)
    return None


def _joined_spans(n) -> set:
    """The spans of cell line a mesh's own joined (linked) edges cover."""
    got = set()
    for i in range(len(n.tri)):
        for k in range(3):
            if n.flags[i] & (1 << k) and 0 <= int(n.edge[i][k]) < len(n.links):
                s = _line_span(n.verts[n.tri[i][k]], n.verts[n.tri[i][(k + 1) % 3]])
                if s:
                    got.add(s)
    return got


def _twin_joined(joined: set, a, b) -> bool:
    """An open edge on a cell line whose span a joined edge of the same mesh already covers: a sliver triangle one of
    whose vertices stands under a unit off the line has two edges over one stretch of seam, and the neighbour's edge
    there takes one link, so the twin stays open though the way across is joined."""
    s = _line_span(a, b)
    return s is not None and any((s[0], s[1], s[2] + d, s[3] + e) in joined for d in (-1, 0, 1) for e in (-1, 0, 1))


def _across(idx: NavIndex, n, mid, a=None, b=None) -> bool:
    """A neighbour's navmesh meets this open seam edge: one of its own edges lies on the same cell line over a
    stretch of ours at a like height at both ends of the stretch (the world's seam audit, tools/navmesh/province.seam_audit: a neighbour that
    only touches the line at a corner, or none, is where walkable ground ends at the seam, a boundary)."""
    from tools.navmesh import params
    if a is None:
        a = b = mid
    ax = 0 if abs(a[0] - b[0]) < 1 else 1  # the axis the cell line fixes
    line = (ax, int(round(a[ax] / B.CELL)))
    lo, hi = sorted((float(a[1 - ax]), float(b[1 - ax])))

    def zat(u0, z0, u1, z1, m):
        d = u1 - u0
        return np.where(np.abs(d) > 1e-6, z0 + (m - u0) / np.where(np.abs(d) > 1e-6, d, 1.0) * (z1 - z0), (z0 + z1) / 2)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for o in idx.by_cell.get((n.cell[0] + dx, n.cell[1] + dy), ()):
            E = o.seam_edges().get(line)
            if o is n or E is None:
                continue
            s0, s1 = np.maximum(lo, E[:, 0]), np.minimum(hi, E[:, 1])
            # the same surface: within SEAM_DZ at both ends of the shared stretch, as the stitch links a pair (a
            # slope on one side against a level top on the other, meeting at one end only, is a crease: a boundary)
            meet = s1 - s0 >= 1
            for m in (s0, s1):
                ours = zat(float(a[1 - ax]), float(a[2]), float(b[1 - ax]), float(b[2]), m)
                meet &= np.abs(ours - zat(E[:, 2], E[:, 3], E[:, 4], E[:, 5], m)) <= params.SEAM_DZ
            if meet.any():
                return True
    return False


def check_land(ctx) -> list[str]:
    from tools.newworld.world import quantize
    bad = []
    rows = B.jsonl(ctx["place_dir"] / "land.jsonl") if ctx.get("place_dir") else []
    rows = ctx.get("land_rows", rows)
    _, steps = ground(ctx)
    world = {(c["x"], c["y"]): B.cell_steps(c) for c in ctx["facts"]["cells"] if c.get("deltas")}
    for (cx, cy), verts in B.summed_land(rows).items():     # a cell's rows add, as the build adds them
        if (cx, cy) not in world or (cx, cy) not in steps:
            bad.append(f"land {cx},{cy}: land.jsonl patches a cell the world has no land for")
            continue
        for (row, col), dz in sorted(verts.items()):
            want = round(world[(cx, cy)][int(row), int(col)] + dz / 8.0)
            got = steps[(cx, cy)][int(row), int(col)]
            if abs(got - want) > 0.5:
                bad.append(f"land {cx},{cy} [{row},{col}]: built {got * 8:.0f}, land.jsonl wants {want * 8:.0f}")
    built = {(L["x"], L["y"]) for L in ctx["dump"]["land"] if L.get("x") is not None}
    for (cx, cy) in built:
        s = steps[(cx, cy)]
        for (dx, dy), mine_edge, their_edge in (((1, 0), (slice(None), 32), (slice(None), 0)), ((-1, 0), (slice(None), 0), (slice(None), 32)),
                                                ((0, 1), (32, slice(None)), (0, slice(None))), ((0, -1), (0, slice(None)), (32, slice(None)))):
            o = steps.get((cx + dx, cy + dy))
            if o is not None and not np.array_equal(s[mine_edge], o[their_edge]):
                bad.append(f"land {cx},{cy}: tears at the seam with {cx + dx},{cy + dy} ({int(np.abs(s[mine_edge] - o[their_edge]).max() * 8)} units)")
    del quantize
    if ctx.get("esp") and ctx.get("place_dir"):   # the place's paint is in the plugin's own ground (ground_paint.py)
        from tools.places import ground_paint
        pdir = Path(ctx["place_dir"])
        bad += ground_paint.faults(pdir.name, pdir.parent, ctx["plan"], ground_paint.built_ground(ctx["esp"]))
    return bad


def check_clear(ctx) -> list[str]:
    bad = []
    over = {o["fk"]: o for o in ctx["dump"]["overrides"]}
    cleared = set()
    for c in ctx["plan"]["clear"]:
        o = over.get(c["fk"])
        cleared.add(c["fk"])
        if o is None or not (int(o["flags"]) & 0x800):
            bad.append(f"cleared plant {c['fk']} is still enabled")
    m = mine(ctx)
    buildings = [r for r in m["refs"].values() if m["rows"].get(r["fk"], {}).get("kind") in ("building", "static") and r["space"] == "exterior"]
    doors = [r for r in m["refs"].values() if r.get("door") and r["space"] == "exterior"]
    paths = ctx.get("paths") if "paths" in ctx else (B.jsonl(ctx["place_dir"] / "paths.jsonl") if ctx.get("place_dir") else [])
    G = 1024.0  # a grid over the place: each plant is tested against what reaches its square only
    near_b, near_d, near_p = defaultdict(list), defaultdict(list), defaultdict(list)

    def squares(x0, y0, x1, y1):
        return ((i, j) for i in range(math.floor(x0 / G), math.floor(x1 / G) + 1) for j in range(math.floor(y0 / G), math.floor(y1 / G) + 1))
    for b in buildings:
        bb = b.get("bounds")
        if bb:
            rad = math.sqrt(sum(max(abs(bb[i]), abs(bb[i + 3])) ** 2 for i in range(3))) * float(b.get("scale") or 1.0)
            for sq in squares(b["pos"][0] - rad, b["pos"][1] - rad, b["pos"][0] + rad, b["pos"][1] + rad):
                near_b[sq].append(b)
    for d in doors:
        for sq in squares(d["pos"][0] - PLANT_DOOR_CLEAR, d["pos"][1] - PLANT_DOOR_CLEAR, d["pos"][0] + PLANT_DOOR_CLEAR, d["pos"][1] + PLANT_DOOR_CLEAR):
            near_d[sq].append(d)
    for pa in paths:
        half = float(pa.get("width", 256)) / 2
        for a, b in zip(pa["points"][:-1], pa["points"][1:]):
            for sq in squares(min(a[0], b[0]) - half, min(a[1], b[1]) - half, max(a[0], b[0]) + half, max(a[1], b[1]) + half):
                near_p[sq].append((pa["id"], half, a, b))
    for cell in ctx["facts"]["cells"]:
        for w in cell.get("refs", []):
            if w["fk"] in cleared or int(w.get("flags", 0)) & 0x800 or not (w.get("base_type") in PLANT_TYPES or w.get("plant") is True):  # a plant by its kind, never by default
                continue
            p = w.get("pos")
            if p is None:
                continue
            why = None
            sq = (math.floor(p[0] / G), math.floor(p[1] / G))
            if any(obb_contains(b, p, 1.0) for b in near_b.get(sq, ())):
                why = "in a building"
            elif any(math.dist(p[:2], d["pos"][:2]) < PLANT_DOOR_CLEAR for d in near_d.get(sq, ())):
                why = "in a doorway"
            else:
                on = next((pid for pid, half, a, b in near_p.get(sq, ()) if point_seg(p, a, b) < half), None)
                why = f"on path {on}" if on is not None else None
            if why:
                bad.append(f"world plant {w['fk']} ({w['base']}) stands {why}")
    return bad


RENT_ROOM_FACTION, RENT_WI = "Skyrim.esm:09CC97", "Skyrim.esm:035D64"
# an innkeeper's factions, as Dagur's but JobMerchantFaction: our barter line is our own (ServiceTalk.cs), and the
# rent offer (079B1A) reads JobRentRoomFaction alone
RENT_INN_RANKS = {RENT_ROOM_FACTION: -1, "Skyrim.esm:05091B": 0}
_CMP = {"EqualTo": lambda a, b: a == b, "NotEqualTo": lambda a, b: a != b, "GreaterThan": lambda a, b: a > b,
        "GreaterThanOrEqualTo": lambda a, b: a >= b, "LessThan": lambda a, b: a < b, "LessThanOrEqualTo": lambda a, b: a <= b}


def rent_offer_verdicts(npc: dict, offer: list[dict]) -> list[tuple[str, str]]:
    """Each condition of vanilla's rent offer INFO (Skyrim.esm:079B1A, read into dump["rent_offer"]) against this
    actor base's records: (the condition in words, "ok" | "FAIL" | "runtime: why" | "not evaluated: why"). Conditions on
    the actor are decided from the base's factions, ranks and ids; what only the running game knows (the player's gold,
    an actor value) is named, never guessed."""
    ranks = {f["faction"]: f["rank"] for f in npc.get("faction_ranks") or []}
    out = []
    for c in offer:
        fn, op, want = c.get("fn", "?"), c.get("op", "EqualTo"), c.get("value")
        text = f"{fn} {c.get('faction') or c.get('actor_value') or c.get('item') or c.get('object') or ''} {op} {want} ({c.get('run_on')})"
        if c.get("run_on") != "Subject":
            out.append((text, f"runtime: {c.get('run_on')} is the player or a reference, not this actor's records"))
        elif fn == "GetInFaction" and isinstance(want, (int, float)):
            out.append((text, "ok" if _CMP[op](1 if c["faction"] in ranks else 0, want) else "FAIL"))
        elif fn == "GetFactionRank" and isinstance(want, (int, float)):
            out.append((text, "ok" if _CMP[op](ranks.get(c["faction"], -1), want) else "FAIL"))
        elif fn == "GetIsID" and isinstance(want, (int, float)):
            out.append((text, "ok" if _CMP[op](1 if c["object"] in (npc["fk"], npc.get("template")) else 0, want) else "FAIL"))
        elif fn == "GetActorValue":
            out.append((text, "runtime: an actor value is set by scripts; a new base starts at its source's value"))
        else:
            out.append((text, f"not evaluated: {fn} is not one the check knows"))
    return out


def inn_room_problems(npc: dict, m: dict, facts: dict, dump: dict) -> list[str]:
    """What one innkeeper lacks to rent a room the vanilla way (empty: nothing)."""
    bad = []
    ranks = {f["faction"]: f["rank"] for f in npc.get("faction_ranks") or []}
    for fa, want in RENT_INN_RANKS.items():
        if ranks.get(fa) != want:
            bad.append(f"{fa} at rank {want} (has {ranks.get(fa)})")
    if npc.get("voice") not in (dump.get("rent_voices") or []):
        bad.append(f"a voice of form list Skyrim.esm:03B4A5 (has {npc.get('voice')})")
    script = next((s for s in npc.get("scripts") or [] if s["name"] == "RentRoomScript"), None)
    props = {p["name"]: p.get("value") for p in (script or {}).get("props", [])}
    if script is None:
        bad.append("RentRoomScript")
    else:
        bed = m["refs"].get(props.get("Bed"))
        if not (bed and bed.get("base_type") == "FURN" and bed.get("owner") in facts and facts[bed["owner"]].get("vendor")
                and bed["owner"] in npc.get("faction_keys", [])):
            bad.append(f"RentRoomScript Bed {props.get('Bed')} a FURN ref of ours owned by this innkeeper's vendor faction")
        if props.get("WI") != RENT_WI:
            bad.append(f"RentRoomScript WI {RENT_WI} (has {props.get('WI')})")
    bad += [f"rent offer 079B1A: {t}" for t, v in rent_offer_verdicts(npc, dump.get("rent_offer") or []) if v == "FAIL"]
    return bad


SHRINE_SCRIPT = "TempleBlessingScript"
SHRINE_SECONDS = 28800  # eight hours, as vanilla's blessings


def shrine_problems(ctx: dict, m: dict) -> list[str]:
    """What the place's Hist shrine lacks to bless the vanilla way (empty: nothing). A ref of ours whose base is an
    activator of ours carrying TempleBlessingScript with TempleBlessing a spell of ours (Resist Disease for eight hours at one
    fixed magnitude), BlessingMessage a message of ours with text, and AltarRemoveMsg set."""
    dump = ctx["dump"]
    acts = {a["fk"]: a for a in dump.get("activators") or []}
    spells = {s["fk"]: s for s in dump.get("spells") or []}
    msgs = {x["fk"]: x for x in dump.get("messages") or []}
    shrines = [r for r in m["refs"].values() if r.get("base") in acts]
    # a temple of the Nine keeps Skyrim's own shrine of its divine, whose script and blessing are the game's
    if any(str(r.get("base")).startswith("Skyrim.esm:") and re.match(r"shrineof", str(r.get("base_edid") or ""), re.I)
           for r in m["refs"].values()):
        return []
    if not shrines:
        return ["no shrine ref: the draft must add one where the source town's shrine or Hist stands"]
    tried = []
    for r in shrines:
        bad = []
        sc = next((x for x in acts[r["base"]].get("scripts") or [] if x["name"] == SHRINE_SCRIPT), None)
        props = {p["name"]: p.get("value") for p in (sc or {}).get("props", [])}
        if sc is None:
            bad.append(f"base {acts[r['base']].get('edid')} has no {SHRINE_SCRIPT}")
        else:
            sp = spells.get(props.get("TempleBlessing") or "")
            if sp is None:
                bad.append(f"TempleBlessing {props.get('TempleBlessing')} is not a spell of ours")
            else:
                for want in B.blessing_effects(next((g.get("detail") for g in ctx.get("gives") or []
                                                   if g.get("give_kind_id") == "shrine-blessing"), None)):
                    av = want["actor_value"]
                    eff = [e for e in sp["effects"] if e.get("actor_value") == av]
                    if not eff:
                        bad.append(f"{sp.get('edid')} has no {want['name']} effect, which the record's blessing names")
                    elif not all(e.get("duration") == SHRINE_SECONDS and (e.get("magnitude") or 0) > 0 for e in eff):
                        bad.append(f"{sp.get('edid')}: {want['name']} must last {SHRINE_SECONDS} s at a fixed magnitude "
                                   f"above 0 (has {[(e.get('magnitude'), e.get('duration')) for e in eff]})")
                    elif want.get("race") and not any({"race": want["race"], "is": want["race_is"]} in (e.get("races") or [])
                                                      for e in eff):
                        bad.append(f"{sp.get('edid')}: {want['name']} is for "
                                   f"{'' if want['race_is'] else 'every race but '}{want['race']} alone, and has no such condition")
            msg = msgs.get(props.get("BlessingMessage") or "")
            if msg is None or not (msg.get("text") or "").strip():
                bad.append(f"BlessingMessage {props.get('BlessingMessage')} is not a message of ours with text")
            if not props.get("AltarRemoveMsg"):
                bad.append("AltarRemoveMsg is not set")
        if not bad:
            return []
        tried.append(f"{m['rows'].get(r['fk'], {}).get('id', r['fk'])}: " + "; ".join(bad))
    return ["the shrine lacks " + " | ".join(tried)]


BOAT_SCRIPT, BOAT_GOLD = "TIF_ARG_BoatTravel", "Skyrim.esm:00000F"
BOAT_PEX = B.ROOT / "out" / "gpu" / "papyrus" / "TIF_ARG_BoatTravel.pex"
RESIST_PEX = B.ROOT / "out" / "gpu" / "papyrus" / "TIF_ARG_NoSurrender.pex"
WARNINGS: list[str] = []  # what a check notes without failing; main prints them


def travel_problems(ctx: dict, m: dict, facts: dict, npcs: list[dict], mode: str) -> list[str]:
    """What a place's stop of one mode lacks to take the player on each of its routes (empty: nothing). A placed person
    of ours in that mode's travel faction of ours; for every route of the stop (travel_route) whose destination has an
    arrival point (its map marker in the world ESM), an INFO on that faction (subject in it, the player holding the
    fare in gold) running TIF_ARG_BoatTravel with Destination the arrival (a persistent heading marker of ours where the
    destination's arrival ref stands, build.stop_arrival, else that map marker), Fare the route's fare, Gold001 set and the
    fragment Fragment_0. A route whose destination has no arrival point yet is not offered: it waits on that place."""
    from tools.places.people import TRAVEL_TAG
    dump = ctx["dump"]
    markers = dump.get("world_markers") or {}
    by_edid = {v: k for k, v in markers.items()}
    routes = ctx.get("routes", B.travel_routes(ctx.get("place_id", ""))).get(mode, [])
    if not routes:
        return [f"the network gives this {mode} stop no route"]
    tag = f"_{TRAVEL_TAG[mode]}_"
    ops = [(n, [f for f in n["faction_keys"] if tag in (facts.get(f, {}).get("edid") or "") and f.startswith(B.PLUGIN + ":")]) for n in npcs]
    ops = [(n, fs) for n, fs in ops if fs]
    if not ops:
        return [f"no person of ours in a {TRAVEL_TAG[mode].lower()} faction of ours"]
    infos = [i for t in dump.get("topics") or [] for i in t.get("infos") or []]
    tried = []
    for n, fs in ops:
        bad = []
        for r in routes:
            dest = r["to_place_id"]
            want = "ANW_MapMarker_" + dest.replace("-", "_")
            if want not in by_edid:
                WARNINGS.append(f"travel: {mode} to {dest} waits on that place (no {want} in the world ESM)")
                continue
            mine_ = [i for i in infos if any(c.get("fn") == "GetInFaction" and c.get("faction") in fs and c.get("run_on") == "Subject"
                                             and c.get("op") == "EqualTo" and c.get("value") == 1 for c in i.get("conditions") or [])
                     and any(sc["name"] == BOAT_SCRIPT for sc in i.get("scripts") or [])]
            back = (ctx["returns"].get((mode, dest), False) if "returns" in ctx
                    else B.return_operator(dest, mode, ctx.get("place_id", "")))
            if not back:   # every route is a pair: no ride where nobody sends the player back
                if any(r_["name"] == "Destination" and dest in (i.get("prompt") or "").lower().replace(" ", "-")
                       for i in mine_ for sc in i["scripts"] for r_ in sc["props"]):
                    bad.append(f"{dest}: a one-way ride: nobody at {dest} sends the player back by {mode}")
                else:
                    WARNINGS.append(f"travel: {mode} to {dest} waits on that place (nobody there sends the player back yet)")
                continue
            end = ctx["arrivals"].get((mode, dest)) if "arrivals" in ctx else B.stop_arrival(dest, mode)

            def lands(i: dict, end=end, want=want) -> bool:
                to = next((p["value"] for sc in i["scripts"] for p in sc["props"] if p["name"] == "Destination"), None)
                if end is None:
                    return to == by_edid[want]
                x = next((x for x in dump.get("refs") or [] if x["fk"] == to), None)   # this place's heading marker there
                return bool(x and x.get("base") == B.XMARKER_HEADING and x.get("persistent")
                            and math.dist(x["pos"][:3], end["pos"]) < 2)
            hit = [i for i in mine_ if lands(i)]
            if not hit:
                where = want if end is None else f"a persistent heading marker at {B.arrival_id(dest, mode)}"
                bad.append(f"{dest}: no INFO of this operator running {BOAT_SCRIPT} to {where}"
                           + ("" if mine_ else f" (no {BOAT_SCRIPT} line at all)"))
                continue
            i = hit[0]
            props = {p["name"]: p["value"] for sc in i["scripts"] for p in sc["props"]}
            fare = props.get("Fare")
            if fare != r["fare"]:
                bad.append(f"{dest}: Fare {fare!r} is not the route's {r['fare']}")
                continue
            if props.get("Gold001") != BOAT_GOLD:
                bad.append(f"{dest}: Gold001 is {props.get('Gold001')!r} (want {BOAT_GOLD})")
            if not any(c.get("fn") == "GetGold" and c.get("run_on") == "Target" and c.get("op") == "GreaterThanOrEqualTo" and c.get("value") == fare
                       or c.get("fn") == "GetItemCount" and c.get("item") == BOAT_GOLD and c.get("op") == "GreaterThanOrEqualTo" and c.get("value") == fare
                       for c in i.get("conditions") or []):
                bad.append(f"{dest}: no condition that the player holds {fare} gold")
            fr = i.get("fragment") or {}
            if fr.get("file") != BOAT_SCRIPT or fr.get("on_end") != "Fragment_0":
                bad.append(f"{dest}: fragment {fr} is not {BOAT_SCRIPT} OnEnd Fragment_0")
            # the choice is always there to take: its topic has a line after the ride with no gold condition, the
            # fare told to a player short of it, as each of vanilla's carriage destinations has
            topic = next((t for t in dump.get("topics") or [] if any(x is i for x in t.get("infos") or [])), {})
            rest = (topic.get("infos") or [])[(topic.get("infos") or []).index(i) + 1:] if topic else []
            if not any(not any(c.get("fn") in ("GetGold", "GetItemCount") for c in x.get("conditions") or [])
                       and not x.get("scripts") for x in rest):
                bad.append(f"{dest}: a player short of {fare} gold gets no answer (no line after the ride without "
                           f"a gold condition): the choice vanishes and the talk ends")
        if not bad:
            if not BOAT_PEX.exists():
                WARNINGS.append(f"{BOAT_PEX} is not compiled: the travel lines do nothing in game until it is")
            return []
        tried.append("; ".join(bad))
    return tried[:1]


def service_rows(ctx) -> list[str]:
    """Each placed person's services against the record's promises (draft/people.service_problems): the person
    file is the drafter's copy of the promise and is read as the truth by the stock and the studio."""
    from tools.places.draft import people as draft_people
    folk = ctx.get("folk")
    if folk is None:
        pf = Path(ctx["place_dir"]) / "people.jsonl" if ctx.get("place_dir") else None
        folk = B.jsonl(pf) if pf and pf.exists() else []
    if not folk:
        return []
    routes = ctx.get("routes", B.travel_routes(ctx.get("place_id", "")))
    dests = {mode: [r["to_place_id"] for r in rs] for mode, rs in routes.items()}
    return draft_people.service_problems(folk, ctx["gives"], dests)


def check_population(ctx) -> list[str]:
    """The place's people, with the quest people placed there at the start, against its kind's rule measured from
    Skyrim (tools/places/populations.py): within the ceiling, at most four a room, no more outdoors by day than the
    kind allows."""
    from tools.places import populations as P
    if ctx.get("population_measure"):   # a measure given whole (the check's fixture)
        return P.place_faults(ctx["population_measure"])
    pid = ctx.get("place_id")
    if not pid:
        return []
    places = Path(ctx.get("place_dir") or B.PLACES / pid).parent
    return P.place_faults(P.measure(pid, P.records().get(pid, {}), places=places))


def vendor_day_problems(dump: dict, npcs: list[dict]) -> list[str]:
    """Each trader's vendor faction as Skyrim.esm makes all 145 of its own: it names where it trades (PLVD), its hours
    never wrap midnight (0 to 24 for a whole day), and at its opening hour the trader's running package stands in that
    place (a shop's room, or the stall's marker); a vendor faction with no place, or a trader elsewhere at the hour,
    never trades."""
    from tools.places.people import SELLS_ALL_BUT_LIST
    facts = {f["fk"]: f for f in dump["factions"]}
    pk = {p["fk"]: p for p in dump["packages"]}
    space = {r["fk"]: r.get("space") for r in dump["refs"]}
    pos = {r["fk"]: r.get("pos") for r in dump["refs"]}
    cells = {c["fk"]: c.get("space") for c in dump["cells"]}
    bad = []
    for n in npcs:
        for fk in n.get("faction_keys") or []:
            f = facts.get(fk) or {}
            if not f.get("vendor"):
                continue
            who = f"{f.get('edid')}"
            plvd, hours = f.get("plvd"), f.get("vendor_hours") or [0, 0]
            if str(f.get("list") or "").split(":")[-1] in SELLS_ALL_BUT_LIST and not f.get("not_sell_buy"):
                bad.append(f"vendor {who}: list {f.get('list')} names what it does NOT trade (VendorItemsMisc, as every "
                           f"general-goods vendor of Skyrim's) but its not-sell-buy flag is off: it trades only keys and "
                           f"its side of the trade window is empty")
            if f.get("buys_stolen") is False:
                bad.append(f"vendor {who}: its Only Buys Stolen Items flag is off, so the player cannot sell it stolen "
                           f"goods; every trader of ours buys them as Skyrim's fences do (owner, #128 item 29)")
            if not plvd:
                bad.append(f"vendor {who}: no place it trades (PLVD): the trader is never at his trade, so never trades")
                continue
            a, b = hours
            if not a < b <= 24:
                bad.append(f"vendor {who}: hours {a} to {b} wrap or are empty: Skyrim's run 0 to 24 or end by 24")
                continue
            running = [p for p in (pk.get(k) for k in n.get("packages") or []) if p and (p.get("hour") if p.get("hour") is not None else -1) >= 0
                       and (a - p["hour"]) % 24 * 60 < (p.get("minutes") or 0)]
            at = running[0].get("location") if running else None
            if "cell" in plvd and space.get(at) != cells.get(plvd["cell"]):
                bad.append(f"vendor {who}: trades in {cells.get(plvd['cell'])} but at {a}:00 its trader's package is in "
                           f"{space.get(at) or 'no place'}")
            elif "ref" in plvd and at != plvd["ref"] and not (     # each work stop has a marker of its own, two on one spot for a split day
                    pos.get(at) and pos.get(at) == pos.get(plvd["ref"]) and space.get(at) == space.get(plvd["ref"])):
                bad.append(f"vendor {who}: trades at {plvd['ref']} but at {a}:00 its trader's package is at {at}")
    return bad


def market_owner_problems(dump: dict) -> list[str]:
    """A room where two or more vendor factions trade is a market hall: public, and owned by the hall's own faction
    with every seller in it, as Skyrim's shared halls (the Ragged Flagon, the Bee and Barb), never by one seller's
    vendor faction, which makes every buyer that seller's guest."""
    cells = {c["fk"]: c for c in dump.get("cells") or []}
    vendors = {f["fk"] for f in dump.get("factions") or [] if f.get("vendor")}
    trading: dict = {}
    for f in dump.get("factions") or []:
        cell = ((f.get("plvd") or {}) if f.get("vendor") else {}).get("cell")
        if cell:
            trading.setdefault(cell, []).append(f.get("edid"))
    bad = []
    for c, v in trading.items():
        cell = cells.get(c)
        if len(v) < 2 or not cell:
            continue
        if not cell.get("public"):
            bad.append(f"room {cell.get('space')}: {len(v)} sellers trade here but it is not public: a market hall is public")
        if cell.get("owner") in vendors:
            bad.append(f"room {cell.get('space')}: {len(v)} sellers trade here but one seller's vendor faction owns it: a "
                       f"market hall is owned by the hall's own faction (place-npcs, A shop that works)")
    return bad


BARTER_TALK = "ANP_ServiceTalkBarterFaction"
TRAIN_TALK = "ANP_ServiceTalkTrainFaction"
SKILL_ALIAS = {"Marksman": "Archery", "Speechcraft": "Speech", "Lockpick": "Lockpicking"}   # JobTrainer<X>Faction -> skill


def barter_line_problems(dump: dict, npcs: list[dict]) -> list[str]:
    """Our people's "What have you got for sale?" and "Can you train me ...?" are our own lines, the only ones that
    pass for them: never Random, for our barter faction inside the vendor faction's hours and for our trainer faction
    with the skill's faction (ServiceTalk.cs). Skyrim's own lines are Random and showed the sale topic in only some
    conversations for our people, so none may pass for them: no person of ours in JobMerchantFaction or
    JobTrainerFaction, every trader in our barter faction, every trainer in our trainer faction, and the lines built."""
    facts = {f["fk"]: f for f in dump.get("factions") or []}
    classes = {c["fk"]: c for c in dump.get("classes") or []}
    bad = []
    for n in npcs:
        vendor = any((facts.get(f) or {}).get("vendor") for f in n.get("faction_keys") or [])
        if "JobMerchantFaction" in (n.get("factions") or []):
            bad.append(f"{n.get('edid')}: in JobMerchantFaction: Skyrim's Random barter lines pass for them and show "
                       f"the sale topic in only some conversations; our barter faction alone (people.py BARTER_TALK)")
        if vendor and BARTER_TALK not in (n.get("factions") or []) and n.get("edid") not in service_gates.person_edids():
            bad.append(f"{n.get('edid')}: a trader not in {BARTER_TALK}: our sale line never passes for them")
        if "JobTrainerFaction" in (n.get("factions") or []):
            bad.append(f"{n.get('edid')}: in JobTrainerFaction: Skyrim's Random training lines pass for them; our "
                       f"trainer faction alone (people.py TRAIN_TALK)")
        if TRAIN_TALK in (n.get("factions") or []):
            skills = [k for e, k in zip(n.get("factions") or [], n.get("faction_keys") or [])
                      if e.startswith("JobTrainer") and e != "JobTrainerFaction"]
            topic = next((t for t in dump.get("topics") or [] if t.get("edid") == "ANP_ServiceTalkOffersTrainingTopic"), None)
            mine = [i for i in (topic or {}).get("infos") or [] for c in i.get("conditions") or []
                    if c.get("fn") == "GetInFaction" and c.get("faction") in skills]
            if len(skills) != 1 or len(mine) != 1:
                bad.append(f"{n.get('edid')}: a trainer without exactly one skill faction ({skills}) and one training "
                           f"line of ours for it ({len(mine)})")
            taught = (classes.get(n.get("class")) or {}).get("teaches")
            want = [e[len("JobTrainer"):-len("Faction")] for e in n.get("factions") or []
                    if e.startswith("JobTrainer") and e.endswith("Faction") and e != "JobTrainerFaction"]
            if want and SKILL_ALIAS.get(want[0], want[0]) != taught:
                bad.append(f"{n.get('edid')}: trains {want[0]} by line but the class teaches {taught} (the menu trains "
                           f"the class's skill: ServiceTalk.Teaches writes it in the game's skill order)")
    gated = service_gates.person_edids()     # a trader whom a quest opens is not in our barter faction: no line of the plugin's is hers
    if any((facts.get(f) or {}).get("vendor") for n in npcs if n.get("edid") not in gated for f in n.get("faction_keys") or []):
        topic = next((t for t in dump.get("topics") or [] if t.get("edid") == "ANP_ServiceTalkOfferServicesTopic"), None)
        infos = (topic or {}).get("infos") or []
        if not topic or len(infos) != 1:
            bad.append("our sale topic ANP_ServiceTalkOfferServicesTopic is missing or has other than one line (ServiceTalk.cs)")
        elif not any(c.get("fn") == "GetOffersServicesNow" for c in infos[0].get("conditions") or []):
            bad.append("our sale line does not ask GetOffersServicesNow: it would show out of hours")
    return bad


WORK_STOP_FAR = 512.0   # how far round an off-mesh work stop the mesh the game stands the person on is looked for
SANDBOX = "Skyrim.esm:01C254"   # the Sandbox package template our work and wander packages are built on
PIN = 64.0              # a keeper pinned at a spot: the work radius place-npcs sets for one (48 or 64); a wider ring is
                        # a day spent roaming the room's furniture, as Skyrim's own keepers do


def work_stop_problems(ctx, npcs: list[dict]) -> list[str]:
    """A service-giver at work stands where a buyer comes to them. Each work package's stop of a person in our barter
    or trainer faction: a marker stop or a lean marker (a person stands on the point itself) lies within a body's width
    (2 x reach.ACTOR_RADIUS) of the walking mesh in plan at its own level, for the game stands a person whose point is
    off the mesh on the nearest mesh instead, wherever that is (Ishaxa, F108: a mark 72 units off the mesh in her
    bench, stood on in the game 107 units away behind a strip; Leeshaa's lean marker 84 off it against a wall, never
    reached, so she idled side-on with a basket), with no other furniture in a pinned keeper's sandbox ring (PIN);
    any other furniture stop is entered from the mesh beside it (the stop lookup, STOP_PLAN_TOL). In a room, a body-wide
    way runs on the built mesh from a door's arrival into the room to that triangle (reach.solve with fit; on a mesh the
    build generated, the body less the mesh's own erosion), so the buyer can walk up to them and talk."""
    from tools.places import reach as R
    dump, navs = ctx["dump"], ctx["navs"]
    refs = {r["fk"]: r for r in dump["refs"]}
    pk = {p["fk"]: p for p in dump["packages"]}
    idx = nav_index(ctx)
    spaces = {n.space for n in navs.values()}
    arrivals: dict = defaultdict(list)   # {mesh space: [arrival point]}
    for r in (ctx.get("plan") or {}).get("refs") or []:
        d = r.get("door")
        if isinstance(d, dict) and d.get("to_space") and d.get("to_pos"):
            arrivals[R.mesh_space(d["to_space"], spaces)].append(list(d["to_pos"][:3]))
    # a room whose mesh the build generated (its notes say so) stands OBJECT_AGENT_RADIUS back from every solid, so a
    # strip of it is that much wider on each side on the floor; a carried source mesh runs to the solids
    from tools.navmesh.params import OBJECT_AGENT_RADIUS
    made = {R.mesh_space(m.group(1), spaces) for m in (re.match(r"interior (\S+): .*; generated \(", x)
                                                         for x in (ctx.get("plan") or {}).get("notes") or []) if m}
    bad = []
    for n in npcs:
        if BARTER_TALK not in n.get("factions", []) and TRAIN_TALK not in n.get("factions", []) and n.get("edid") not in service_gates.person_edids():
            continue
        for k in n.get("packages") or []:
            p = pk.get(k)
            if not p or "_work" not in (p.get("edid") or "") or p.get("location") not in refs:
                continue
            at = refs[p["location"]]
            space, pos = at["space"], at["pos"]
            stood_on = at.get("base_type") != "FURN" or "leanmarker" in (at.get("base_edid") or "").lower()
            tol = 2 * R.ACTOR_RADIUS if stood_on else STOP_PLAN_TOL
            hit, best = None, math.inf
            for nv in idx.around(space, pos, tol):
                t, sc = nv.near(pos, tol, STOP_LEVEL)
                if t >= 0 and sc < best:
                    hit, best = (nv.fk, t), sc
            who = f"{n.get('name') or n['fk']}: {p['edid']} stop {[round(v) for v in pos[:3]]} in {space}"
            if stood_on and p.get("template") == SANDBOX and 0 < float(p.get("radius") or 0) <= PIN:
                # a sandbox uses any furniture in its ring not flagged Ignored By Sandbox: a chair there wins over the
                # stop (Paxu-Lei sat side-on at a table, a chair 18 units from her lean marker)
                for o in refs.values():
                    if o is at or o.get("space") != space or o.get("base_type") != "FURN" or o.get("ignored_by_sandbox"):
                        continue
                    d = math.dist(o["pos"][:2], pos[:2])
                    if d <= float(p.get("radius") or 0):
                        bad.append(f"{who}: its sandbox ({say(float(p.get('radius') or 0))}) holds {o.get('base_edid')} {say(d)} "
                                   f"off, which the game may sit or lie them in instead of the stop: set the stop clear "
                                   f"of it by more than the radius")
            if hit is None:
                near = min(((nv.near(pos, WORK_STOP_FAR, STOP_Z_TOL), nv) for nv in idx.around(space, pos, WORK_STOP_FAR)),
                           key=lambda x: x[0][1], default=((-1, math.inf), None))
                (t, sc), nv = near
                where = ""
                if t >= 0:
                    v = np.asarray(nv.verts, float).reshape(-1, 3)[np.asarray(nv.tri[t], int)].mean(axis=0)
                    where = (f"; the game stands them on the mesh instead, the nearest of it {round(sc)} units off, by "
                             f"{[round(float(x)) for x in v[:2]]}")
                bad.append(f"{who} is off the walking mesh (more than {tol:g} units from it){where}: "
                           f"set the stop on the floor where a buyer reaches them")
                continue
            if space == "exterior" or not arrivals.get(space):
                continue
            room = {kk: nv for kk, nv in navs.items() if nv.space == space}
            ok = False
            for a in arrivals[space]:
                ta = idx.at(space, a)
                fit = max(R.ACTOR_RADIUS - OBJECT_AGENT_RADIUS, 0.0) if space in made else R.ACTOR_RADIUS
                if ta and R.solve(room, {}, ta, hit, a, pos, fit=fit)["yes"]:
                    ok = True
                    break
            if not ok:
                bad.append(f"{who}: no way a body wide ({2 * R.ACTOR_RADIUS:g} units) runs on the room's walking mesh from "
                           f"its door's arrival to the stop (python -m tools.places reach to see the strip): a buyer "
                           f"cannot walk up to them")
    return bad


def said_hours_problems(ctx, npcs: list[dict], talk_root: Path | None = None) -> list[str]:
    """A trader's own Services lines tell the hours and the room their vendor faction trades (service_hours): a line
    that says eight until seven at the Lamp Walk where the record trades two until seven in the Offering House leaves a
    buyer at a closed stall (F132)."""
    from tools.places import service_hours
    pid = ctx.get("place_id", "")
    root = talk_root or B.ROOT / "newworld" / "story" / "talk" / pid
    facts = {f["fk"]: f for f in ctx["dump"]["factions"]}
    names = {n.get("name") for n in ctx["dump"]["npcs"] if n.get("name")}
    rooms = {i["fk"]: i["name"] for i in (ctx.get("plan") or {}).get("interiors") or [] if i.get("fk") and i.get("name")}
    bad = []
    for n in npcs:
        m = re.match(r"ANP_(.+)_([0-9A-Z]{26})$", n.get("edid") or "")
        vend = [facts[f] for f in n.get("faction_keys") or [] if facts.get(f, {}).get("vendor")]
        if not m or m.group(1) != pid or not vend:
            continue
        talk, others = root / f"{pid}.{m.group(2)}.tsv", names - {n.get("name")}
        said = service_hours.said_hours(talk, others)
        hours = tuple(vend[0].get("vendor_hours") or ())
        if said and hours and tuple(said) != hours:
            bad.append(f"{n.get('name')}: says they trade {said[0]} to {said[1]} (talk.services), but their vendor "
                       f"faction {vend[0]['edid']} trades {hours[0]} to {hours[1]}: the line or the day gives way "
                       f"(docs/design/consistency.md)")
        cell = ((vend[0].get("plvd") or {}).get("cell"))
        if cell in rooms:   # a shop's trader names their shop when they name a room at all
            named = service_hours.said_places(talk, others, list(rooms.values()))
            if named and rooms[cell] not in named:
                bad.append(f"{n.get('name')}: says they trade at {', '.join(sorted(named))} (talk.services), but their "
                           f"vendor faction {vend[0]['edid']} trades in {rooms[cell]}: the line or the record gives way")
    return bad


def check_services(ctx) -> list[str]:
    bad = service_rows(ctx)
    m = mine(ctx)
    facts = {f["fk"]: f for f in ctx["dump"]["factions"]}
    classes = {c["fk"]: c for c in ctx["dump"]["classes"]}
    placed_npcs = {a["base"] for a in m["actors"].values()}
    npcs = [n for n in m["npcs"].values() if n["fk"] in placed_npcs]
    bad += vendor_day_problems(ctx["dump"], npcs) + market_owner_problems(ctx["dump"]) + barter_line_problems(ctx["dump"], npcs)
    bad += work_stop_problems(ctx, npcs)
    bad += said_hours_problems(ctx, npcs)
    from tools.places import homes
    for s in ((ctx.get("plan") or {}).get("homes") or {}).get("sales", []):   # a house for sale, read back
        bad += [f"{homes.FILE} {s['space']}: {x}" for x in homes.dump_problems(s["space"], ctx["plan"]["homes"], ctx["dump"])]
    for g in ctx["gives"]:
        k = g["give_kind_id"]
        if k in NOT_A_PLACE_SERVICE:
            continue
        ok = False
        if k in TRADE_JOB:
            # our own barter line (ServiceTalk.cs) asks for our barter faction; a vendor faction with its chest
            ok = any((BARTER_TALK in n["factions"] or n.get("edid") in service_gates.person_edids())
                     and any(facts.get(f, {}).get("vendor") and facts[f].get("chest") for f in n["faction_keys"]) for n in npcs)
        elif k == "trainer":
            ok = any((TRAIN_TALK in n["factions"] or n.get("edid") in service_gates.person_edids()) and classes.get(n["class"], {}).get("teaches") for n in npcs)
        elif k == "inn-room":
            tried = [inn_room_problems(n, m, facts, ctx["dump"]) for n in npcs if "JobInnkeeperFaction" in n["factions"]]
            ok = any(not t for t in tried)
            if not ok:
                bad.append(f"promised {k} ({g.get('detail', '')}): " + ("no innkeeper (JobInnkeeperFaction)" if not tried else "the innkeeper lacks " + "; ".join(tried[0])))
                continue
        elif k in CRAFT_KEYWORD:
            ok = any(CRAFT_KEYWORD[k] in (r.get("keywords") or []) for r in m["refs"].values())
        elif k == "shrine-blessing":
            tried = shrine_problems(ctx, m)
            if tried:
                bad.append(f"promised {k} ({g.get('detail', '')}): " + tried[0])
                continue
            ok = True
        elif k in TRAVEL_STOP:
            mode = TRAVEL_STOP[k]
            own = "ANW_MapMarker_" + ctx.get("place_id", "").replace("-", "_")
            tried = travel_problems(ctx, m, facts, npcs, mode)
            if own not in (ctx["dump"].get("world_markers") or {}).values():
                tried = [f"no arrival point here ({own} is not in the world ESM): passages to this place land nowhere"] + tried
            if tried:
                bad.append(f"promised {k} ({g.get('detail', '')}): " + tried[0])
                continue
            ok = True
        if not ok:
            bad.append(f"promised {k} ({g.get('detail', '')}): nobody and nothing gives it")
    return bad


def is_door_or_hatch(base_type: str | None, edid: str | None, model: str | None) -> bool:
    """A door or a hatch, which may be Nordic (owner, 2026-12-08: "doors and hatches I am always fine with being Nordic
    if it's easiest, or when it's what the building was designed to go with")."""
    return str(base_type or "").upper() == "DOOR" or "hatch" in f"{edid or ''} {model or ''}".lower()


def is_nordic(model: str | None, edid: str | None) -> bool:
    return bool((model and NORDIC_MODEL.search(model)) or (edid and NORDIC_EDID.match(edid)))


def source_bases(ctx) -> set[str]:
    """The bases the source place itself uses (its bundle's bases.jsonl; `source_bases` in a test's context)."""
    if ctx.get("source_bases") is not None:
        return set(ctx["source_bases"])
    pj = Path(ctx.get("place_dir") or B.PLACES / ctx.get("place_id", "")) / "place.json"
    source_id = json.loads(pj.read_text()).get("source_id") if pj.exists() else None
    p = B.OUT / "bundles" / f"src.{source_id}" / "bases.jsonl"
    return {r["key"] for r in B.jsonl(p)} if source_id and p.exists() else set()


def check_nordic(ctx) -> list[str]:
    """Nothing Nordic among what we add from elsewhere (decision 0006), but for a door or a hatch, which may be Nordic.
    A piece the source place itself uses is
    accepted as it comes and is not judged. Any other ref of ours (a station, a replacement, a laid piece): the
    Nordic review's looked-at verdict on its base (newworld/places/nordic_review.jsonl) outranks the folder and
    editor-id rule."""
    from tools.places.draft.io import nordic_review, reviewed, NORDIC_SIGN
    review = ctx.get("nordic_review")
    review = nordic_review() if review is None else review
    own = source_bases(ctx)
    m = mine(ctx)
    bad = []
    for r in m["refs"].values():
        if r.get("base_type") not in ("STAT", "MSTT", "DOOR", "FURN", "CONT", "ACTI", "LIGH", "TREE", "FLOR", "MISC"):
            continue
        if r.get("base_type") == "LIGH" and not r.get("model"):
            continue  # a light with no model shows nothing: no look to judge
        sign = NORDIC_SIGN.search(f"{r.get('base_edid') or ''} {r.get('model') or ''}")
        if not sign and is_door_or_hatch(r.get("base_type"), r.get("base_edid"), r.get("model")):
            continue  # a door or a hatch may be Nordic (owner, 2026-12-08)
        if m["rows"].get(r["fk"], {}).get("base") in own and not sign:
            continue  # the source place's own piece (a Nordic sign is never accepted as it comes)
        v = reviewed(m["rows"].get(r["fk"], {}).get("base"), r, review)
        if sign or (v["verdict"] == "nordic" if v else is_nordic(r.get("model"), r.get("base_edid"))):
            bad.append(f"{m['rows'].get(r['fk'], {}).get('id', r['fk'])}: Nordic base {r.get('base_edid')} ({r.get('model')})")
    return bad


def check_rulings(ctx) -> list[str]:
    """No piece breaks a machine rule of the place's standing rulings (newworld/places/<place>/rulings.jsonl and the
    shared file; tools/places/rulings.py), its material read from the textures it is drawn with."""
    from tools.places import rulings
    pdir = Path(ctx.get("place_dir") or B.PLACES / ctx.get("place_id", ""))
    rows = ctx.get("rulings")
    rows = rulings.load(pdir.name, pdir.parent) if rows is None else rows
    if not any(r.get("rule") for r in rows):
        return []
    from tools.places.own_bases import key_of_copy
    m = mine(ctx)
    pieces = []
    for r in m["refs"].values():
        row = m["rows"].get(r["fk"], {})
        base = key_of_copy(r.get("base_edid")) or row.get("base")   # a copy of ours is drawn with our key's swaps
        pieces.append({"id": row.get("id", r["fk"]), "base": base, "model": r.get("model"),
                       "edid": r.get("base_edid"), "kind": row.get("kind"), "space": row.get("space") or "exterior"})
    return rulings.faults(rows, pieces, ctx.get("textures") or rulings.diffuse)


def copied_room_expected(I: dict, place_dir: Path, plan: dict, refs: list[dict] | None = None) -> tuple[dict[str, str], str] | None:
    """The source refs a copied room must be built with, by key -> bundle kind: the bundle's cell (the load order's
    winner of every ref, people aside; `refs` gives its rows instead), the kept room where the space copies one room
    (the Build recipe's room rule), the part inside its cut, less what the place's own rows remove (a strip's refs among them) and the loose things the stock takes out.
    None: no bundle to compare."""
    copy_of = I.get("copy_of")
    if not I.get("copy") or not copy_of or "/" not in copy_of:
        return None
    src_id, cell = copy_of.split("/", 1)
    if refs is None:
        rp = B.OUT / "bundles" / f"src.{src_id}" / "spaces" / cell / "refs.jsonl"
        if not rp.exists():
            return None
        refs = B.jsonl(rp)
    refs = [r for r in refs if r.get("kind") not in ("actor", "npc") and "pos" in r]
    from tools.places import leftovers   # the copy drops the source's story leftovers no row of ours names
    sbases = leftovers.bases_of(B.OUT / "bundles" / f"src.{src_id}")
    named = {r["src"] for r in B.jsonl(place_dir / "spaces" / I["space"] / "refs.jsonl") if r.get("src")} \
        if (place_dir / "spaces" / I["space"] / "refs.jsonl").exists() else set()
    refs = [r for r in refs if r["id"] in named or not leftovers.why(r, sbases.get(r.get("base")))]
    cut = I.get("cut")
    if cut is None:   # the place's space file carries the cut of a room copied as only one part of its source cell
        sj = place_dir / "spaces" / I["space"] / "space.json"
        cut = json.loads(sj.read_text(encoding="utf-8")).get("cut") if sj.exists() else None
    want = {r["id"]: r.get("kind") for r in refs if B.in_cut(cut, r["pos"])}   # a cut keeps only the part inside its box
    if I.get("room"):
        tmp = B.OUT / "tmp" / f"rooms_{I['space']}"
        tmp.mkdir(parents=True, exist_ok=True)
        kept = B.room_partition(copy_of, refs, tmp)["rooms"].get(I["room"], {}).get("refs", set())
        want = {k: v for k, v in want.items() if k in kept}
    rows = B.jsonl(place_dir / "spaces" / I["space"] / "refs.jsonl")
    for r in rows:
        if r.get("removed") and r.get("src"):
            want.pop(r["src"], None)
    for t in (plan.get("stock") or {}).get("taken_out", []):
        if want.get(t.get("holder")) not in (None, "container"):
            want.pop(t["holder"], None)
    return want, copy_of


AMBIENT_INHERIT = 1   # CellLighting.Inherit.AmbientColor: the room's six ambient directions come from its template
PLACEHOLDER_WHITE = 200   # own ambient this bright on every side is a source's unfilled placeholder, never a room's light


def room_light_problems(dump: dict, spaces: set) -> list[str]:
    """A room that inherits its ambient light inherits it from a lighting template, never from none: a cell that inherits
    with no template falls back to its own six ambient directions, and where those are a source's placeholder white
    the room reads in the game as blown out (Helstrom's Market Cave). Rooms whose own ambient is a real light pass."""
    bad = []
    for c in dump.get("cells") or []:
        if c.get("space") not in spaces or c.get("grid") is not None:
            continue
        if not c.get("lighting_template") and int(c.get("light_inherits") or 0) & AMBIENT_INHERIT \
                and (c.get("ambient_own_min") or 0) >= PLACEHOLDER_WHITE:
            bad.append(f"room {c['space']}: inherits its ambient light from no lighting template; give its space.json "
                       f'"light" a template of a room of its kind (place-rooms, Light)')
    return bad


def check_rooms(ctx) -> list[str]:
    """Every copied room is built whole: its built refs and lights are the source cell's kept room as the bundle holds
    it (every plugin of the source's load order, the winner per ref), one line per room that is not, naming what is
    missing."""
    m, plan = mine(ctx), ctx["plan"]
    built: dict[str, dict[str, dict]] = {}
    for fk, r in m["refs"].items():
        row = m["rows"].get(fk) or {}
        if row.get("space") not in (None, "exterior") and row.get("src"):
            built.setdefault(row["space"], {})[row["src"]] = r
    bad = room_light_problems(ctx["dump"], {"ANP_" + I["space"] for I in plan.get("interiors", [])})
    for I in plan.get("interiors", []):
        got = copied_room_expected(I, Path(ctx.get("place_dir") or B.PLACES / ctx.get("place_id", "")), plan,
                                   (ctx.get("room_refs") or {}).get(I.get("copy_of")))
        if got is None:
            continue
        want, copy_of = got
        have = built.get(I["space"], {})
        lights_want = sum(1 for k in want.values() if k == "light")
        lights_have = sum(1 for k, r in have.items() if k in want and r.get("base_type") == "LIGH")
        missing = sorted(set(want) - set(have))
        if missing or lights_have != lights_want:
            by_plugin = Counter(k.split(":", 1)[0] for k in missing)
            bad.append(f"room {I['space']} ({copy_of}): built {len(set(have) & set(want))} refs, {lights_have} lights of the "
                       f"source's kept room's {len(want)} refs, {lights_want} lights; missing {len(missing)} "
                       f"({dict(by_plugin)}; {missing[:5]})")
    return bad


def check_wildlife(ctx) -> list[str]:
    """A place's small life: day insects and birds at each way in and along its walks, the place's own spawner rows and
    the world's counting (tools/newworld/ecology/approach.py); every critter spawner the world's rain copy."""
    from tools.newworld.ecology import approach
    pdir = Path(ctx.get("place_dir") or B.PLACES / ctx.get("place_id", ""))
    eco = ctx.get("eco_plugin")
    out = rain_faults(ctx)
    if not approach.laid(pdir.name, Path(eco) / "ecology" if eco else None):
        NOTES.append(f"wildlife: waiting for the ecology-patch stage to lay {pdir.name}'s ways in "
                     f"(tools/newworld/rebuild.sh run --patch ecology-patch); not judged on an older world file")
        return out
    # a place's own small life: day insects and birds at each way in and along its walks; calm animals belong to the
    # countryside between places (the world's ecology), never to a place's way in
    return out + approach.walk_faults(pdir.name, pdir.parent, eco) + approach.critter_way_faults(pdir.name, pdir.parent, eco)


def rain_faults(ctx) -> list[str]:
    """Every critter spawner the place built stands as the world's copy that spawns in rain (draft_bundle.rain_copy):
    Skyrim's own starts nothing in rain or snow, and a Hist's torchbugs or the life at an arrival would not show."""
    from tools.places import draft_bundle
    rows = ctx.get("catalogue") if ctx.get("catalogue") is not None else draft_bundle.catalogue()
    out = []
    for r in (ctx.get("plan") or {}).get("refs", []):
        if (r.get("space") or "exterior") != "exterior":
            continue
        b = str(r.get("base") or "")
        # judged once the world file holds a copy of that spawner (never red ahead of the world stage that makes it)
        if draft_bundle.CRITTER_SPAWN.match(str((rows.get(b) or {}).get("edid") or "")) and not b.startswith(draft_bundle.WORLD + ":") \
                and draft_bundle.rain_copy(b, rows, ctx.get("registry") or draft_bundle.WORLD_FORMIDS) != b:
            out.append(f"{r.get('id')}: a critter spawner on {b}, not the world's copy that spawns in rain (rebuild the place)")
    return out


def check_levelled(ctx) -> list[str]:
    return [f"levelled: {x}" for x in ctx["dump"]["levelled"]]


def check_stock(ctx) -> list[str]:
    from tools.places.stock import rules, verify
    bad = verify.check_stock(ctx)
    if ctx.get("stock"):
        bad += rules.faults(ctx["place_id"], notes=NOTES)   # the owner's stock rules, on the source rows (the lane check's own)
        from tools.places.stock import ground
        if ground.CATALOGUE.exists():   # the base catalogue a build makes; a test's tree has none
            bad += ground.faults(ctx["place_id"])   # every item it sells, sets out or hands out shows a model (place-stock)
    for o in (ctx.get("stock") or {}).get("owed", []):   # the items ladder retiered it: the place's restock owes it
        NOTES.append(f"stock owed to the restock (the items ladder retiered it; out/places/stock-audit): {o}")
    return bad


def check_promises(ctx) -> list[str]:
    """The record's promises kept (the stock's deliveries of the plan's gives, and the place's promise list with its
    quest states: tools/places/promises.py), and the place's promise to be its own: a later place on a shared source says how
    it differs and takes another part or turn (tools/places/draft/differs.py)."""
    from tools.places.draft import differs
    from tools.places.stock import verify
    pdir = Path(ctx.get("place_dir") or B.PLACES / ctx.get("place_id", ""))
    from tools.places import promises
    own = promises.faults(pdir.name, pdir) if (pdir / "place.json").exists() else []
    return verify.check_promises(ctx) + own + (differs.faults(pdir.name, pdir.parent) if (pdir / "place.json").exists() else [])


def island_report(ctx, person: str | None = None) -> list[str]:
    """The walkable islands of the built place (navmesh triangles joined by edges, edge links and paired doors): per
    island its triangles, doors, routine stops and people, the main one first; with `person`, each leg of that
    person's day and the islands its two stops are on. The studio and the lessons agent read the same lines."""
    comp = components(ctx["navs"], door_pairs(ctx))
    sizes = defaultdict(int)
    for c in comp.values():
        sizes[c] += 1
    m = mine(ctx)
    info = defaultdict(lambda: {"doors": set(), "stops": 0, "people": set(), "spaces": set()})
    for n in ctx["navs"].values():
        for ti, d in n.doors:
            if d in m["rows"]:
                info[comp[(n.fk, ti)]]["doors"].add(m["rows"][d]["id"].split(".")[-1][:6])
    allrefs = {r["fk"]: r for r in ctx["dump"]["refs"]}
    pk = {p["fk"]: p for p in ctx["dump"]["packages"]}
    legs = []
    for n in (ctx["plan"].get("people") or {}).get("npcs", []):
        got = m["npcs"].get(n["fk"])
        prev = None
        for k in (got or {}).get("packages", []):
            p = pk.get(k) or {}
            r = allrefs.get(p.get("location") or p.get("target"))
            if r is None:
                continue
            nd = nav_index(ctx).at(r["space"], r["pos"])
            c = comp.get(nd)
            info[c]["stops"] += 1
            info[c]["people"].add(n["id"])
            info[c]["spaces"].add(r["space"])
            if person and n["id"].endswith(person):
                legs.append(f"  {p.get('edid')}: {r['space']} {[round(v) for v in r['pos']]} on island "
                            f"{sizes.get(c, 0)} tris{' (not reachable from the stop before)' if prev is not None and prev != c else ''}")
            prev = c
    main = max(sizes, key=sizes.get) if sizes else None
    out = []
    for c in sorted(info, key=lambda c: (c != main, -sizes.get(c, 0))):
        i = info[c]
        out.append(f"island {sizes.get(c, 0)} tris{' (main)' if c == main else ''}: doors {sorted(i['doors'])}, "
                   f"{i['stops']} stops of {len(i['people'])} people, spaces {sorted(i['spaces'])}")
    return out + legs


JAIL_FLAGS = ("TrackCrime", "CanBeOwner")
IS_GUARD_FACTION = "Skyrim.esm:086EEE"
# Skyrim's guard talk reaches an actor by these routes (measured on the quests' dialogue conditions): DialogueCrimeGuards
# (its arrest lines: the Jarl, the hold, the Thane) an IsGuard actor in GuardDialogueFaction; DialogueGuardsGeneral (its
# chatter: an arrow in the knee, the Jarl, Skyrim) an actor of a GuardVoiceTypes voice (Skyrim.esm 0B3E4E)
STOCK_GUARD_FACTION = "Skyrim.esm:02BE3B"
STOCK_GUARD_VOICES = ("MaleGuard", "MaleNordCommander", "FemaleNord")
NOTES: list[str] = []  # what a passing check says plainly; main prints them


def resist_problems(ctx, cf: dict, jail: dict, native: bool) -> list[str]:
    """Native law: the resist line first in our resist topic, said only by this faction's guards, Goodbye,
    running TIF_ARG_NoSurrender at its start with Guards the place's guard faction (the guards then take no
    surrender). Foreign law: no line of ours there for this faction, so vanilla's resist and its yield stand."""
    from tools.places.people import OUR_RESIST as RESIST_TOPIC, RESIST_SCRIPT
    topic = next((t for t in ctx["dump"].get("topics") or [] if t["fk"] == RESIST_TOPIC), None)
    ours = [i for i in (topic or {}).get("infos") or []
            if any(c.get("fn") == "GetInFaction" and c.get("faction") == cf["fk"] for c in i.get("conditions") or [])]
    if not native:
        return [f"{i['fk']}: a resist line of ours for {cf['edid']}, whose law is foreign: vanilla's yield must stand" for i in ours]
    rs = jail.get("resist") or {}
    info = next((i for i in ours if i["fk"] == rs.get("info")), None)
    if info is None:
        return [f"the native resist line {rs.get('info') or '(none planned)'} is not in our resist topic {RESIST_TOPIC} "
                f"for the guards of {cf['edid']}: the guards would take a surrender"]
    bad = []
    if info.get("previous"):
        bad.append(f"the native resist line follows {info['previous']}: it must come first, before vanilla's unconditioned line")
    frag = info.get("fragment") or {}
    if (frag.get("file") or "") != RESIST_SCRIPT or frag.get("on_begin") != "Fragment_0":
        bad.append(f"the native resist line runs {frag.get('file')}.{frag.get('on_begin')}, not {RESIST_SCRIPT}.Fragment_0 at its start")
    sc = next((s for s in info.get("scripts") or [] if s.get("name") == RESIST_SCRIPT), None)
    guards = next((p.get("value") for p in (sc or {}).get("props") or [] if p.get("name") == "Guards"), None)
    if not guards or guards != rs.get("guards"):
        bad.append(f"the native resist line's Guards is {guards or 'unset'}, not the place's guard faction {rs.get('guards')}")
    if not RESIST_PEX.exists():
        WARNINGS.append(f"{RESIST_PEX} is not compiled: the native resist line does nothing in game until it is "
                        f"(infra/gpu-box/records_jobs.sh papyrus)")
    return bad


def check_jail(ctx) -> list[str]:
    """The crime faction's sentence by the place's law. A jail as vanilla's hold factions have it: JAIL and WAIT our
    exterior prison marker, STOL and PLCN our two evidence chests, each a ref of our plugin; the jail marker on its
    room's navmesh, the release point on the town's main network; the chests in the jail, empty, never respawning,
    owned by the faction. Native law's Owing: JAIL and WAIT the return spot's prison marker, whose teleport leads to
    the work spot's and back, both on the town's main network; the worker's mat beside the work spot; STOL the stolen
    goods chest, out of reach under the ground, empty, never respawning, owned by the faction; no PLCN; the Owing's
    line first in vanilla's "go to jail" topic, said only by this faction's guards, running vanilla's fragment that
    keeps the player's belongings; and the resist line that takes no surrender (`resist_problems`), which a foreign
    law's faction never has. Either way every guard is in IsGuardFaction and our guard dialogue faction of its law
    (`guard_talk_problems`). A place with no sentence fines only, which is said, not failed, unless its law is native
    (the Owing is then missing)."""
    from tools.places.people import OUR_GO_TO_JAIL as GO_TO_JAIL, OWING_LINE, OWING_PROMPT
    ppl = ctx["plan"].get("people") or {}
    cf = ppl.get("crime_faction") or {}
    pid = ctx.get("place_id") or ctx["plan"].get("place_id")
    if not cf:
        return []
    jail = cf.get("jail")
    m = mine(ctx)
    if not jail:
        if cf.get("law") == "native":
            return [f"{pid}: native law with no Owing: run `draft jail {pid}`"]
        if not cf.get("law") and any(n.get("role") == "guard" for n in ppl.get("npcs", [])):
            # a place whose law was never built (one taken in from the city kit): the database says what it owes
            from tools.places.draft.jail import law as place_law
            try:
                kind, why = place_law(pid)
            except ValueError:
                kind, why = "none", ""
            if kind != "none":
                return [f"{pid}: it has guards and a {kind} law ({why}), and none of it is built: run `draft jail {pid}`"]
        NOTES.append(f"jail: {pid} has no sentence ({cf.get('law_why') or cf.get('law') or 'no jail room'}): its crime faction fines only")
        # with no sentence, no "go to jail" line may be offered: no guard speaks the arrest lines
        return guard_talk_problems(ctx, None)
    owing = jail.get("owing")
    bad = []
    # the space where the sentence is served as the read-back names it: the jail's cell's editor id, or outside
    space = "exterior" if owing else (next((I.get("edid") for I in ctx["plan"].get("interiors") or []
                                             if I.get("space") == jail.get("space")), None) or jail.get("space"))
    fac = next((f for f in ctx["dump"].get("factions") or [] if f["fk"] == cf["fk"]), None)
    if fac is None:
        return [f"crime faction {cf['fk']} is not in the plugin"]
    fields = ("jail", "wait", "stolen") + (() if owing else ("inventory",))
    for k in fields:
        want = jail["exterior" if k in ("jail", "wait") else k]
        if fac.get(k) != want:
            bad.append(f"crime faction {cf['edid']}: {k} is {fac.get(k) or 'unset'}, not {want}")
        if want not in m["refs"]:
            bad.append(f"crime faction {cf['edid']}: its {k} {want} is not a ref of ours in the plugin")
    if owing and fac.get("inventory"):
        bad.append(f"crime faction {cf['edid']}: the Owing takes nothing of the player's, yet PLCN is {fac['inventory']}")
    for fl in JAIL_FLAGS:
        if fl not in str(fac.get("flag_names") or ""):
            bad.append(f"crime faction {cf['edid']}: no {fl} flag (vanilla's hold factions have it)")
    if not fac.get("arrest"):
        bad.append(f"crime faction {cf['edid']}: does not arrest")
    idx = nav_index(ctx)
    comp = components(ctx["navs"], door_pairs(ctx))
    sizes: dict = defaultdict(int)
    for c in comp.values():
        sizes[c] += 1
    main = max(sizes, key=sizes.get) if sizes else None
    ext, inner = m["refs"].get(jail["exterior"]), m["refs"].get(jail["marker"])
    where = "the work spot's marker" if owing else "jail marker"
    if inner is None or inner.get("space") != space:
        bad.append(f"{where} {jail['marker']}: not a ref of ours in {space}")
    elif owing:
        nd = idx.at("exterior", inner["pos"])
        if nd is None or comp.get(nd) != main:
            bad.append(f"the Owing's work spot at {[round(v) for v in inner['pos']]} is off the town's main network")
    elif idx.at(inner["space"], inner["pos"]) is None:
        bad.append(f"jail marker at {[round(v) for v in inner['pos']]} in {inner['space']} is off its room's navmesh")
    if ext is not None and ext.get("door") and inner is not None:
        land = inner.get("door", {}).get("to_pos") or ext["pos"]  # where a released prisoner stands
        nd = idx.at("exterior", land)
        if nd is None or comp.get(nd) != main:
            bad.append(f"release point at {[round(v) for v in land]} is off the town's main network")
        if (ext.get("door") or {}).get("to_ref") != jail["marker"] or (inner.get("door") or {}).get("to_ref") != jail["exterior"]:
            bad.append(f"exterior marker {jail['exterior']} and {where} {jail['marker']} do not lead to each other")
    elif ext is not None:
        bad.append(f"exterior jail marker {jail['exterior']}: no teleport to the {where}")
    if owing and inner is not None:
        bed = m["refs"].get(jail.get("bed") or "")
        if bed is None:
            bad.append(f"the Owing's mat {jail.get('bed')}: not a ref of ours in the plugin")
        elif math.dist(bed["pos"], inner["pos"]) > 256:
            bad.append(f"the Owing's mat stands {say(math.dist(bed['pos'], inner['pos']))} from the work spot")
    for k in ("stolen",) + (() if owing else ("inventory",)):
        c = m["refs"].get(jail[k])
        if c is None:
            continue
        if not owing and c.get("space") != space:
            bad.append(f"evidence chest {k}: in {c.get('space')}, not the jail {space}")
        if owing and inner is not None and c["pos"][2] < inner["pos"][2] - 1024:   # it stands in the law-keeper's room or by their tent
            bad.append(f"the Owing's stolen goods chest at {[round(v) for v in c['pos']]} is buried: "
                       f"give it a spot (place.json draft.owing_chest) and run draft jail again")
        if c.get("contents"):
            bad.append(f"evidence chest {k}: holds {len(c['contents'])} things (it starts empty)")
        if c.get("respawns"):
            bad.append(f"evidence chest {k}: respawns")
        if c.get("owner") != cf["fk"]:
            bad.append(f"evidence chest {k}: owned by {c.get('owner') or 'nobody'}, not the crime faction {cf['fk']}")
    if owing:
        topic = next((t for t in ctx["dump"].get("topics") or [] if t["fk"] == GO_TO_JAIL), None)
        info = next((i for i in (topic or {}).get("infos") or [] if i["fk"] == owing.get("info")), None)
        if info is None:
            bad.append(f"the Owing's line {owing.get('info')} is not in our go-to-jail topic {GO_TO_JAIL}")
        else:
            if info.get("prompt") != OWING_PROMPT:
                bad.append(f"the Owing's line reads {info.get('prompt')!r}, not {OWING_PROMPT!r}")
            if info.get("previous"):
                bad.append(f"the Owing's line follows {info['previous']}: it must come first, before vanilla's unconditioned line")
            if not any(c.get("fn") == "GetInFaction" and c.get("faction") == cf["fk"] and c.get("value") == 1 for c in info.get("conditions") or []):
                bad.append(f"the Owing's line is not limited to the guards of {cf['edid']}")
            want = "TIF__" + OWING_LINE.split(":")[1].rjust(8, "0")
            if ((info.get("fragment") or {}).get("file") or "").upper() != want.upper():
                bad.append(f"the Owing's line runs {(info.get('fragment') or {}).get('file')}, not vanilla's {want} (the sentence that keeps the player's belongings)")
    bad += resist_problems(ctx, cf, jail, bool(owing))
    return bad + guard_talk_problems(ctx, "native" if owing else "foreign")


def guard_talk_problems(ctx, law: str | None) -> list[str]:
    """No guard of ours is reached by Skyrim's guard talk: none in GuardDialogueFaction (DialogueCrimeGuards: "by order
    of the Jarl"), none of a GuardVoiceTypes voice (DialogueGuardsGeneral: the Jarl, the hold, an arrow in the knee).
    With a sentence (`law`), each guard is in IsGuardFaction and our guard dialogue faction of that law, so our arrest
    quest (CrimeTalk.cs) speaks to them; with none, in no guard dialogue faction at all."""
    from tools.places.people import GUARD_TALK
    ppl = ctx["plan"].get("people") or {}
    m = mine(ctx)
    pid = ctx.get("place_id") or ctx["plan"].get("place_id")
    guard = next((f["fk"] for f in ppl.get("factions") or [] if f.get("name") == f"{pid} guard"), None)
    watch = guard or (law and "none made")     # a place with a sentence has one, whoever forgot to give it
    bad = []
    for n in ppl.get("npcs", []):
        got = m["npcs"].get(n["fk"])
        if n.get("role") != "guard" or got is None:
            continue
        fks = got.get("faction_keys") or []
        if STOCK_GUARD_FACTION in fks:
            bad.append(f"{n['id']}: a guard in Skyrim's GuardDialogueFaction, whose arrest lines name the Jarl and the hold")
        if (got.get("voice_edid") or "") in STOCK_GUARD_VOICES:
            bad.append(f"{n['id']}: a guard of voice {got['voice_edid']}, which Skyrim's guard chatter (DialogueGuardsGeneral) reaches")
        if watch and watch not in fks:
            bad.append(f"{n['id']}: a guard outside the place's guard faction ({pid}.guard in people.jsonl faction_ranks), "
                       "so the guards' shared answers and the resist line pass them by")
        if law is None:
            bad += [f"{n['id']}: a guard in our {k} guard talk faction, whose arrest lines offer a sentence the place does not have"
                    for k, f in GUARD_TALK.items() if f in fks]
        else:
            gone = [f for f in (IS_GUARD_FACTION, GUARD_TALK[law]) if f not in fks]
            if gone:
                bad.append(f"{n['id']}: a guard not in {', '.join(gone)} (our arrest lines of {law} law need both)")
    return bad


def _prim_same(a: dict | None, b: dict | None) -> bool:
    if not a or not b or a.get("type") != b.get("type") or list(a.get("color") or []) != list(b.get("color") or []):
        return False
    return all(abs(float(x) - float(y)) < 0.01 for x, y in zip(a.get("bounds") or [], b.get("bounds") or []))


def primitive_inputs(ctx) -> tuple[dict, list[dict], dict] | None:
    """(the source's refs by space id, the ledger, the place files' removed sources by space) for check_primitives:
    a fixture's `primitive_inputs`, else the source bundle and the place files."""
    if "primitive_inputs" in ctx:
        return ctx["primitive_inputs"]
    pdir = ctx.get("place_dir")
    if not pdir or not (pdir / "place.json").exists():
        return None
    place = json.loads((pdir / "place.json").read_text())
    bdir = B.OUT / "bundles" / f"src.{place.get('source_id')}" / "spaces"
    if not bdir.exists():
        return None

    def src_refs(d: Path):
        if (d / "refs.jsonl").exists():
            return B.jsonl(d / "refs.jsonl")
        if (d / "refs.jsonl.gz").exists():
            return [json.loads(ln) for ln in gzip.open(d / "refs.jsonl.gz", "rt") if ln.strip()]
        return []
    src = {d.name: [r for r in src_refs(d) if r.get("primitive")] for d in bdir.iterdir() if d.is_dir()}
    ledger = B.jsonl(pdir / "ledger.jsonl") if (pdir / "ledger.jsonl").exists() else []
    removed = {sp.name: {x["src"] for x in B.jsonl(sp / "refs.jsonl") if x.get("removed") and x.get("src")}
               for sp in (pdir / "spaces").iterdir() if (sp / "refs.jsonl").exists()} if (pdir / "spaces").exists() else {}
    return src, ledger, removed


def check_primitives(ctx) -> list[str]:
    """Every copied ref whose source has a primitive is built with it, identical (type, half extents, colour), or is in
    the ledger as dropped with its reason (`draft primitives`). A source ref outside a copy's kept room is not copied."""
    got = primitive_inputs(ctx)
    if got is None:
        return []
    src, ledger, removed = got
    led = {(lr.get("copy") or lr["space"], lr["src"]): lr for lr in ledger}
    m = mine(ctx)
    rows = ctx["plan"]["refs"]
    by_id = {r["id"]: r for r in rows}
    by_src = {(r["space"], r.get("src")): r for r in rows if r.get("src")}
    bad, n = [], Counter()

    def built(row, want, what):
        b = m["refs"].get(row["fk"]) if row else None
        if b is None:
            bad.append(f"{what}: has a primitive in the source and is neither built nor in the ledger as dropped")
        elif not _prim_same(b.get("primitive"), want):
            bad.append(f"{what}: built with primitive {b.get('primitive')}, the source's is {want}")
        else:
            n["written"] += 1

    for r in src.get("exterior", []):
        lr = led.get(("exterior", r["id"]))
        if lr and lr.get("status") == "dropped":
            n["dropped"] += 1
            if not lr.get("why"):
                bad.append(f"{r['id']}: dropped with no reason in the ledger")
            continue
        as_ = (lr or {}).get("as")
        built(by_id.get(as_[0] if isinstance(as_, list) else as_) or by_src.get(("exterior", r["id"])), r["primitive"], r["id"])
    for I in ctx["plan"].get("interiors") or []:
        if not I.get("copy_of"):
            continue
        sid = I["space"]
        for r in src.get(I["copy_of"].split("/", 1)[1], []):
            row = by_src.get((sid, r["id"]))
            if row is not None:
                built(row, r["primitive"], f"{sid}/{r['id']}")
            elif r["id"] in removed.get(sid, set()):
                lr = led.get((sid, r["id"]))
                n["dropped"] += 1
                if not lr or lr.get("status") != "dropped" or not lr.get("why"):
                    bad.append(f"{sid}/{r['id']}: removed with no ledger row saying why")
            else:
                n["not_in_room"] += 1
    ctx["primitives"] = dict(n)
    return bad


# ---- parity: what the studio shows is what the game shows -----------------------------------------------------------

DISABLED = 0x800                      # a reference's Initially Disabled flag
VISIBLE_WHEN_DISTANT = 0x8000          # a landmark: Visible When Distant (tools/newworld/world/lodplan.py gives it far LOD)
SCALE_USED = {"DOOR": (0.75, 1.35), "FURN": (0.75, 1.35), "CONT": (0.75, 1.35)}   # a thing the player walks through or uses
SCALE_ANY = (0.05, 10.0)              # anything else (Skyrim.esm's own references stay inside this)
FREE_TOL = 32.0                       # units a `free` row may stand off the ground with nothing under it
DOOR_REACH = 128.0                    # units an added door may stand from the box of the building it opens


def is_marker(r: dict) -> bool:
    """A reference the game never draws: an editor marker (no model, or a marker's model or editor id)."""
    m, e = str(r.get("model") or "").lower(), str(r.get("base_edid") or "").lower()
    return not m or "marker" in m or "marker" in e


def is_load_door(r: dict) -> bool:
    """A door whose mesh is a load door (a leaf that does not swing: one uses it to go elsewhere), by Bethesda's names."""
    if r.get("base_type") != "DOOR":
        return False
    m, e = str(r.get("model") or "").lower(), str(r.get("base_edid") or "").lower()
    return "load" in Path(m).name or "load" in e


def game_enabled(fk: str, refs: dict, opp_of: dict, seen=()) -> bool:
    """Whether the game shows a reference at the start: its own Initially Disabled flag, then its enable parent's
    state (the opposite with SetEnableStateToOppositeOfParent). A parent outside the plugin (the player) is enabled."""
    r = refs.get(fk)
    if r is None or fk in seen:
        return True
    if int(r.get("flags") or 0) & DISABLED:
        return False
    ep = r.get("enable_parent")
    if not ep:
        return True
    on = game_enabled(ep, refs, opp_of, seen + (fk,))
    return (not on) if "SetEnableStateToOppositeOfParent" in str(opp_of.get(fk) or "") else on


def asset_resolver(shared: dict):
    """path -> bool: whether a model or texture is laid in the NewWorld profile, as the assets audit reads it (its
    aliases and its allow-list of names nothing draws count as laid); and model -> the textures it names."""
    if "assets" not in shared:
        from tools.newworld import assets_audit as AA
        from tools.places.assets.resolve import Resolver, STACK
        aliases = json.loads(AA.ALIASES.read_text())["aliases"] if AA.ALIASES.exists() else {}
        allowed = json.loads(AA.ALLOWED.read_text())["allowed"] if AA.ALLOWED.exists() else {}
        audit = AA.Audit(Resolver(), AA.active_plugins(STACK / "MO2/profiles/NewWorld"), aliases=aliases, allowed=allowed)

        seen: dict = {}

        def laid(key: str) -> bool:   # one lookup a path: Helstrom's rows name the same textures 53,914 times
            got = seen.get(key)
            if got is None:
                got = seen[key] = key in audit.aliases or key in audit.allowed or audit.R.where(key) is not None
            return got
        recs: dict = {}

        def swapped(key: str, base: str | None, esp) -> set[str]:
            """The textures the base's alternate textures (MODS) replace on its model, as the assets audit reads them:
            the engine never loads them, so one not laid shows nothing."""
            if not base or not esp:
                return set()
            if esp not in recs:
                from tools.argonia_world.esm import Plugin
                recs[esp] = {r.key: r for r in Plugin.read(esp, {"ACTI", "STAT", "MSTT", "FURN", "DOOR", "CONT",
                                                                  "LIGH", "FLOR", "TREE", "MISC"}).records()
                             if r.sub("MODS")}
            plugin, _, fid = base.rpartition(":")       # the dump's "Plugin.esp:0169BD"; the reader's "0169BD:Plugin.esp"
            r = recs[esp].get(base) or recs[esp].get(f"{fid}:{plugin}")
            return audit.swapped(key, r.subs) if r is not None else set()
        shared["assets"] = (laid, audit.nif, AA.norm_asset, swapped)
    return shared["assets"]


def _makers_door(ctx, rid: str, src: str | None = None) -> bool:
    """Whether the place's door `rid` is its building's source door at its source seat (draft/doors.py at_makers_seat)."""
    from tools.places.draft import doors as D
    pid = ctx.get("place_id")
    if not pid:
        return False
    memo = ctx.setdefault("_makers_doors", {})
    if rid not in memo:
        for sp in D.spaces_of(pid):
            key = ("space", sp)
            if key not in memo:
                memo[key] = D.place_inputs(pid, space=sp)
            refs, bases, _ = memo[key]
            # a carried room's rows are composed under their source ids
            d = next((r for r in refs if r.get("id") == rid or (src and r.get("id") == src)), None)
            if d is not None:
                memo[rid] = D.at_makers_seat(d, refs, bases)
                break
        else:
            memo[rid] = False
    return memo[rid]


def _entrance_seated(ctx, rid: str) -> bool:
    """Whether the place's outside door `rid` is its building's source door at its source seat (doors.at_makers_seat):
    a foot its maker buries stays buried."""
    from tools.places.draft import doors as D
    pid = ctx.get("place_id")
    if not pid:
        return False
    memo = ctx.setdefault("_entrance_seated", {})
    if "exterior" not in memo:
        memo["exterior"] = D.place_inputs(pid)
    refs, bases, _ = memo["exterior"]
    if rid not in memo:
        d = next((r for r in refs if r.get("id") == rid), None)
        memo[rid] = d is not None and D.at_makers_seat(d, refs, bases)
    return memo[rid]


def check_parity(ctx) -> list[str]:
    """What the studio shows is what the game shows. Every row the studio draws has a built reference, shown at the
    game's start exactly when the studio's start state shows it (a parent no state of ours names hides nothing); its
    model and every texture the model names are laid in the NewWorld profile; a load door has its teleport; a scale
    is sane for the thing's kind; a `free` row stands on the ground or on something; an added door stands at a
    building."""
    from tools.places import states as ST
    m = mine(ctx)
    built, rows = m["refs"], m["rows"]
    every = {r["fk"]: r for r in ctx["dump"]["refs"]}
    pdir = Path(ctx.get("place_dir") or B.PLACES / ctx.get("place_id", "-"))
    states = ST.load(pdir)
    start, named = ST.default(states), ST.named_parents(states)
    place = {r["id"]: r for r in ST.place_refs(pdir)} if (pdir / "spaces").is_dir() else {}
    opp_of = {r["fk"]: r.get("enable_parent_flags") for r in rows.values()}
    assets = ctx.get("assets") or (asset_resolver(ctx.setdefault("_shared", {})) if ctx.get("esp") else None)
    bad = []
    for fk, row in rows.items():
        rid = row.get("id") or fk
        got = built.get(fk)
        if got is None:
            bad.append(f"{rid}: the studio shows it; the plugin has no reference for it")
            continue
        if is_marker(got):
            continue
        studio = ST.enabled(place.get(rid, {"id": rid}), start, named) if start else True
        game = game_enabled(fk, every, opp_of)
        if studio and not game:
            ep = got.get("enable_parent")
            why = (f"its enable parent {ep} is off at the start" if ep and not int(got.get("flags") or 0) & DISABLED
                   else "it is built Initially Disabled")
            bad.append(f"{rid}: the studio shows it at the start; the game hides it ({why}, and no state of ours says so)")
        elif game and not studio:
            bad.append(f"{rid}: the studio hides it at the start ({start.get('id')}); the game shows it")
        if assets:
            laid, nif, norm = assets[:3]
            mk = norm(got["model"])
            if not laid(mk):
                bad.append(f"{rid}: its model {mk} is not laid in the NewWorld profile")
            else:
                gone = sorted({norm(t) for t in nif(mk) or () if not laid(norm(t))})
                if gone and len(assets) > 3:   # a texture the base's alternate textures replace is never loaded
                    gone = sorted(set(gone) - assets[3](mk, got.get("base"), ctx.get("esp")))
                if gone:
                    bad.append(f"{rid}: its model {mk} names textures not laid in the NewWorld profile: {', '.join(gone)}")
        mark = "visible_when_distant" in (place.get(rid, {}).get("flags") or [])
        if mark != bool(int(got.get("flags") or 0) & VISIBLE_WHEN_DISTANT):
            bad.append(f"{rid}: the studio {'marks' if mark else 'does not mark'} it a landmark; the plugin "
                       f"{'does not' if mark else 'does'} (Visible When Distant)")
        if mark and got.get("space") != "exterior":
            bad.append(f"{rid}: a landmark inside a room: no one sees it from afar")
        if is_load_door(got) and not got.get("door"):
            bad.append(f"{rid}: a load door ({got.get('base_edid')}) with no teleport: it opens nowhere")
        lo, hi = SCALE_USED.get(got.get("base_type"), SCALE_ANY)
        sc = float(got.get("scale") or 1.0)
        if not lo <= sc <= hi and got.get("base_type") == "DOOR" and _makers_door(ctx, rid, (place.get(rid) or {}).get("src")):
            continue    # a door at its maker's scale (place-doors): in scale by definition
        if not lo <= sc <= hi:
            bad.append(f"{rid}: scale {sc:g} is outside {lo:g} to {hi:g} for a {got.get('base_type')}")
    bad += _parity_footing(ctx, built, rows)
    bad += _parity_reverse(ctx, rows, place, every)
    bad += _parity_occlusion(ctx)
    return bad


def others_refs(pdir: Path, shard: Path | None = None) -> set[str]:
    """The plugin's form keys every other place's form ids hold (every part of them): rows of a neighbour the lane's plugin builds
    beside the place (a kit place's navmesh group), never this place's to show. The plans this plugin was written from
    (beside `shard`) say it too: a draft check's build gives a neighbour's new rows ids it leaves out of their files."""
    out = set()
    for f in shard.parent.glob("*/plan.json") if shard else ():
        if f.parent.name != pdir.name:
            out |= {r["fk"] for r in json.loads(f.read_text()).get("refs") or [] if r.get("fk")}
    for f in pdir.parent.glob("*/formids.json"):
        if f.parent == pdir or "@" in f.parent.name:
            continue
        try:
            ids = formids.read(f.parent)
        except (OSError, ValueError):
            continue
        out |= {f"{B.PLUGIN}:{v:06X}" for v in ids.values() if isinstance(v, int)}
    return out


JOINED = re.compile(r"ArgoniaJoined_([a-z0-9]+)_")     # a square's joined model (tools.places.joined), its place's id in its name
CULLERS = re.compile(r"roommarker|portalmarker|multibound", re.I)   # what hides other things by where one stands


def _parity_reverse(ctx, rows: dict, place: dict, every: dict) -> list[str]:
    """The other way: every reference the plugin puts in the place's cells and rooms is a row the studio draws, at the
    same world pose, but for the models the build draws a kit's things by, a square or a block each (their things are the
    studio's rows); no room marker, portal or multibound stands in the open world (an occlusion plane
    may, inside closed solid mass: `_parity_occlusion`)."""
    plan = ctx["plan"]
    cells = {(c["x"], c["y"]) for c in plan.get("cells") or []}
    rooms = {I.get("fk") for I in plan.get("interiors") or []} | {I.get("edid") for I in plan.get("interiors") or []}
    from tools.places import kit_blocks
    known = set(rows) | {m["fk"] for m in (plan.get("people") or {}).get("markers", [])} \
        | {r["fk"] for r in plan.get("refs") or [] if kit_blocks.drawing(r)} \
        | {a["fk"] for k in ("people", "foes") for a in (plan.get(k) or {}).get("actors", [])}
    own = B.PLUGIN + ":"
    pdir = Path(ctx.get("place_dir") or B.PLACES / ctx.get("place_id", "-"))
    from tools.places import variant
    tags = {p.replace("-", "") for p in variant.game_places(pdir.parent) if p != pdir.name}
    others = others_refs(pdir, ctx.get("shard"))   # a neighbour built beside it (a kit place group) owns its rows in shared cells
    bad = []
    for fk, r in every.items():
        if not fk.startswith(own) or fk in known or fk in others:
            continue
        if (m := JOINED.match(str(r.get("base_edid") or ""))) and m[1] in tags:   # its id is given in this build, in no file yet
            continue
        here = r.get("space") in rooms or (r.get("space") == "exterior" and r.get("pos") is not None
                                           and (int(r["pos"][0] // 4096), int(r["pos"][1] // 4096)) in cells)
        if here and not is_marker(r):
            bad.append(f"{fk} ({r.get('base_edid')}): built here, and no row of the studio shows it")
    for fk, row in rows.items():
        r = every.get(fk)
        if r is None:
            continue
        if r.get("space") == "exterior" and CULLERS.search(str(r.get("base_edid") or "")):
            bad.append(f"{row.get('id')}: a {r.get('base_edid')} in the open world (it hides things by where one stands)")
        p = place.get(row.get("id"))
        if not p or not p.get("pos"):
            continue
        d = math.dist(p["pos"][:2], r["pos"][:2])
        rot = [float(v) for v in (p.get("rot") or [0, 0, 0])]
        drot = max(abs(math.remainder(a - b, 2 * math.pi)) for a, b in zip(rot, r.get("rot") or [0, 0, 0]))
        dsc = abs(float(p.get("scale") or 1.0) - float(r.get("scale") or 1.0))
        if d > 2.0 or drot > 0.01 or dsc > 0.01:
            bad.append(f"{row.get('id')}: built {say(d)}, {math.degrees(drot):.1f} degrees or {dsc:.2f} in scale "
                       f"from where the studio draws it")
    return bad


def _parity_occlusion(ctx) -> list[str]:
    """Each occlusion plane outside stands upright and wholly inside closed solid mass (tools/places/occlusion.py), at
    the poses the game has; its row carries the primitive Skyrim's own have."""
    from tools.places import occlusion
    m = mine(ctx)
    planes, built = [], {}
    for fk, got in m["refs"].items():
        row = m["rows"].get(fk)
        if not row or row.get("space") != "exterior":
            continue
        pose = {"pos": list(got["pos"]), "rot": list(got.get("rot") or row.get("rot") or [0, 0, 0]),
                "scale": got.get("scale") or row.get("scale") or 1.0}
        if row.get("base") == occlusion.PLANE:
            planes.append({"id": row["id"], "primitive": got.get("primitive") or row.get("primitive"), **pose})
        else:
            built[row["id"]] = pose
    if not planes:
        return []
    if "occlusion_tris" in ctx:            # a test's solids
        return occlusion.faults(planes, ctx["occlusion_tris"], ctx.get("ground_fn"))
    from tools.places import footing
    from tools.places.interiors import _solid_tris
    pieces, _world, _studio = footing.scene_pieces(ctx["place_id"], built)
    tris = [t for p in pieces if p["id"] in built and p.get("kind") != "door" and p.get("model") and p.get("m") is not None
            and (t := _solid_tris(p)) is not None]
    return occlusion.faults(planes, np.concatenate(tris) if tris else np.zeros((0, 3, 3)), ctx.get("ground_fn") or ground(ctx)[0])


def _piece(r: dict) -> dict:
    """A built reference as the shape tools' piece: its model, its record box and its pose (tools/places/shape.py)."""
    from tools.places import kit_blocks, xform
    b = r["bounds"]
    return {"id": r["fk"], "model": kit_blocks.drawn_model(str(r.get("model") or "")).removeprefix("meshes/") or None, "resolved": True,
            "m": xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], float(r.get("scale") or 1.0)),
            "lo": list(b[:3]), "hi": list(b[3:])}


def _lowest_over(p: dict, height) -> float | None:
    """How far the mesh's lowest foot (its real triangles, look/geom.legs) stands over the ground under it."""
    from tools.places import shape
    from tools.places.look import geom
    over = [f["z"] - h for f in geom.legs(shape.posed(p)) if (h := height(*f["at"])) is not None]
    return min(over) if over else None


def _boxes(pieces: dict) -> tuple[list, np.ndarray, np.ndarray]:
    """(the pieces' keys, their boxes' low and high corners as posed), each piece posed once however many are asked of it."""
    from tools.places import shape
    got = [shape.posed(q) for q in pieces.values()]
    return list(pieces), np.array([s.lo for s in got], float).reshape(-1, 3), np.array([s.hi for s in got], float).reshape(-1, 3)


def _rests(p: dict, boxes: tuple, skip: str, gap: float = 8.0) -> bool:
    """Is the mesh held by another piece: its underside rests on it (a deck, a hearth stone), or it touches it (a Hist
    flower on its trunk, ivy on a wall, a wind chime under an eave)? Only a thing clear of every other is in the air."""
    from tools.places import shape
    a, (keys, lo, hi) = shape.posed(p), boxes
    near = ~(((a.lo - gap) > hi).any(axis=1) | ((lo - gap) > a.hi).any(axis=1))      # shape.boxes_apart, of every piece at once
    return any(keys[i] != skip for i in np.flatnonzero(near)[:2])


def _parity_footing(ctx, built: dict, rows: dict) -> list[str]:
    """A `free` exterior row off the ground with nothing under it, and an added door far from every building."""
    ext = [(rows[fk], r) for fk, r in built.items() if fk in rows and r.get("space") == "exterior"]
    solids = [r for _row, r in ext if r.get("base_type") in ("STAT", "MSTT", "FURN", "CONT", "ACTI") and r.get("bounds")
              and not is_marker(r)]
    try:
        g = ctx.get("ground_fn") or built_ground(ctx).height
    except Exception:          # no ground bundle for the place: the footing is not judged
        g = None
    bad = []
    pieces = {r["fk"]: _piece(r) for _row, r in ext if r.get("bounds") and not is_marker(r)}
    boxes = None
    for row, r in ext:
        x, y, z = r["pos"]
        if g is not None and (row.get("seat") or {}).get("mode") == "free" and r["fk"] in pieces \
                and r.get("base_type") not in ("LIGH",):
            over = _lowest_over(pieces[r["fk"]], g)
            if over is not None and over > FREE_TOL:
                boxes = boxes or _boxes(pieces)
            if over is not None and over > FREE_TOL and not _rests(pieces[r["fk"]], boxes, r["fk"]):
                bad.append(f"{row['id']}: seat free, its mesh's lowest foot {say(over, signed=True)} over the ground "
                           f"with nothing under it")
        if r.get("base_type") == "DOOR" and not row.get("src") and not is_marker(r) and (r.get("door") or is_load_door(r)):
            big = [o for o in solids if o is not r and o.get("base_type") == "STAT"
                   and max(o["bounds"][3] - o["bounds"][0], o["bounds"][4] - o["bounds"][1]) * float(o.get("scale") or 1) >= 256]
            if not any(obb_contains(o, (x, y), pad=DOOR_REACH, z=False) for o in big):
                bad.append(f"{row['id']}: an added door more than {say(DOOR_REACH)} from any building")
    return bad


class _BuiltLand:
    """The built land as a ground the shape tools read (`height(x, y)`); `cells`, each landscape cell's heights, key a
    kept piece's grounding by the land under it (look/piecekeep.ground_key)."""
    default_water = None

    def __init__(self, z, cells=None):
        self.height = z
        self.cells = cells
        self.water_by_cell = {}


def check_footing(ctx) -> list[str]:
    """Every exterior structure, carried or ours, alone or in a unit, foot by foot from its mesh's real lowest
    triangles against the game's land under each foot, and every outside door's sill against the ground touching it:
    floating, sunk or a door in the ground beyond Skyrim's own tolerances (tools/places/footing.py), less the place's
    owed list."""
    from tools.places import footing
    # a maker's leaf on its entrance's back wall stands with its foot under the ground its maker brings to the
    # entrance's foot (draft/doors.py entrance_seat): its sill under that ground is the maker's seat
    pdir = Path(ctx.get("place_dir") or B.PLACES / ctx["place_id"])
    # the one verdict (footing.verdict); the accepted rows are applied by this check's runner (apply_accepted)
    fails, owed, notes = footing.verdict(footing_found(ctx), pdir, lambda i: _entrance_seated(ctx, i), accepted=False)
    NOTES.extend(f"footing owed ({footing.OWED}): {o}" for o in owed)
    NOTES.extend(notes)
    if owed:
        NOTES.append(f"footing: {len(owed)} owed in {pdir.name}/{footing.OWED}, each to be cured and its row deleted")
    return fails


def check_owners(ctx) -> list[str]:
    """Every banner and sign hung only for what it was made for, on what its owner runs, and named under the
    crosshair (tools/places/owners.py), less the place's owed list."""
    from tools.places import owners
    pdir = Path(ctx.get("place_dir") or B.PLACES / ctx["place_id"])
    if not (pdir / "spaces").is_dir():
        return []
    fails, owed = owners.apply_owed(owners.faults(pdir.name, pdir.parent), owners.owed_rows(pdir))
    NOTES.extend(f"owners owed ({owners.OWED}): {o}" for o in owed)
    if owed:
        NOTES.append(f"owners: {len(owed)} owed in {pdir.name}/{owners.OWED}, each to be cured and its row deleted")
    return fails


def check_kitsigns(ctx) -> list[str]:
    """A kit-built place's signs and banners exactly as the owner's kit placed them, and none of ours added
    (tools/places/kit_services.py), less the place's owed list (one row a ref id)."""
    from tools.places import kit_services as K
    pdir = Path(ctx.get("kitsigns_dir") or ctx.get("place_dir") or B.PLACES / ctx["place_id"])   # kitsigns_dir: the fixture
    if not (pdir / "spaces").is_dir():
        return []
    rows = [json.loads(x) for x in (pdir / OWED_LISTS["kitsigns"]).read_text().splitlines() if x.strip()] \
        if (pdir / OWED_LISTS["kitsigns"]).is_file() else []
    ids = {r.get("id") for r in rows}
    found = K.faults(pdir.name, pdir.parent)
    owed = [f for f in found if f.split(" ")[1] in ids]
    NOTES.extend(f"kitsigns owed ({OWED_LISTS['kitsigns']}): {o}" for o in owed)
    return [f for f in found if f not in owed]


def check_takeable(ctx) -> list[str]:
    """Every loose thing to take or open shows its name and prompt, and nothing laid as clutter rolls when nudged yet
    can never be taken (tools/places/takeable.py), less the place's owed list."""
    from tools.places import takeable
    pdir = Path(ctx.get("place_dir") or B.PLACES / ctx["place_id"])
    m = mine(ctx)
    fails, owed = takeable.apply_owed(takeable.findings(m["rows"], m["refs"]), takeable.owed_rows(pdir))
    NOTES.extend(f"takeable owed ({takeable.OWED}): {o}" for o in owed)
    if owed:
        NOTES.append(f"takeable: {len(owed)} owed in {pdir.name}/{takeable.OWED}, each to be cured and its row deleted")
    return fails


def footing_found(ctx) -> list[dict]:
    """The footing measure's findings for the place on the game's own land and the built poses."""
    from tools.places import footing
    if ctx.get("footing_scene") is not None:          # a test's pieces and world, as the scene would give them
        pieces, world = ctx["footing_scene"]
    else:
        if not (Path(ctx.get("place_dir") or B.PLACES / ctx["place_id"]) / "place.json").exists():
            return []          # no place files: nothing the scene could read (a test's fixture plugin)
        m = mine(ctx)
        built = {}
        for fk, got in m["refs"].items():
            row = m["rows"].get(fk)
            if row and row.get("space") == "exterior":
                built[row["id"]] = {"pos": list(got["pos"]), "rot": list(got.get("rot") or row.get("rot") or [0, 0, 0]),
                                    "scale": got.get("scale") or row.get("scale") or 1.0}
        pieces, world, _studio = footing.scene_pieces(ctx["place_id"], built)
        pieces = [p for p in pieces if p["id"] in built]          # what the game holds
    if ctx.get("ground_fn"):
        return footing.measure(pieces, _BuiltLand(ctx["ground_fn"]), world)
    from tools.places.look import piecekeep
    z, steps = ground(ctx)
    # each piece's grounding kept by exactly what it read (its row, mesh, the candidates near it, the land under it):
    # a change re-tests only the pieces it reaches; the chain to the ground is worked out whole every run
    with piecekeep.kept():
        return footing.measure(pieces, _BuiltLand(z, steps), world)


def check_foes(ctx) -> list[str]:
    """A place's own foes as built (tools/places/foes.py): each at its row's fixed level, on no template, hostile, of the
    place's foe faction, and standing where its row says."""
    from tools.places import foes
    return foes.problems(ctx["plan"].get("foes") or {}, ctx["dump"])


def check_faces(ctx) -> list[str]:
    """Every person's face and dress (tools/places/faces.py): a face the player's files hold, no two people of the
    place with one face, one look or one set of clothes, no full-head headgear on more than half of them, the record
    its people row."""
    from tools.places import faces
    npcs = faces.with_faces(ctx["plan"])
    if not npcs:
        return []
    dump = {n["fk"]: n for n in ctx["dump"].get("npcs") or []}
    got = faces.place_findings(ctx["place_id"], npcs, dump, ctx.get("faces_resolver"), ctx.get("faces_full_head"))[1]
    return [f"{c}: {who}: {why}" for c, _, who, why in got]


CHECKS = {"plugin": check_plugin, "seat": check_seat, "overlap": check_overlap, "doors": check_doors, "people": check_people,
          "population": check_population,
          "navmesh": check_navmesh, "streets": check_streets, "land": check_land, "clear": check_clear, "services": check_services,
          "nordic": check_nordic, "rulings": check_rulings, "rooms": check_rooms, "levelled": check_levelled, "jail": check_jail,
          "primitives": check_primitives, "stock": check_stock, "promises": check_promises, "parity": check_parity,
          "faces": check_faces, "foes": check_foes, "wildlife": check_wildlife, "footing": check_footing, "owners": check_owners,
          "takeable": check_takeable, "kitsigns": check_kitsigns}


# a place check added since 2026-12-07 lands with its owed list in every drafted place (one row a finding it makes there
# on the day it lands, each cured by the place's agent and its row deleted), never red on them
# (docs/design/what-your-change-is-tested-on.md; tools/tests/test_places_owed_lists.py)
OWED_LISTS = {"footing": "footing_owed.jsonl", "owners": "owners_owed.jsonl", "takeable": "takeable_owed.jsonl",
              "kitsigns": "kitsigns_owed.jsonl", "stock": "stock_owed.jsonl"}
# a check that judges only rows made for it, in the commit that brought it or after: no drafted place can owe it anything
NOTHING_OWED = {"foes": "a place's foes.jsonl rows are written against this check; a place with none has nothing for it to judge"}
CHECKS_BEFORE_OWED = ("plugin", "seat", "overlap", "doors", "people", "population", "navmesh", "streets", "land", "clear",
                      "services", "nordic", "rulings", "rooms", "levelled", "jail", "primitives", "stock", "promises",
                      "parity", "faces", "wildlife")
ACCEPTABLE = ("overlap", "doors", "clear", "nordic", "parity", "streets", "footing", "doorfit", "scales", "shore")   # the checks a drafter may accept a finding of, after looking (doorfit: the draft check's door findings, 14d)
# of these checks, only the findings this matches: the approach rows (approach.py), and a building on the world road's
# painted bed (townplan.py), accepted where the owner's city kit built it there and it is kept as built
ACCEPT_ONLY = {"streets": re.compile(r"A\d |\S+ \([^)]*\) stands on the world road's painted bed")}
WITH_STILL = ("footing", "doorfit", "scales")   # of these checks, an accepted row names the still it was judged from (`still`: a file)
OWN_READER = ("spacing", "life", "doorfit", "scales", "shore")   # accepted rows another tool reads itself (spacing.py, life.py, draft/doors.py, draft/scales.py): not this check's
WHY_WORDS = 6                                           # an accepted finding's reason is at least a sentence


def accepted_checks(ctx: dict) -> list[dict]:
    """The build-check findings the drafter accepted after looking (place.json `draft.accepted_checks`:
    [{check, ids, why}]): `check` one of ACCEPTABLE, `ids` the ref ids the finding names (an overlap's pair, a door),
    `why` at least a sentence saying what was seen."""
    pj = Path(ctx.get("place_dir") or B.PLACES / ctx.get("place_id", "")) / "place.json"
    try:
        place = json.loads(pj.read_text())
    except (OSError, ValueError):
        return []
    return list((place.get("draft") or {}).get("accepted_checks") or [])


def _names(finding: str, rid: str) -> bool:
    # an id is never part of a longer id or key ("id.x", "id:x"); a colon or full stop that ends a clause may follow it
    return re.search(rf"(?<![\w.:-]){re.escape(rid)}(?![\w-]|[.:][\w-])", finding) is not None


def apply_accepted(res: dict[str, list[str]], rows: list[dict]) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """Split each check's findings into (failures, accepted): a finding is accepted by a row of its check whose every
    id it names, shown as "accepted: <why> (<finding>)", counted apart, never failing. A row with no ids, an unknown
    check or a reason under a sentence, and a row that matches no finding (stale: the list must not rot), are failures
    of their check (`draft` when the check is unknown): never silent."""
    fails = {k: list(v) for k, v in res.items()}
    acc: dict[str, list[str]] = {k: [] for k in res}
    for r in rows:
        chk, ids, why = r.get("check"), [str(i) for i in (r.get("ids") or [])], str(r.get("why") or "").strip()
        if chk in OWN_READER:
            continue
        key = chk if chk in res else "draft"
        if chk not in ACCEPTABLE or not ids or len(why.split()) < WHY_WORDS:
            fails.setdefault(key, []).append(
                f"accepted entry {chk} {ids} is invalid: a check of {', '.join(ACCEPTABLE)}, the ref ids and a reason "
                f"of at least a sentence ({WHY_WORDS} words) are required")
            continue
        if chk in WITH_STILL:
            from tools.places import accept
            if why_still := accept.still_fault(r):   # the one rule, the lane check's too
                fails.setdefault(key, []).append(f"accepted entry {chk} {ids} is invalid: {why_still}")
                continue
        # each id first by plain substring (cheap), then by the whole-id rule: thousands of overlap findings
        # against hundreds of rows took 38 s of every draft check of Helstrom
        hit = [f for f in res.get(chk, []) if all(i in f for i in ids) and all(_names(f, i) for i in ids)
               and (chk not in ACCEPT_ONLY or ACCEPT_ONLY[chk].match(f))]
        if not hit:
            fails.setdefault(key, []).append(f"stale accepted entry {chk} {ids}: no finding names them now; delete it")
            continue
        for f in hit:
            if f in fails[chk]:
                fails[chk].remove(f)
                acc[chk].append(f"accepted: {why} ({f})")
    return fails, acc


def check_code_key() -> str:
    """The checks' code as a whole: their declared output version (tools/output_versions.json, places-check), bumped
    with its reason when a change of the checks changes a verdict; never a hash of the source."""
    from tools import output_versions
    return output_versions.version("places-check")


def check_codes() -> dict[str, str]:
    """{check: its declared version}: a check's own number in places-check's `checks`, else the whole's; bumping one
    reruns that check alone."""
    from tools import output_versions
    return {name: output_versions.version("places-check", name) for name in CHECKS}


def versioned(code) -> bool:
    """A check code of the version scheme; any other is a source hash of a stamp made before it, which stands."""
    return isinstance(code, str) and code.startswith("places-check")


def check_stamp(pdir: Path, shard: Path) -> dict:
    """What a built check stands on, by content: the plan's key (the place files the build reads, the code, the stock,
    travel and world records: build.place_key), each file the build or the checks read by its sha256, and this code."""
    kp = shard / "key.txt"
    return {"plan_key": kp.read_text() if kp.exists() else None, "files": B.checked_files(pdir), "check_code": check_code_key(),
            "check_codes": check_codes(), "plan_sha": plan_sha(shard)}


def plan_sha(shard: Path) -> str | None:
    """The content of what the plan step made for the place (its plan, its world records, its form ids): a check
    stands for a plan made again when this is as it was, whatever the plan's key says of the code that made it."""
    h = hashlib.sha256()
    for name in ("plan.json", "world.json", "formids.sha"):
        f = shard / name
        if not f.exists():
            if name == "plan.json":
                return None
            continue
        data = f.read_bytes()
        if name == "plan.json":   # without the seconds the planning took (stats.plan_s), which no check reads
            try:
                plan = json.loads(data)
                (plan.get("stats") or {}).pop("plan_s", None)
                data = json.dumps(plan, sort_keys=True, separators=(",", ":")).encode()
            except (ValueError, AttributeError):
                pass
        h.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
    return h.hexdigest()


CHECK_CODE_CHANGED = "the checks' code changed (tools/places/check.py)"
PLAN_CODE_CHANGED = "the build's code, the place's stock or travel, or the world records it stands on changed"
CODE_ONLY = (CHECK_CODE_CHANGED, PLAN_CODE_CHANGED)   # stale with the place's own files as checked: a refresh is owed


def stamp_stale(stamp: dict | None, pdir: Path, shard: Path) -> list[str]:
    """Why a built check no longer stands for the place as it is: each file whose content differs (added, gone or
    changed), else the code or the records the plan reads; nothing when it is current. File times never count."""
    if not stamp:
        return ["the built check carries no content stamp (made before stamps): build and check once"]
    now = B.checked_files(pdir)
    was = {f: h for f, h in (stamp.get("files") or {}).items() if B.built_name(f) or f in B.CHECKED_TOO}
    why = [f"{f}: {'added' if f not in was else 'gone' if f not in now else 'changed'}"
           for f in sorted(set(now) | set(was)) if now.get(f) != was.get(f)]
    if why:
        return why
    codes = stamp.get("check_codes")
    if codes is None:
        if versioned(stamp.get("check_code")) and stamp.get("check_code") != check_code_key():
            return [CHECK_CODE_CHANGED]
    else:
        now_codes = check_codes()
        changed = sorted(n for n, k in now_codes.items() if versioned(codes.get(n)) and codes.get(n) != k
                         or n not in codes)
        if changed:
            return [f"{CHECK_CODE_CHANGED}: {', '.join(changed)}"]
    wj = shard / "world.json"
    if not wj.exists():
        return ["the built plan is gone"]
    was_cells = json.loads(wj.read_text())["cells"]
    wk = B.world_stamp(pdir.name, was_cells)["key"]
    held = stamp.get("plan_key")
    now_key = B.key_stands(held, pdir, wk, shard=shard) or B.key_stands(held, pdir, wk, ":nonav", shard)
    if now_key is None:
        # the plan was made again by other code (a declared output version moved its key) and came out as it was:
        # the check stands for it and takes its key (owner, 2026-12-14: "a tool change must never remake every
        # place"; 2026-12-15: one version bump planned seven places again and every check of every one ran, 3,536 s)
        kp = shard / "key.txt"
        made = kp.read_text() if kp.exists() else None
        if made and made != held and stamp.get("plan_sha") and stamp["plan_sha"] == plan_sha(shard):
            migrate_key(shard, held, made)
            stamp["plan_key"] = made
            return []
        return [PLAN_CODE_CHANGED]
    if now_key != held:
        migrate_key(shard, held, now_key)
    return []


def _stamp_codes(shard: Path, legacy: str | None, codes: dict) -> None:
    try:
        cj = shard / "check.json"
        r = json.loads(cj.read_text())
        if (r.get("stamp") or {}).get("check_code") == legacy and "check_codes" not in r["stamp"]:
            r["stamp"]["check_codes"] = codes
            cj.write_text(json.dumps(r, indent=1, sort_keys=True) + "\n")
    except (OSError, ValueError):
        pass


def migrate_key(shard: Path, held: str, key: str) -> None:
    """A plan and check made under the old key of the same files take the new key in place (the shard's key.txt and
    its check's stamp), so a later edit of a file no build reads never makes them stale. Another tree's shard is
    left as it is (it is read-only here, and judged again by the old key)."""
    try:
        kp = shard / "key.txt"
        if kp.exists() and kp.read_text() == held:
            kp.write_text(key)
        cj = shard / "check.json"
        if cj.exists():
            r = json.loads(cj.read_text())
            st = r.get("stamp") or {}
            if st.get("plan_key") == held:
                st["plan_key"] = key
                st["files"] = {f: h for f, h in (st.get("files") or {}).items() if B.built_name(f) or f in B.CHECKED_TOO}
                cj.write_text(json.dumps(r, indent=1, sort_keys=True) + "\n")
    except OSError:
        pass


def rechecks(stamp: dict | None, pdir: Path, shard: Path) -> tuple[str, ...] | None:
    """The checks to run again, alone, when the built check is stale only by files the checks alone read
    (build.CHECK_READS: a promise list's edit reruns the promises check); None when anything else is stale."""
    why = stamp_stale(stamp, pdir, shard)
    if not why:
        return ()
    if len(why) == 1 and why[0].startswith(CHECK_CODE_CHANGED + ": "):   # one check's code edited: that check alone
        return tuple(why[0].split(": ", 1)[1].split(", "))
    names = [w.split(":", 1)[0] for w in why]
    if all(n in B.CHECK_READS for n in names):
        fresh = {**stamp, "files": {**stamp["files"], **{n: B.checked_files(pdir).get(n) for n in names}}}
        rest = stamp_stale(fresh, pdir, shard)
        if rest == [] or (len(rest) == 1 and rest[0].startswith(CHECK_CODE_CHANGED + ": ")):
            more = rest[0].split(": ", 1)[1].split(", ") if rest else []
            return tuple(dict.fromkeys([*(c for n in names for c in B.CHECK_READS[n]), *more]))
    return None


def recheck(place_id: str, out: Path, places_dir: Path, names: tuple[str, ...], shared: dict | None = None) -> int:
    """Run only `names` of the checks on the built plugin the place's check read, fold their results into its
    check.json and stamp the files they read: seconds, never a build or the other checks."""
    shard = out / "shards" / place_id
    report = json.loads((shard / "check.json").read_text())
    ctx = load(place_id, out, shared if shared is not None else {})
    ctx["place_dir"] = places_dir / place_id
    from tools.places import check_reads as CR
    rec = CR.Recorder()
    ctx = rec.wrap(ctx)
    run(ctx, names, rec)
    raw = dict(ctx["raw"])
    # only the rows of the checks run again: a row of a check not run has no findings here to match, and is not stale
    res, acc = apply_accepted(raw, [r for r in accepted_checks(ctx) if r.get("check") in raw])
    if "reads" in report:
        report["reads"].update(CR.stamp(rec, ctx))
        report.setdefault("check_notes", {}).update(ctx["check_notes"])
    for k, v in res.items():
        report["results"][k] = {"ok": not v, "failures": v[:REPORT_MAX], "n": len(v), "accepted": acc.get(k, []),
                                "n_accepted": len(acc.get(k, []))}
        (shard / "check_failures").mkdir(parents=True, exist_ok=True)
        (shard / "check_failures" / f"{k}.txt").write_text("".join(f"{f}\n" for f in v))
        if k in raw:
            (shard / "check_failures" / f"{k}.raw.txt").write_text("".join(f"{f}\n" for f in raw.get(k, [])))
    st = report["stamp"]
    st.setdefault("check_codes", {}).update({n: check_codes()[n] for n in names})
    if set(st["check_codes"]) >= set(CHECKS) and all(st["check_codes"][n] == k for n, k in check_codes().items()):
        st["check_code"] = check_code_key()
    now = B.checked_files(places_dir / place_id)
    for f, cs in B.CHECK_READS.items():
        if set(cs) <= set(names):
            if f in now:
                report["stamp"]["files"][f] = now[f]
            else:
                report["stamp"]["files"].pop(f, None)
    (shard / "check.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    for k, v in res.items():
        print(f"{'ok  ' if not v else 'FAIL'} {k}" + ("" if not v else f" ({len(v)})"))
        for f in v[:20]:
            print(f"     {f}")
    print(f"recheck {place_id}: {', '.join(names)} run again on the built plugin")
    return 0 if not any(res.values()) else 1


def run(ctx: dict, names=None, rec=None) -> dict[str, list[str]]:
    """The checks `names` (every check when None), each one's seconds kept in ctx["check_times"] (the report's
    `check_times`, printed slowest first), its notes in ctx["check_notes"], its findings before the accepted rows in
    ctx["raw"]; with a check_reads.Recorder, what each read."""
    from tools.places import edits
    NOTES.clear()
    res, times, notes = {}, {}, {}
    for name in (CHECKS if names is None else names):
        t, n0 = time.time(), len(NOTES)
        # a check reads the place's tables only as it asks for them (a quest spot's row change reruns only the checks
        # that read quests.jsonl), each check from the files afresh so its own reads are the ones recorded
        edits._LAZY_BASE.clear()
        lazy, edits.PEOPLE_LAZY = edits.PEOPLE_LAZY, True
        try:
            res[name] = rec.run(name, CHECKS[name], ctx) if rec is not None else CHECKS[name](ctx)
        finally:
            edits.PEOPLE_LAZY = lazy
        times[name] = round(time.time() - t, 1)
        notes[name] = list(NOTES[n0:])
    ctx["check_times"], ctx["check_notes"], ctx["raw"] = times, notes, dict(res)
    res, ctx["accepted"] = apply_accepted(res, accepted_checks(ctx))
    return res


def kept_raw(shard: Path, name: str) -> list[str] | None:
    """A check's findings before the accepted rows, as its last run left them; None when none were kept."""
    f = shard / "check_failures" / f"{name}.raw.txt"
    return f.read_text().splitlines() if f.exists() else None


def narrow(ctx: dict, prev: dict | None, shard: Path) -> tuple[list[str], dict[str, list[str]]]:
    """The checks to run again for this build, each with why: a check whose code version moved, one never recorded,
    one whose kept findings are gone, and one a part of whose recorded reads moved (check_reads.moved); the rest keep
    their findings."""
    from tools.places import check_reads as CR
    if not prev or not (prev.get("reads") and prev.get("stamp")):
        return list(CHECKS), {n: ["no recorded reads"] for n in CHECKS}
    codes, was = check_codes(), (prev["stamp"].get("check_codes") or {})
    why: dict[str, list[str]] = {}
    for n in CHECKS:
        if was.get(n) != codes[n]:
            why[n] = ["its code version moved"]
        elif kept_raw(shard, n) is None or n not in (prev.get("check_notes") or {}):
            why[n] = ["its findings were not kept"]
    rest = [n for n in CHECKS if n not in why]
    why.update(CR.moved(prev["reads"], ctx, rest))
    for n in list(why):         # a check run again runs with the checks whose values it reads
        for m in (prev["reads"].get(n) or {}).get("made_by", []):
            why.setdefault(m, [f"made a value {n} reads"])
    return [n for n in CHECKS if n in why], why


def main(argv: list[str]) -> int:
    """Run once admitted by memory (a check reads the whole plugin: about 1 GB a place set)."""
    if {"-h", "--help"} & set(argv):
        return _main(argv)      # words, not a check: never queued (25 December 2026: 19 minutes for the help)
    from tools.places.heavy_lock import heavy_lock
    # each place's check is its own kind, charged its own measured peak (Helstrom's is not an outpost's)
    named = [a for a in argv if not a.startswith("-") and "/" not in a][:2]   # place ids, never an option's path
    with heavy_lock(" ".join(["place check", *named])):
        return _main(argv)


def _main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places check")
    ap.add_argument("places", nargs="*", metavar="place_id")
    ap.add_argument("--keep-going", action="store_true", help="several places: carry on past a place that fails")
    ap.add_argument("--out", default=str(B.OUT))
    ap.add_argument("--places-dir", default=str(B.PLACES))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--reach", nargs="?", const="", default=None, metavar="PERSON",
                    help="only the island report (and one person's legs): what is cut off from what")
    ap.add_argument("--only", metavar="CHECK[,CHECK]", help="just these checks (names as --list prints them) on the place's "
                    "current build: the rows print as a full check's, nothing is stamped (only a full check stamps)")
    ap.add_argument("--list", action="store_true", help="print the checks' names")
    ap.add_argument("--whole", action="store_true", help="run every check, whatever its recorded reads say (the "
                    "narrow run's proof: tools/places/check_replay.py)")
    a = ap.parse_args(argv)
    if a.list:
        print("\n".join(CHECKS))
        return 0
    if not a.places:
        ap.error("a place_id is needed")
    a.only_names = tuple(dict.fromkeys(x for x in (a.only or "").replace(" ", "").split(",") if x))
    if a.only is not None and (not a.only_names or any(n not in CHECKS for n in a.only_names)):
        print(f"--only: unknown check {[n for n in a.only_names if n not in CHECKS] or a.only!r}; checks: {', '.join(CHECKS)}",
              file=sys.stderr)
        return 2
    shared: dict = {}   # what the places share: the plugin's dump and navmeshes, read once
    rc = 0
    for pid in a.places:
        try:
            r = check_one(a, pid, shared)
        except Exception as e:
            if len(a.places) == 1:
                raise
            print(f"check {pid}: ERROR {type(e).__name__}: {e}", file=sys.stderr)
            r = 1
        rc = rc or r
        if r and not a.keep_going:
            break
    return rc


def check_one(a, place_id: str, shared: dict) -> int:
    """One place's check and its output, as the one-place call prints it."""
    a.place_id = place_id
    t0 = time.time()
    if a.only_names and not _plan_stands(a):
        from tools.places import refresh
        print(f"check {place_id}: the build is stale for what {', '.join(a.only_names)} read "
              f"({refresh.what(Path(a.places_dir), Path(a.out), place_id, None, 'plan changed')}); building this place only", flush=True)
        if B.main([place_id, "--places-dir", a.places_dir, "--out", a.out]):
            print(f"check {place_id}: the build failed; nothing checked", file=sys.stderr)
            return 1
        shared.clear()
    ctx = load(a.place_id, Path(a.out), shared)
    if a.reach is not None:
        print("\n".join(island_report(ctx, a.reach or None)))
        return 0
    ctx["place_dir"] = Path(a.places_dir) / a.place_id
    if a.only_names:
        return only_checks(a, ctx, t0)
    from tools.places import check_reads as CR
    shard = Path(a.out) / "shards" / a.place_id
    try:
        prev = None if getattr(a, "whole", False) else json.loads((shard / "check.json").read_text())
    except (OSError, ValueError):
        prev = None
    rec = CR.Recorder()
    ctx = rec.wrap(ctx)
    names, why = narrow(ctx, prev, shard)
    if len(names) < len(CHECKS):
        print(f"check {a.place_id}: {len(names)} of {len(CHECKS)} checks read what moved"
              + "".join(f"; {n} ({', '.join(why[n][:3])}{' ...' if len(why[n]) > 3 else ''})" for n in names), flush=True)
    run(ctx, names, rec)
    raw = {n: (ctx["raw"][n] if n in names else kept_raw(shard, n)) for n in CHECKS}
    notes = {n: (ctx["check_notes"][n] if n in names else prev["check_notes"][n]) for n in CHECKS}
    times = {n: (ctx["check_times"][n] if n in names else (prev.get("check_times") or {}).get(n, 0.0)) for n in CHECKS}
    res, accepted = apply_accepted(raw, accepted_checks(ctx))
    ctx["accepted"], ctx["check_times"] = accepted, times
    NOTES[:] = [x for n in CHECKS for x in notes[n]]
    reads = {**((prev or {}).get("reads") or {}), **CR.stamp(rec, ctx)}
    counts = ctx["dump"]["counts"]
    esp_sha = hashlib.sha256((Path(a.out) / "plugin" / B.PLUGIN).read_bytes()).hexdigest()  # which build was checked
    report = {"place_id": a.place_id, "check_s": round(time.time() - t0, 1), "check_times": times,
              "masters": ctx["dump"]["masters"], "counts": counts,
              "esp_sha256": esp_sha,
              "results": {k: {"ok": not v, "failures": v[:REPORT_MAX], "n": len(v), "accepted": accepted.get(k, []),
                              "n_accepted": len(accepted.get(k, []))} for k, v in res.items()},
              "notes": list(NOTES), "check_notes": notes, "reads": reads, "ran": names,
              "primitives": ctx.get("primitives") if "primitives" in names else (prev or {}).get("primitives"),
              "stamp": check_stamp(Path(a.places_dir) / a.place_id, shard)}
    (shard / "check.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    # the full lists, never cut, one file per check, so nothing is hidden; and before the accepted rows (the next
    # narrow run applies the place's accepted rows to a kept check's findings afresh)
    full = shard / "check_failures"
    full.mkdir(parents=True, exist_ok=True)
    for k, v in res.items():
        (full / f"{k}.txt").write_text("".join(f"{f}\n" for f in v))
        (full / f"{k}.raw.txt").write_text("".join(f"{f}\n" for f in raw.get(k, [])))
    if a.json:
        print(json.dumps(report, sort_keys=True))
    else:
        for w in WARNINGS:
            print(f"warn {w}")
        for w in NOTES:
            print(f"note {w}")
        for k, v in res.items():
            ac = ctx["accepted"].get(k, [])
            print(f"{'ok  ' if not v else 'FAIL'} {k}" + ("" if not v else f" ({len(v)})")
                  + (f" ({len(ac)} accepted)" if ac else ""))
            for f in v[:20]:
                print(f"     {f}")
            for f in ac:
                print(f"     {f}")
        from tools.places import timelog
        timelog.count("checks_green", sum(1 for v in res.values() if not v))
        timelog.count("checks", len(res))
        slow = sorted(report["check_times"].items(), key=lambda x: -x[1])[:6]
        print(f"check {a.place_id}: {sum(1 for v in res.values() if not v)}/{len(res)} green in {report['check_s']} s"
              + (f" (slowest: {', '.join(f'{n} {s} s' for n, s in slow)})" if slow else ""))
        print(handover_line(a.place_id, Path(a.places_dir)))
    return 0 if not any(res.values()) else 1


def _plan_stands(a) -> bool:
    from tools.places import refresh
    return refresh.plan_stands(Path(a.places_dir), Path(a.out), a.place_id) and (Path(a.out) / "plugin" / B.PLUGIN).exists()


def only_checks(a, ctx: dict, t0: float) -> int:
    """`check <place> --only a,b`: these checks alone on the place's current build, printed as a full check prints
    them, the accepted findings applied. Nothing is written: the check.json and its stamp are a full check's."""
    NOTES.clear()
    t1 = time.time()
    res = {n: CHECKS[n](ctx) for n in a.only_names}
    ran = round(time.time() - t1, 1)
    res, acc = apply_accepted(res, [r for r in accepted_checks(ctx) if r.get("check") in res])   # the others' rows are theirs
    for k, v in res.items():
        ac = acc.get(k, [])
        print(f"{'ok  ' if not v else 'FAIL'} {k}" + ("" if not v else f" ({len(v)})") + (f" ({len(ac)} accepted)" if ac else ""))
        for f in v[:20]:
            print(f"     {f}")
        for f in ac:
            print(f"     {f}")
    print(f"check {a.place_id} --only {','.join(a.only_names)}: {sum(1 for v in res.values() if not v)}/{len(res)} green in "
          f"{round(time.time() - t0, 1)} s, {ran} s of them the checks, the rest the load (not stamped: a full check stamps)")
    return 0 if not any(res.values()) else 1


def handover_line(pid: str, places_dir: Path = B.PLACES) -> str:
    """Whether the built check is current against the place files, by the consistency stage's own rule."""
    from tools.places import handover
    root = places_dir.resolve().parents[1]
    return handover.built_check_current(root, handover.out_root(root), pid)[1]
