"""The key of each LOD step: what that step truly reads, so a change reruns only the steps it reaches (decision 0037).

    python -m tools.newworld.world.lodkeys [--plugin out/newworld/plugin] [--preset Medium] [--lodmodels <manifest>]
                                       [--esm ArgoniaNewWorld.esm] [--world ArgoniaBlackMarsh]
        -> one JSON object {"terrain-tool": k, "terrain": k, "texgen-tool": k, "texgen": k, "dyndolod": k,
                            "proof": {"terrain": k, "texgen": k, "dyndolod": k}, "parts": {...}}

  terrain-tool  (xLODGen, the long run) reads the world's land and water: from the ESM itself the world record's
            land and water fields, every LAND record, every exterior cell's grid, water height and water type, and
            the land textures (each LTEX, and the texture sets a LTEX names: a plant's or a tree's texture set is no
            land's); the .lod file; lod-settings.json's terrain.tool; the xLODGen archive.
  terrain   (our pass over it: LODGen again with our mesh settings, the counts, the link into Data) stands on
            terrain-tool and reads lod-settings.json's terrain.post. A change there never reruns xLODGen.
  roads     (our road emphasis over the LOD32 ground textures, tools/newworld/maproads.py) stands on terrain and reads
            lod-settings.json's roads section, the road field (landcover/road.npy, roadcls.npy and the land's grid)
            and the pass's own code; "off" when roads.on is false. It runs after terrain and before collect; nothing
            else reads it. A change to any of the three reruns it alone, on the LOD32 files of the terrain output.
  texgen-tool  (TexGen, the long run) reads the bases a billboard is made for: the billboard files, the ESM's tree
            and static base records (model, bounds, flags); lod-settings.json's texgen.tool; the leaf textures we lay
            corrected (newworld/sources/flora/recolour.json), which the billboards are drawn from; the DynDOLOD and
            Resources archives.
  grass     (FasterNGIO, the grass cache DynDOLOD's grass LOD reads) the whole ESM, the places plugin, lod-settings.json's
grass section and the tool; "off" when grass.on is false. It enters dyndolod (grass LOD); texgen-tool reads grass.on
alone (billboards of the grass models); terrain neither.
texgen    (our pass: every planned billboard is there, the link into Data) stands on texgen-tool and reads
            lod-settings.json's texgen.post.
  dyndolod  (DynDOLOD) reads the whole ESM (references and bases), the rule file and billboard files, the derived
            LOD models, and stands on the other two steps' outputs (it culls object LOD under the terrain LOD and
            reads TexGen's textures): every record of the ESM bar what no LOD is made from (the teleport and map
            markers, the cells' names, the world's map box), the plan files, the LOD models' key, both other keys,
            lod-settings.json's "dyndolod" section, the preset, the DynDOLOD and Resources archives; and, in the real
            run, the places plugin's bytes (--places), whose references DynDOLOD reads after the world file's.

"proof" is each step's code key: the scripts that drive it, its settings, its tools and what writes its plan
(PROOF). `lod.sh selftest` records it on the machine for each step it ran green on the small world, and
`lod.sh stage` refuses a step whose code key is not the one recorded: the same code was never run on the small
world. A step whose code key stands is not proven again.

lod-settings.json holds each step's settings and a "rev" a change to that step's code in lod.ps1 raises when it
changes what the step writes; lod.ps1's own text is in no key, so a fix to how a window is driven reruns nothing.
The ESM is read raw (TES4 groups walked by size), so a key follows the world file, never a stamp beside it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SETTINGS = REPO / "infra/gpu-box/lod-settings.json"
TOOLS = REPO / "infra/gpu-box/lod-tools.json"
LEAVES = REPO / "newworld/sources/flora/recolour.json"
COMPRESSED = 0x00040000
WRLD_SUBS = {b"EDID", b"WNAM", b"PNAM", b"NAM2", b"NAM3", b"NAM4", b"DNAM", b"NAM0", b"NAM9", b"DATA"}  # land, water, bounds
CELL_SUBS = {b"DATA", b"XCLC", b"XCLW", b"XCWT"}  # flags (has water), grid, water height, water type
LAND_TEX = {b"LTEX", b"TXST"}  # a TXST only when a LTEX names it (TNAM)
BASES = {b"STAT", b"TREE"}
# What the map stage writes and no LOD is made from: references to Skyrim.esm's marker bases (COCMarkerHeading 000032,
# MapMarker 000010; Skyrim.esm is every plugin's first master), a cell's editor id, the world's map box.
MARKER_BASES = {0x00000032, 0x00000010}


def _subs(body: bytes):
    o, big = 0, None
    while o + 6 <= len(body):
        sig, ln = body[o:o + 4], struct.unpack_from("<H", body, o + 4)[0]
        if sig == b"XXXX":  # the next subrecord's true size
            big = struct.unpack_from("<I", body, o + 6)[0]
            o += 6 + ln
            continue
        if big is not None:
            ln, big = big, None
        yield sig, body[o + 6:o + 6 + ln]
        o += 6 + ln


def esm_parts(esm: Path) -> dict[str, str]:
    """{"terrain": h, "bases": h, "world": h, "esm": h} of one plugin file: the records each step reads, hashed in
    file order ("world": everything DynDOLOD can read; "esm": the file's own sha, for the record)."""
    hs = {"terrain": hashlib.sha256(), "bases": hashlib.sha256(), "world": hashlib.sha256(), "esm": hashlib.sha256()}

    def world(h: bytes, raw: bytes, drop: set[bytes] | None = None) -> None:
        hs["world"].update(h[:4] + h[8:16])
        if drop is None:
            hs["world"].update(body(h, raw))
            return
        for sig, d in _subs(body(h, raw)):
            if sig not in drop:
                hs["world"].update(sig + struct.pack("<I", len(d)) + d)

    def body(h: bytes, raw: bytes) -> bytes:
        return zlib.decompress(raw[4:]) if struct.unpack_from("<I", h, 8)[0] & COMPRESSED else raw

    def picked(part: str, h: bytes, raw: bytes, keep: set[bytes]) -> None:
        hs[part].update(h[:4] + h[12:16])
        for sig, d in _subs(body(h, raw)):
            if sig in keep:
                hs[part].update(sig + struct.pack("<I", len(d)) + d)

    sets: dict[int, bytes] = {}  # each texture set of the file, by form id: read by terrain LOD only as a land texture's
    named: set[int] = set()
    with open(esm, "rb") as f:
        size = f.seek(0, 2)
        f.seek(0)
        exterior = False
        while f.tell() < size:
            h = f.read(24)
            if len(h) < 24:
                break
            sig, n = h[:4], struct.unpack_from("<I", h, 4)[0]
            if sig == b"GRUP":
                label, kind = h[8:12], struct.unpack_from("<i", h, 12)[0]
                if kind == 0 and label not in (b"WRLD",) + tuple(LAND_TEX | BASES):
                    hs["world"].update(h[:12] + f.read(n - 24))  # a top group read whole: no part of it is keyed alone
                elif kind == 1:
                    exterior = True  # a world's children: its cells are exterior
                continue  # walk into the group
            raw = f.read(n)
            if sig == b"WRLD":
                world(h, raw, {b"MNAM", b"MODL", b"MODT"})  # the map's fields: its box and its cloud
            elif sig == b"CELL":
                world(h, raw, {b"EDID"})
            elif sig == b"REFR":
                name = next((d for s, d in _subs(body(h, raw)) if s == b"NAME"), b"")
                if len(name) != 4 or struct.unpack("<I", name)[0] not in MARKER_BASES:
                    world(h, raw)
            elif sig != b"TES4":
                world(h, raw)
            if sig == b"LAND":
                hs["terrain"].update(body(h, raw))
            elif sig == b"WRLD":
                picked("terrain", h, raw, WRLD_SUBS)
            elif sig == b"CELL" and exterior:
                picked("terrain", h, raw, CELL_SUBS)
            elif sig == b"LTEX":
                hs["terrain"].update(h[:4] + h[12:16] + body(h, raw))
                named.update(struct.unpack("<I", d)[0] for s, d in _subs(body(h, raw)) if s == b"TNAM" and len(d) == 4)
            elif sig == b"TXST":
                sets[struct.unpack_from("<I", h, 12)[0]] = h[:4] + h[12:16] + body(h, raw)
            elif sig in BASES:
                hs["bases"].update(h[:4] + h[8:16] + body(h, raw))  # the flags too: Has Tree LOD is one
        for fid in sorted(named & set(sets)):  # after the walk: texture sets come before land textures in a plugin
            hs["terrain"].update(sets[fid])
        f.seek(0)
        while chunk := f.read(1 << 22):
            hs["esm"].update(chunk)
    return {k: v.hexdigest() for k, v in hs.items()}


def _sha(*parts) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update((p if isinstance(p, bytes) else json.dumps(p, sort_keys=True).encode()) + b"\0")
    return h.hexdigest()[:16]


# What each step's code is: the files whose change must be run on the small world before a full run (repo paths).
DRIVERS = ("infra/gpu-box/lod.sh", "infra/gpu-box/lod.ps1", "infra/gpu-box/pscheck.ps1", "tools/newworld/world/lodkeys.py")
PLAN = ("tools/newworld/world/lodplan.py", "tools/newworld/world/lod_models.json", "tools/ArgoniaPlugin/NewWorldMap.cs")
PROOF = {"terrain": (*DRIVERS, "tools/newworld/world/mapdata.py"),
         "texgen": (*DRIVERS, *PLAN),
         "dyndolod": (*DRIVERS, *PLAN, "tools/newworld/world/lodmodels.py", "tools/newworld/niflod/niflod.cpp")}


def proof_keys(settings: dict | None = None, tools: dict | None = None, repo: Path = REPO) -> dict:
    settings = settings or json.loads(SETTINGS.read_text())
    tools = tools or {m["id"]: m["sha256"] for m in json.loads(TOOLS.read_text())["mods"]}
    grass = [settings["grass"], tools["fasterngio"]] if settings.get("grass", {}).get("on") else []
    # TexGen's grass billboards are of the grass models, whatever the density or the cache's cells: it reads grass.on alone
    tex_grass = [{"on": True}] if grass else []
    own = {"terrain": [tools["xlodgen"]], "texgen": [tools["dyndolod"], tools["dyndolod-resources"], *tex_grass],
           "dyndolod": [tools["dyndolod"], tools["dyndolod-resources"], *grass]}
    return {step: _sha("proof", step, [hashlib.sha256((repo / f).read_bytes()).hexdigest() for f in files],
                       settings[step], own[step]) for step, files in PROOF.items()}


ROAD_FIELD = ("out/newworld/landcover/road.npy", "out/newworld/landcover/roadcls.npy", "out/newworld/plugin/land/manifest.json")
ROAD_CODE = ("tools/newworld/maproads.py",)


def roads_inputs(repo: Path = REPO) -> tuple[str, str]:
    """(the road field's sha, the pass's code sha), "" for a file this tree does not hold (the key is then of nothing)."""
    def one(files):
        h = hashlib.sha256()
        for f in files:
            p = repo / f
            h.update(hashlib.sha256(p.read_bytes()).digest() if p.is_file() else b"-")
        return h.hexdigest()
    return one(ROAD_FIELD), one(ROAD_CODE)


def keys(plugin: Path, preset: str = "Medium", lodmodels: str = "", settings: dict | None = None,
         tools: dict | None = None, parts: dict | None = None, esm: str = "ArgoniaNewWorld.esm",
         world: str = "ArgoniaBlackMarsh", places: str = "", roads_inputs_: tuple[str, str] | None = None,
         leaves: dict | None = None) -> dict:
    settings = settings or json.loads(SETTINGS.read_text())
    tools = tools or {m["id"]: m["sha256"] for m in json.loads(TOOLS.read_text())["mods"]}
    parts = parts or esm_parts(plugin / esm)
    m = plugin / "map"
    # one worldspace or several, comma-separated (docs/design/worldspaces.md): each one's .lod, in the order given
    lod = hashlib.sha256(b"".join((m / "LODSettings" / f"{w}.lod").read_bytes() for w in world.split(","))).hexdigest()
    if "," not in world:   # one world: the key as it always was
        lod = hashlib.sha256((m / "LODSettings" / f"{world}.lod").read_bytes()).hexdigest()
    bills = [(f.name, hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(m.glob("DynDOLOD_SSE_TexGen_Billboards_*.txt"))]
    rules = [(f.name, hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(m.glob("DynDOLOD_SSE_*.ini"))]
    dyn = [tools["dyndolod"], tools["dyndolod-resources"]]
    places_h = __import__("tools.newworld.world.placeskey", fromlist=["world_part"]).world_part(Path(places)) if places else ""   # its world part: rooms, people and talk never
    # grass: the cache (FasterNGIO) reads the land, its textures' grass lists, the grass records and every placed
    # thing that rejects grass, so the whole ESM and the places plugin; off by lod-settings.json's grass.on, then
    # "off" and texgen and dyndolod are made without grass
    grass_on = bool(settings.get("grass", {}).get("on"))
    grass = _sha("grass", parts["world"], places_h, settings["grass"], tools["fasterngio"]) if grass_on else "off"
    # a save point inside a step: the long tool run alone, then our own pass over its output
    terrain_tool = _sha("terrain-tool", parts["terrain"], lod, settings["terrain"]["tool"], tools["xlodgen"])
    terrain = _sha("terrain", terrain_tool, settings["terrain"]["post"])
    rs = settings.get("roads")
    field, code = roads_inputs_ if roads_inputs_ is not None else roads_inputs()
    roads = _sha("roads", terrain, rs, field, code) if rs and rs.get("on") else "off"
    if leaves is None:
        leaves = json.loads(LEAVES.read_text())["textures"]
    leaves = {p: {k: v for k, v in t.items() if k != "why"} for p, t in leaves.items()}  # what the file is made of
    texgen_tool = _sha("texgen-tool", parts["bases"], bills, settings["texgen"]["tool"], dyn, leaves,
                       *([{"on": True}] if grass_on else []))  # grass billboards: the grass models; density and cells never
    texgen = _sha("texgen", texgen_tool, settings["texgen"]["post"])
    # the places plugin (the real run loads it after the world file): its whole bytes, so a places build reruns DynDOLOD
    dyn_parts = [parts["world"], bills, rules, lodmodels, terrain, texgen, settings["dyndolod"], preset, dyn]
    if places:
        dyn_parts.append(places_h)
    if grass_on:
        dyn_parts.append(grass)
    dyndolod = _sha("dyndolod", *dyn_parts)
    return {"terrain": terrain, "roads": roads, "texgen": texgen, "dyndolod": dyndolod, "grass": grass, "terrain-tool": terrain_tool, "texgen-tool": texgen_tool,
            "proof": proof_keys(settings, tools),
            "parts": {**parts, "lod": lod, "billboards": bills, "rules": rules, "lodmodels": lodmodels, "preset": preset}}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plugin", default=str(REPO / "out/newworld/plugin"))
    ap.add_argument("--preset", default="Medium")
    ap.add_argument("--lodmodels", default="", help="the derived LOD models' manifest (its key enters dyndolod's)")
    ap.add_argument("--esm", default="ArgoniaNewWorld.esm", help="the world file's name in the plugin folder")
    ap.add_argument("--world", default="ArgoniaBlackMarsh", help="the worldspace (its .lod's name), or several comma-separated")
    ap.add_argument("--places", default="", help="the built places plugin the real run loads (its bytes enter dyndolod's key)")
    a = ap.parse_args(argv)
    lm = ""
    if a.lodmodels and Path(a.lodmodels).exists():
        lm = json.loads(Path(a.lodmodels).read_text())["key"]
    print(json.dumps(keys(Path(a.plugin), a.preset, lm, esm=a.esm, world=a.world, places=a.places)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
