"""Which placed bases of the new world get LOD, and by which of Skyrim's mechanisms (nw-02 walk 5, item 4).

Skyrim draws three things beyond the loaded cells: terrain LOD, tree LOD (a billboard per tree base, drawn in the
.btt chunks) and object LOD (a base's own LOD models, merged into the .bto chunks). What gets which, measured on
DynDOLOD 3 Alpha-217 and its documentation (dyndolod.info Help/Tree-LOD, Help/TexGen-Configuration) and on the run
of 2026-11-09 (DynDOLOD_SSE_BillboardsUsed_ArgoniaBlackMarsh.txt, LODGen_SSE_Export_ArgoniaBlackMarsh.txt):
  - tree LOD is drawn for TREE bases, and STAT bases with the "Has Tree LOD" flag, that have a billboard; TexGen
    makes a billboard only for a base whose bounds reach MinTreeModelMagnitude 512 and MinTreeModelHeight 256
    (TexGen_SSE.ini) AND whose model path holds "tree". Most King of the Murkmire plants and every BM&V or KotM tree
    kept as a STAT failed one of those: 54 TREE bases (91,469 refs) and 50 STAT trees were listed ",False" or never
    considered. TexGen's override file DynDOLOD_SSE_TexGen_Billboards_<plugin>.txt forces a listed base's billboard
    (",True"), and the writer sets "Has Tree LOD" on our STAT trees (a master's static tree on an override of ours).
    At most 256 billboards a world: past that the fewest-placed get none.
  - object LOD is drawn for a STAT with LOD models (its own <model>_lod*.nif or DynDOLOD Resources' meshes\\lod\\...,
    found where DynDOLOD looks); a large log, cliff or rock (over 1,500 units) without one may be drawn by a rule naming
    its full model ("Full", no decimation) at LOD4, and LOD8 for cliffs alone, only while every LOD block stays within
    BUDGET, the triangles Tamriel's own object LOD carries per block; past it the model is heavy: it gets a derived
    LOD model (lodmodels.py: <model>_lod.nif, drawn at LOD4 by a rule naming it) with a triangle target that
    keeps every block within BUDGET, and none when no such model could be made. Skyrim's own None families
    (RockL/M/S, rock piles) and rocks under 1,500 units get none.
  - a place's pieces (the places plugin, ArgoniaNWPlaces.esp, loaded after the world file in the real LOD run) take
    object LOD by the same mechanisms: a static with LOD models of its own is found by DynDOLOD by name, as anywhere;
    a large static without (a house, a temple, a tower, a hull: bounds diagonal at least PLACE_MAGNITUDE and
    MIN_HEIGHT high) gets the full-model rule at LOD4 within the same per-block budget as the world's own, and
    also at LOD8 and LOD16 (the map draws objects from LOD16) within BUDGET[16], Tamriel's own LOD16 p90 (far_levels:
    a crowded block drops its smallest buildings' LOD16 first); a static tree, a small piece, a rock under BOULDER_MAGNITUDE and Skyrim's None families get none. A place's TREE
    bases get tree LOD when the world already billboards their base, and none otherwise (TexGen's list is the
    world's). Read from the built plugin by place_refs (--places).
  - the world map draws object LOD from LOD16 only and hides standard tree LOD: a planned tree's row carries lod16
    "billboard" (leafy: DynDOLOD's Ultra tree LOD puts a billboard at LOD16, the map shows it) or "None" (bare by
    model path or editor id: BARE_TREE; the mangrove bases are the world lane's, item 25), written as a tree rule.
  - small things get no LOD in Skyrim (grass, ground cover, herbs, ferns, small rocks: DynDOLOD's Medium preset
    rules \\rockl, \\rockm, \\rockpile None): they are drawn only inside the loaded cells, fading by the ini's
    fLODFadeOutMultObjects; nothing here changes that.

    python -m tools.newworld.world.lodplan build [--plugin out/newworld/plugin] [--lodmodels <manifest.json>]
                                                 [--places out/places/plugin/ArgoniaNWPlaces.esp]
        -> <plugin>/map/lodplan.json   per placed base: mechanism (tree, object, lodmodel, own, none) and why, with
           counts, and "lod_targets": the triangle target of each heavy model's LOD model (lodmodels.py reads it;
           a model the manifest holds at its target is planned "lodmodel")
    python -m tools.newworld.world.lodplan preflight [--plugin ...] [--lodmodels ...]
        before a LOD run: the plan against the world's build, the plan files and the profile; a FAULT line each
    python -m tools.newworld.world.lodplan coverage <lod logs dir> [--plugin ...]
        the last DynDOLOD run's read-back: per base, what it actually got, against the plan (exit 1 on a large base
        planned for LOD that got none, or a rule that matched nothing); writes <lod logs dir>/coverage.json

`ArgoniaPlugin nwmap apply` reads lodplan.json: sets the flag, writes the TexGen override file and the rules file
(both with the ESM's own form ids) beside the map files; lod.sh sends them and lod.ps1 lays them.
"""
from __future__ import annotations

import argparse
import collections
import copy
import glob
import json
import math
import re
import struct
import sys
from pathlib import Path

from tools.newworld.world import squares

REPO = Path(__file__).resolve().parents[3]
OWN_LOD = Path(__file__).with_name("lod_models.json")  # models DynDOLOD found LOD models for (measured; coverage names any it lacks)
# A derived LOD model's triangles: the share of the full model's that Skyrim's own level-0 LOD models keep (median
# of the pairs in Skyrim - Meshes, 2026-11-11: 0.137; their triangles 123 to 741), never under LOD_MIN.
LOD_RATIO, LOD_MIN, LOD_MAX = 0.137, 12, 741
MIN_MAGNITUDE = 512.0  # TexGen_SSE.ini MinTreeModelMagnitude: bounds diagonal
MIN_HEIGHT = 256.0  # TexGen_SSE.ini MinTreeModelHeight: bounds Z2
BOULDER_MAGNITUDE = 1500.0  # a rock smaller than this gets no LOD (Skyrim gives its RockL/M/S none)
BILLBOARD_TEST = 128  # TexGen bakes a billboard's alpha to 0 or 255 at 128, whatever threshold the model draws its leaves at
LEAF_KEPT_MIN = 0.5  # a billboard that keeps less of its model's leaves than this reads as a dead tree (measured on the 201 far
# models of 2026-12-23: the bare ones keep 0.09 to 0.23, every other tree 0.71 or more)
BILLBOARD_CAP = 256  # DynDOLOD: at most 256 billboards in one worldspace's tree LOD atlas
TREE_CLASSES = {"canopy_tree", "palm", "understorey", "water_plant", "seabed_plant"}
OBJECT_CLASSES = {"log", "boulder", "cliff", "road_boulder", "seabed_rock", "mushroom", "road_fence", "road_cairn",
                  "road_signpost"}
ROCK_CLASSES = {"boulder", "road_boulder", "seabed_rock"}
LOD8_CLASSES = {"cliff"}  # a full model also at LOD8: cliffs alone (DynDOLOD: LOD8/16 None for small objects)
# DynDOLOD's Medium preset rules that give a model family no LOD (Rules\DynDOLOD_SSE_Medium.ini, in its preset ini):
SKYRIM_NONE = ("\\rockl", "\\rockm", "\\rocks0", "\\rockpile", "\\icepile", "\\snowdrifts\\", "\\roadchunk", "\\hay\\")
# The triangles a full-model rule may add to one LOD block: the 90th percentile of what Tamriel's own object LOD
# carries per block (Skyrim - Meshes1.bsa, meshes\terrain\tamriel\objects: 517 LOD4 .bto p50 3,864, p90 9,327,
# max 18,141; 152 LOD8 .bto p50 6,156, p90 14,263), measured 2026-11-10.
# LOD16 measured the same way (np.percentile over the 48 LOD16 .bto of meshes/terrain/tamriel/objects/tamriel.16.*.bto in
# Skyrim - Meshes0/1.bsa, triangles of every shape, 2026-12-19; the same code reads LOD4/LOD8 back to the numbers above):
# p50 4,301, p90 14,748, max 24,508. The map draws objects at LOD16 only ([MapMenu] uLockedObjectMapLOD).
BUDGET = {4: 9327, 8: 14263, 16: 14748}
# A block with a kit-built place in it, or TOWN of a place's large buildings, carries as much as the fullest block of each level of Tamriel's (the maxima of the
# same files): a city, as Skyrim's cities are. Its merged squares (squares.py: every building and street of 2,800 units
# in one model) take CITY_SHARE of that between them, at most SQUARE_MAX triangles a square and never under SQUARE_MIN.
CITY = {4: 18141, 8: 25970, 16: 24508}
TOWN = 5
CITY_SHARE, SQUARE_MAX, SQUARE_MIN = 0.8, 600, 60
LANDMARK_FULL = 8000           # the most triangles of a landmark tree drawn by its full model (a Hist: 2,730 and 6,942; one of 38,018 is not)
# A tree whose far model has lost its leaves: at least LEAVES of the full model's surface is cut-out (leaves, needles,
# moss), under LEAVES_FAR of the far model's. Every tree's own far model is measured by it (2026-12-27: the five
# landscape\trees\cypress*_lod.nif are bark alone, 1.0 against 0.0; the cypress knees' moss is 0.16 to 0.34 and stands).
LEAVES, LEAVES_FAR = 0.5, 0.05
# A tree whose model or editor id says it has no leaves draws no billboard on the map (LOD16 None): a leafless billboard
# is a dead grey card, the "mostly bare / dead" trees of owner #131 item 31. The mangrove bases (01MANGROVE*) are the
# world lane's (item 25): never marked bare here.
# "browntwigs" is a texture's name on trees with golden leaves (gkbjungletreenew2v2, 6v2, 11), never a bare tree.
BARE_TREE = re.compile(r"leafless|leefless|dead|dry|(?<!brown)twig|trunk|stump|snag")
# A place's static gets a full-model rule from this bounds diagonal (a house, a tower, a temple, a hull; a tent, a boat,
# a post is drawn in the loaded cells only, as Skyrim's own clutter-sized architecture), and never a flora model:
PLACE_MAGNITUDE = 1024.0
# A place's building under the large-static floor (a hut, a small house, a wall run, a gate, a watchtower) reaches the
# world map too: drawn at LOD16 alone (its LOD4 and LOD8 stay the loaded cells'), by its full model when the block's
# LOD16 budget allows, else by a derived LOD model (the map is Skyrim's own bar: its cities read there, Whiterun's
# LOD16 block carries 20,323 triangles, Riften's 10,827 to 15,818: 48 Tamriel LOD16 .bto, p90 14,748).
BUILDING_MAGNITUDE, BUILDING_HEIGHT = 450.0, 100.0
BUILDING_WORDS = re.compile(r"house|hut\b|hall|tower|wall|stockade|palisade|gate|temple|dwelling|entrance|dome|longhouse|keep|"
                            r"platform|shack|lodge|inn\b|cabin|manor|castle|fort|ext_|exttower|ziggurat|pyramid|shrine|building")
