"""Whether the world map will show its trees, its buildings and its roads: the laid far files the map draws, read back.

    python -m tools.newworld.world.mapcheck <folder> --logs <lod logs> [--plugin ...] [--places ArgoniaNWPlaces.esp]
        [--world ArgoniaBlackMarsh] [--roads]
    <folder> holds the laid Data's meshes/terrain/<world>/objects/<world>.16.*.bto and textures/terrain/<world>/<world>.32.*.dds

The map draws the ground at LOD32 and objects at LOD16, and never the tree LOD (.btt): a tree, a building or a road that is
not in these files is not on the map, whatever stands at LOD4. Each is looked for where it stands in the world:
  trees      in every LOD16 block, up to SAMPLE of its leafy trees (lodplan.json lod16 "billboard"): the opposite corners
             of the tree's billboard about its spot
  kinds      of every leafy kind of tree the plan has placed, up to SAMPLE of its trees wherever they stand: its billboard's
             corners, wearing that kind's own billboard texture (its place in the atlas); the count of each kind is
             written to <logs>/map-kinds.txt
  buildings  every reference of a place the plan draws at LOD16: vertices of the block inside its model's bounds, more than
             the trees over it could leave
  roads      every LOD32 texture a road crosses: the texels a road covers standing out from the ground beside them
Exit 1 when a block of trees, a leafy kind, a place's building or a crossed texture has nothing to show.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
CELL, SPAN = 4096.0, 16
SAMPLE = 40
TREES = 0.8         # the least share of a block's sampled trees that stand in it
KIND = 0.5          # the least share of a kind's sampled trees that stand with their billboard: under it the kind is missing
FEW = 3             # a block of fewer leafy trees than this is only counted
DARK, PALE = 0.85, 1.5   # a road reads when its texels are this dark or this pale against the ground beside them (Skyrim's own is
                         # 0.75 of pale tundra; on our dark ground 0.6 could not be seen in the game and 2.2 is plain)
DARK_GROUND = 60 / 255   # ground darker than this shows no dark line


def block(x: float, y: float) -> tuple[int, int]:
    return tuple(int(v // CELL) // SPAN * SPAN for v in (x, y))


def tiles(folder: Path, world: str) -> dict[tuple[int, int], Path]:
    out = {}
    for f in folder.rglob("*.bto"):
        if m := re.fullmatch(rf"{re.escape(world)}\.16\.(-?\d+)\.(-?\d+)\.bto", f.name, re.I):
            out[int(m[1]), int(m[2])] = f
    return out


def leafy(plugin: Path) -> dict[tuple[int, int], list[dict]]:
    """The placed references of every planned leafy tree, by LOD16 block; the small world's probes among them."""
    from tools.newworld.world import lodplan
    plan = json.loads((plugin / "map" / "lodplan.json").read_text())["bases"]
    rows = {r["source"]: r for r in plan if r["mech"] == "tree" and r.get("lod16") == "billboard" and r.get("cls") != lodplan.SEA_BED}
    d = plugin / "patch" / "flora"
    d = d if any(d.glob("cy*.jsonl")) else plugin / "refs" / "flora"
    by = collections.defaultdict(list)
    for f in sorted(d.glob("cy*.jsonl")):
        with open(f) as fh:
            for r in map(json.loads, fh):
                if r["base"] in rows:
                    by[block(r["x"], r["y"])].append({"edid": rows[r["base"]]["edid"], "x": r["x"], "y": r["y"], "z": r["z"],
                                                              "rot": r.get("rot") or [r.get("rx", 0), r.get("ry", 0), r.get("rz", 0)], "scale": r["scale"]})
    for r in rows.values():
        for p in (r.get("probe") or {}).get("refs", ()):
            by[block(*p["pos"][:2])].append({"edid": r["edid"], "x": p["pos"][0], "y": p["pos"][1], "z": p["pos"][2], "scale": p["scale"]})
    return by


