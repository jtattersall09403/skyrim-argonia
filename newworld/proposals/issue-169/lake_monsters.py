"""Where the large beasts of Lake Ulaish go round Xal-Bok (outpost-9-m85), and proof that nobody swims past them.

    ~/.argonia/venv/bin/python newworld/proposals/issue-169/lake_monsters.py          # write lake-monsters.json
    ~/.argonia/venv/bin/python newworld/proposals/issue-169/lake_monsters.py --check  # read it back and prove it
    ~/.argonia/venv/bin/python newworld/proposals/issue-169/lake_monsters.py --rows   # the rows of ecology_patches.jsonl that lay it, at the built depths

The water and the island are the map's (tools/cloud_data/map/raster/water.png, terrain_shape.carve_islets) and the depths are
the lake bed's own rule (terrain_shape.BED), so the plan needs no file of the built world; `--rows` reads the built bed at every spot and stops where it is too shallow. The proof is not along one line: it is
the widest gap that any swimmer can find, by any way round, from any other dry land to the island.
"""
from __future__ import annotations

import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.newworld import frame, terrain_shape as ts  # noqa: E402

OUT = Path(__file__).with_name("lake-monsters.json")
ISLAND, TOWN = "outpost-9-m85", "truowa"
M = 204.8 / 70                    # metres a map pixel
BOX = (1860, 2300, 1340, 1750)    # the lake round both, in map pixels
NEAR = 20.0                       # metres: no swimmer passes further than this from a crocodile or a leviathan
K = "King of the Murkmire.esp:"
SMALL, BULL, LEVI = K + "EncCrocodileBlackMarsh01", K + "EncCrocodileBlackMarsh02", K + "SwampLeviathan"
LEECH, FISH = "BirbWalker21_Leeches.esp:BW21_EncLeechGiant0", "Skyrim.esm:EncSlaughterfish"
KIND = {SMALL: "crocodile", BULL: "crocodile", LEVI: "swamp-leviathan", LEECH: "giant-leech", FISH: "slaughterfish"}
DEEP = {SMALL: 3.0, BULL: 4.0, LEVI: 9.5, LEECH: 2.0, FISH: 2.0}


def rows(name: str) -> list[dict]:
    return [json.loads(x) for x in (ROOT / f"newworld/story/data/db/{name}.jsonl").read_text().splitlines()]


def lake():
    Image.MAX_IMAGE_PIXELS = None
    w = np.array(Image.open(ROOT / "tools/cloud_data/map/raster/water.png").convert("L")) > 127
    pl = {p["id"]: p for p in rows("place")}
    ts.carve_islets(w, [(n["place_id"], pl[n["place_id"]]["px"], pl[n["place_id"]]["py"], n["radius_m"])
                        for n in rows("place_terrain_need") if n["terrain_need_id"] == "island"], M)
    x0, x1, y0, y1 = BOX
    win = w[y0:y1, x0:x1]
    off = np.maximum(ndi.distance_transform_edt(win) * M - M / 2, 0)
    slope, cap = ts.BED["lake"]
    return win, off, np.where(win, np.minimum(ts.MIN_DEPTH / ts.U + slope * off, cap), 0), pl[ISLAND], pl[TOWN]


def gap(win, pts, isle, town) -> float:
    """The widest clearance from every point in `pts` that a way over water from any other land to the island can hold."""
    f = np.ones(win.shape, bool)
    for x, y in pts:
        f[int(y - BOX[2]), int(x - BOX[0])] = False
    clear = ndi.distance_transform_edt(f) * M
    lab, _ = ndi.label(~win)
    me = lab[int(isle["py"] - BOX[2]), int(isle["px"] - BOX[0])]
    lo, hi = 0.0, 300.0
    for _ in range(18):
        mid = (lo + hi) / 2
        # land other than the island joins nothing by itself but is a place to start from
        way, _ = ndi.label(((clear > mid) & win) | (lab == me), np.ones((3, 3)))
        mine = way == way[int(isle["py"] - BOX[2]), int(isle["px"] - BOX[0])]
        reach = ndi.binary_dilation(mine, np.ones((3, 3))) & ~win & (lab != me)
        lo, hi = (mid, hi) if reach.any() else (lo, mid)
    return round(hi, 1)


