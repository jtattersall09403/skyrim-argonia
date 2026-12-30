"""Writes the tiles and legends of souls.js from grid.json (which make_plan.py writes from the design). Run it after make_plan.py.

    ~/.argonia/venv/bin/python newworld/proposals/issue-166/paper/souls/tiles.py

A square of the design at (x, y) is the paper game's (x - OX, y - OY). Each stair is drawn on both of the levels it joins."""
import json
from pathlib import Path

HERE = Path(__file__).parent
OFF = {"one": (2, -33), "two": (14, 3), "three": (23, -5), "four": (30, 8), "five": (28, -47), "six": (-1, -1)}
STEPS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKMNOPQRSTUVWXYZ"
G = json.loads((HERE / "grid.json").read_text())["levels"]


def rect(x, y, w, h):
    return [(i, j) for i in range(x, x + w) for j in range(y, y + h)]


def level(i, name):
    lv, g = G[i], {}
    for r in lv["rooms"]:
        for x, y in r["squares"]:
            g[(x, y)] = {"h": {"5": -6.5}.get(r["area"], r["z"] if not isinstance(r["z"], str) else lv["z"])}
    put = lambda cells, **p: [g.__setitem__(c, dict(p)) for c in cells]
    def stair(x, y, w, h, z0, dz, along):
        for a, b in rect(x, y, w, h):
            g[(a, b)] = {"h": round(z0 + dz * ((a - x) if along == "x" else (b - y)), 2), "say": "stairs"}
    if name == "one":
        put(rect(12, -32, 22, 18), h=0, say="wet grass and stones")
        stair(19, -14, 3, 12, -.5, -.5, "y")
        stair(13, 44, 18, 3, -7, -.59, "x")
        put(rect(28, -32, 6, 6), h=-.8, say="black water, to the thigh")
        put(rect(19, 25, 4, 4), h=-6, say="the middle of the bowl, dark and wet")
        put(rect(36, -1, 3, 3), h=-6, say="the hoist's cage")
    if name == "two":
        stair(26, 44, 5, 3, -15.6, -.6, "x")
        stair(66, 23, 3, 23, -18, -.6, "y")
        hole = rect(40, 14, 8, 14)
        put(hole, h=-52, pool="deep", ceil=43, say="the open shaft: 27 metres down to water")
        put(rect(40, 14, 8, 1), h=-52, wall=1, say="the falling water")
        put(rect(43, 10, 2, 2), h=-52, pool="deep", ceil=38, say="a hole down to water, 27 metres")
        put([(29, 39)], h=-18, say="under the slab, a chimney")
        put(rect(15, 22, 12, 12), h=-22, say="ankle-deep water and bones")
        put(rect(46, 34, 5, 1), h=-18, wall=1, say="a round patch of pale clay in the wall")
    if name == "three":
        stair(66, 41, 3, 5, -29.6, -.6, "y")
        put(rect(66, 46, 3, 3), h=-32)
        stair(34, 44, 3, 18, -32.4, -.6, "y")
        put(rect(40, 14, 8, 14), h=-52, pool="deep", ceil=60, say="the open shaft: 13 metres down to water")
        put(rect(24, 38, 6, 5), h=-25, ceil=2.6, say="a ledge")
        put(rect(60, 32, 16, 3), h=-32, loud=1, say="knee-deep shed skins")
        
        for q in ((38, 34), (47, 31), (53, 37)):
            put(rect(*q, 4, 4), h=-32, say="where the hum can't be heard, until the water is off")
    if name == "four":
        stair(34, 57, 3, 5, -41, -.6, "y")
        stair(79, 63, 18, 3, -44.5, -.6, "x")
        for r in ((41, 64, 10, 3), (53, 30, 4, 28), (59, 62, 10, 3)):
            put(rect(*r), h=-49, pool="deep", ceil=5.8, say="a flooded passage, its roof at -46")
        put(rect(53, 42, 4, 4), h=-49, pool="deep", ceil=6.5, say="air above the water")
        put(rect(38, 12, 15, 22), h=-52, pool="deep", ceil=40, say="the pool")
        put(rect(43, 10, 2, 2), h=-52, pool="deep", ceil=37, say="a slot behind the fall, the foot of the chimney")
        put(rect(43, 9, 2, 1), h=-18, ceil=3, say="the top of the chimney")
        put([(38 + i, 33) for i in range(15)], h=-46.2, pool="deep", ceil=12, say="a stone shelf under the water, bare once it has dropped")
    if name == "five":
        for x, y in g:
            g[(x, y)]["h"] = -56 if y >= 5 else max(-60, -56 - (5 - y) // 4 * .5)
        put([tuple(c) for r in lv["racks"][:3] for c in rect(*r)], h=-53, say="the top of a stone shelf, 3 m up")
        put([tuple(c) for r in lv["racks"][3:] for c in rect(*r)], h=-60)
        put(rect(33, -30, 1, 4), h=-60, wall=1, say="a round patch of pale clay in the wall")
        put(rect(56, -10, 5, 5), h=-60, ceil=5, say="the mouth of a round tunnel")
        stair(92, 63, 5, 3, -53.6, -.6, "x")
        put([(x, y) for x, y in rect(97, 26, 4, 40) if x > 97 or 45 <= y < 48], h=-56, loud=1, say="snail shells")
        put([(97, 45), (97, 46), (97, 47)], h=-56, loud=1, say="the break in the kerb: shells")
        put([(97, 36), (97, 56)], h=-56, say="kerb, by a hole in the wall")
        put(rect(94, 8, 4, 14) + rect(100, 8, 4, 14), h=-56, loud=1, say="broken tablets")
        for q in ((41, -29), (73, -29)):
            put(rect(*q, 2, 2), h=-60, say="a ring worn in the floor")
    if name == "six":
        import heapq
        q, best = [(0, 0, y) for y in range(4)], {(0, y): 0 for y in range(4)}
        while q:
            d, x, y = heapq.heappop(q)
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n = (x + i, y + j)
                if n in g and (x + i, y) in g and (x, y + j) in g and d + (i * i + j * j) ** .5 < best.get(n, 1e9) - 1e-9:
                    best[n] = d + (i * i + j * j) ** .5
                    heapq.heappush(q, (best[n], *n))
        top = max(best.values())
        for c, d in best.items():
            g[c] = {"h": round(-60 + round(d / top * 40) / 40 * 24, 2), "say": "shed skins", "loud": 1}
    ox, oy = OFF[name]
    walls = {(x + i, y + j) for x, y in g for i in (-1, 0, 1) for j in (-1, 0, 1)} - set(g)
    xs, ys = [c[0] for c in g] + [c[0] for c in walls], [c[1] for c in g] + [c[1] for c in walls]
    assert min(xs) == ox and min(ys) == oy, (name, min(xs), min(ys))
    common = max((json.dumps(v, sort_keys=True) for v in g.values()), key=[json.dumps(v, sort_keys=True) for v in g.values()].count)
    legend, chars, pool = {}, {common: "."}, iter(STEPS)
    legend["."] = json.loads(common)
    rows = []
    for y in range(oy, max(ys) + 1):
        row = ""
        for x in range(ox, max(xs) + 1):
            if (x, y) in g:
                k = json.dumps(g[(x, y)], sort_keys=True)
                if k not in chars:
                    chars[k] = "~" if "pool" in g[(x, y)] and "~" not in legend else next(pool)
                    legend[chars[k]] = g[(x, y)]
                row += chars[k]
            else:
                row += "#" if (x, y) in walls else " "
        rows.append(row.rstrip())
    return {"tiles": "\n".join(rows), "legend": legend}


out = {n: level(i, n) for i, n in enumerate(OFF)}
p = HERE / "souls.js"
t, a, b = p.read_text(), "/* tiles:start, written by tiles.py */", "/* tiles:end */"
block = "\nconst OFF = " + json.dumps(OFF) + ";\nconst GRID = {" + ",\n".join(f"{n}: {{ legend: {json.dumps(v['legend'])},\n  tiles: `\n{v['tiles']}` }}" for n, v in out.items()) + "};\n"
p.write_text(t[:t.index(a) + len(a)] + block + t[t.index(b):])
print({n: len(v["legend"]) for n, v in out.items()})
