"""Bled Root, drawn on squares of one metre: every room, its floor and its ceiling, once.

    python3 plan.py     writes plan.json (for tools/newworld/dungeon_plan.py) and maps.txt

x runs east and y south from one corner, and heights are metres above the floor of the knot. The machine and the doors are in model.py."""
import json
import math
from pathlib import Path

import heights as H
import model

here = Path(__file__).parent
ramp = lambda x0, a, x1, b: lambda x, y: a + (b - a) * min(1, max(0, (x + .5 - x0) / (x1 - x0)))
fall = lambda y0, a, y1, b: lambda x, y: a + (b - a) * min(1, max(0, (y + .5 - y0) / (y1 - y0)))
slope = H.rise
S = H.SILL


def split(x):
    """The two sides of the Split at x: a cleft between two rings of the wood, bent as the rings are, with the knot at its west end.
    Eleven metres wide for the first eighteen metres of the slope, and five at the top."""
    c = 30 - (5 * math.sin(math.pi * (x + .5 - 20) / 42) if x >= 20 else 0)
    h = H.WIDE / 2 - max(0, x - 44) * (H.WIDE - H.NARROW) / 2 / 17
    if x < 22:
        h = max(h if x > 19 else 0, 8.6 * math.sqrt(max(0, 1 - ((x + .5 - 11.5) / 11.6) ** 2)))
    return math.ceil(c - h), math.floor(c + h)


def door(no, level, x, w, room, floor, up, sign="+"):
    """A doorway from the edge of a room to the wall of the Split, column by column, so that none stops short."""
    out = []
    for q in range(x, x + w):
        a, b = split(q)
        y0, y1 = (room, a) if room <= a else (b, room)
        if y1 > y0:
            out.append((no, level, q, y0, 1, y1 - y0, floor, up, sign))
    return out


# no, level, x, y, w, h, floor, height of the ceiling over it, sign
ROOMS = [
    ("2", "road", 77, 38, 27, 4, ramp(77, 24, 104, 28), 4, "r"), ("2b", "road", 84, 43, 6, 6, 25.5, 4, "h"), ("3", "road", 64, 35, 12, 12, 24, 7, "."), ("3", "road", 76, 39, 1, 2, 24, 3, "."), ("4s", "road", 51, 45, 13, 2, ramp(51, 18, 64, 24), 3, "s"),
    ("4", "top", 47, 36, 15, 7, S["landing"], 4, "."), ("4", "top", 51, 43, 2, 2, 18, 3, "."), *door("4", "top", 58, 2, 36, 18, 3), ("4a", "top", 37, 37, 10, 2, ramp(37, S["ramp"], 47, 18), 3, "s"), ("4b", "top", 43, 33, 14, 2, ramp(43, S["lobby"], 57, 18), 3, "s"), ("4", "top", 55, 35, 2, 1, 18, 3, "."),
    ("5", "top", 40, 9, 19, 11, S["loft"], 4, "."), *door("5", "top", 50, 2, 20, 18, 3),
    ("14", "middle", 25, 33, 12, 6, S["ramp"], 3, "."), *door("14", "middle", 32, 3, 33, 12, 3), ("14", "middle", 34, 28, 4, 2, ramp(34, H.STEP, 38, H.RAMP_FOOT), 3, "s"), ("14", "middle", 34, 30, 1, 1, 12, 3, "s"), ("15", "middle", 28, 12, 7, 6, S["hall"], 3, "."), *door("15", "middle", 32, 2, 18, 12, 3), ("15", "middle", 32, 21, 2, 5, 12, 3, "P"), ("16", "middle", 22, 1, 15, 10, S["hall"], 9, "."), ("16", "middle", 30, 11, 2, 1, 12, 3, "+"),
    ("4c", "low", 37, 32, 6, 4, S["lobby"], 2.5, "."), *door("4c", "low", 40, 2, 32, 8, 2.5), ("21", "low", 31, 33, 4, 3, S["cup"], 2, "."), *door("21", "low", 32, 2, 33, 9.5, 2), ("21", "low", 35, 34, 2, 1, 9.5, 1.9, "v"),
    ("6", "low", 5, 12, 5, 8, S["low_door"], 3.5, "r"), *door("6", "low", 7, 2, 20, 6, 3), ("7", "low", 0, 0, 18, 11, 6, 5, "."), ("7", "low", 7, 11, 2, 1, 6, 3, "+"), ("7", "low", -3, 4, 3, 3, 6, 3, "d"), ("8", "low", -9, 1, 6, 7, 6, 3, "."),
    ("9", "low", -20, 12, 25, 4, ramp(5, 6, -20, 5), 4, "r"), ("9", "low", -20, 16, 4, 30, fall(16, 5, 46, 4.5), 4, "r"),
    ("10", "deep", -20, 46, 4, 4, 4.5, 6, "e"), ("10", "deep", -16, 48, 18, 2, ramp(-16, 4.5, 2, 1), 9, "e"), ("23", "deep", -20, 50, 22, 12, H.LOWER_BED, 24, "R"), ("23", "deep", -5, 58, 7, 4, H.LOWER + .5, 18, "."), ("23", "deep", 0, 50, 2, 8, fall(50, 1, 58, -4), 5, "s"), ("23", "deep", -2, 50, 2, 8, fall(50, H.LOWER - .3, 58, -4), 5, "s"), ("23f", "deep", -20, 50, 5, 5, 11, 18, "R"), ("23", "deep", 2, 59, 14, 2, ramp(2, H.LOWER + .5, 16, S["bottom"]), 3, "s"),
    ("10b", "deep", 3, 45, 7, 6, S["bottom"], 3, "."), ("10", "deep", 2, 48, 1, 2, 1, 3, "e"), *door("10b", "deep", 7, 2, 45, S["bottom"], 3), ("17", "deep", 11, 12, 13, 7, S["bottom"], 5, "."), *door("17", "deep", 13, 3, 19, S["bottom"], 3), ("17c", "deep", 22, 10, 2, 3, 5.6, 6.5, "v"),
    ("6b", "deep", 3, 12, 6, 6, 0, 5.3, "."), ("20", "deep", -13, 24, 10, 12, S["bottom"], 9.5, "."), ("20", "deep", -3, 28, 3, 4, S["bottom"], 4, "="),
    *door("12", "deep", 17, 3, 42, S["bottom"], 3, "|"),
]
for y in range(42, 58):   # the den is round
    h = math.sqrt(max(0, 8 ** 2 - (y + .5 - 50) ** 2))
    a, b = round(24 - h), round(24 + h)
    ROOMS.append(("12", "deep", a, y, b - a, 1, S["bottom"], 6, "."))