WHY = ("Dangerous beasts between Truowa and Xal-Bok and all round the island. Owner, #169, 2027-01-01: 'The water areas of lake Ulaish are mostly "
       "D4 which are probably going to kill you if you swim them (check and make sure we have dangerous lake monsters between truowa and the "
       "island)'")
SIZE = {"crocodile": "predator", "swamp-leviathan": "giant", "giant-leech": "insect", "slaughterfish": "small"}   # the lake's roster's
SHORT = {SMALL: "crocodile", BULL: "bull", LEVI: "leviathan", LEECH: "leech", FISH: "slaughterfish"}


def laid(spots: list[dict]) -> list[dict]:
    """One `place` row a record (tools/newworld/ecology/patch.py), each thing between the built bed and the surface."""
    from tools.newworld.place.place import World
    ground, out = World().ground, {}
    for s in spots:
        b = s["base"]
        row = out.setdefault(b, {"op": "place", "id": f"lake-ulaish-{SHORT[b]}", "base": b, "kind": s["kind"], "size": SIZE[s["kind"]],
                                 "hab": "water-fresh", "at": [], "why": WHY, "by": "creatures lane for the owner, 2027-01-02"})
        for k in range(s["count"]):
            # two of a kind at a spot are 4 metres apart; each looks its own way
            a = 2.4 * k + sum(map(ord, s["id"]))
            x, y = s["x"] + 280 * k * math.cos(a), s["y"] + 280 * k * math.sin(a)
            bed = -float(ground(x, y)) / 70
            if bed < DEEP[b]:
                raise SystemExit(f"{s['id']}: the built bed is {bed:.1f} m down, {DEEP[b]} needed")
            row["at"].append({"id": s["id"] + (f"-{k + 1}" if s["count"] > 1 else ""), "x": round(x, 1), "y": round(y, 1),
                              "z": round(-70 * min(bed / 2, 5), 1), "rz": round(a % 6.283, 3)})
    return list(out.values())


