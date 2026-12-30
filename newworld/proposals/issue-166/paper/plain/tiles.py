"""The squares of Ninth Shaft, one a metre: writes them into plain.js between its markers, maps.txt beside it, and plan.json.

    ~/.argonia/venv/bin/python tiles.py        (from anywhere)

Heights are metres, with the grass at the head of the shaft at 0. x runs east, y south."""
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).parent


class Map:
    def __init__(self, w, h):
        self.w, self.h, self.c = w, h, {}

    def put(self, x, y, w, d, **p):
        for j in range(y, y + d):
            for i in range(x, x + w):
                self.c[i, j] = dict(p)

    def out(self):
        """Walls of '#' round everything that has a floor, and a legend letter for every other sort of square."""
        for (x, y) in [k for k, v in self.c.items() if not v.get("wall")]:
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    self.c.setdefault((x + i, y + j), {"wall": 1})
        letters = iter("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$%&*+=;:,?!<>/|^")
        names, legend, rows = {'{"wall": 1}': "#"}, {}, []
        for y in range(self.h):
            r = ""
            for x in range(self.w):
                v = self.c.get((x, y))
                if v is None:
                    r += " "
                    continue
                k = json.dumps(v)
                if k not in names:
                    names[k] = next(letters)
                    legend[names[k]] = v
                r += names[k]
            rows.append(r.rstrip() or " ")                                                     # the game drops empty rows at the top
        return {"legend": legend, "tiles": "\n" + "\n".join(rows)}


def mine():
    m = Map(90, 97)
    m.put(22, 37, 13, 11, h=0, say="wet grass")                                          # the clearing
    m.put(30, 24, 12, 12, h=-17, say="burnt timbers, 5 metres below the landing")         # the shaft
    # the stair down the inside of it, two wide: 28 steps in 4 flights, a flat square at each corner
    n, h = 0, 0.0
    flights = [[(x, 34, 1, 2) for x in (35, 34, 33, 32)], [(30, 34, 2, 2)], [(30, y, 2, 1) for y in range(33, 25, -1)], [(30, 24, 2, 2)],
               [(x, 24, 1, 2) for x in range(32, 40)], [(40, 24, 2, 2)], [(40, y, 2, 1) for y in range(26, 34)]]
    for f in flights:
        for sq in f:
            if len(f) > 1:
                n += 1
                h = round(-12 * n / 28, 2)
            m.put(*sq, h=h, say="timber stair" if len(f) > 1 else "timber landing on the stair")
    m.put(34, 36, 2, 1, h=0, say="the top of the stair")
    m.put(37, 34, 5, 2, h=-12, say="the landing")
    m.put(42, 33, 3, 2, h=-12)                                                             # through the gate
    m.put(45, 20, 20, 16, h=-12)                                                           # the hall
    m.put(60, 21, 3, 3, h=-39, pool="well", ceil=33, say="the hauling well, black water 22.6 metres down")
    m.put(60, 24, 3, 1, h=-34, ceil=28, say="a stone sill at the foot of the well, just above the water")
    m.put(39, 36, 2, 6, h=-12)                                                             # the crooked passage
    m.put(38, 42, 12, 10, h=-12)                                                           # the berths
    m.put(50, 45, 26, 3, h=-12)                                                            # the iron gallery
    m.put(56, 44, 1, 1, h=-12)
    m.put(54, 39, 6, 5, h=-12)                                                             # the pay office
    m.put(76, 42, 10, 10, h=-12)                                                           # the winding floor
    for i in range(32):
        m.put(80, 52 + i, 3, 1, h=round(-8 * (i + 1) / 32, 2) - 12, say="the ore track, falling one metre in four")
    for x, y in ((78, 62), (83, 73)):
        m.put(x, y, 2, 2, h=round(-8 * (y - 50) / 32, 2) - 12, say="a refuge hole cut in the side wall")
    m.put(76, 84, 10, 11, h=-20)                                                           # the foot of the track
    m.put(46, 91, 30, 3, h=-20)                                                            # the lower gallery
    m.put(64, 87, 8, 8, h=-20)                                                             # the guards' barricade
    m.put(56, 91, 3, 2, h=-20, say="old planks over a hole, wall to beam")
    m.put(56, 93, 3, 1, h=-20, say="planks lying on a thick beam")
    return m