NOT_BUILDING = re.compile(r"boat|ship|dock|walkway|bridge|tent|stairs|steps|clutter|rubble|marker|root|rope|post\b|"
                          r"\\trees\\|\\plants\\|flora|rock|stump|log\d|debris|mushroom|bunting|fence|banner|sign|posts")
# a place's large static of these is never drawn at LOD16 (Skyrim gives rocks, stumps and plants none)
FAR_SKIP = re.compile(r"rock|stump|debris|mushroom|root|rope|rubble|\\trees\\|\\plants\\|flora|posts")
PLACE_FLORA = ("\\trees\\", "\\plants\\", "\\vurt\\", "\\flora\\")
# A place row flagged visible_when_distant (the reference flag Skyrim.esm sets on 10,149 of the 16,494 refs whose base
# has distant LOD) is a landmark: its own reference rule, at LOD4, LOD8 and LOD16 as Skyrim's landmark LOD models are
# (HighHrothgarTower01, SBluePalace, Windhelmbridge: MNAM at levels 4, 8, 16; none at 32), within the LOD4/LOD8 budget.
VISIBLE_WHEN_DISTANT = 0x8000
HAS_DISTANT_LOD = 0x8000  # a STAT base's Has Distant LOD flag: with its LOD models (MNAM), DynDOLOD's catch-all rule draws it


def initials(file: str) -> str:
    """ForeignCopy.Initials: 'King of the Murkmire.esp' -> 'KotM'."""
    return "".join(m[0] for m in re.findall(r"[A-Z][a-z]*|[a-z]+|[0-9]+", re.sub(r"\.[^.]+$", "", file)))


def our_edid(b: dict) -> str:
    return f"ANW_{initials(b['plugin'])}_{b['edid']}" if b["copied"] else b["edid"]


def refs_per_base(plugin: Path) -> tuple[collections.Counter, dict, dict]:
    """Refs per base, its placer class, and its refs per LOD block {level: Counter((bx, by))} (a level-L block holds
    L x L cells from a multiple of L, the .lod grid's)."""
    n, cls, blocks = collections.Counter(), {}, {}
    for f in glob.glob(str(plugin / "refs" / "flora" / "cy*.jsonl")):
        with open(f) as fh:
            for ln in fh:
                r = json.loads(ln)
                n[r["base"]] += 1
                cls.setdefault(r["base"], r.get("cls"))
                cx, cy = int(r["x"] // 4096), int(r["y"] // 4096)
                b = blocks.setdefault(r["base"], {4: collections.Counter(), 8: collections.Counter(), 16: collections.Counter()})
                for lvl in (4, 8, 16):
                    b[lvl][(cx // lvl, cy // lvl)] += 1
    return n, cls, blocks


def lod_model(model: str, read) -> str | None:
    """A LOD model of the same shape where DynDOLOD looks for one by name (dyndolod.info Mod-Authors: <model>_lod_0..3
    beside it or under meshes\\lod\\), found in the NewWorld profile; None when there is none."""
    m = model.replace("/", "\\").lower()
    stem = m[:-4] if m.endswith(".nif") else m
    rest = stem.split("\\", 1)[1] if "\\" in stem else stem
    for c in (f"{stem}_lod.nif", f"{stem}_lod_0.nif", f"lod\\{rest}_lod_0.nif", f"lod\\{rest}_lod.nif", f"lod\\{stem}_lod.nif", f"lod\\{stem}_lod_0.nif"):
        if read(c) is not None:
            return c
    return None


def cut_out(model: str, read) -> float | None:
    """The share of a model's drawn surface that is alpha-cut or blended (leaves, needles, moss); None when unreadable."""
    import numpy as np
    from tools.places.assets import nifglb
    raw = read(model)
    if raw is None:
        return None
    try:
        whole = cut = 0.0
        for s in nifglb.dump(raw)["shapes"]:
            if s.get("hidden") or not s["tris"]:
                continue
            P, tri = np.asarray(s["P"], float), np.asarray(s["I"]).reshape(-1, 3)
            a = float(np.linalg.norm(np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]), axis=1).sum())
            whole += a
            cut += a if (s.get("alpha") or {}).get("flags", 0) & 0x201 else 0.0
    except Exception:  # noqa: BLE001 - a mesh nifdump cannot read is another check's finding
        return None
    return cut / whole if whole else None


_lost: dict[str, bool] = {}


def lost_leaves(model: str, read) -> bool:
    """Whether a tree's own far model is its trunk alone: the tree is then drawn by its billboard, never by that model."""
    m = model.replace("/", "\\").lower()
    if "\\trees\\" not in "\\" + m:
        return False
    if m not in _lost:
        lm = lod_model(m, read)
        full, far = (cut_out(m, read), cut_out(lm, read)) if lm else (None, None)
        _lost[m] = full is not None and far is not None and full >= LEAVES and far < LEAVES_FAR
    return _lost[m]


def triangles(model: str, read) -> int | None:
    """The full model's drawn triangles (every shape not hidden), or None when it cannot be read."""
    from tools.places.assets import nifglb
    raw = read(model)
    if raw is None:
        return None
    try:
        return sum(s["tris"] for s in nifglb.dump(raw)["shapes"] if not s.get("hidden"))
    except Exception:  # noqa: BLE001 - a mesh nifdump cannot read is a model with no count
        return None


def resolver():
    """read(model path under meshes) -> bytes | None, as the NewWorld profile has it (tools/places/assets/resolve.py)."""
    from tools.places.assets import resolve
    r = resolve.default()
    return lambda p: r.read(resolve.norm(p, "meshes"))


def tex_resolver():
    """read(texture path) -> bytes | None, as the NewWorld profile has it."""
    from tools.places.assets import resolve
    r = resolve.default()
    return lambda p: r.read(resolve.norm(p, "textures"))


def leaf_kept(model: str, read, tex, n: int = 20000) -> tuple[float, dict] | None:
    """The share of a tree's cut-out surface (leaves and twigs, by area) that its billboard keeps: (share, {texture:
    (drawn by the full model, passing BILLBOARD_TEST)}). TexGen tests alpha at BILLBOARD_TEST whatever the model's own
    threshold. None for a model with no cut-out surface or one that cannot be read."""
    import io
    import numpy as np
    from PIL import Image
    from tools.places.assets import nifglb
    raw = read(model)
    try:
        shapes = nifglb.drawable(nifglb.dump(raw)) if raw else []
    except Exception:  # noqa: BLE001 - a mesh nifdump cannot read is another check's finding
        return None
    full = far = 0.0
    by: dict = {}
    for s in shapes:
        al, t = s.get("alpha"), (s.get("tex") or [""])[0]
        if not al or not al["flags"] & 0x200 or not t or s.get("UV") is None:
            continue
        d = tex(t)
        if d is None:
            continue
        a = np.asarray(Image.open(io.BytesIO(d)).convert("RGBA").getchannel("A"))
        tri = np.asarray(s["I"]).reshape(-1, 3)
        v = s["P"][tri]
        area = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) / 2
        if area.sum() <= 0:
            continue
        rng = np.random.default_rng(0)
        k = rng.choice(len(tri), n, p=area / area.sum())
        uv = (s["UV"][tri[k]] * rng.dirichlet((1, 1, 1), n)[:, :, None]).sum(1)
        h, w = a.shape
        px = a[np.floor(uv[:, 1] * h).astype(int) % h, np.floor(uv[:, 0] * w).astype(int) % w]
        on, off = float((px > al["threshold"]).mean()), float((px >= BILLBOARD_TEST).mean())
        full, far = full + area.sum() * on, far + area.sum() * min(on, off)
        by[t.replace("/", "\\").lower()] = (round(on, 3), round(off, 3))
    return (far / full, by) if full else None


def own_lod_models() -> set[str]:
    return {m.lower() for m in json.loads(OWN_LOD.read_text())["models"]}


def classify(b: dict, refs: int, cls: str | None, own: set[str]) -> tuple[str, str]:
    o = b["obnd"]
    mag = math.dist(o[:3], o[3:])
    big = mag >= MIN_MAGNITUDE and o[5] >= MIN_HEIGHT
    model = b["model"].replace("/", "\\").lower()
    if not refs:
        return "none", "not placed"
    if model in own:
        return "own", "its own LOD models (DynDOLOD's catch-all rule)"
    if b["sig"] == "TREE" and big:
        return "tree", "TREE base at TexGen's size: billboard forced"
    if b["sig"] == "STAT" and cls in TREE_CLASSES and big:
        # ours carries the flag itself; a master's (Black Marsh.esm) gets an override of ours that carries it
        return "tree", "STAT tree at TexGen's size: Has Tree LOD set" + ("" if b["copied"] else " on our override") + ", billboard forced"
    if b["sig"] == "STAT" and any(s in "\\" + model for s in SKYRIM_NONE):
        return "none", "a model family Skyrim's own LOD rules give none (RockL/M/S, rock piles)"
    if b["sig"] == "STAT" and cls in ROCK_CLASSES and mag < BOULDER_MAGNITUDE:
        return "none", f"rock under {BOULDER_MAGNITUDE:.0f} units: no LOD, as Skyrim's RockL/M/S"
    if model.startswith("trdata\\"):
        # DynDOLOD reads a TRdata\ record path as Meshes\<the rest> (Meshes\mushrooms\x.nif), finds no file and exports
        # nothing: a rule naming the model would match no reference
        return "none", "model under TRdata\\, which DynDOLOD cannot find (it drops the folder): no object LOD"
    if b["sig"] == "STAT" and mag >= MIN_MAGNITUDE and (cls in OBJECT_CLASSES or (cls in TREE_CLASSES and o[5] >= MIN_HEIGHT)):
        return "object", "large STAT without LOD models: full model rule at LOD4" + (" and LOD8" if cls in LOD8_CLASSES else "")
    if b["sig"] == "FLOR":
        return "none", "flora (harvestable plant): no LOD in Skyrim"
    if mag >= MIN_MAGNITUDE:
        return "none", f"low ({cls}, {o[5]:.0f} units high, under TexGen's {MIN_HEIGHT:.0f}): ground cover, no LOD in Skyrim"
    return "none", f"small ({cls}, bounds {mag:.0f} units): no LOD in Skyrim, drawn in the loaded cells"


