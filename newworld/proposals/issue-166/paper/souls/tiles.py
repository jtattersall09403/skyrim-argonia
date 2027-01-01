"""Writes the tiles and legends of souls.js from grid.json (which make_plan.py writes from the design). Run it after make_plan.py.

    ~/.argonia/venv/bin/python newworld/proposals/issue-166/paper/souls/tiles.py

A square of the design at (x, y) is the paper game's (x - OX, y - OY). Each stair is drawn on both of the levels it joins.
The gallery, its stair and the bore are drawn on the vault's map, because the vault is seen from them."""
import heapq
import json
from pathlib import Path

HERE = Path(__file__).parent
NAMES = ["one", "two", "three", "four", "five", "vault", "six"]
STEPS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKMNOPQRSTUVWXYZ0123456789!$%&*+,-/:;<=>?@^_|"
G = json.loads((HERE / "grid.json").read_text())["levels"]


def rect(x, y, w, h):
    return [(i, j) for i in range(x, x + w) for j in range(y, y + h)]


def squares(i, *areas):
    return [tuple(c) for r in G[i]["rooms"] if not areas or r["area"] in areas for c in r["squares"]]


def level(i, name):
    g = {}

    def put(cells, **p):
        for c in cells:
            g[c] = dict(p)

    def flight(x, y, w, h, z, dz, along, **p):
        for a, b in rect(x, y, w, h):
            g[(a, b)] = {"h": round(z + dz * ((a - x) if along == "x" else (b - y)), 2), "say": "steps", **p}

    if name == "one":
        put(squares(0), h=-6)
        put(squares(0, "1"), h=0, say="grass and stones")
        put(rect(82, 94, 16, 6), h=-.6, say="a dry stream bed")
        put(rect(76, 84, 6, 18), h=-3.5, pool="pond", say="black water")
        put(rect(78, 102, 3, 10), h=-2.5, pool="pond", say="the river, coming in")
        flight(77, 94, 5, 6, -3, .6, "x", pool="pond")
        flight(88, 72, 3, 12, -6, .5, "y")
        put(squares(0, "5"), h=-7)
        flight(79, 23, 18, 3, -17.8, .6, "x")
        put(rect(97, 23, 1, 3), h=-7.2)
        put(rect(102, 30, 2, 1), h=-6.5)
        put(rect(71, 68, 3, 3), h=-6, say="the hoist's cage")
        put(rect(102, 39, 2, 1), h=-6, say="a floor stone from wall to wall")
        put(rect(88, 41, 4, 4), h=-26, pool="sump", ceil=25, noclimb=1, say="an open hole: 15 metres down to water")
    if name == "two":
        put(squares(1), h=-18)
        put(squares(1, "9"), h=-22, pool="sump", say="ankle-deep water")
        put(rect(86, 39, 7, 7), h=-26, pool="sump", say="deep water, under the boards")
        flight(86, 39, 2, 7, -22.5, -.55, "y", pool="sump")      # out of it for somebody in heavy armour, who sinks and walks along the bed
        flight(41, 24, 3, 20, -30, .6, "y")
        put(rect(62, 42, 8, 12), h=-52, pool="deep", ceil=48, noclimb=1, say="the open shaft: 27 metres down to water")
        put(rect(62, 55, 8, 2), h=-52, pool="deep", ceil=48, noclimb=1, say="the shaft of the climb")
        put(rect(62, 54, 8, 1), h=-18, wall=1, say="stone bars, a hand apart, from the rock to the roof")
        put(squares(1, "21"), h=-14)
        flight(58, 54, 3, 6, -17.4, .6, "y")
        put(rect(60, 34, 6, 1), h=-18, say="a patch of pale clay in the wall")
        for c in rect(60, 27, 6, 7):             # what is behind the clay isn't drawn: nobody in the hall can see it
            g.pop(c)
    if name == "three":
        put(squares(2), h=-32)
        put(squares(2, "13"), h=-25, say="a ledge")
        put(squares(2, "14"), h=-32, loud=1, say="knee-deep shed skins")
        put(rect(28, 33, 6, 7), h=-32, loud=1, say="shed skins")
        put(rect(29, 35, 3, 3), h=-32, say="swept floor before the niche")
        flight(73, 10, 3, 16, -41.6, .6, "y")
        put(rect(62, 42, 8, 12), h=-52, pool="deep", ceil=60, noclimb=1, say="the open shaft: 13 metres down to water")
        for x, y in ((71, 29), (58, 34), (52, 28)):
            put(rect(x, y, 4, 4), h=-32, say="where the dust lies still")
        put(rect(72, 68, 1, 1), h=-32, say="the hoist's cage")
    if name == "four":
        put(squares(3), h=-44)
        put(rect(44, 46, 2, 2), h=-50, pool="deep", noclimb=1, say="the ball's well")
        tube = {"h": -48, "pool": "deep", "ceil": 4.5, "say": "a flooded tunnel, its roof a metre and a half above the water"}
        put(rect(57, 5, 10, 3) + rect(47, 14, 4, 28) + rect(52, 55, 10, 3) + rect(42, 18, 5, 2), **tube)
        put(rect(51, 31, 1, 5), h=-45.5, pool="deep", ceil=2.5, say="steps")
        put(rect(52, 31, 2, 5), h=-44.6, ceil=2.1, say="a dry shelf of rock")
        put(rect(48, 42, 8, 12), h=-48, pool="deep", ceil=9, say="deep water, beside the quay")
        for y, h in ((43, -48.6), (44, -49.2), (45, -49.8), (46, -50), (47, -50)):
            put(rect(48, y, 8, 1), h=h, pool="deep", ceil=9, say="a hole in the bed, at the foot of the steps")
        flight(54, 48, 1, 3, -49.4, .6, "y", ceil=9, pool="deep")
        put(rect(48, 54, 4, 4), h=-48, pool="deep", ceil=9, say="deep moving water")
        put(rect(47, 5, 10, 4), h=-48, pool="deep", ceil=8, say="deep water")
        put(rect(47, 5, 1, 4) + rect(66, 5, 1, 3) + rect(49, 14, 1, 1) + rect(61, 55, 1, 2), h=-47.6, pool="deep", ceil=4.5, say="the lowest step")
        put(rect(47, 9, 2, 5), h=-48, pool="deep", ceil=8, say="a channel, from the pool to the tunnel")
        put(rect(57, 36, 15, 18), h=-52, pool="deep", ceil=48, say="the pool")
        put(rect(62, 55, 8, 2), h=-52, pool="deep", ceil=48, say="white water, at the foot of the climb")
        wet = {"pool": "deep"}
        flight(67, 5, 5, 3, -47, .6, "x", ceil=7, noclimb=1, **wet)
        flight(42, 5, 5, 4, -44.6, -.6, "x", ceil=7, noclimb=1, **wet)
        flight(56, 9, 1, 5, -47, .6, "y", ceil=7, noclimb=1, **wet)
        flight(49, 9, 2, 5, -44.6, -.6, "y", ceil=7, noclimb=1, **wet)
        flight(48, 48, 6, 3, -44.6, -.6, "x", ceil=7, noclimb=1, **wet)
        flight(62, 55, 5, 1, -47, .6, "x", ceil=40, noclimb=1, **wet)
        for c in map(tuple, G[3]["ledge"]):       # a ledge under the water, where somebody too heavy to swim can walk with their head out
            g[c] = {"h": -46.2, "pool": "deep", "ceil": 2.7 if c[1] < 42 or c[1] == 55 and c[0] > 51 else 7, "say": "a ledge under the water, below the weed"}
        for c in ((67, 7), (56, 9), (56, 10), (50, 13), (50, 12), (62, 55)):
            g[c]["h"] = max(g[c]["h"], -46.2)
        put(rect(67, 55, 3, 1) + rect(62, 56, 8, 1), h=-44.2, ceil=40, say="a wet ledge at the foot of the wall")
        flight(59, 36, 3, 13, -44.6, -.6, "y", ceil=40, noclimb=1, **wet)
        flight(59, 19, 3, 17, -34.4, -.6, "y")
        put(rect(40, 49, 2, 3), h=-44.3, say="under the gate")
        for c in g:                              # nobody climbs out of the water but by steps
            if g[c]["h"] == -44 and g[c].get("say") != "steps":
                g[c]["noclimb"] = 1
    if name == "five":
        put(squares(4, "22", "23", "24", "24a"), h=-50)
        flight(28, 49, 14, 3, -50, .3, "x")
        put(rect(24, 49, 3, 23), h=-50, loud=1, say="snail shells")
        put(rect(27, 52, 1, 20), h=-50, say="a stone kerb, a foot wide")
        put(rect(27, 59, 1, 3), h=-50, say="the break in the kerb: flat stones over the shells")
        put(rect(10, 75, 4, 15) + rect(16, 75, 4, 15), h=-50, loud=1, say="broken tablets")
        put([tuple(c) for r in G[4]["racks"] for c in rect(*r)], h=-47, say="a hollow stone shelf, up to the roof")
    if name == "vault":
        put(squares(5, "25"), h=-62, pool="below")
        for c in [c for c in g if c[0] < 34 and c[1] > 90 or c[0] < 58 and c[1] > 108 or c[0] < 38 and c[1] > 102]:
            g.pop(c)
        for x, y in ((64, 104), (45, 104), (45, 92), (64, 92)):
            put([c for c in rect(x - 3, y - 3, 7, 7) if c in g and (c[0] - x) ** 2 + (c[1] - y) ** 2 < 11], h=-62, pool="below", light=.3, say="pale glowing crust, under a rain-mouth")
        put(rect(76, 96, 5, 4), h=-62)
        put(rect(76, 96, 1, 4), h=-62, wall=1, say="a bank of pale clay")
        put(squares(4, "26a", "26b"), h=-50, say="the gallery")
        put(squares(4, "26c"), h=-50, say="the bench, behind a corner of rock")
        flight(38, 109, 20, 3, -50.6, -.6, "x", pool="below")
        put(rect(29, 91, 1, 1), h=-50)
    if name == "six":                            # one tunnel, from the den to the crust over the pond, climbing evenly all the way
        put(squares(i))
        ends = [(81, y) for y in range(96, 100)]
        q, best = [(0, *c) for c in ends], {c: 0 for c in ends}
        while q:
            d, x, y = heapq.heappop(q)
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n, w = (x + a, y + b), d + (a * a + b * b) ** .5
                if n in g and (x + a, y) in g and (x, y + b) in g and w < best.get(n, 1e9) - 1e-9:
                    best[n] = w
                    heapq.heappush(q, (w, *n))
        top = max(best.values())
        for c, d in best.items():
            g[c] = {"h": round(-62 + round(d / top * 70) / 70 * 65, 2), "say": "shed skins"}
    walls = {(x + a, y + b) for x, y in g for a in (-1, 0, 1) for b in (-1, 0, 1)} - set(g)
    ox, oy = min(c[0] for c in walls), min(c[1] for c in walls)
    for v in g.values():                    # a hair less than the design, so that a step of 0.6 is never counted as more
        v.update({"h": round(v["h"] * .999, 4)} if "h" in v else {})
    keys = [json.dumps(v, sort_keys=True) for v in g.values()]
    common = max(set(keys), key=lambda k: (keys.count(k), k))
    legend, chars, pool, rows = {".": json.loads(common)}, {common: "."}, iter(STEPS), []
    for y in range(oy, max(c[1] for c in walls) + 1):
        row = ""
        for x in range(ox, max(c[0] for c in walls) + 1):
            if (x, y) not in g:
                row += "#" if (x, y) in walls else " "
                continue
            k = json.dumps(g[(x, y)], sort_keys=True)
            if k not in chars:
                chars[k] = "~" if "pool" in g[(x, y)] and "~" not in legend else next(pool)
                legend[chars[k]] = g[(x, y)]
            row += chars[k]
        rows.append(row.rstrip())
    return {"off": [ox, oy], "tiles": "\n".join(rows), "legend": legend}


out = {n: level(i, n) for i, n in enumerate(NAMES)}
p = HERE / "souls.js"
t, a, b = p.read_text(), "/* tiles:start, written by tiles.py */", "/* tiles:end */"
block = "\nconst OFF = " + json.dumps({n: v["off"] for n, v in out.items()}) + ";\nconst GRID = {" + ",\n".join(f"{n}: {{ legend: {json.dumps(v['legend'])},\n  tiles: `\n{v['tiles']}` }}" for n, v in out.items()) + "};\n"
p.write_text(t[:t.index(a) + len(a)] + block + t[t.index(b):])
print({n: (v["off"], len(v["legend"])) for n, v in out.items()})