def vale():
    m, r = Map(66, 62), random.Random(9)
    m.put(4, 24, 52, 34, h=-34, say="moss")
    m.put(4, 4, 30, 20, h=-34, say="moss")
    m.put(34, 4, 28, 22, h=-40, pool="lake", say="the lake")
    m.put(34, 21, 22, 3, h=-35.2, pool="lake", say="shallows")
    for y in range(4, 24):
        m.put(34, y, 2, 1, h=-35.2, pool="lake", say="shallows")
    m.put(34, 24, 22, 2, h=-34, say="black sand")
    m.put(56, 26, 7, 12, h=-20, say="the ledge")
    m.put(60, 22, 3, 4, h=-20, say="the ledge, over the water")
    n = 24                                                                                  # the cut path: 24 steps, south down the cleft and back north
    for i in range(14):
        m.put(61, 38 + i, 2, 1, h=round(-20 - 14 * (i + 1) / n, 2), say="the cut path down the cliff")
    m.put(60, 50, 1, 2, h=round(-20 - 14 * 15 / n, 2), say="the cut path down the cliff")
    m.put(58, 50, 2, 2, h=round(-20 - 14 * 16 / n, 2), say="the cut path down the cliff")
    for i in range(8):
        m.put(58, 49 - i, 2, 1, h=round(-20 - 14 * (17 + i) / n, 2), say="the cut path down the cliff")
    m.put(56, 42, 2, 2, h=-34, say="moss")
    # the little xanmeer: two steps, a passage from the east, a room
    m.put(6, 6, 16, 16, h=-32, say="a stone step of the xanmeer, 2 metres up")
    m.put(8, 8, 12, 12, h=-30, say="the upper step of the xanmeer")
    m.put(9, 9, 10, 10, wall=1)
    m.put(11, 11, 6, 6, h=-34, ceil=3)
    m.put(17, 13, 5, 2, h=-34, ceil=2.4)
    for x in (17, 18, 19, 20, 21):
        for y in (12, 15):
            m.put(x, y, 1, 1, wall=1)
    m.put(29, 33, 4, 4, h=-30, say="the top of the rock, 4 metres up")
    m.put(30, 58, 2, 3, h=-34, ceil=2.2)                                                   # to Red Chimney
    for _ in range(46):                                                                     # the fern wood
        x, y = r.randint(5, 52), r.randint(26, 54)
        for i in range(r.randint(3, 6)):
            for j in range(r.randint(2, 4)):
                if m.c.get((x + i, y + j), {}).get("say") == "moss" and not (26 <= x + i <= 35 and 30 <= y + j <= 39):
                    m.put(x + i, y + j, 1, 1, h=-34, ceil=1.3, say="ferns higher than a person: nothing is seen through them but under the fronds")
    for _ in range(40):
        x, y = r.randint(5, 53), r.randint(27, 55)
        if m.c[x, y].get("say", "").startswith(("moss", "ferns")) and not (26 <= x <= 35 and 30 <= y <= 39) and not 29 <= x <= 32:
            m.put(x, y, 1, 1, h=-24, wall=1, say="the trunk of a tree fern")
    return m


def drown():
    m = Map(24, 46)
    w = dict(pool="gallery")
    m.put(9, 38, 3, 6, h=-37.2, ceil=2.4, **w)                                             # the mouth
    m.put(9, 25, 2, 13, h=-37.2, ceil=2.2, **w)                                            # the first length
    m.put(6, 17, 9, 8, h=-37.2, ceil=3, **w)                                               # the sunk store
    m.put(15, 20, 6, 2, h=-37.2, ceil=2.2, **w)                                            # the blind branch
    m.put(9, 4, 2, 13, h=-37.2, ceil=2.2, **w)                                             # to the well
    return m