SPLIT = [(x, *split(x)) for x in range(0, 62)]
OPEN = "2 2b|2 3|3 4s|4s 4|4 4a|4 4b|4b 4c|4a 14|4 S|4c S|4c 21|S 5|14 S|15 S|15 16|S 21|S 6|6 7|6 9|6 6b|7 8|9 10|10 23|10 10b|10b S|23 12|12 S|16 17c|17c 17|17 S|20 S|10b 23|9 6b|23 23f|10 23f|9 23f|23 lake|S water|10 lake|14 water|15 water|4c water|21 water|6 water|10b water|17 water|12 water|20 water|5 water|4 water".split("|")

LEVELS = [
    ("road", "The upper road and the tapping room, 28 metres falling to 24"), ("top", "The landing, the skin loft and the sheet at its highest, 18 metres"),
    ("middle", "The raft shed, the hall and the sheet in the middle, 12 metres"), ("low", "The low road, the cups and the sheet at its lowest, 6 metres"), ("deep", "The knot, and everything at the bottom, 0 metres"),
]
MARKS = {   # level: (x, y, sign, kind for the drawing)
    "road": [(97, 39, "!", "trap"), (88, 47, "$", "prize"), (85, 44, "X", "hid"), (66, 36, "w", None), (74, 44, "w", None), (64, 45, ">", "stair")],
    "top": [(60, 37, "!", "work"), (60, 39, "!", "work"), (60, 41, "!", "work"), (56, 11, "$", "prize"), (55, 17, "X", "hid"), (57, 10, "!", "trap"), (30, 30, "!", "work"), (52, 34, "!", "trap"), (47, 37, ">", "stair"), (56, 34, ">", "stair"), (32, 28, "B", None), (33, 28, "B", None)],
    "middle": [(30, 30, "!", "work"), (32, 28, "B", None), (33, 28, "B", None), (32, 30, "B", None), (33, 26, "B", None), (28, 35, "O", None), (34, 13, "Z", "bed"), (29, 6, "X", "hid"), (22, 10, ">", "stair"), (24, 9, "!", "trap")],
    "low": [(33, 34, "$", "prize"), (32, 28, "B", None), (33, 28, "B", None), (3, 9, "Z", "bed"), (12, 3, "X", "hid"), (14, 8, "X", "hid"), (-2, 5, "!", "trap"), (-7, 5, "k", "key"), (-7, 3, "$", "prize"), (7, 15, "!", "trap"), (-18, 30, "!", "trap")],
    "deep": [(9, 28, "k", "key"), (13, 33, "X", "hid"), (6, 33, "X", "hid"), (11, 29, "T", "prize"), (15, 26, "X", "hid"), (24, 50, "x", "foe"), (29, 53, "Z", "bed"), (21, 16, "!", "work"), (12, 15, "X", "hid"), (18, 13, "X", "hid"), (14, 13, "!", "work"), (-8, 29, "W", "stair"), (-11, 26, "$", "prize"),
             (6, 14, "X", "hid"), (-12, 48, "!", "trap"), (-5, 49, "!", "trap"), (-12, 56, "X", "hid"), (20, 27, "O", None), (4, 27, "O", None), (12, 35, "O", None)],
}
RING = {"top": 18, "middle": 12, "low": 6, "deep": 0}