def drawn_from(folder: Path) -> dict[str, str]:
    """base -> the model its level-16 form is made from, of every world's export: DynDOLOD draws a building with a far model of
    its own where one is held (Skyrim's farmhouse: 37 triangles for 6,716)."""
    from tools.newworld.world import farland
    out = {}
    for f in sorted(folder.glob("LODGen_SSE_Export_*.txt")):
        for r in farland.read_export(f)[1]:
            if len(r) > 15 and r[15].lower().endswith(".nif"):
                out.setdefault(r[9].lower(), farland.norm(r[15]).removeprefix("meshes\\"))
    return out


def buildings(plugin: Path, places: Path | None, drawn: dict[str, str] | None = None) -> list[dict]:
    """Every reference the plan draws at LOD16 as a place's building: its block, its spot, the middle and reach of its bounds."""
    from tools.newworld.world import lodplan
    plan = json.loads((plugin / "map" / "lodplan.json").read_text())["bases"]
    rows = {r["source"]: r for r in plan if r.get("cls") == "place" and r.get("lod16") is True and r["mech"] in ("object", "lodmodel")}
    got = []
    for r in lodplan.place_refs(places) if places else []:
        if r.get("state"):
            continue              # shown by a quest's state: no far form
        if (row := rows.get("landmark:" + r["mask"] if r.get("landmark") else "places:" + r["base"])):
            got.append((row, r["pos"], [v * r.get("scale", 1.0) for v in r["obnd"]]))
    for row in rows.values():
        for p in (row.get("probe") or {}).get("refs", ()):
            got.append((row, p["pos"], row["probe"]["obnd"]))
    held = plugin.parent / "lodmodels" / "manifest.json"
    ours = {m["lod"].lower(): m["triangles"] for m in json.loads(held.read_text())["models"].values()} if held.exists() else {}
    read, tris = lodplan.resolver() if drawn else None, {}
    for e in {w["edid"].lower() for w, _, _ in got} & (drawn or {}).keys():
        m = drawn[e]
        tris[e] = ours.get(m) or lodplan.triangles(m, read)
    return [{"edid": w["edid"], "model": w["model"], "tris": tris.get(w["edid"].lower()) or w.get("lod_triangles") or w.get("triangles") or 0, "at": tuple(p[:2]), "z": p[2],
             "off": math.hypot((o[0] + o[3]) / 2, (o[1] + o[4]) / 2), "reach": math.dist(o[:2], o[3:5]) / 2, "low": o[2], "high": o[5]}
            for w, p, o in got]


def trees_fault(by: dict, tile: dict, width: dict[str, float]) -> list[str]:
    from tools.newworld.world import farheight
    faults, seen, tried, few = [], 0, 0, 0
    for k, refs in sorted(by.items()):
        refs = [r for r in refs if r["edid"].lower() in width]
        if len(refs) < FEW:
            few += len(refs)
            continue
        pick = [refs[i] for i in np.linspace(0, len(refs) - 1, min(SAMPLE, len(refs))).astype(int)]
        V = farheight.bto(tile[k].read_bytes()) if k in tile else np.zeros((0, 3))
        n = sum(farheight.quad_bottom(V, r, width[r["edid"].lower()]) is not None for r in pick) if len(V) else 0
        seen, tried = seen + n, tried + len(pick)
        if n < TREES * len(pick):
            faults.append(f"the map's block {k} shows {n} of {len(pick)} leafy trees looked for ({len(refs)} stand there)")
    if not tried:
        faults.append("no leafy tree was looked for: no plan of them, or no billboard found for any")
    print(f"map trees: {seen} of {tried} leafy trees looked for stand in the map's own files ({len(by)} blocks; {few} in blocks of under {FEW})")
    return faults


def shapes(raw: bytes) -> list[tuple[np.ndarray, np.ndarray, str]]:
    """(vertices in the world's space, their UVs, diffuse texture) of each shape of an object LOD file."""
    from tools.places.assets import nifglb
    out = []
    for s in nifglb.dump(raw)["shapes"]:
        if s["verts"] and s.get("UV") is not None:
            m = np.asarray(s["m"], float).reshape(3, 4)
            out.append((np.asarray(s["P"], float) @ m[:, :3].T + m[:, 3], np.asarray(s["UV"], float).reshape(-1, 2), _tex((s.get("tex") or [""])[0])))
    return out


