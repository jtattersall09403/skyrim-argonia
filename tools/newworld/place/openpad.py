"""The open country inside a place's circle, given back to the world's plants (skills world-build, place-kit-intake).

The base left every place a bare circle (`radius_m`, landcover flag 2, no canopy), sized before the place was drawn. A
place built from a kit has a shape of its own, so the circle past its walls stays empty ground. A flora patch row with
`"open": {"cx,cy": [mask, canopy]}` lifts the circle where the place is not: `mask` is 32 x 32 bits, north row first,
west sample first, as hex, one a sample that is open country; `canopy` is 4 x 4 bytes (a block of 8 samples each), the
stands and glades the base's own fields give there, 150 for 1. `lift` lays the rows over the placer's reading of the
land cover, and the cells are then planted by the world's own rules: each habitat's mix, the wet kinds in the wet, the
roads kept clear. The row holds all it needs, so no plant of the world waits on a place's files.

    python -m tools.newworld.place.openpad gideon,giovesse [--write] [--look out.png]   # places that share one circle

Open country is a sample of the circle with no piece within CLEAR_U (seen from above, by the pieces' own triangles),
outside every stroke of paint that grows no grass (the street ground, the paths to the gates), and not on ground the
place's `land.jsonl` moved: there the world's height is not the ground's, so the plants are the place's own
(`banks`): the same rules on the place's ground, rows of its exterior under the layout BANKS, made anew at each run,
less those the place's `kit.plants_out` names (`kept`)."""
from __future__ import annotations

import argparse
import json
import math
import tempfile
from pathlib import Path

import numpy as np

CELL, SAMPLE = 4096, 128.0
CLEAR_U = 320.0                                   # units of open ground at a wall's foot and beside a paved way
MOVED_U = 15.0                                    # a place's ground moved further than this is the place's to plant
POCKET = 300                                      # samples (about 1,000 m2): a smaller opening is no country
WET_TREES = ("cypress_swamp", "drowned_forest", "mangrove_fringe")


def bits(m: np.ndarray) -> str:
    return np.packbits(np.asarray(m, bool).ravel()).tobytes().hex()


def unbits(h: str) -> np.ndarray:
    return np.unpackbits(np.frombuffer(bytes.fromhex(h), "u1")).reshape(32, 32).astype(bool)


def window(W, cx: int, cy: int) -> tuple[slice, slice]:
    r, c = int(round((W.oy - (cy + 1) * CELL) / SAMPLE)), int(round((cx * CELL - W.ox) / SAMPLE))
    return slice(r, r + 32), slice(c, c + 32)


def cover(W, P, s, stands: np.ndarray) -> np.ndarray:
    """The canopy (0..255) of a cell by landcover's own rule, but for the pad's ramp."""
    names = W.legend["habitats"]
    base = np.zeros(len(names), "f4")
    for i, n in enumerate(names):
        h = P.hab.get(n)
        if h is None:
            continue
        if n in ("reed_marsh", "beach_shore", "cliff_face"):
            base[i] = .15
        elif h.get("water") != "seabed" and n != "open_still_water":
            base[i] = min(1., .25 + float(h.get("density_per_ha") or 0) / 200)
    hab, wet = np.asarray(W.habitat[s]), (np.asarray(W.flags[s]) & 1) > 0
    v = base[hab] * np.kron(stands, np.ones((8, 8)))
    v = v * np.clip((np.asarray(W.road[s]) / 10. - 8) / 4, 0, 1)
    v = v * np.where(~wet & (np.asarray(W.run[s]) < 120), .5, 1)
    v[wet & (~np.isin(hab, [names.index(n) for n in WET_TREES if n in names]) | P.kind_flows[np.asarray(W.kind[s])])] = 0
    return np.clip(v * 200, 0, 255).astype("u1")