def grid(level):
    g = {}
    if level in RING:
        for x, a, b in SPLIT:
            for y in range(a, b):
                z = max(slope(x), RING[level])
                if level != "deep" and slope(x) > RING[level] + .3 and level != "low":
                    z = slope(x)
                g[x, y] = ("o" if slope(x) <= RING[level] + .01 else "/", z if slope(x) <= RING[level] else slope(x))
    for no, lv, x, y, w, h, f, up, c in ROOMS:
        if lv == level:
            for a in range(x, x + w):
                for b in range(y, y + h):
                    g[a, b] = (c, f(a, b) if callable(f) else f)
    if level == "middle":   # the trough
        for a in range(25, 34):
            for b in range(4, 8):
                g[a, b] = ("t", H.TROUGH)
    if level == "low":   # stacked cups, with crooked lanes
        for a, b, w, h in ((1, 1, 4, 3), (1, 6, 2, 2), (5, 6, 3, 3), (7, 1, 2, 3), (11, 1, 5, 1), (11, 4, 2, 5), (15, 4, 2, 3), (15, 9, 2, 1), (1, 10, 3, 1), (9, 6, 1, 3)):
            for q in range(a, a + w):
                for r in range(b, b + h):
                    g[q, r] = ("C", 6)
    for x, y, c, _ in MARKS[level]:
        assert (x, y) in g, (level, x, y, c)
        g[x, y] = (c, g[x, y][1])
    return g