# ---------- the plan: the rooms by number, what stands where, and how it can be played ----------
ROOMS = {
    "mine": [[1, 22, 37, 13, 11], [2, 30, 24, 12, 12], [4, 37, 34, 5, 2], [5, 39, 36, 2, 6], [6, 38, 42, 12, 10], [7, 54, 39, 6, 5], [8, 50, 45, 26, 3], [9, 76, 42, 10, 10],
             [10, 80, 52, 3, 32], [21, 60, 21, 3, 3], [22, 45, 20, 20, 16], [23, 42, 33, 3, 2]],
    "low": [[11, 75, 84, 10, 11], [12, 64, 87, 8, 8], [13, 46, 91, 18, 3], [24, 56, 91, 3, 3]],
    "vale": [[14, 56, 22, 7, 16], [15, 58, 38, 5, 14], [16, 5, 22, 51, 36], [17, 29, 33, 4, 4], [18, 6, 6, 16, 16], [19, 34, 4, 26, 20], [25, 30, 58, 2, 3]],
    "drown": [[20, 9, 4, 2, 40], [20, 6, 17, 9, 8], [20, 15, 20, 6, 2]],
}
MARKS = {
    "mine": [["hid", 38, 24], ["foe", 42, 49], ["foe", 44, 43], ["foe", 47, 50], ["hid", 84, 43], ["hid", 78, 63], ["foe", 47, 23], ["foe", 54, 24], ["foe", 54, 31],
             ["trap", 39, 40], ["trap", 64, 46], ["trap", 81, 49], ["work", 43, 33], ["work", 58, 21], ["work", 81, 45], ["stair", 30, 34], ["stair", 40, 34],
             ["ore", 53, 45], ["ore", 58, 47], ["ore", 61, 45], ["ore", 67, 47], ["ore", 72, 45], ["key", 47, 24], ["prize", 61, 22], ["prize", 45, 51], ["prize", 58, 41], ["prize", 42, 43], ["bed", 54, 40]],
    "low": [["foe", 50, 92], ["trap", 57, 92], ["ore", 57, 91], ["prize", 66, 90]],
    "vale": [["foe", 30, 29], ["foe", 48, 27], ["foe", 24, 13], ["trap", 13, 13], ["prize", 11, 13], ["prize", 32, 33], ["bed", 30, 35], ["stair", 62, 30], ["stair", 58, 4], ["stair", 30, 60]],
    "drown": [["hid", 13, 22], ["hid", 13, 23], ["hid", 12, 24], ["prize", 8, 21], ["prize", 19, 20], ["stair", 10, 43], ["stair", 10, 4]],
}
NAMES = {"mine": "The upper level, 12 metres down, with the clearing (0) and the ore track (falling to -20)", "low": "The lower level, 20 metres down", "vale": "The sunken valley, 34 metres down, with the ledge at -20",
         "drown": "The drowned gallery, floor 37 metres down"}
CROP = {"mine": (21, 19, 88, 85), "low": (45, 83, 87, 96), "vale": (3, 3, 63, 61), "drown": (5, 3, 22, 45)}
GLYPH = {"foe": "!", "hid": "?", "trap": "^", "work": "&", "stair": ">", "ore": "$", "key": "k", "prize": "*", "bed": "="}
PLAY = {
    "start": 1, "exit": 1, "goal": 26,
    "state": {"safiya": "alive", "gate": "barred", "key": "no", "box": "down", "planks": "whole", "truck": "up"},
    "links": [
        [1, 2, {}], [2, 4, {}], [2, 3, {}], [3, 4, {}], [4, 5, {}], [5, 6, {}], [6, 8, {}], [8, 7, {}], [8, 9, {}], [9, 10, {}], [10, 11, {}], [11, 12, {}], [12, 13, {}], [13, 24, {}], [13, 14, {}],
        [14, 15, {}], [15, 16, {}], [14, 16, {}], [14, 19, {}, "oneway"], [16, 17, {}], [16, 18, {}], [16, 19, {}], [16, 25, {}], [25, 1, {}], [19, 20, {}], [20, 21, {}], [21, 22, {}], [22, 23, {}],
        [23, 4, {"gate": "open"}], [1, 26, {"safiya": ["dead", "bought"]}, "oneway"]],
    "acts": [
        {"at": 4, "do": "buy peace through the hatch", "if": {"safiya": "alive", "gate": "barred"}, "set": {"safiya": "bought", "gate": "open"}},
        {"at": 22, "do": "buy peace in the hall", "if": {"safiya": "alive"}, "set": {"safiya": "bought", "gate": "open"}},
        {"at": 22, "do": "kill Safiya", "if": {"safiya": ["alive", "bought"]}, "set": {"safiya": "dead"}},
        {"at": 22, "do": "take her key", "if": {"safiya": "dead"}, "set": {"key": "yes"}},
        {"at": 22, "do": "wind up the box", "if": {"safiya": ["dead", "bought"], "box": "down"}, "set": {"box": "up"}},
        {"at": 22, "do": "open the box", "if": {"key": "yes", "box": "up"}, "set": {"box": "open"}},
        {"at": 23, "do": "lift the bar off the gate", "if": {"gate": "barred"}, "set": {"gate": "open"}},
        {"at": 9, "do": "knock out the chock", "if": {"truck": "up"}, "set": {"truck": "down"}},
        {"at": 13, "do": "break the planks", "if": {"planks": "whole"}, "set": {"planks": "gone"}}],
    "needed": [],
}