def _tex(p: str) -> str:
    p = p.replace("/", "\\").lower()
    return p if p.startswith("textures\\") or not p else "textures\\" + p


def billboards(logs: Path) -> dict[str, str]:
    """base -> its billboard texture, of every world of the run (lodplan.py drawn)."""
    return {m[1].lower(): _tex(m[2]) for f in sorted(logs.glob("DynDOLOD_SSE_BillboardsUsed_*.txt"))
            for m in re.finditer(r"^(\S+) \[\w+:\w+\] Billboard found (.+?\.dds) ", f.read_text(errors="replace"), re.M)}


def atlas(logs: Path, world: str) -> dict[str, tuple[str, float, float, float, float]]:
    """texture -> (atlas, its corner and far corner there as UVs), from the atlas list DynDOLOD wrote for LODGen."""
    out = {}
    f = logs / f"LODGen_SSE_ObjectAtlasMap_{world}.txt"
    for ln in f.read_text(errors="replace").splitlines() if f.exists() else ():
        p = ln.split("\t")
        if len(p) >= 8:
            w, h, x, y, W, H = (float(v) for v in (*p[1:5], *p[6:8]))
            out[_tex(p[0])] = (_tex(p[5]), x / W, y / H, (x + w) / W, (y + h) / H)
    return out


def wears(ref: dict, width: float, tex: str, held: list, at: dict) -> tuple[bool, bool]:
    """(the ref's billboard stands in the block, it wears its own texture)."""
    from tools.newworld.world import farheight
    stands = False
    where, u0, v0, u1, v1 = at.get(tex, (tex, 0.0, 0.0, 1.0, 1.0))
    for V, UV, t in held:
        hit = farheight.corners(V, ref, width)[0]
        stands |= bool(len(hit))
        uv = UV[hit]
        if t == where and ((uv >= (u0 - 0.002, v0 - 0.002)) & (uv <= (u1 + 0.002, v1 + 0.002))).all(1).any():
            return True, True
    return stands, False


def kinds_fault(by: dict, tile: dict, width: dict[str, float], tex: dict[str, str], at: dict, out: Path | None) -> list[str]:
    kind = collections.defaultdict(list)
    for k, refs in by.items():
        for r in refs:
            kind[r["edid"]].append((k, r))
    pick = {e: [v[i] for i in np.linspace(0, len(v) - 1, min(SAMPLE, len(v))).astype(int)] for e, v in kind.items()}
    want = collections.defaultdict(list)
    for e, v in pick.items():
        for k, r in v:
            want[k].append(r)
    stand, worn = collections.Counter(), collections.Counter()
    for k, refs in want.items():
        held = shapes(tile[k].read_bytes()) if k in tile else []
        for r in refs:
            e = r["edid"].lower()
            if e in width and e in tex:
                a, b = wears(r, width[e], tex[e], held, at)
                stand[r["edid"]] += a
                worn[r["edid"]] += b
    faults, rows = [], ["kind\tplaced\tlooked for\tstand\twear their billboard"]
    for e, v in sorted(kind.items(), key=lambda x: -len(x[1])):
        n = len(pick[e])
        rows.append(f"{e}\t{len(v)}\t{n}\t{stand[e]}\t{worn[e]}")
        if worn[e] < KIND * n:
            faults.append(f"the leafy tree {e} ({len(v)} placed) is not on the map: of {n} looked for, {stand[e]} stand in the LOD16 blocks and {worn[e]} wear its billboard")
    if out:
        out.write_text("\n".join(rows) + "\n")
    print(f"map kinds: {len(kind) - len(faults)} of {len(kind)} leafy kinds of tree stand on the map with their own billboard")
    return faults