def draw(level, heights=False):
    g = grid(level)
    x0, x1, y0, y1 = min(x for x, _ in g) - 1, max(x for x, _ in g) + 2, min(y for _, y in g) - 1, max(y for _, y in g) + 2
    near = lambda x, y: any((x + i, y + j) in g for i in (-1, 0, 1) for j in (-1, 0, 1))
    rule = "    " + "".join(str(abs(x) // 10 % 10) if x % 10 == 0 else " " for x in range(x0, x1))
    digit = lambda v: "-" if v < -.4 else str(int(v + .5) % 10)
    return [rule, *(f"{y:3} " + "".join((digit(g[x, y][1]) if heights else g[x, y][0]) if (x, y) in g else "#" if near(x, y) else " " for x in range(x0, x1)).rstrip() for y in range(y0, y1))], x0


def boxes():
    out = []
    for no, _, x, y, w, h, f, up, _ in ROOMS:
        if callable(f) and w >= h:
            parts = [(x + i, y, min(2, w - i), h) for i in range(0, w, 2)]
        elif callable(f):
            parts = [(x, y + i, w, min(2, h - i)) for i in range(0, h, 2)]
        else:
            parts = [(x, y, w, h)]
        for a, b, c, e in parts:
            v = [f(q, r) if callable(f) else f for q in range(a, a + c) for r in range(b, b + e)]
            out.append([no, a, b, c, e, round(min(v), 1), round(max(v) + up, 1)])
    out += [["S", x, a, 1, b - a, round(slope(x), 1), H.ROOF] for x, a, b in SPLIT]
    out += [["water", x, a, 1, b - a, round(slope(x), 1), H.WATER[3]] for x, a, b in SPLIT if slope(x) < H.WATER[3]]
    return [*out, ["lake", -20, 50, 22, 8, H.LOWER_BED, H.LOWER]]


def text():
    s = ["One square is one metre. # solid wood. o the sheet, when it's at this height (on the last map, the red floor). / the slope of the Split where it's above that. x somebody who fights (one who is hidden: X). k key. + door or gate. | the night gate. ! chain, wheel, lever or trap. $ chest or prize. Z bed. > stair or chute. O solid cover. C stacked cups. w something hanging. B the raft. P the pier. t the trough. T the First Tap (drawn as a prize on the plan). W the worm. R the lower river. e the strand. d the drum. = the red plug. v a chute or a crawlway.",
         "All the maps but the first share the same squares: x and y mean the same place on each, so one can be laid over another. A number at the top is tens of metres; west of nought they count down again. The second drawing of each gives the height of the floor in whole metres by its last digit; - is below nought.", "",
         "== The river bank, 29 metres, turned so that its top is the building's east", *here.joinpath("bank.txt").read_text().splitlines(), ""]
    for lv, name in LEVELS:
        s += [f"== {name} ({lv}), x from {draw(lv)[1]}", *draw(lv)[0], "", "heights", *draw(lv, True)[0], ""]
    s += ["== The building cut from east to west, with every height in metres (section)", "# wood or earth. = where the sheet stands at each of the three heights. A room is drawn with the last figure of its number. One letter across is two metres.", ""]
    s += section("Along the Split itself, with the rooms at its two ends", lambda q: q[0] in ("S", "2", "3", "20"))
    s += section("The rooms north of it", lambda q: q[0] in ("5", "15", "16", "17", "6", "7", "8", "17c") and q[2] < 24 and True)
    s += section("The rooms south of it", lambda q: q[0] in ("4", "4a", "4b", "4c", "14", "12", "10b", "21", "10", "23", "23f") and q[2] > 28)
    return "\n".join(s)


def section(title, pick):
    """A cut from east to west: two metres to a square across, one metre up."""
    b = [q for q in boxes() if q[0] not in ("water", "lake") and pick(q)]
    out = [title]
    for z in range(31, -11, -1):
        row = ""
        for x in range(-22, 106, 2):
            hit = next((q for q in b if q[1] < x + 2 and q[1] + q[3] > x and q[5] <= z < q[6]), None)
            c = "#" if z < 29 else " "
            if hit:
                c = ("=" if z + 1 in (6, 12, 18) else ".") if hit[0] == "S" else {"17c": "7", "23f": "3"}.get(hit[0], hit[0][-1] if hit[0][-1].isdigit() else hit[0][0])
            row += c
        out.append(f"{z:4} {row}" + ("  the ground, 29" if z == 28 else "  the river's top, 28" if z == 27 else ""))
    return [*out, ""]


def level(lv, name):
    rooms = [[no, x, y, w, h] for no, l, x, y, w, h, *_ in ROOMS if l == lv and not (no == "12" and h == 1)]
    if lv == "deep":
        rooms.append(["12", 24, 50, 8])
    if lv in RING:
        rooms.append(["11" if lv == "deep" else "S", 11.5, 30, 8.5])
        for a, b in ((20, 27), (27, 34), (34, 41), (41, 48), (48, 55), (55, 62)):
            p = [split(x) for x in range(a, b)]
            rooms.append(["", a, min(q[0] for q in p), b - a, max(q[1] for q in p) - min(q[0] for q in p)])
    big = {}   # only the largest piece of a room carries its number
    for r in rooms:
        big[r[0]] = max(big.get(r[0], 0), r[3] * r[-1])
    rooms = [[r[0] if r[3] * r[-1] == big[r[0]] else r[0] + "x", *r[1:]] for r in rooms]
    x0 = min(r[1] - (r[3] if len(r) == 4 else 0) for r in rooms) - 1
    y0 = min(r[2] - (r[3] if len(r) == 4 else 0) for r in rooms) - 1
    return {"name": name, "rooms": [[r[0], round(r[1] - x0, 1), round(r[2] - y0, 1), *r[3:]] for r in rooms], "ways": [], "marks": [[k, x + .5 - x0, y + .5 - y0] for x, y, _, k in MARKS[lv] if k]}


BANK = {"name": "The river bank, 29 metres", "rooms": [["1", 1, 1, 46, 21]], "ways": [], "marks": [["foe", 19, 18], ["foe", 26, 19], ["foe", 35, 16], ["foe", 40, 9], ["prize", 20, 11]]}
if __name__ == "__main__":
    D = {"id": "bled-root", "name": "Bled Root", "levels": [BANK] + [level(*x) for x in LEVELS], "start": "1", "goal": "end", "exit": "1", "state": model.START, "links": model.LINKS, "acts": model.ALL, "needed": model.NEEDED,
         "boxes": boxes(), "open": [x.split() for x in OPEN]}
    (here / "plan.json").write_text(json.dumps({"dungeons": [D]}))
    (here / "maps.txt").write_text(text())
    d = (here / "design.md").read_text()      # the table of heights in the design is written from heights.py
    a, b = "<!-- heights -->\n", "\n<!-- /heights -->"
    if a in d:
        (here / "design.md").write_text(d[:d.index(a) + len(a)] + H.table() + d[d.index(b):])