def budget(rows: list[dict], blocks: dict, tris: dict, load: dict | None = None, city: dict | None = None) -> dict:
    """Full-model rules within the per-block budget: models taken largest first; a model whose triangles times its
    refs would carry any LOD4 block (or, for an LOD8 rule, any LOD8 block) past BUDGET is heavy and gets no rule.
    A rule is per model (a mesh mask), so a model's bases are taken or refused together. Returns the triangles the
    accepted rules put in each block, {level: Counter}."""
    by_model: dict[str, list[dict]] = {}
    for r in rows:
        if r["mech"] == "object" and r.get("lod4", True) and not r.get("tree_shared"):  # those: squares_first
            by_model.setdefault(r.get("mask") or r["model"].lower(), []).append(r)  # a landmark: its own rule
    load = load if load is not None else {4: collections.Counter(), 8: collections.Counter()}   # what the squares took
    for model, rs in sorted(by_model.items(), key=lambda kv: -max(r["magnitude"] for r in kv[1])):
        t = tris.get(rs[0]["model"].lower())
        add = {lvl: collections.Counter() for lvl in (4, 8)}
        for r in rs:
            for lvl in (4, 8) if r["lod8"] else (4,):
                for k, v in blocks[r["source"]][lvl].items():
                    add[lvl][k] += v * (t or 0)
        over = [(lvl, k, load[lvl][k] + v) for lvl in add for k, v in add[lvl].items() if load[lvl][k] + v > most(lvl, k, city)]
        if t is None or over:
            why = ("its full model cannot be read" if t is None else
                   f"its full model ({t} triangles) would carry LOD{over[0][0]} block {over[0][1]} to {over[0][2]} triangles, "
                   f"past Tamriel's {most(over[0][0], over[0][1], city)}: no LOD without a LOD model of the shape")
            for r in rs:
                r["mech"], r["why"], r["lod8"], r["heavy"] = "none", why, False, t is not None
            continue
        for lvl in add:
            load[lvl].update(add[lvl])
    for r in rows:
        if r["mech"] == "object":
            r["block_peak"] = {lvl: max((load[lvl][k] for k in blocks[r["source"]].get(lvl, ())), default=0) for lvl in (4, 8)}
    return load


def by_faces(r: dict) -> bool:
    """A far model made of flat faces (squares.py) and not by collapsing edges: what a place builds, never its trees or rocks."""
    return r.get("cls") == "place" and (bool(r.get("square")) or not FAR_SKIP.search(_model(r)))


def city_blocks(rows: list[dict], blocks: dict) -> dict[int, set]:
    """The blocks of each level that hold a town: a merged square of a kit-built place, or TOWN of a place's large buildings."""
    out = {}
    for lvl in CITY:
        n = collections.Counter()
        for r in rows:
            if r.get("square") or (by_faces(r) and r["mech"] == "object" and r["magnitude"] >= PLACE_MAGNITUDE):
                for k, v in blocks[r["source"]].get(lvl, {}).items():
                    n[k] += TOWN if r.get("square") else v
        out[lvl] = {k for k, v in n.items() if v >= TOWN}
    return out


def most(lvl: int, k: tuple, city: dict[int, set] | None) -> int:
    """The triangles block `k` of a level may carry: Tamriel's fullest where a city stands, else its 90th percentile."""
    return CITY[lvl] if city and k in city[lvl] else BUDGET[lvl]


def squares_first(rows: list[dict], blocks: dict, made: dict) -> tuple[dict, dict[str, int]]:
    """Every merged square's far model at LOD4, LOD8 and LOD16 (its place's skyline and its look on the world map), before
    anything else is planned into its blocks: (the triangles they put in each block, their targets). The squares of a block
    share CITY_SHARE of it evenly; a square is one model in one place, so its target is the least of its three blocks'."""
    load = {lvl: collections.Counter() for lvl in CITY}
    n = {lvl: collections.Counter() for lvl in CITY}
    sq = [r for r in rows if r.get("square")]
    for r in sq:
        for lvl in CITY:
            n[lvl].update(blocks[r["source"]][lvl])
    targets = {}
    for r in sq:
        m = _model(r)
        t = min([SQUARE_MAX, *(int(CITY_SHARE * CITY[lvl] / n[lvl][k]) for lvl in CITY for k in blocks[r["source"]][lvl])])
        t = targets[m] = max(SQUARE_MIN, min(t, r["triangles"] or t))
        if m in made:  # used as it was made, whatever today's target
            t = made[m]["triangles"]
            r.update(mech="lodmodel", lod_model=made[m]["lod"], lod_triangles=t, lod8=True, lod16=True,
                     why=f"a kit place's merged square: its far faces {made[m]['lod']} ({t} triangles) at LOD4, LOD8 and LOD16")
        else:
            r.update(lod16=True, why=f"a kit place's merged square: far faces of {t} triangles are owed (lodmodels.py build)")
        for lvl in CITY:
            for k, v in blocks[r["source"]][lvl].items():
                load[lvl][k] += v * t
    for r in (r for r in rows if r.get("tree_shared") and r["mech"] == "object"):  # a place's Hist, drawn whole: with the squares
        for lvl in CITY if r["lod16"] else (4,):
            if lvl == 16 and r.get("state"):
                continue        # one a quest shows and hides is never drawn on the map
            for k, v in blocks[r["source"]][lvl].items():
                load[lvl][k] += v * r["triangles"]
    return load, targets


def far_levels(rows: list[dict], blocks: dict, load: dict, targets: dict, made: dict, city: dict | None = None) -> None:
    """The world map's level for a place's buildings (`_far_levels`), so that no large building is left off for another's
    detail: where a block would leave one with LOD4 alone, a large building drawn there by its full model takes a derived
    one instead, the smallest first, until every large one is on the map or none is left to lighten."""
    light: set[str] = set()
    while True:
        rs, ld, tg = copy.deepcopy((rows, load, targets))
        _far_levels(rs, blocks, ld, tg, made, city, light)
        on = [r for r in rs if r.get("cls") == "place" and not r.get("landmark") and not r.get("square") and not r.get("state")
              and r.get("triangles") and is_building(_model(r), r["magnitude"], r.get("high", 0)) and not FAR_SKIP.search(_model(r))]
        full = {k for r in on if r["mech"] in ("object", "lodmodel") and r.get("lod4", True) and r.get("lod16") is not True
                and "is owed for LOD16" not in r["why"] for k in blocks[r["source"]].get(16, {})}
        heavy = [r for r in on if r["mech"] == "object" and r.get("lod16") is True and r.get("lod4", True) and r["triangles"] > LOD_MAX
                 and _model(r) not in light and full & set(blocks[r["source"]].get(16, {}))]
        if not heavy:
            break
        light.add(_model(min(reversed(heavy), key=lambda r: r["magnitude"])))
    for r, new in zip(rows, rs):
        r.clear()
        r.update(new)
    for old, new in ((load, ld), (targets, tg)):
        old.clear()
        old.update(new)