def main() -> int:
    win, off, depth, isle, town = lake()

    def at(east, north):
        return isle["px"] + east / M, isle["py"] - north / M

    def see(a, x, y):
        return float(a[int(y - BOX[2]), int(x - BOX[0])])

    lab, _ = ndi.label(~win)
    shore = ndi.distance_transform_edt(lab != lab[int(isle["py"] - BOX[2]), int(isle["px"] - BOX[0])]) * M

    def faults(spots):
        out = []
        for s in spots:
            x, y = s["px"]
            b = s["base"]
            if see(depth, x, y) < DEEP[b]:
                out.append(f"{s['id']}: {see(depth, x, y):.1f} m of water, {DEEP[b]} needed")
            if see(shore, x, y) < (120 if b == LEVI else 30):
                out.append(f"{s['id']}: {see(shore, x, y):.0f} m from the island's shore")
            if math.hypot(x - town["px"], y - town["py"]) * M < town["footprint_radius_m"] + 40:
                out.append(f"{s['id']}: inside Truowa's water")
        return out

    if "--rows" in sys.argv:
        print("\n".join(json.dumps(x, ensure_ascii=False) for x in laid(json.loads(OUT.read_text())["spots"])))
        return 0
    if "--check" in sys.argv:
        spots = json.loads(OUT.read_text())["spots"]
    else:
        brg = math.degrees(math.atan2(town["px"] - isle["px"], isle["py"] - town["py"]))
        spots = []

        def add(part, base, count, bearing, dist, side=0.0):
            a, b = math.radians(bearing), math.radians(bearing + 90)
            x, y = at(dist * math.sin(a) + side * math.sin(b), dist * math.cos(a) + side * math.cos(b))
            wx, wy = frame.px_to_world(x, y)
            spots.append({"id": f"{part}-{sum(s['part'] == part for s in spots) + 1}", "part": part, "kind": KIND[base],
                          "base": base, "count": count, "px": [round(x, 1), round(y, 1)], "x": round(wx), "y": round(wy),
                          "cell": [math.floor(wx / 4096), math.floor(wy / 4096)],
                          "depth_m": round(see(depth, x, y), 1), "below_m": round(min(see(depth, x, y) / 2, 5), 1),
                          "from_island_shore_m": round(see(shore, x, y))})

        # the ring: every way in from every side crosses it
        n = 16
        for i in range(n):
            add("ring", BULL if i % 2 == 0 else SMALL, 1, brg + 360 * (i + .5) / n, 92)
        # the crossing from Truowa: three rows over the straight line, 160 m wide, and the leviathan between them
        for row, d in enumerate((175, 255, 345)):
            for side in (-70, -35, 0, 35, 70):
                add("crossing", BULL if (row + side // 35) % 2 == 0 else SMALL, 1, brg, d, side + (17 if row == 1 else 0))
        add("deep", LEVI, 1, brg, 300)
        add("deep", LEVI, 1, 285, 190)
        add("deep", LEVI, 1, 75, 210)
        # the short gaps to the nearest islets
        for b, d in ((20, 118), (207, 122), (228, 128), (246, 138)):
            add("gaps", BULL, 1, b, d)
        # the small ones that bite first, near the line and the gaps
        for b, d, base, c in ((brg, 210, FISH, 4), (brg, 375, FISH, 4), (20, 105, LEECH, 2), (215, 105, LEECH, 2)):
            add("small", base, c, b, d, 12)
    bad = faults(spots)
    big = [s["px"] for s in spots if s["kind"] in ("crocodile", "swamp-leviathan")]
    g = gap(win, big, isle, town)
    line = [at(t * math.sin(a), t * math.cos(a)) for a in [math.atan2(town["px"] - isle["px"], isle["py"] - town["py"])]
            for t in range(60, 420, 5)]
    near = [min(math.dist(p, q) for q in big) * M for p in line]
    cells = Counter()
    for s in spots:
        cells[tuple(s["cell"])] += s["count"]
    print("\n".join(bad) or "every spot is deep enough and clear of both shores")
    print(f"widest gap any swimmer can find: passes {g} m from a crocodile or leviathan (at most {NEAR})")
    print(f"straight from Truowa: {sum(d <= NEAR for d in near)} of {len(near)} points within {NEAR} m of one")
    print(f"{len(spots)} spots, {sum(s['count'] for s in spots)} creatures, most in a cell {max(cells.values())}")
    if "--check" not in sys.argv:
        OUT.write_text(json.dumps({"about": ABOUT, "near_m": NEAR, "widest_gap_m": g, "rules": RULES,
                                   "spots": spots}, indent=1, ensure_ascii=False) + "\n")
    return int(bool(bad) or g > NEAR)


ABOUT = ("The large beasts of Lake Ulaish between Truowa and Xal-Bok, round the island and in the gaps to the nearest islets. A plan "
         "for the next game session: nothing here is built. Written by lake_monsters.py beside it; `--check` proves it. Owner, #169, 2027-01-01: \"The "
         "water areas of lake Ulaish are mostly D4 which are probably going to kill you if you swim them (check and make sure we have dangerous lake "
         "monsters between truowa and the island).\"")
RULES = [
    "Only what fights in water is used (docs/research/skyrim/minor-place-promises.md, 1b): the crocodiles swim and never leave it, the swamp "
    "leviathan swims and walks, slaughterfish and giant leeches swim. No wamasu: the one we hold that can swim cannot attack in water.",
    "Each is the D4 actor of its base (`<base>@D4` in newworld/sources/world_formids.json), never one that follows the player's level.",
    "`below_m` is how far under the lake's surface the spot is. The depths are the bed rule's: read the built ground at each spot before it is laid.",
    "A leviathan can walk ashore, so it stands at least 120 metres from the island. Nothing stands within 30 metres of the island's shore, where "
    "Nedhiel's boat comes in, or within 40 metres of Truowa's own water.",
    "The boat crosses in a fade to black, so nothing needs to be cleared for it.",
    "Measure on the build machine before laying: how far off each of the two notices a swimmer (foes.reach_m of its record). The spacing is made for "
    "20 metres; if either notices at less, add to the ring and the rows until `--check` holds at the measured figure (NEAR).",
    "Measure too that the crocodiles' and the leviathan's factions do not fight each other. If they do, give both the lake's own faction.",
]

if __name__ == "__main__":
    raise SystemExit(main())