def lift(W, P, rows: list[dict]) -> int:
    """Lay the rows' open country over the placer's land cover (its own copy, never the file). -> samples opened."""
    todo = {tuple(map(int, k.split(","))): v for r in rows for k, v in (r.get("open") or {}).items()}
    if not todo or getattr(W, "opened", None) == todo:
        return 0
    flags, canopy, n = np.array(W.flags), np.array(W.canopy), 0
    for (cx, cy), (mask, stands) in sorted(todo.items()):
        s = window(W, cx, cy)
        if s[0].start < 0 or s[1].start < 0 or flags[s].shape != (32, 32):
            continue                              # a smaller world's block does not reach this cell
        m = unbits(mask) & ((flags[s] & 2) > 0)
        c = cover(W, P, s, np.frombuffer(bytes.fromhex(stands), "u1").reshape(4, 4) / 150.)
        free = m | ((flags[s] & 2) == 0)          # the ramp just past the circle's rim was thinned for it too
        canopy[s] = np.where(free, np.maximum(canopy[s], c), canopy[s])
        flags[s] = np.where(m, flags[s] & ~np.uint8(2), flags[s])
        n += int(m.sum())
    W.flags, W.canopy, W.opened = flags, canopy, todo
    return n


# ---- making a row ------------------------------------------------------------------------------------------------------

def taken(places: list[str], grassy: set[str], x0: float, y1: float, shape) -> tuple[np.ndarray, np.ndarray]:
    """Samples (north row first from the corner x0, y1) under or within CLEAR_U of what the places built, and those they
    moved."""
    from PIL import Image, ImageDraw
    from scipy import ndimage as nd

    from tools.kits.economy import blocks as K
    from tools.places.build import jsonl, summed_land
    root, table, geo = K.ROOT / "newworld/places", K.load(), {}
    built, moved = np.zeros(shape, bool), np.zeros(shape, bool)

    def dot(xy, m=built):
        c, r = np.floor((xy[:, 0] - x0) / SAMPLE).astype(int), np.floor((y1 - xy[:, 1]) / SAMPLE).astype(int)
        k = (r >= 0) & (c >= 0) & (r < shape[0]) & (c < shape[1])
        m[r[k], c[k]] = True
    ink = Image.new("1", shape[::-1])
    pen = ImageDraw.Draw(ink)
    for p in places:
        for row in K.rows_of(p):
            f = K.model_file(row, table)
            if f not in geo:
                geo[f] = K.spread(K.faces(K.once(f)[1])[0].astype("f8"), 1.2)[0]
            dot((geo[f] @ (K.turn(*row["rot"]) * row["scale"]).T * K.UNITS + row["pos"])[:, :2])
        dot(np.array([r["pos"][:2] for r in jsonl(root / p / "spaces/exterior/refs.jsonl") if r.get("layout") != BANKS], float))
        for s in jsonl(root / p / "paint.jsonl"):
            if s.get("texture") in grassy:
                continue
            at = [((q[0] - x0) / SAMPLE, (y1 - q[1]) / SAMPLE) for q in s.get("polygon") or s.get("points") or ()]
            if s.get("polygon"):
                pen.polygon(at, fill=1)
            elif at:
                w = float(s["size"]) / SAMPLE
                pen.line(at, fill=1, width=max(1, round(w)))
                for x, y in at:
                    pen.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=1)
        for (cx, cy), v in summed_land(jsonl(root / p / "land.jsonl")).items():
            q = np.array([((cx * 32 + c) * SAMPLE, (cy * 32 + r) * SAMPLE) for (r, c), d in v.items() if abs(d) >= MOVED_U])
            for dx in (-1, 1):
                for dy in (-1, 1):
                    if len(q):
                        dot(q + [dx, dy], moved)
    near = nd.distance_transform_edt(~built) * SAMPLE < CLEAR_U
    return near | np.asarray(ink), moved