def _far_levels(rows: list[dict], blocks: dict, load: dict, targets: dict, made: dict, city: dict | None, light: set[str]) -> None:
    """The world map's level for a place's buildings: LOD16, inside each block's BUDGET[16] beside what is already in it
    (a landmark's own three levels first). Largest first, a model's bases together (a rule is per model):
      - a large static drawn at LOD4 (the PLACE_MAGNITUDE rule) also at LOD8 and LOD16 by the same model, when no LOD8
        or LOD16 block would pass its BUDGET; else a building is drawn by a derived LOD model that fits (as below), and
        anything else keeps LOD4 alone;
      - a building under that floor, or a large one the LOD4 budget refused: at LOD16 alone, by its full model when it
        fits, else by a derived LOD model (lodmodels.py: <model>_lod.nif, LOD_RATIO of the triangles, at most LOD_MAX)
        shrunk to what the crowded block has room for (its target joins lod_targets); drawn once made, owed till then;
        a block with no room for LOD_MIN triangles a building drops that building: the smallest go first.
    Fills load[8] and load[16]; load[16] holds what is taken."""
    load.setdefault(16, collections.Counter())
    for r in rows:  # a landmark's LOD16 is its own rule, counted first; one a quest shows and hides is never drawn there
        if r.get("landmark") and not r.get("state") and r.get("lod16") and r["mech"] in ("object", "lodmodel") and not r.get("tree_shared"):
            t = r.get("lod_triangles") or r.get("triangles") or 0
            for k, v in blocks[r["source"]].get(16, {}).items():
                load[16][k] += v * t
    by_model: dict[str, list[dict]] = {}
    for r in rows:
        if r.get("cls") != "place" or r.get("landmark") or r.get("square") or not r.get("triangles"):
            continue
        if FAR_SKIP.search(_model(r)):
            continue
        if r["mech"] in ("object", "lodmodel") or (r["mech"] == "none" and r.get("heavy")):
            by_model.setdefault(_model(r), []).append(r)
    for model, rs in sorted(by_model.items(), key=lambda kv: -max(r["magnitude"] for r in kv[1])):
        full = rs[0]["triangles"]
        planned = rs[0]["mech"] == "none" and model in targets  # LOD4 by a derived model owed: the same model at LOD16
        lod4 = rs[0]["mech"] in ("object", "lodmodel") and rs[0].get("lod4", True) or planned
        if rs[0]["mech"] == "lodmodel":  # drawn at LOD4 by its derived model: the same model at LOD16
            full = rs[0]["lod_triangles"]
        elif planned:
            full = targets[model]

        def room(t: int, lvls: tuple) -> bool:
            return all(load[lvl][k] + v * t <= most(lvl, k, city) for lvl in lvls for r in rs if not (lvl == 16 and r.get("state")) for k, v in blocks[r["source"]].get(lvl, {}).items())

        def take(t: int, lvls: tuple) -> None:
            for lvl in lvls:
                for r in (r for r in rs if not (lvl == 16 and r.get("state"))):        # what a quest shows and hides is not drawn there
                    for k, v in blocks[r["source"]].get(lvl, {}).items():
                        load[lvl][k] += v * t
        lvls = (8, 16) if lod4 and rs[0]["mech"] == "object" else (16,)
        if model not in light and room(full, lvls):
            take(full, lvls)
            for r in rs:
                r["lod16"] = True
                r["lod8"] = r["lod8"] or lvls == (8, 16)
                if not lod4:
                    r.update(mech="object", lod4=False, lod8=False, heavy=False,
                             why="a place's building: its full model at LOD16 alone, for the world map")
            continue
        if lod4 and (rs[0]["mech"] != "object" or not is_building(model, rs[0]["magnitude"], rs[0].get("high", 0))):
            continue  # a drawn-at-LOD4 large static that does not fit LOD8 and LOD16 keeps LOD4 alone; a building goes on
        t0 = max(LOD_MIN, min(LOD_MAX, round(full * LOD_RATIO), full))
        t = t0
        for r in rs:
            for k, v in blocks[r["source"]].get(16, {}).items():
                t = min(t, (most(16, k, city) - load[16][k]) // max(v, 1))
        if t < LOD_MIN and lod4:
            for r in rs:
                r["why"] += f"; no room for a LOD16 model of {LOD_MIN} triangles in its block"
            continue
        if t < LOD_MIN:
            for r in rs:
                r.update(mech="none", lod4=False, lod8=False, lod16=False, heavy=True,
                         why=f"a place's building: no room for a LOD16 model of {LOD_MIN} triangles in its block (past Tamriel's {BUDGET[16]})")
            continue
        take(min(t, made[model]["triangles"]) if lod4 and model in made else t, (16,))
        targets[model] = min(targets.get(model, t), t)
        ok = model in made  # used as it was made, whatever today's target
        if lod4:  # a large building: near, as it was; on the map by a far model that fits its block
            for r in rs:
                if ok:
                    r.update(mech="lodmodel", lod_model=made[model]["lod"], lod_triangles=made[model]["triangles"], lod16=True,
                             why=f"a place's large building whose full model does not fit its LOD16 block: its derived LOD model {made[model]['lod']} ({made[model]['triangles']} triangles)")
                else:
                    r["why"] += f"; a LOD model of {targets[model]} triangles is owed for LOD16 (lodmodels.py build)"
            continue
        for r in rs:
            r.update(lod4=False, lod8=False, lod16=True, heavy=False, far16=targets[model])
            if ok:
                r.update(mech="lodmodel", lod_model=made[model]["lod"], lod_triangles=made[model]["triangles"],
                         why=f"a place's building: its derived LOD model {made[model]['lod']} ({made[model]['triangles']} triangles) at LOD16 alone, for the world map")
            else:
                r.update(mech="none", why=f"a place's building: a LOD model of {targets[model]} triangles is owed for LOD16 (lodmodels.py build)")
    for r in rows:
        if r["mech"] in ("object", "lodmodel"):
            r["block_peak"] = {lvl: max((load[lvl][k] for k in blocks[r["source"]].get(lvl, ())), default=0) for lvl in (4, 8, 16)
                               if lvl in blocks[r["source"]]}


def lod_targets(rows: list[dict], blocks: dict, load: dict, city: dict | None = None) -> dict[str, int]:
    """The triangle target of each heavy model's LOD model: Skyrim's own share of the full model (LOD_RATIO, at most
    LOD_MAX), lowered where the model's refs are dense so that every LOD4 block stays within BUDGET beside the
    full-model rules; a model that would need fewer than LOD_MIN triangles gets no target (and so no LOD)."""
    refs: dict[str, collections.Counter] = {}
    t0: dict[str, int] = {}
    for r in rows:
        if r.get("heavy"):
            m = r["model"].replace("/", "\\").lower()
            refs.setdefault(m, collections.Counter()).update(blocks[r["source"]][4])
            t0[m] = max(LOD_MIN, min(LOD_MAX, round(r["triangles"] * LOD_RATIO), r["triangles"]))
    want = collections.Counter()
    for m, c in refs.items():
        for k, v in c.items():
            want[k] += v * t0[m]
    factor = {m: 1.0 for m in refs}
    for k, v in want.items():
        room = most(4, k, city) - load[4][k]
        if v > room:
            for m, c in refs.items():
                if k in c:
                    factor[m] = min(factor[m], max(room, 0) / v)
    out = {m: int(t0[m] * factor[m]) for m in refs}
    return {m: t for m, t in sorted(out.items()) if t >= LOD_MIN}


def place_refs(esp: Path, data: Path | None = None) -> list[dict]:
    """The places plugin's enabled exterior references of statics, each with its base: {base (form key), edid, model,
    obnd, pos}. A base is the plugin's own record or the last master's that holds it (each master read where the game
    loads it from)."""
    from tools.argonia_world import esm
    from tools.navmesh import meshes
    from tools.places.assets.resolve import DATA
    data = data or DATA
    p = esm.Plugin.read(esp)
    bases: dict[str, dict] = {}

    def take(plug) -> None:
        for r in plug.records():
            if r.sig not in ("STAT", "ACTI"):
                continue
            m, o = r.zstr("MODL"), r.sub("OBND")
            if m and o and len(o) == 12:
                bases[r.key] = {"edid": r.edid, "model": m, "obnd": list(struct.unpack("<6h", o)), "sig": r.sig,
                                "distant_lod": r.sig == "STAT" and bool(r.flags & HAS_DISTANT_LOD) and bool(r.sub("MNAM"))}
    for name in p.masters:
        f = meshes.plugin_file(name, data)
        if f is not None:
            take(esm.Plugin.read(f, {"STAT", "ACTI"}))
    take(p)
    out = []
    for r in p.records("REFR"):
        d, base = r.sub("DATA"), r.ref("NAME")
        if r.flags & 0x820 or not d or len(d) < 24 or base not in bases or not any(g == 1 for g, _ in r.parents):
            continue  # deleted, disabled (a quest state's), no static, or in an interior
        landmark = bool(r.flags & VISIBLE_WHEN_DISTANT)
        if bases[base]["sig"] != "STAT" and not landmark:
            continue  # an activator gets LOD only as a landmark (a Hist that is a shrine)
        out.append({"base": base, **bases[base], "pos": list(struct.unpack_from("<3f", d)), "landmark": landmark,
                    "state": bool(r.sub("XESP")),  # shown or hidden by a quest: a far tile is fixed, so DynDOLOD draws none of them
                    "rot": list(struct.unpack_from("<3f", d, 12)), "scale": struct.unpack("<f", x)[0] if (x := r.sub("XSCL")) else 1.0,
                    "mask": f"{esp.name};{r.formid & 0xFFFFFF:08X}"})  # as DynDOLOD's docs write one: Dawnguard.esm;0000DD63
    return out


def is_building(model: str, mag: float, height: float) -> bool:
    """A place's building below the large-static floor: a building word in its model path, no boat, dock, tent, clutter or
    flora word, from BUILDING_MAGNITUDE across and BUILDING_HEIGHT high."""
    return mag >= BUILDING_MAGNITUDE and height >= BUILDING_HEIGHT and bool(BUILDING_WORDS.search(model)) \
        and not NOT_BUILDING.search("\\" + model)


def place_rows(refs: list[dict], read, own: set[str]) -> tuple[list[dict], dict]:
    """The plan's rows for a place's statics (one per base, cls "place") and their refs per LOD block, as
    refs_per_base gives the world's."""
    n, blocks, first, shown = collections.Counter(), {}, {}, set()
    for r in refs:
        src = "landmark:" + r["mask"] if r.get("landmark") else "places:" + r["base"]
        n[src] += 1
        if not r.get("state"):
            shown.add(src)
        first.setdefault(src, r)
        cx, cy = int(r["pos"][0] // 4096), int(r["pos"][1] // 4096)
        b = blocks.setdefault(src, {4: collections.Counter(), 8: collections.Counter(), 16: collections.Counter()})
        for lvl in (4, 8, 16):
            b[lvl][(cx // lvl, cy // lvl)] += 1
    rows = []
    for src, r in first.items():
        o, model = r["obnd"], r["model"].replace("/", "\\").lower()
        mag = math.dist(o[:3], o[3:])
        lm = None
        far_only = False
        mark = bool(r.get("landmark"))
        square = False
        if squares.is_carrier(model):
            mech, why = "none", "a piece's collision, never seen: its place is drawn by its merged squares"
        elif squares.is_joined(model):
            mech, why = "none", "a street's small fixed things in one model: drawn in the loaded cells only"
        elif squares.is_square(model):
            mech, why, square = "none", "a kit place's merged square", True
        elif lost_leaves(model, read):
            mech, why = "none", "a place's tree whose own far model is bare bark: the world's rule for its model draws its billboard"
        elif mark and model not in own and not (lm := lod_model(model, read)):
            mech, why = "object", "a landmark: its full model at LOD4, LOD8 and LOD16 by a rule naming the reference"
        elif model in own:
            mech, why = "own", "its own LOD models (DynDOLOD's catch-all rule)"
        elif any(s in "\\" + model for s in SKYRIM_NONE) or model.startswith("trdata\\"):
            mech, why = "none", "a model family Skyrim's own LOD rules give none, or one DynDOLOD cannot find"
        elif (lm := lod_model(model, read)):
            mech, why = "own", f"a LOD model of the same shape, {lm} (DynDOLOD's catch-all rule finds it)"
        elif any(s in "\\" + model for s in PLACE_FLORA) or "tree" in model.rsplit("\\", 1)[-1]:
            mech, why = "none", "a place's static tree or plant: no billboard planned (TexGen's list is the world's)"
        elif "rock" in model and mag < BOULDER_MAGNITUDE:
            mech, why = "none", f"rock under {BOULDER_MAGNITUDE:.0f} units: no LOD, as Skyrim's RockL/M/S"
        elif mag >= PLACE_MAGNITUDE and o[5] >= MIN_HEIGHT:
            mech, why = "object", "a place's large static without LOD models: full model rule at LOD4"
        elif is_building(model, mag, o[5]):
            mech, why = "object", "a place's building under the large-static floor: LOD16 alone, for the world map"
            far_only = True
        else:
            mech, why = "none", f"small or low (bounds {mag:.0f}, {o[5]} units high): drawn in the loaded cells only"
        row = {"edid": r["edid"], "plugin": r["base"].split(":", 1)[1], "key": r["base"], "source": src,
               "sig": r.get("sig", "STAT"), "cls": "place", "refs": n[src], "magnitude": round(mag), "model": r["model"],
               "mech": mech, "why": why, "triangles": triangles(model, read) if mech == "object" else None,
               "high": round(o[5]), "lod_model": lm, "lod8": mark and mech == "object"}
        if far_only:
            row["lod4"] = False
        if square:
            row.update(square=True, triangles=triangles(model, read))
        if src not in shown:
            row["state"] = True
        if mark:  # a base with LOD models of its own is drawn by DynDOLOD's catch-all rule; one without needs a model rule
            row.update(landmark=True, mask=r["mask"], lod16=mech == "object", distant_lod=bool(r.get("distant_lod")))
        rows.append(row)
    return rows, blocks


RUIN = re.compile(r"ruin", re.I)
HIST = re.compile(r"\\hist trees\\histtree\d")        # a Hist: the tree a place is known by


def own_on_map(rows: list[dict], blocks: dict, load: dict, city: dict | None, read) -> None:
    """A place's building with far models of its own (a kit's), which DynDOLOD's catch-all rule draws at LOD4 alone: that
    model at LOD16 too, where each block has room for it beside the squares and the Hists. Largest first; no rule of the tool's is written for it: its lines
    are given the level by the edit (farland.py)."""
    load.setdefault(16, collections.Counter())
    for r in sorted((r for r in rows if r.get("cls") == "place" and r["mech"] == "own" and not r.get("landmark")), key=lambda r: (-r["magnitude"], r["edid"])):
        m = _model(r)
        if not r.get("high", 0) >= BUILDING_HEIGHT or r["magnitude"] < BUILDING_MAGNITUDE or NOT_BUILDING.search("\\" + m) \
                or not (BUILDING_WORDS.search(m) or RUIN.search(m)):
            continue
        t = triangles(r.get("lod_model") or lod_model(m, read) or m, read) or 0
        at = blocks[r["source"]].get(16, {})
        if all(load[16][k] + v * t <= most(16, k, city) for k, v in at.items()):
            r["lod16"], r["lod_triangles"] = True, t
            for k, v in at.items():
                load[16][k] += v * t


def stand_ins(place_list: list[dict], rows: list[dict]) -> list[dict]:
    """A place's Hist, whose model trees of the forest have too: it is drawn far away and on the map as such a tree is, by its billboard and its crown. [{"ref": "<plugin>:<form id>", "as": the forest tree's editor id, "edid"}].
    One a quest shows and hides is drawn when another state of the same model stands on the same spot, so that a tree
    is there whatever the quest has done; the states share the one far form."""
    forest = {}
    for r in sorted((r for r in rows if r["mech"] == "tree" and r.get("lod16") == "billboard"), key=lambda r: (-r["refs"], r["edid"])):
        forest.setdefault(_model(r), r["edid"])
    spots = collections.defaultdict(list)
    whole = {r["source"] for r in rows if r["mech"] in ("object", "lodmodel") and r.get("lod16") is True and not r.get("state")}
    for r in place_list:
        if ("landmark:" + r["mask"] if r.get("landmark") else "places:" + r["base"]) in whole:
            continue          # drawn by its own model
        m = r["model"].replace("/", "\\").lower()
        if m in forest and HIST.search(m) and r["obnd"][5] * r["scale"] >= MIN_HEIGHT:
            spots[m, tuple(round(v) for v in r["pos"])].append(r)
    out = []
    for (m, _), rs in sorted(spots.items()):
        always = [r for r in rs if not r.get("state")]
        for r in always or (sorted(rs, key=lambda r: r["mask"])[:1] if len(rs) > 1 else []):
            plug, fid = r["mask"].split(";")
            out.append({"ref": f"{plug.lower()}:{fid[-6:].lower()}", "as": forest[m], "edid": r["edid"], "pos": [round(v, 1) for v in r["pos"]], "scale": r["scale"]})
    return out


def build_rows(plugin: Path, read=None, lodmodels: Path | None = None, places: Path | None = None) -> list[dict]:
    return _plan(plugin, read, lodmodels, places)[0]


def build(plugin: Path, read=None, lodmodels: Path | None = None, places: Path | None = None) -> dict:
    rows, targets, bases = _plan(plugin, read, lodmodels, places)
    tally = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        tally[r["mech"]][0] += 1
        tally[r["mech"]][1] += r["refs"]
    doc = {"build_id": bases["build_id"], "bases_key": bases["key"],
           "counts": {k: {"bases": v[0], "refs": v[1]} for k, v in sorted(tally.items())}, "lod_targets": targets,
           "tree_models": sorted({_model(r) for r in rows if r["mech"] == "tree"}),
           "lod_faces": sorted({_model(r) for r in rows if by_faces(r)} & targets.keys()),
           "stand_ins": bases["stand_ins"], "bases": rows}
    d = plugin / "map"
    d.mkdir(parents=True, exist_ok=True)
    (d / "lodplan.json").write_text(json.dumps(doc, indent=1))
    return doc


def _plan(plugin: Path, read=None, lodmodels: Path | None = None, places: Path | None = None,
          place_list: list[dict] | None = None) -> tuple[list[dict], dict, dict]:
    bases = json.loads((plugin / "refs" / "flora" / "bases.json").read_text())
    n, cls, blocks = refs_per_base(plugin)
    own = own_lod_models()
    lodmodels = lodmodels or plugin.parent / "lodmodels" / "manifest.json"
    read = read or resolver()
    rows, tris = [], {}
    for b in bases["bases"]:
        # a base with a texture repair is placed as our copy of it (NewWorld.cs forces the copy to carry the repair),
        # so the flag and the billboard belong to that copy, never to the master's record
        b = {**b, "copied": b["copied"] or bool(b.get("alt_textures"))}
        # a tree whose own far model is bare bark is a billboard tree like any other
        mech, why = classify(b, n[b["ref"]], cls.get(b["ref"]), own - {_model(b)} if n[b["ref"]] and lost_leaves(b["model"], read) else own)
        o = b["obnd"]
        model = b["model"].replace("/", "\\").lower()
        lm = None
        if mech == "object":
            lm = lod_model(model, read)
            if lm:
                mech, why = "own", f"a LOD model of the same shape, {lm} (DynDOLOD's catch-all rule finds it)"
            elif model not in tris:
                tris[model] = triangles(model, read)
        rows.append({"edid": our_edid(b), "plugin": "ArgoniaNewWorld.esm" if b["copied"] else b["plugin"],
                     "key": None if b["copied"] else b["key"],  # a master's own form key; ours is read from the ESM
                     "source": b["ref"], "sig": b["sig"], "cls": cls.get(b["ref"]), "refs": n[b["ref"]],
                     "magnitude": round(math.dist(o[:3], o[3:])), "model": b["model"], "mech": mech, "why": why,
                     "triangles": tris.get(model), "lod_model": lm,
                     "lod8": mech == "object" and cls.get(b["ref"]) in LOD8_CLASSES})
    if place_list is None and places is not None and places.exists():
        place_list = place_refs(places)
    if place_list:
        prow, pblocks = place_rows(place_list, read, own)
        for r in prow:
            if r["triangles"] is not None:
                tris.setdefault(r["model"].lower(), r["triangles"])
        rows += prow
        blocks.update(pblocks)
    if plugin.parent.name == SMALL_ROOT:
        probe_row(plugin, rows, blocks, tris, read)
    tree_lod16(rows)
    shared_tree_models(rows)
    made = json.loads(lodmodels.read_text())["models"] if lodmodels.exists() else {}
    city = city_blocks(rows, blocks)
    load, square_targets = squares_first(rows, blocks, made)
    load = budget(rows, blocks, tris, load, city)
    targets = {**lod_targets(rows, blocks, load, city), **square_targets}
    for r in rows:
        m = r["model"].replace("/", "\\").lower()
        if not r.get("heavy"):
            continue
        if m not in targets:
            r["why"] += f"; its refs are too dense for a LOD model of {LOD_MIN} triangles or more"
        elif m in made:  # used as it was made, whatever today's target (lodmodels.py)
            r["mech"], r["lod_model"], r["lod_triangles"] = "lodmodel", made[m]["lod"], made[m]["triangles"]
            if r.get("landmark"):  # a landmark keeps its far levels, drawn from the LOD model
                r["lod8"] = r["lod16"] = True
            r["why"] = (f"heavy full model ({r['triangles']} triangles): its derived LOD model {made[m]['lod']} "
                        f"({made[m]['triangles']} triangles) at LOD4, by a rule naming it")
            for k, v in blocks[r["source"]][4].items():
                load[4][k] += v * made[m]["triangles"]
        else:
            r["why"] += f"; a LOD model of {targets[m]} triangles is owed (lodmodels.py build)"
    for r in rows:
        if r["mech"] == "lodmodel":
            r["block_peak"] = {4: max((load[4][k] for k in blocks[r["source"]][4]), default=0)}
            over = [k for k in blocks[r["source"]][4] if load[4][k] > most(4, k, city)]
            if over:
                raise ValueError(f"{r['edid']}: LOD4 block at {load[4][over[0]]} triangles with its LOD model, past {most(4, over[0], city)}")
    own_on_map(rows, blocks, load, city, read)      # first: these have one far model each, and the others may be made to fit
    far_levels(rows, blocks, load, targets, made, city)
    trees = [r for r in rows if r["mech"] == "tree"]
    if len(trees) > BILLBOARD_CAP:  # the atlas holds 256: the most-placed keep theirs
        trees.sort(key=lambda r: -r["refs"])
        for r in trees[BILLBOARD_CAP:]:
            r["mech"], r["why"] = "none", f"past the {BILLBOARD_CAP}-billboard atlas (fewer refs than the {BILLBOARD_CAP} kept)"
    return rows, targets, {**bases, "stand_ins": stand_ins(place_list or [], rows)}


def worlds(plugin: Path) -> list[str]:
    """The worldspaces the world file holds, as lod.sh passes them to the tools: the mainland, then each isle
    (worldspaces.json beside the file, docs/design/worldspaces.md); the mainland alone while the file is one world."""
    p = plugin / "worldspaces.json"
    if p.exists():
        plan = json.loads(p.read_text())
        if plan.get("split", True):
            return [plan["mainland"]["edid"]] + [s["edid"] for s in plan.get("isles", [])]
    from tools.newworld.world import mapdata
    return [mapdata.WORLD]


def read_back(logs: Path, names: list[str] | None = None) -> tuple[dict, dict, set[str]]:
    """The last DynDOLOD run over every worldspace: billboard found per base editor id (found in any world), the LOD4
    model of each object-LOD base editor id, and the full models whose LOD models it used (a model whose LOD rows
    name *_lod*.nif)."""
    bb = {}
    for f in _logfiles(logs, "DynDOLOD_SSE_BillboardsUsed", names):
        for ln in f.read_text(errors="replace").splitlines():
            m = re.match(r"(\S+) \[(\w+):(\w+)\] Billboard (found|not found)", ln)
            if m:
                bb[m[1].lower()] = bb.get(m[1].lower(), False) or m[4] == "found"
    obj, own = {}, set()
    for f in _logfiles(logs, "LODGen_SSE_Export", names):
        for ln in f.read_text(errors="replace").splitlines():
            p = ln.split("\t")
            if len(p) == 17 and "\\lodgen\\" not in p[13].lower():
                obj.setdefault(p[9].lower(), re.sub(r"^meshes\\", "", p[13].lower()))
                if any("_lod" in x.lower() for x in p[13:16]):
                    own.add(re.sub(r"^meshes\\", "", p[12].lower()))
    return bb, obj, own


def drawn(logs: Path) -> int:
    """The billboards the object tiles are drawn with, written as DynDOLOD's own list of billboards used
    (DynDOLOD_SSE_BillboardsUsed_<world>.txt), one a base: with Ultra on, the tool writes none, and one left by an earlier
    run would pass for this one's. From each world's LODGen export (a tree's rows name its billboard) and the sizes TexGen
    gave the billboards (billboards.tsv, lod.ps1 list)."""
    size = {}
    f = logs / "billboards.tsv"
    for ln in f.read_text(errors="replace").splitlines() if f.exists() else ():
        p = ln.lower().split("\t")
        if len(p) == 3 and p[1] and p[2]:
            size[p[0]] = f"{float(p[1]):.1f}x{float(p[2]):.1f}"
    n = 0
    for e in sorted(logs.glob("LODGen_SSE_Export_*.txt")):
        refs, tex = collections.Counter(), {}
        for ln in e.read_text(errors="replace").splitlines():
            p = ln.split("\t")
            t = next((x.lower() for x in p[13:16] if "\\lodgen\\" in x.lower() and x.lower().endswith(".dds")), None) if len(p) == 17 else None
            if t:
                refs[p[9]] += 1
                tex[p[9]] = t
        out = [f"{b} [{'TREE' if 'argonianwplaces.esp' in tex[b] else 'STAT'}:{tex[b][-12:-4].upper()}] Billboard found {tex[b]} "
               f"X {size.get(tex[b], '0.0x0.0')} {v}" for b, v in sorted(refs.items())]
        (logs / e.name.replace("LODGen_SSE_Export", "DynDOLOD_SSE_BillboardsUsed")).write_text("".join(x + "\n" for x in out))
        n += len(out)
    print(f"billboards drawn in the object tiles: {n} bases, {len(size)} billboards made")
    return 0 if n else 1


def _logfiles(logs: Path, stem: str, names: list[str] | None = None) -> list[Path]:
    """The run's <stem>_<world>.txt, one per worldspace: those named (each must exist: a missing one is read as
    empty, so its bases count as got none), or every one the folder holds."""
    if names:
        return [logs / f"{stem}_{w}.txt" for w in names if (logs / f"{stem}_{w}.txt").exists()]
    return sorted(logs.glob(f"{stem}_*.txt"))


def model_extent(model: str, read) -> tuple[float, float] | None:
    """A model's drawn shapes' bounds in the root's space as (width = the XY diagonal, height), None if unreadable."""
    import numpy as np
    from tools.places.assets import nifglb
    raw = read(model)
    if raw is None:
        return None
    try:
        P = []
        for s in nifglb.dump(raw)["shapes"]:
            if s.get("hidden") or not s["verts"]:
                continue
            m = np.asarray(s["m"], np.float64).reshape(3, 4)
            P.append(np.asarray(s["P"], np.float64) @ m[:, :3].T + m[:, 3])
    except Exception:  # noqa: BLE001 - a mesh nifdump cannot read has no extent
        return None
    if not P:
        return None
    e = np.ptp(np.concatenate(P), axis=0)
    return float(math.hypot(e[0], e[1])), float(e[2])


# A billboard's size against its full model's (width: the XY diagonal; TexGen draws the widest view, so it falls
# between the narrow side and the diagonal): measured on the run of 2026-11-11, 162 billboards whose stem is the
# model's own: height 0.60 to 0.96 of the model's (a sprawling driftwood tree whose lowest branch cards are bare
# is cut short), width 0.38 to 1.60. Outside these the far form is another shape.
BILLBOARD_H, BILLBOARD_W = (0.55, 1.4), (0.3, 1.75)
OWN_AXIS = (0.7, 1.4)  # a base's own LOD model against its full model, each axis (measured 0.82 to 1.01)


def far_form(plan: dict, logs: Path, read=None, extent=model_extent, names: list[str] | None = None) -> tuple[list[str], list[str]]:
    """The far form each placed base is drawn with, against its full model: (stale, faults).
    stale: a billboard drawn for a base the plan no longer draws as a tree (taken away or replanned since the LOD
    run: a fresh tree LOD alone mends it). faults: a billboard made from another model (its file stem is not the
    model's), or of another size (BILLBOARD_H/W); a base's own LOD model of another size (OWN_AXIS)."""
    read = read or resolver()
    rows: dict[str, dict] = {}
    for r in plan["bases"]:  # a place's copy of a world tree shares its edid: the world's tree row is the one drawn
        if r["edid"].lower() not in rows or r["mech"] == "tree":
            rows[r["edid"].lower()] = r
    stale, faults, seen = [], [], set()
    lines = [ln for f in _logfiles(logs, "DynDOLOD_SSE_BillboardsUsed", names) for ln in f.read_text(errors="replace").splitlines()]
    for ln in lines:
        if ln in seen:  # a tree on the mainland and an isle is listed by each world's run
            continue
        seen.add(ln)
        m = re.match(r"(\S+) \[(\w+):(\w+)\] Billboard found (.+?\.dds) \w+ ([\d.]+)x([\d.]+)", ln)
        if not m:
            continue
        r = rows.get(m[1].lower())
        if r is None and m[2] == "TREE" and "\\argonianewworld.esm\\" not in m[4].lower():
            continue  # a place's tree (a TREE base the places carry): TexGen gives it its own billboard, as Skyrim's
        if r is None or r["mech"] != "tree" or not r["refs"]:
            stale.append(f"{m[1]}: a billboard is drawn, the plan has {'no such base' if r is None else str(r['refs']) + ' refs, ' + r['mech']}")
            continue
        stem = m[4].replace("/", "\\").rsplit("\\", 1)[-1].rsplit("_", 1)[0].lower()
        mstem = r["model"].replace("/", "\\").rsplit("\\", 1)[-1].lower().removesuffix(".nif")
        if stem != mstem:
            faults.append(f"{m[1]}: its billboard {m[4]} is of another model than {r['model']}")
            continue
        ext = extent(r["model"], read)
        if ext is None:
            continue  # preflight names a model that is not in the profile
        w, h = float(m[5]) / max(ext[0], 1.0), float(m[6]) / max(ext[1], 1.0)
        if not (BILLBOARD_H[0] <= h <= BILLBOARD_H[1] and BILLBOARD_W[0] <= w <= BILLBOARD_W[1]):
            faults.append(f"{m[1]}: billboard {m[5]}x{m[6]} against its model's width {ext[0]:.0f}, height {ext[1]:.0f}")
    for r in plan["bases"]:
        if r["mech"] != "own" or not r["refs"] or r.get("cls") == "place":
            continue  # a place's piece is drawn with the LOD model its own mod ships, whatever its shape
        lm = lod_model(r["model"], read)
        full, far = extent(r["model"], read), (extent(lm, read) if lm else None)
        if full is None or far is None:
            continue
        for name, a, b in (("width", far[0], full[0]), ("height", far[1], full[1])):
            if not OWN_AXIS[0] <= a / max(b, 1.0) <= OWN_AXIS[1]:
                faults.append(f"{r['edid']}: its LOD model {lm} {name} {a:.0f} against the full model's {b:.0f}")
    return stale, faults


def coverage(plugin: Path, logs: Path, read=None) -> int:
    plan = json.loads((plugin / "map" / "lodplan.json").read_text())
    names = worlds(plugin)
    # each worldspace's run read back: a world without its lists got no tree or object LOD at all
    absent = []
    for w in names:
        have = [f"{stem}_{w}.txt" for stem in ("DynDOLOD_SSE_BillboardsUsed", "LODGen_SSE_Export") if (logs / f"{stem}_{w}.txt").exists()]
        nb = sum(1 for f in have if f.startswith("DynDOLOD") for ln in (logs / f).read_text(errors="replace").splitlines() if "Billboard found" in ln)
        nr = sum(1 for f in have if f.startswith("LODGen") for ln in (logs / f).read_text(errors="replace").splitlines() if len(ln.split("\t")) == 17)
        print(f"{w}: {nb} billboards found, {nr} object LOD rows")
        if len(have) < 2 or not nb or not nr:
            absent.append(w)
            print(f"  FAIL {w}: DynDOLOD's lists of it are missing or empty (its tree and object LOD were not made or not fetched)")
    stale, far = far_form(plan, logs, read, names=names)
    print(f"far forms: {len(stale)} stale billboards (a fresh tree LOD mends them), {len(far)} far forms unlike their model")
    for x in stale[:40]:
        print("  FAIL stale:", x)
    for x in far[:40]:
        print("  FAIL far form:", x)
    bb, obj, own = read_back(logs, names)
    counted = collections.Counter()  # refs drawn a base, all worlds together (drawn, above)
    for f in _logfiles(logs, "DynDOLOD_SSE_BillboardsUsed", names):
        for m in re.finditer(r"^(\S+) \[\S+ Billboard found .+? X \S+ (\d+)$", f.read_text(errors="replace"), re.M):
            counted[m[1].lower()] += int(m[2])
    got = collections.Counter()
    miss = []
    for r in plan["bases"]:
        e = r["edid"].lower()
        have = "tree" if bb.get(e) else ("object" if e in obj else "none")
        got[(r["mech"], have)] += r["refs"]
        if r.get("state"):
            continue  # its things are shown by a quest's state: no far form is drawn of them
        if r.get("lod4") is False:
            continue  # drawn at LOD16 alone: the LOD4 lists do not hold it (the map read-back owns it)
        if r["mech"] in ("tree", "object", "lodmodel", "own") and have == "none" and r["refs"]:
            miss.append(f"{r['edid']} ({r['refs']} refs) planned {r['mech']}, got none")
        elif r["mech"] == "tree" and have != "tree":
            miss.append(f"{r['edid']} ({r['refs']} refs) planned a tree billboard, got {have}")
        elif r["mech"] == "tree" and counted and counted[e] < 0.9 * r["refs"]:
            miss.append(f"{r['edid']} ({r['refs']} refs) planned a tree billboard, drawn for {counted[e]}")
        elif r["mech"] in ("object", "lodmodel") and obj.get(e) and obj[e] != _model(r) and stranger(r["model"], obj[e]):
            miss.append(f"{r['edid']} ({r['refs']} refs) drawn as another mod's {obj[e]}")
        elif r["mech"] == "lodmodel" and obj.get(e) != r["lod_model"].lower() and not obj.get(e, "").startswith("lod\\"):
            miss.append(f"{r['edid']} ({r['refs']} refs) planned its LOD model {r['lod_model']}, drawn from {obj.get(e)}")
    # every rule of ours matched references: each model a rule names is the LOD4 model of some base
    rules = collections.Counter()
    for r in plan["bases"]:
        if r["mech"] in ("object", "lodmodel") and not r.get("landmark") and r.get("lod4") is not False:
            rules[r["model"].replace("/", "\\").lower()] += r["edid"].lower() in obj
    dead = sorted(m for m, v in rules.items() if not v)
    unlisted = sorted(own - own_lod_models() - {r["model"].replace("/", "\\").lower() for r in plan["bases"] if r["mech"] == "lodmodel"})
    (logs / "coverage.json").write_text(json.dumps({"own_lod_models": sorted(own), "planned_vs_got_refs":
                                                    {f"{a}->{b}": v for (a, b), v in sorted(got.items())}, "missing": miss,
                                                    "rules": len(rules), "rules_without_refs": dead,
                                                    "own_lod_models_not_listed": unlisted,
                                                    "stale_billboards": stale, "far_forms_unlike": far}, indent=1))
    for (a, b), v in sorted(got.items()):
        print(f"planned {a:8} got {b:6}: {v} refs")
    print(f"billboards: {sum(1 for r in plan['bases'] if r['mech'] == 'tree' and bb.get(r['edid'].lower()))} of "
          f"{sum(1 for r in plan['bases'] if r['mech'] == 'tree')} planned; rules that matched references: {len(rules) - len(dead)} of {len(rules)}")
    for m in dead:
        print("  FAIL rule matched no reference:", m)
    for m in unlisted:  # drawn from LOD models of its own, better than the plan's full model: the list is owed the row
        print(f"  note: DynDOLOD found LOD models of {m}; add it to {OWN_LOD.name}")
    print(f"large bases planned for LOD that got none: {len(miss)}")
    for m in miss[:40]:
        print("  FAIL", m)
    return 1 if miss or dead or stale or far or absent else 0


def _model(r: dict) -> str:
    return r["model"].replace("/", "\\").lower()


def carried(r: dict) -> bool:
    """A landmark drawn by its reference rule whose base has no LOD models of its own: its model needs a model rule."""
    return bool(r.get("mask")) and r["mech"] in ("object", "lodmodel") and not r.get("distant_lod")


SMALL_ROOT = "newworld-small"   # the small world's build folder (tools/newworld/small ROOT)
PROBE_EDID = "ANW_LodProbeLandmark"
PROBE_REF = 0x000804           # its reference's form id (NewWorldMap.cs IdProbeRef; idspace.py `lod-probe`)


def probe_row(plugin: Path, rows: list[dict], blocks: dict, tris: dict, read) -> None:
    """The small world's LOD probe: a landmark as a place makes one, a static whose model is the most-placed billboarded
    TREE's, its one reference flagged Visible When Distant 256 units beside one of those trees (NewWorldMap.cs Probe
    makes the base and the reference). The self-test's coverage then proves both sides: the landmark gets its far model
    and the trees of its model keep their billboards. The province's plan never holds it."""
    trees = sorted((r for r in rows if r["mech"] == "tree" and r.get("sig") == "TREE" and r["refs"]),
                   key=lambda r: (-r["refs"], r["edid"]))
    tree = next((r for r in trees if triangles(_model(r), read)), None)
    if tree is None:
        raise ValueError("the small world places no billboarded TREE whose model can be read: no LOD probe")
    at = None
    for f in sorted(glob.glob(str(plugin / "refs" / "flora" / "cy*.jsonl"))):
        with open(f) as fh:
            for ln in fh:
                r = json.loads(ln)
                if r["base"] == tree["source"] and (at is None or r["fid"] < at["fid"]):
                    at = r
    if at is None:
        raise ValueError(f"the probe's tree {tree['edid']} has no reference in the flora shards")
    t = triangles(_model(tree), read)
    tris.setdefault(_model(tree), t)
    x, y = at["x"] + 256.0, at["y"]
    cx, cy = int(x // 4096), int(y // 4096)
    blocks["probe:landmark"] = {lvl: collections.Counter({(cx // lvl, cy // lvl): 1}) for lvl in (4, 8, 16)}
    obnd = next(list(b["obnd"]) for b in json.loads((plugin / "refs" / "flora" / "bases.json").read_text())["bases"]
                if b["ref"] == tree["source"])
    more_probes(plugin, rows, blocks, read, (x, y))
    rows.append({"edid": PROBE_EDID, "plugin": "ArgoniaNewWorld.esm", "key": None, "source": "probe:landmark",
                 "sig": "STAT", "cls": "place", "refs": 1, "magnitude": round(math.dist(obnd[:3], obnd[3:])),
                 "model": tree["model"], "mech": "object", "triangles": t, "lod_model": None, "lod8": True,
                 "why": "the small world's LOD probe: a landmark sharing a billboarded tree's model",
                 "landmark": True, "mask": f"ArgoniaNewWorld.esm;{PROBE_REF:08X}", "lod16": True,
                 "probe": {"base": PROBE_REF - 1, "flags": VISIBLE_WHEN_DISTANT, "obnd": obnd, "tree": tree["edid"],
                           "refs": [{"fid": PROBE_REF, "pos": [x, y, at["z"]], "scale": 1.0}]}})


# What the block does not hold and the far landscape is judged by: the mangroves, each at the scale the province places
# it at (medians of its flora refs, 2026-12-27), and a merged square of a kit-built city.
MANGROVES = {"01MANGROVE": ("11FE76", 3.0), "01MANGROVE2": ("11FE77", 8.0), "01MANGROVE3": ("11FE78", 3.0), "01MANGROVE4": ("11FE79", 10.0)}
MANGROVE_MODEL = {"01MANGROVE": 2, "01MANGROVE2": 3, "01MANGROVE3": 8, "01MANGROVE4": 9}
EACH = 4                       # refs of each mangrove
SQUARE_EDID, SQUARE_MODEL, SQUARE_IDS = "ANW_LodProbeSquare", "Argonia\\Gideon\\blocks\\gideon_m2_m1.nif", (0x000805, 0x000806)
MANGROVE_REF = 0x000810        # the first mangrove's form id, one after another


def more_probes(plugin: Path, rows: list[dict], blocks: dict, read, by: tuple[float, float]) -> None:
    """The small world's mangroves and city square: the mangroves on the spots of its own trees nearest the landmark (each a
    spread from the last), the square on the pad of its place. Without the models nothing is added and it is said."""
    def put(src: str, at: list) -> None:
        b = blocks[src] = {lvl: collections.Counter() for lvl in (4, 8, 16)}
        for x, y, *_ in at:
            for lvl in b:
                b[lvl][(int(x // 4096) // lvl, int(y // 4096) // lvl)] += 1
    stand = {r["source"] for r in rows if r["mech"] == "tree"}
    spots = []
    for f in sorted(glob.glob(str(plugin / "refs" / "flora" / "cy*.jsonl"))):
        with open(f) as fh:
            spots += [(t["x"], t["y"], t["z"]) for t in map(json.loads, fh) if t["base"] in stand]
    spots.sort(key=lambda t: math.dist(t[:2], by))
    taken: list[tuple] = []
    for t in spots:
        if len(taken) < EACH * len(MANGROVES) and all(math.dist(t[:2], u[:2]) > 1500 for u in taken):
            taken.append(t)
    for i, (edid, (key, scale)) in enumerate(MANGROVES.items()):
        model = f"landscape\\trees\\mangrovereachtree0gkb{MANGROVE_MODEL[edid]}.nif"
        ext = raw_bounds(model, read)
        at = taken[i::len(MANGROVES)][:EACH]
        if ext is None or not at:
            print(f"lodplan: no probe of {edid}: {'its model is not in the profile' if ext is None else 'no tree to stand beside'}")
            continue
        src = f"probe:{edid}"
        put(src, at)
        rows.append({"edid": edid, "plugin": "Black Marsh.esm", "key": f"{key}:Black Marsh.esm", "source": src, "sig": "STAT",
                     "cls": "canopy_tree", "refs": len(at), "magnitude": round(math.dist(ext[:3], ext[3:])), "model": model,
                     "mech": "tree", "triangles": None, "lod_model": None, "lod8": False,
                     "why": "the small world's LOD probe: a mangrove, billboard forced",
                     "probe": {"base": None, "flags": 0, "refs": [{"fid": MANGROVE_REF + i * EACH + j, "pos": [x, y, z], "scale": scale}
                                                                 for j, (x, y, z) in enumerate(at)]}})
    pads = plugin / "map" / "teleports.json"
    ext = raw_bounds(SQUARE_MODEL, read)
    pad = next((t for t in json.loads(pads.read_text())["teleports"] if t["kind"] == "place"), None) if pads.exists() else None
    if ext is None or pad is None:
        print("lodplan: no probe of a city square: " + ("its model is not in the profile" if ext is None else "the block has no place's pad"))
        return
    at = [pad["x"] + 3000.0, pad["y"], pad["ground"] + 40.0]
    put("probe:square", [at])
    rows.append({"edid": SQUARE_EDID, "plugin": "ArgoniaNewWorld.esm", "key": None, "source": "probe:square", "sig": "STAT",
                 "cls": "place", "refs": 1, "magnitude": round(math.dist(ext[:3], ext[3:])), "model": SQUARE_MODEL, "mech": "none",
                 "square": True, "triangles": triangles(SQUARE_MODEL, read), "lod_model": None, "lod8": False,
                 "why": "the small world's LOD probe: a kit place's merged square",
                 "probe": {"base": SQUARE_IDS[0], "flags": 0, "obnd": ext, "refs": [{"fid": SQUARE_IDS[1], "pos": at, "scale": 1.0}]}})


def raw_bounds(model: str, read) -> list[int] | None:
    """The bounds of a model's drawn shapes as an OBND holds them, None when it cannot be read."""
    import numpy as np
    from tools.places.assets import nifglb
    raw = read(model) if read else None
    if raw is None:
        return None
    P = [np.asarray(s["P"], float) @ (m := np.asarray(s["m"], float).reshape(3, 4))[:, :3].T + m[:, 3]
         for s in nifglb.dump(raw)["shapes"] if not s.get("hidden") and s["verts"]]
    if not P:
        return None
    P = np.concatenate(P)
    return [int(v) for v in (*np.floor(P.min(0)), *np.ceil(P.max(0)))]


def is_bare(r: dict) -> bool:
    """A tree with no leaves by its model path or editor id; the mangrove bases (01MANGROVE*) are the world lane's."""
    if r["edid"].lower().startswith("01mangrove"):
        return False
    return bool(BARE_TREE.search(_model(r)) or BARE_TREE.search(r["edid"].lower()))


SEA_BED = "seabed_plant"   # the class of kelp (newworld/sources/flora/families.json)


def tree_lod16(rows: list[dict]) -> None:
    """What each planned tree's model draws on the world map (LOD16): "billboard" when leafy, "None" when bare. One rule is
    per model, so a model is bare when any of its trees is. A plant of the sea bed stands under the water the map draws: none."""
    bare = {_model(r) for r in rows if r["mech"] == "tree" and (is_bare(r) or r.get("cls") == SEA_BED)}
    for r in rows:
        if r["mech"] == "tree":
            r["lod16"] = "None" if _model(r) in bare else "billboard"
            if r["edid"].lower().startswith("01mangrove"):
                r["world_lane_owns"] = "item 25: the mangrove bases' look"


def shared_tree_models(rows: list[dict]) -> None:
    """A landmark whose model is also a tree's of the forest (a place's Hist). A rule naming the model draws every base of it,
    the trees too; and an LOD model of it, which DynDOLOD finds by name for both, leaves the trees with no far form at all.
    So the trees of such a model have no rule of their own: they take DynDOLOD's one rule for every tree (the mask "tree"),
    written above the model's rule, which then draws the statics alone, by the full model (NewWorldMap.cs; proven on the small
    world, 2026-12-27: 84 trees with their billboards and the landmark whole). A model over LANDMARK_FULL is left without."""
    trees = {_model(r) for r in rows if r["mech"] == "tree"}
    shared = {_model(r) for r in rows if carried(r) and _model(r) in trees}
    for r in rows:
        if _model(r) not in shared or r["mech"] == "tree" or r.get("cls") != "place":
            continue
        if not r.get("triangles") or r["triangles"] > LANDMARK_FULL:
            r.update(mech="none", lod8=False, lod16=False, heavy=False, tree_shared=True,
                     why=f"a place's tree whose model is also a billboarded tree's: its full model ({r.get('triangles')} triangles) is "
                     f"over {LANDMARK_FULL}, and an LOD model would leave the trees without a far form")
        else:
            far = bool(r.get("landmark"))
            r.update(mech="object", lod8=far, lod16=far, heavy=False, tree_shared=True,
                     why="a place's tree whose model is also a billboarded tree's: its full model, by a rule under the one for all trees")


TREE_RULE = "tree"  # the mask of every tree no rule above it names (dyndolod.info Help/Mesh-Mask-Reference-Rules)


def ruled_trees(rows: list[dict]) -> dict[str, str]:
    """The masks of the trees' rules, each with its map level: a model's own, or the one for all trees where a place's static
    shares the model."""
    shared = {_model(r) for r in rows if r.get("tree_shared") and r["mech"] == "object"}
    out = {_model(r): r["lod16"] for r in rows if r["mech"] == "tree" and _model(r) not in shared}
    return {**out, TREE_RULE: "billboard"} if shared else out


def rule_masks(rows: list[dict]) -> dict[str, dict]:
    """The rule file's masks, each with the row it draws: one per planned object or LOD-model model, one per landmark's
    reference, and each landmark's model (DynDOLOD applies a reference rule only over the model rule that drew the
    reference's base: a base with no LOD models of its own and no model rule is passed over, reference rules and all)."""
    want = {(r.get("mask") or _model(r)).lower(): r for r in rows if r["mech"] in ("object", "lodmodel")}
    for r in rows:
        if carried(r):
            want.setdefault(_model(r), r)
    return want


def reference_rule_faults(rows: list[dict], masks: list[str], places: Path | None = None) -> list[str]:
    """Each reference rule of the file draws a reference DynDOLOD will apply it to: its plugin is the places plugin
    (the one that adds the reference, as DynDOLOD reads "<plugin>;<form id>"), its form id is a planned landmark's,
    and a model rule for that landmark's model lies in the file (the base drawn first, the reference rule over it)."""
    faults, marks = [], {r["mask"].lower(): r for r in rows if r.get("mask")}
    models = {m.lower() for m in masks if ";" not in m}
    for m in (m for m in masks if ";" in m):
        plugin = m.split(";", 1)[0]
        if places is not None and plugin.lower() != places.name.lower():
            faults.append(f"the reference rule {m} names {plugin}, not the places plugin {places.name} that adds its reference")
        r = marks.get(m.lower())
        if r is None:
            faults.append(f"the reference rule {m} names no planned landmark (lod.sh map)")
        elif carried(r) and _model(r) not in models:
            faults.append(f"the reference rule {m} ({r['edid']}) has no model rule for {_model(r)}: DynDOLOD passes its base over")
    return faults


def bare_billboards(trees: list[dict], read, tex) -> list[str]:
    """The planned trees whose billboards would lose their leaves (leaf_kept under LEAF_KEPT_MIN), one line a model."""
    out, by = [], collections.defaultdict(list)
    for r in trees:
        by[_model(r)].append(r["edid"])
    for m, names in sorted(by.items()):
        k = leaf_kept(m, read, tex)
        if k and k[0] < LEAF_KEPT_MIN:
            faint = ", ".join(f"{t} ({a:.0%} of it drawn, {b:.0%} over {BILLBOARD_TEST})" for t, (a, b) in k[1].items() if b < LEAF_KEPT_MIN * a)
            out.append(f"{', '.join(names)}: its billboard keeps {k[0]:.0%} of the leaves of {m}: {faint}; give the texture an "
                       "alpha_test row in newworld/sources/flora/recolour.json, then stack.py stage and push")
    return out


def lod_names() -> list[str]:
    """Every LOD model of the profile, loose or in an archive, by its path under Data."""
    from tools.places.assets import resolve
    r = resolve.default()
    names = set(r.loose)
    for _, a in r.archives():
        names |= {k.replace("/", "\\").lower() for k in a.files}
    return sorted(n for n in names if re.search(r"_lod(_\d)?\.nif$", n))


def _paired(names: list[str], ignore: str | None) -> dict[str, list[str]]:
    """File name of a full model -> the LOD models DynDOLOD pairs with it: by that name alone, whatever the folder, but for
    `ignore`, its IgnoreLODMesh (parts of a path; None: the settings as they stand)."""
    if ignore is None:
        ignore = json.loads((REPO / "infra/gpu-box/lod-settings.json").read_text())["dyndolod"]["ini"]["IgnoreLODMesh"]
    parts = [x.strip().lower() for x in ignore.split(",") if x.strip()]
    by = collections.defaultdict(list)
    for n in names:
        if not any(x in "\\" + n for x in parts):
            by[re.sub(r"(_[0-9a-f]{8})?(passthru)?_lod(_\d)?\.nif$", "", n.rsplit("\\", 1)[-1])].append(n)
    return by


def stranger(model: str, far: str) -> bool:
    """Is the far model `far` another building's than `model`'s, of the same file name by chance? One of the same building
    shares a folder name with it, written alike or longer (architecture\\solitude\\farms and lod\\solitude; dungeons\\ship and
    lod\\ships)."""
    a, b = ([p for p in m.replace("/", "\\").lower().split("\\")[:-1] if p not in ("meshes", "lod", "architecture")] for m in (model, far))
    return not any(x.startswith(y) or y.startswith(x) for x in a for y in b)


def stranger_faults(rows: list[dict], names: list[str], ignore: str | None = None) -> list[str]:
    """The planned large statics DynDOLOD would draw with another building's far model (Helstrom's mud dome towers in Raven
    Rock's, 2026-12-28)."""
    by = _paired(names, ignore)
    return [f"{e} would be drawn far off as another mod's {f} (lod-settings.json, dyndolod.ini.IgnoreLODMesh)"
            for e, m in sorted({(r["edid"], _model(r)) for r in rows if r["mech"] in ("object", "lodmodel") and r["refs"]})
            for f in by.get(m.rsplit("\\", 1)[-1].removesuffix(".nif"), [])[:1] if stranger(m, f)]


def tree_lod_faults(trees: list[dict], names: list[str], ignore: str | None = None) -> list[str]:
    """The planned trees whose model has an LOD model DynDOLOD would find: with Ultra on it then exports nothing for them, at
    any level, whatever their rule (small world, 2026-12-27). It pairs the two by file name alone, whatever the folder.
    `ignore` is its IgnoreLODMesh, parts of a path."""
    by = _paired(names, ignore)
    return [f"the tree {m} has an LOD model ({by[k][0]}): it would have no far form (lod-settings.json, dyndolod.ini.IgnoreLODMesh)"
            for m in sorted({_model(r) for r in trees}) if (k := m.rsplit("\\", 1)[-1].removesuffix(".nif")) in by]


def preflight(plugin: Path, lodmodels: Path, read=None, places: Path | None = None, tex=None, names: list[str] | None = None) -> int:
    """Before a LOD run: the plan is this world build's, the plan files hold what it plans, every planned model (and
    LOD model) is there to be read. One FAULT line per fault; exit 1 on any."""
    faults = []
    m = plugin / "map"
    plan = json.loads((m / "lodplan.json").read_text())
    for name, f in (("land", plugin / "land" / "manifest.json"), ("bases", plugin / "refs" / "flora" / "bases.json")):
        bid = json.loads(f.read_text())["build_id"]
        if bid != plan["build_id"]:
            faults.append(f"lodplan.json is of build {plan['build_id']}, the {name} of {bid} (lod.sh map)")
    if json.loads(json.dumps(build_rows(plugin, read, lodmodels, places))) != plan["bases"]:
        faults.append("lodplan.json is not what the plan builds to now (refs, bases or LOD models changed: lod.sh map)")
    rows = plan["bases"]
    trees = [r for r in rows if r["mech"] == "tree"]
    bill = [ln for f in m.glob("DynDOLOD_SSE_TexGen_Billboards_*.txt") for ln in f.read_text().splitlines() if ln.strip()]
    if len(bill) != len(trees) or {ln.rsplit(";", 1)[1].split(",")[0] for ln in bill} != {r["edid"] for r in trees}:
        faults.append(f"the billboard files list {len(bill)} bases, the plan {len(trees)} trees (lod.sh map)")
    if len(trees) > BILLBOARD_CAP:
        faults.append(f"{len(trees)} billboards planned, over the atlas's {BILLBOARD_CAP}")
    ini = m / "DynDOLOD_SSE_argonianewworldesm.ini"
    rules = [ln.split("=", 1)[1] for ln in ini.read_text().splitlines() if ln.startswith("LODGen")] if ini.exists() else []
    # each rule names a model, or a landmark's own reference (its mask); a tree's model has the rule of its billboard
    want = rule_masks(rows)
    leaf = ruled_trees(rows)
    if {x.split(",")[0].lower() for x in rules} != set(want) | set(leaf):
        faults.append(f"the rule file names {len(rules)} models, the plan {len(set(want) | set(leaf))} (lod.sh map)")
    for x in rules:
        m16 = leaf.get(x.split(",")[0].lower())
        if m16 and x.split(",")[1:4] != ["Billboard1", "Billboard1", "Billboard1" if m16 == "billboard" else "None"]:
            faults.append(f"the rule of the tree {x.split(',')[0]} is {','.join(x.split(',')[1:4])}: the plan draws {m16} on the map (lod.sh map)")
    rules = [x for x in rules if x.split(",")[0].lower() not in leaf]
    for x in rules:
        r = want.get(x.split(",")[0].lower())
        if r and any(v.startswith("Level") for v in x.split(",")[1:4]) != (r["mech"] == "lodmodel"):
            faults.append(f"the rule of {x.split(',')[0]} does not draw what the plan says ({r['mech']})")
    faults += reference_rule_faults(rows, [x.split(",")[0] for x in rules], places)
    read = read or resolver()
    # the kinds of tree the small world lacks are proven here: each has its rule and its billboard's place in the list
    # (above), its model, its leaves, and no LOD model in the billboard's way
    faults += bare_billboards(trees, read, tex or tex_resolver())
    names = lod_names() if names is None else names
    faults += tree_lod_faults(trees, names) + stranger_faults(rows, names)
    made = json.loads(lodmodels.read_text())["models"] if lodmodels.exists() else {}
    names = collections.defaultdict(set)
    for r in rows:
        if r["refs"]:
            names[r["model"].replace("/", "\\").lower().rsplit("\\", 1)[-1]].add(r["model"].replace("/", "\\").lower())
    for r in rows:
        if r["mech"] in ("tree", "object", "lodmodel", "own") and read(r["model"]) is None:
            faults.append(f"{r['edid']}: its model {r['model']} is not in the profile")
        if r["mech"] == "lodmodel":
            k = r["model"].replace("/", "\\").lower()
            f = lodmodels.parent / "meshes" / Path(*r["lod_model"].split("\\"))
            if k not in made or not f.exists():
                faults.append(f"{r['edid']}: its LOD model {r['lod_model']} is not built (lod.sh models)")
            if len(names[k.rsplit("\\", 1)[-1]]) > 1:  # DynDOLOD pairs a LOD model with a full model by file name
                faults.append(f"{r['edid']}: another placed model shares the file name of {k}; its LOD model would serve both")
    for f in faults:
        print("FAULT", f)
    print(f"plan: {len(trees)} billboards, {len(rules)} rules ({sum(1 for r in want.values() if r['mech'] == 'lodmodel')} LOD models), "
          f"{sum(1 for r in rows if r['mech'] == 'own')} bases with LOD models of their own; {len(faults)} faults")
    return 1 if faults else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("build", "coverage", "drawn", "preflight"))
    ap.add_argument("logs", nargs="?")
    ap.add_argument("--plugin", default=str(REPO / "out/newworld/plugin"))
    ap.add_argument("--lodmodels", default=None, help="the derived LOD models' manifest (default: beside the plugin folder)")
    ap.add_argument("--places", default="", help="the built places plugin, whose statics are planned too (the real run)")
    a = ap.parse_args(argv)
    lm = Path(a.lodmodels) if a.lodmodels else Path(a.plugin).parent / "lodmodels" / "manifest.json"
    if a.cmd == "build":
        doc = build(Path(a.plugin), lodmodels=lm, places=Path(a.places) if a.places else None)
        print(json.dumps(doc["counts"]))
        return 0
    if a.cmd == "drawn":
        return drawn(Path(a.logs))
    if a.cmd == "preflight":
        return preflight(Path(a.plugin), lm, places=Path(a.places) if a.places else None)
    return coverage(Path(a.plugin), Path(a.logs))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