def plan(maps):
    levels = [{"name": NAMES[k], "rooms": ROOMS[k], "ways": [], "marks": [[m, x + .5, y + .5] for m, x, y in MARKS[k]]} for k in ROOMS]
    (HERE / "plan.json").write_text(json.dumps({"dungeons": [{"id": "ninth-shaft", "name": "Ninth Shaft", "levels": levels, **PLAY}]}, indent=1) + "\n")


def sheets(maps):
    """The four levels on one-metre squares, for design.md."""
    out = []
    for k, (x0, y0, x1, y1) in CROP.items():
        m = maps["mine" if k == "low" else k]
        marks = {(int(x), int(y)): GLYPH[g] for g, x, y in MARKS[k]}
        num = {}
        for no, x, y, w, h in ROOMS[k]:
            t = str(no)
            for i, c in enumerate(t):
                num.setdefault((x + w // 2 - (len(t) > 1) + i, y + h // 2), c)
        L = ["     " + "".join(str(x // 10) if x % 10 == 0 else " " for x in range(x0, x1)), "     " + "".join(str(x % 10) for x in range(x0, x1))]
        for y in range(y0, y1):
            row = ""
            for x in range(x0, x1):
                c = m.c.get((x, y))
                near = any((x + i, y + j) in m.c and not m.c[x + i, y + j].get("wall") for i in (-1, 0, 1) for j in (-1, 0, 1))
                say = (c or {}).get("say", "")
                row += (marks.get((x, y)) or num.get((x, y)) or ("," if "pool" in c or "water" in say else '"' if say.startswith("ferns") else "/" if "stair" in say or "path" in say or "track" in say else "_" if "planks" in say else "o" if "timbers" in say else ":" if k == "vale" and c["h"] > -33 else ".")) if c and not c.get("wall") else "T" if c and "trunk" in say else "#" if near else " "
            L.append(f"{y:4} {row}".rstrip())
        out.append(f"### {NAMES[k]}\n\n```text\n" + "\n".join(L) + "\n```\n")
    f = HERE / "design.md"
    if f.exists():
        f.write_text(re.sub(r"(<!-- maps:start -->\n).*?(<!-- maps:end -->)", lambda q: q[1] + "\n" + "\n".join(out) + "\n" + q[2], f.read_text(), flags=re.S))


def main():
    maps = {"mine": mine(), "vale": vale(), "drown": drown()}
    grid = {k: v.out() for k, v in maps.items()}
    js = "const GRID = {\n" + ",\n".join(f'{k}: {{ legend: {json.dumps(g["legend"])},\n  tiles: `{g["tiles"]}` }}' for k, g in grid.items()) + "};\n"
    f = HERE / "plain.js"
    if f.exists():
        f.write_text(re.sub(r"(/\* tiles:start.*?\*/\n).*?(/\* tiles:end \*/)", lambda q: q[1] + js + q[2], f.read_text(), flags=re.S))
    txt = []
    for k, g in grid.items():
        txt.append(f"{k}\n" + "\n".join(f"  {c}  {v.get('h', '')}  {v.get('say', '')}{' water ' + v['pool'] if 'pool' in v else ''}{' solid' if v.get('wall') else ''}" for c, v in g["legend"].items()))
        rows = g["tiles"].strip("\n").split("\n")
        txt.append("     " + "".join(str(i // 10 % 10) if i % 10 == 0 else " " for i in range(90)) + "\n" + "\n".join(f"{i:4} {r}" for i, r in enumerate(g["tiles"].split("\n")[1:])))
    plan(maps)
    sheets(maps)
    (HERE / "maps.txt").write_text("\n\n".join(txt) + "\n")


if __name__ == "__main__":
    main()