def make(places: list[str]) -> tuple[dict, dict, np.ndarray, np.ndarray]:
    """-> ({"cx,cy": [mask, stands]} of the open country, the same of the open ground the places moved, the circle's
    samples, the open ones) over the places' circles."""
    from scipy import ndimage as ndi

    from tools.newworld import landcover as LC
    from tools.newworld.place import place as P
    from tools.places.build import world_facts
    P._init()
    W = P._W
    pads = [p for p in json.loads((P.OUT / "terrain/places_terrain.json").read_text()) if p["place_id"] in places]
    R = [(LC.f.px_to_world(p["px"], p["py"]), float(p.get("radius_m") or 60) / LC.M_PER_S * SAMPLE) for p in pads]
    lo = [math.floor(min(c[k] - r for c, r in R) / CELL) for k in (0, 1)]
    hi = [math.floor(max(c[k] + r for c, r in R) / CELL) for k in (0, 1)]
    with tempfile.TemporaryDirectory() as tmp:
        grassy = {t["fk"] for t in world_facts({(lo[0], lo[1])}, Path(tmp))["ltex"] if t.get("grass")}
    shape = ((hi[1] - lo[1] + 1) * 32, (hi[0] - lo[0] + 1) * 32)
    a, b = window(W, lo[0], hi[1])
    r0, c0 = a.start, b.start
    rr, cc = np.mgrid[r0:r0 + shape[0], c0:c0 + shape[1]]
    circle = np.zeros(shape, bool)
    for (x, y), r in R:
        circle |= np.hypot(W.ox + cc * SAMPLE - x, W.oy - rr * SAMPLE - y) <= r
    circle &= (np.asarray(W.flags[r0:r0 + shape[0], c0:c0 + shape[1]]) & 2) > 0
    shut, moved = taken(places, grassy, lo[0] * CELL, (hi[1] + 1) * CELL, shape)
    free = circle & ~shut & ~moved
    lab, n = ndi.label(free)                      # a pocket shut in among the place's own is the place's to dress
    size = np.bincount(lab.ravel())
    free &= size[lab] >= POCKET
    fields = LC.Fields((W.H, W.W), W.legend["habitats"][1:] + ["_band", "_stand", "_glade"])
    wr, wc = fields.coords(rr[4::8, 4::8].astype(float), cc[4::8, 4::8].astype(float))
    st = np.clip(1 + .4 * fields.at("_stand", wr, wc), .2, 1.6) * np.clip((1.15 - fields.at("_glade", wr * 2.1, wc * 2.1)) / .35, .08, 1)
    st = np.clip(np.rint(st * 150), 0, 255).astype("u1")
    def rows(at: np.ndarray) -> dict:
        out = {}
        for j in range(shape[0] // 32):
            for i in range(shape[1] // 32):
                m = at[j * 32:j * 32 + 32, i * 32:i * 32 + 32]
                if m.any():
                    out[f"{lo[0] + i},{hi[1] - j}"] = [bits(m), st[j * 4:j * 4 + 4, i * 4:i * 4 + 4].tobytes().hex()]
        return out
    return rows(free), rows(circle & ~shut & moved), circle, free


BANKS = "the ground the place moved, outside its walls"
KIND = {"TREE": "tree", "FLOR": "plant"}


def banks(places: list[str], moved: dict) -> dict[str, list[dict]]:
    """{place: its own plants on the open ground it moved}: the world's rules on the place's ground, beside the
    world's plants of the same cells, each a row of the place that writes its cell's ground."""
    from tools.newworld.place import patch
    from tools.newworld.place import place as P
    from tools.places.kit_land import patched
    P._init()
    W, (total, held) = P._W, patched(places)
    world = json.loads((P.PLACED / "manifest.json").read_text())
    factor = {i: d["factor"] for i, d in patch.enumerate_habitats(world)}
    P._FACTOR = factor
    lift(W, P._P, patch.rows())
    near = {}
    for k in moved:                               # the world's own plants there, before its ground is the place's
        cx, cy = map(int, k.split(","))
        base = [o for o in map(json.loads, patch.base_rows(P.PLACED, cy)) if tuple(o["cell"]) == (cx, cy)]
        road = [patch.internal(o) for o in base if o["cls"].startswith("road_")]
        near[k] = road + patch.replace(cx, cy, road, factor)
    h, slope, flags = np.array(W.h), np.array(W.slope), np.array(W.flags)
    for (x, y), d in total.items():
        r, c = int(round(W.oy / SAMPLE)) - y, x - int(round(W.ox / SAMPLE))
        if 0 <= r < h.shape[0] and 0 <= c < h.shape[1]:
            h[r, c] += d
    for k in moved:
        a, b = window(W, *map(int, k.split(",")))
        q = h[a.start:a.stop + 1, b.start:b.stop + 1]
        slope[a, b] = np.degrees(np.arctan(np.hypot(np.diff(q, axis=0)[:, :-1], np.diff(q, axis=1)[:-1]) / SAMPLE))
        flags[a, b] |= 2
    W.h, W.slope, W.flags, W.opened = h, slope, flags, None
    lift(W, P._P, [{"open": moved}])
    out: dict = {p: [] for p in places}
    for k in moved:
        cx, cy = map(int, k.split(","))
        p = held.get((cx, cy), (places[0],))[0]
        for r in patch.replace(cx, cy, near[k], factor):
            fid, plugin = r["base"].split(":", 1)
            row = {"id": f"{p}.BANK{r['id'].rsplit('/', 1)[-1].upper()}", "base": f"{plugin}:{fid}",
                   "kind": KIND.get(P._P.rec[r["base"]]["sig"], "static"), "pos": r["pos"], "rot": r["rot"], "scale": min(r["scale"], 10.0),   # Skyrim.esm's own statics go no larger
                   "layer": "place", "flags": [], "layout": BANKS, "seat": {"mode": "free", "dz": 0.0},
                   "why": f"{r['cls'].replace('_', ' ')} of the country's own mix on ground the place moved", "tier": "AGENT_INVENTED"}
            out[p].append(row)
    return out


VERGE = 210.0        # 3 m: a trunk's flare, a fern's leaves


def off_road(rows: list[dict], share_at) -> list[dict]:
    """The rows less those that would stand on the world road's painted bed, which the built check refuses."""
    from tools.places.ways import ROAD_SHARE
    if not rows:
        return rows
    ring = np.array([(d * math.cos(t), d * math.sin(t)) for d in (0, VERGE / 2, VERGE) for t in np.arange(0, 2 * math.pi, math.pi / 4)])
    at = np.array([r["pos"][:2] for r in rows])[:, None] + ring
    on = (np.asarray(share_at(at.reshape(-1, 2))) >= ROAD_SHARE).reshape(len(rows), -1).any(1)
    return [r for r, o in zip(rows, on) if not o]


def kept(rows: list[dict], pdir: Path) -> list[dict]:
    """The rows less those a hand took out for good (place.json `kit.plants_out`): one over the road, one before a gate."""
    out = set((json.loads((pdir / "place.json").read_text()).get("kit") or {}).get("plants_out") or [])
    return [r for r in rows if r["id"] not in out]


def main(argv: list[str] | None = None) -> int:
    from tools.newworld.place import patch
    from tools.places import ways
    ap = argparse.ArgumentParser(prog="python -m tools.newworld.place.openpad", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("places")
    ap.add_argument("--write", action="store_true", help="write the row, in place of these places' last")
    ap.add_argument("--look", type=Path, help="a picture: open country green, the rest of the circle grey")
    a = ap.parse_args(argv)
    places = a.places.split(",")
    rows, moved, circle, free = make(places)
    print(f"{int(circle.sum())} samples of bare circle, {int(free.sum())} of them open country, in {len(rows)} cells")
    if a.look:
        from PIL import Image
        im = np.full((*circle.shape, 3), 255, "u1")
        im[circle], im[free] = (120, 120, 120), (60, 160, 60)
        Image.fromarray(im).resize((circle.shape[1] * 4, circle.shape[0] * 4), 0).save(a.look)
    if a.write:
        by = "openpad " + a.places
        row = {"cells": [list(map(int, k.split(","))) for k in rows], "open": rows, "by": by,
               "why": "the bare circle the base left the place, given back to the country's own plants where the place is not"}
        old = [ln for ln in patch.PATCHES.read_text().splitlines() if ln.strip() and json.loads(ln).get("by") != by]
        patch.PATCHES.write_text("\n".join([*old, json.dumps(row, separators=(",", ":"))]) + "\n")
    for p, got in banks(places, moved).items():
        got = off_road(kept(got, patch.P.REPO / "newworld/places" / p), ways.road_paint(p).many)
        print(f"{p}: {len(got)} plants of its own on the ground it moved")
        if a.write:
            f = patch.P.REPO / "newworld/places" / p / "spaces/exterior/refs.jsonl"
            keep = [ln for ln in f.read_text().splitlines() if ln.strip() and json.loads(ln).get("layout") != BANKS]
            f.write_text("\n".join([*keep, *(json.dumps(r) for r in got)]) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