def crowned(ref: dict, kind: dict, held: list) -> bool:
    """Does the ref's crown stand in the tile where the ref stands (held: a tree of the corners of each shape that wears the
    crowns' texture)?"""
    from tools.navmesh import pose
    R = pose.rotation(*(ref.get("rot") or (0.0, 0.0, 0.0)))
    P = np.asarray(kind["points"][:kind["roof"]], float) * ref["scale"] @ R.T + (ref["x"], ref["y"], ref["z"])
    return any((V.query(P)[0] < 8).mean() > 0.5 for V in held)


def crowns_fault(by: dict, tile: dict, made: Path, out: Path | None) -> list[str]:
    """Every leafy tree of the map wears its crown (maptrees.py), never crossed cards: of all of them by the export the tiles
    were made from, and of each block and each kind by a sample found in the tiles themselves."""
    from scipy.spatial import cKDTree

    from tools.newworld.world import farland, maptrees
    kinds = json.loads((made / "crowns" / "crowns.json").read_text())["kinds"]
    faults, crossed = [], collections.Counter()
    for f in sorted((made / "export").glob("LODGen_SSE_Export_*.txt")):
        crossed.update(r[9] for r in farland.read_export(f)[1] if maptrees.crossed(r))
    faults += [f"the leafy tree {e} ({n} placed) wears crossed cards on the map (lod.sh edit --crowns)" for e, n in crossed.most_common()]
    kind = collections.defaultdict(list)
    want = collections.defaultdict(dict)
    for k, refs in by.items():
        for i in np.linspace(0, len(refs) - 1, min(SAMPLE, len(refs))).astype(int):
            want[k][int(i)] = refs[i]
        for i, r in enumerate(refs):
            kind[r["edid"]].append((k, i, r))
    block_pick = {k: list(v) for k, v in want.items()}
    pick = {e: [v[i] for i in np.linspace(0, len(v) - 1, min(SAMPLE, len(v))).astype(int)] for e, v in kind.items()}
    for v in pick.values():
        for k, i, r in v:
            want[k][i] = r
    stand = {}
    for k, refs in want.items():
        held = [cKDTree(V) for V, _, t in (shapes(tile[k].read_bytes()) if k in tile else ()) if t == maptrees.TEXTURE]
        for i, r in refs.items():
            c = kinds.get(r["edid"].lower())
            stand[k, i] = bool(c) and crowned(r, c, held)
        n = sum(stand[k, i] for i in block_pick[k])
        if n < TREES * len(block_pick[k]):
            faults.append(f"the map's block {k}: {n} of {len(block_pick[k])} trees looked for stand there in their crowns")
    rows = ["kind\tplaced\tlooked for\tstand in their crown"]
    for e, v in sorted(pick.items(), key=lambda x: -len(kind[x[0]])):
        n = sum(stand[k, i] for k, i, _ in v)
        rows.append(f"{e}\t{len(kind[e])}\t{len(v)}\t{n}")
        if n < KIND * len(v):
            faults.append(f"the leafy tree {e} ({len(kind[e])} placed) is not on the map in its crown: {n} of {len(v)} looked for")
    if out:
        out.write_text("\n".join(rows) + "\n")
    print(f"map trees: {sum(stand.values())} of {len(stand)} looked for stand in their crowns, {len(kind)} kinds; {sum(crossed.values())} wear crossed cards")
    return faults


def buildings_fault(rows: list[dict], tile: dict) -> list[str]:
    from tools.newworld.world import farheight
    faults, held, seen = [], {}, 0
    for r in rows:
        k = block(*r["at"])
        if k not in held:
            held[k] = farheight.bto(tile[k].read_bytes()) if k in tile else np.zeros((0, 3))
        V = held[k]
        near = np.hypot(V[:, 0] - r["at"][0], V[:, 1] - r["at"][1]) <= r["off"] + r["reach"] + 50
        near &= (V[:, 2] >= r["z"] + r["low"] - 100) & (V[:, 2] <= r["z"] + r["high"] + 100)
        want = max(4, int(0.2 * r["tris"]))
        if near.sum() >= want:
            seen += 1
        else:
            faults.append(f"{r['edid']} ({r['model']}) at {r['at'][0]:.0f}, {r['at'][1]:.0f}: {int(near.sum())} vertices in the map's block {k}, {want} or more wanted")
    print(f"map buildings: {seen} of {len(rows)} stand in the map's own files")
    return faults


