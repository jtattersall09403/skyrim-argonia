"""Whether the world map will show its trees, its buildings and its roads: the laid far files the map draws, read back.

    python -m tools.newworld.world.mapcheck <folder> --logs <lod logs> [--plugin ...] [--places ArgoniaNWPlaces.esp]
        [--world ArgoniaBlackMarsh] [--roads]
    <folder> holds the laid Data's meshes/terrain/<world>/objects/<world>.16.*.bto and textures/terrain/<world>/<world>.32.*.dds

The map draws the ground at LOD32 and objects at LOD16, and never the tree LOD (.btt): a tree, a building or a road that is
not in these files is not on the map, whatever stands at LOD4. Each is looked for where it stands in the world:
  trees      in every LOD16 block, up to SAMPLE of its leafy trees (lodplan.json lod16 "billboard"): the opposite corners
             of the tree's billboard about its spot
  buildings  every reference of a place the plan draws at LOD16: vertices of the block inside its model's bounds, more than
             the trees over it could leave
  roads      every LOD32 texture a road crosses: the texels a road covers darker than the ground beside them
Exit 1 when a block of trees, a place's building or a crossed texture has nothing to show.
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
FEW = 3             # a block of fewer leafy trees than this is only counted
DARK = 0.85         # a road's texels against the ground beside them, luminance: Skyrim's own is 0.75, ours is made at 0.6


def block(x: float, y: float) -> tuple[int, int]:
    return tuple(int(v // CELL) // SPAN * SPAN for v in (x, y))


def tiles(folder: Path, world: str) -> dict[tuple[int, int], Path]:
    out = {}
    for f in folder.rglob("*.bto"):
        if m := re.fullmatch(rf"{re.escape(world)}\.16\.(-?\d+)\.(-?\d+)\.bto", f.name, re.I):
            out[int(m[1]), int(m[2])] = f
    return out


def leafy(plugin: Path, inside=None) -> dict[tuple[int, int], list[dict]]:
    """The placed references of every planned leafy tree, by LOD16 block; the small world's probes among them."""
    plan = json.loads((plugin / "map" / "lodplan.json").read_text())["bases"]
    rows = {r["source"]: r for r in plan if r["mech"] == "tree" and r.get("lod16") == "billboard"}
    d = plugin / "patch" / "flora"
    d = d if any(d.glob("cy*.jsonl")) else plugin / "refs" / "flora"
    by = collections.defaultdict(list)
    for f in sorted(d.glob("cy*.jsonl")):
        with open(f) as fh:
            for r in map(json.loads, fh):
                if r["base"] in rows:
                    by[block(r["x"], r["y"])].append({"edid": rows[r["base"]]["edid"], "x": r["x"], "y": r["y"], "scale": r["scale"]})
    for r in rows.values():
        for p in (r.get("probe") or {}).get("refs", ()):
            by[block(*p["pos"][:2])].append({"edid": r["edid"], "x": p["pos"][0], "y": p["pos"][1], "scale": p["scale"]})
    return by


def buildings(plugin: Path, places: Path | None) -> list[dict]:
    """Every reference the plan draws at LOD16 as a place's building: its block, its spot, the middle and reach of its bounds."""
    from tools.newworld.world import lodplan
    plan = json.loads((plugin / "map" / "lodplan.json").read_text())["bases"]
    rows = {r["source"]: r for r in plan if r.get("cls") == "place" and r.get("lod16") is True and r["mech"] in ("object", "lodmodel")}
    got = []
    for r in lodplan.place_refs(places) if places else []:
        if (row := rows.get("landmark:" + r["mask"] if r.get("landmark") else "places:" + r["base"])):
            got.append((row, r["pos"], r["obnd"]))
    for row in rows.values():
        for p in (row.get("probe") or {}).get("refs", ()):
            got.append((row, p["pos"], row["probe"]["obnd"]))
    return [{"edid": w["edid"], "model": w["model"], "tris": w.get("lod_triangles") or w.get("triangles") or 0, "at": tuple(p[:2]), "z": p[2],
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


def road_tone(rgb: np.ndarray, cover: np.ndarray) -> tuple[int, float] | None:
    """(texels, luminance against the ground beside them) of a texture's road texels, None when it has too few to judge."""
    from tools.newworld import maproads
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    road, ground = cover > 0.5, (maproads.box(cover, 1) < 0.02).astype(float)
    den = maproads.box(ground, 3)
    ok = road & (den > 0.1)
    if ok.sum() < 20:
        return None
    beside = (maproads.box(lum * ground, 3) / np.maximum(den, 1e-6))[ok]
    return int(ok.sum()), float(np.median(lum[ok] / np.maximum(beside, 1e-3)))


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
        if t[1] > DARK:
            faults.append(f"{p.name}: its roads are {t[1]:.2f} of the ground beside them ({t[0]} texels): they cannot be seen on the map (at most {DARK})")
    if not tones:
        faults.append("no LOD32 texture with a road in it was found")
    else:
        print(f"map roads: {len(tones)} textures with roads, their tone {np.median(tones):.2f} of the ground beside (the palest {max(tones):.2f})")
    return faults


def main(argv: list[str]) -> int:
    from tools.newworld.world import farheight
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--logs", type=Path, required=True)
    ap.add_argument("--plugin", type=Path, default=REPO / "out/newworld/plugin")
    ap.add_argument("--places", default="")
    ap.add_argument("--world", default="ArgoniaBlackMarsh")
    ap.add_argument("--roads", action="store_true", help="the roads too (the small world has no road field)")
    a = ap.parse_args(argv)
    tile = tiles(a.folder, a.world)
    faults = trees_fault(leafy(a.plugin), tile, farheight.widths(a.logs))
    faults += buildings_fault(buildings(a.plugin, Path(a.places) if a.places else None), tile)
    faults += roads_fault(a.folder, a.world) if a.roads else []
    for f in faults[:40]:
        print("  FAIL", f)
    print(f"world map: {len(tile)} LOD16 blocks read, {len(faults)} faults")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