def road_tone(rgb: np.ndarray, cover: np.ndarray) -> tuple[int, float, float] | None:
    """(texels, luminance against the ground beside them, that ground's luminance) of a texture's road texels, None when it has too few to judge."""
    from tools.newworld import maproads
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    road, ground = cover > 0.5, (maproads.box(cover, 1) < 0.02).astype(float)
    den = maproads.box(ground, 3)
    ok = road & (den > 0.1)
    if ok.sum() < 20:
        return None
    beside = (maproads.box(lum * ground, 3) / np.maximum(den, 1e-6))[ok]
    return int(ok.sum()), float(np.median(lum[ok] / np.maximum(beside, 1e-3))), float(np.median(beside))


def road_reads(tone: float, beside: float) -> bool:
    return tone >= PALE or (tone <= DARK and beside >= DARK_GROUND)


def roads_fault(folder: Path, world: str) -> list[str]:
    from tools.newworld import maproads
    grid = json.loads((maproads.NW / "plugin/land/manifest.json").read_text())["grid"]
    road, cls = (np.load(maproads.NW / "landcover" / f, mmap_mode="r") for f in ("road.npy", "roadcls.npy"))
    faults, tones = [], []
    for p, tx, ty in maproads.textures(folder, world):
        rgb = maproads.read_dds(p)
        t = road_tone(rgb, maproads.cover_for(road, cls, grid, tx, ty, rgb.shape[0]))
        if t is None:
            continue
        tones.append(t[1])
        if not road_reads(*t[1:]):
            faults.append(f"{p.name}: its roads are {t[1]:.2f} of the ground beside them ({t[0]} texels, ground {t[2]:.2f}): they cannot be seen on the map (at least {PALE}, or at most {DARK} on light ground)")
    if not tones:
        faults.append("no LOD32 texture with a road in it was found")
    else:
        print(f"map roads: {len(tones)} textures with roads, their tone {np.median(tones):.2f} of the ground beside ({min(tones):.2f} to {max(tones):.2f})")
    return faults


def main(argv: list[str]) -> int:
    from tools.newworld.world import farheight
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--logs", type=Path, required=True)
    ap.add_argument("--plugin", type=Path, default=REPO / "out/newworld/plugin")
    ap.add_argument("--places", default="")
    ap.add_argument("--world", default="ArgoniaBlackMarsh")
    ap.add_argument("--made", type=Path, default=None, help="the made far landscape's record (farland.py): its crowns and its export")
    ap.add_argument("--roads", action="store_true", help="the roads too (the small world has no road field)")
    a = ap.parse_args(argv)
    tile = tiles(a.folder, a.world)
    trees, width = leafy(a.plugin), farheight.widths(a.logs)
    if a.made and (a.made / "crowns" / "crowns.json").exists():
        faults = crowns_fault(trees, tile, a.made, a.logs / "map-kinds.txt")
    else:                         # the make's own state: billboards, whose crowns are the edit owed next
        faults = trees_fault(trees, tile, width)
        faults += kinds_fault(trees, tile, width, billboards(a.logs), atlas(a.logs, a.world), a.logs / "map-kinds.txt")
        if a.made and (a.made / "made.json").exists():
            faults.append("the map's trees wear crossed cards: lod.sh edit --crowns is owed")
    held = a.made / "export" if a.made and (a.made / "export").exists() else a.logs
    faults += buildings_fault(buildings(a.plugin, Path(a.places) if a.places else None, drawn_from(held)), tile)
    faults += roads_fault(a.folder, a.world) if a.roads else []
    for f in faults[:40]:
        print("  FAIL", f)
    print(f"world map: {len(tile)} LOD16 blocks read, {len(faults)} faults")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
