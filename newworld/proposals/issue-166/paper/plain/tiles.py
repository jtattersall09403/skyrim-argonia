"""The squares of Ninth Shaft, one a metre: writes maps.txt, plan.json, plan-from-red-chimney.json, the sheets in design.md and the section drawing.

    ~/.argonia/venv/bin/python tiles.py            (from anywhere)
    ~/.argonia/venv/bin/python tiles.py --play     as well, the squares into plain.js between its markers: only when the playable version is being brought into line

Heights are metres, with the grass at the head of the shaft at 0. x runs east, y south. The mine's and the drowned gallery's squares are the building's own. A square (x, y) of the
valley is (x - 36, y + 19) in the building."""
import json
import random
import re
import sys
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
        letters = iter("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$%&*+=;:,?!<>/|^@~_[]{}àéîõü")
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
    m = Map(106, 64)
    m.put(22, 37, 13, 11, h=0, say="wet grass")                                          # the clearing
    m.put(30, 24, 12, 12, h=-17, say="burnt timbers, 5 metres below the landing")         # the shaft
    # the stair down the inside of it, two wide: 28 squares in 4 flights (about 56 treads), a flat square at each corner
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
    m.put(42, 33, 3, 2, h=-12)                                                             # the recess, with the gate at its far end
    m.put(45, 20, 22, 16, h=-12)                                                           # the hall
    m.put(45, 36, 7, 4, h=-12)                                                             # and its south-west corner, where the steps start
    for i in range(5):
        m.put(47, 36 - i, 2, 1, h=round(-11.4 + .6 * i, 2), say="wooden steps up to the platform")
    m.put(45, 22, 4, 10, h=-9, noclimb=1, say="a timber platform, 3 metres up, boarded in underneath, with the boards leaning out")
    m.put(45, 20, 4, 2, wall=1)                                                            # rock, between the platform and the north wall
    m.put(60, 21, 3, 3, h=-39, pool="well", ceil=33, say="the hauling well, black water 22.6 metres down")
    m.put(60, 24, 1, 1, h=-33.2, ceil=28, say="a stone sill at the foot of the well, a metre and a half above the water")
    m.put(61, 24, 1, 1, h=-33.7, ceil=28, say="the sill, going down in steps")
    m.put(62, 24, 1, 1, h=-34.2, ceil=28, say="the lowest dry step of the sill")
    m.put(62, 23, 1, 1, h=-34.7, ceil=29, say="a step cut in the rock, just under the water")
    m.put(62, 22, 1, 1, h=-35.2, pool="well", ceil=29, say="a step cut in the rock, under the water")
    m.put(37, 36, 2, 3, h=-12)                                                             # the crooked passage: south, east, south
    m.put(39, 37, 3, 2, h=-12)
    m.put(40, 39, 2, 3, h=-12)
    m.put(38, 42, 12, 10, h=-12)                                                           # the berths
    m.put(50, 45, 2, 2, h=-12)                                                             # and out of them
    for y in range(42, 61):                                                                # the churn, worked out, floor at -20
        for x in range(52, 70):
            if abs((x - 60.5) / 9) ** 3 + abs((y - 51) / 9.6) ** 3 <= 1:
                m.put(x, y, 1, 1, h=-20, **({"say": "burnt timbers, some of them on end: the lower staging, where it fell"} if y < 53 else {}))
    lean = dict(h=-12, noclimb=1, say="old staging, 8 metres above the floor of the cavern")
    m.put(52, 43, 2, 4, **lean)
    m.put(52, 42, 18, 2, **lean)
    m.put(70, 42, 2, 2, h=-12)
    m.put(72, 39, 8, 7, h=-12)                                                             # the pay office
    m.put(74, 46, 1, 1, h=-11.4, say="rough steps")
    m.put(74, 47, 1, 1, h=-10.8, say="rough steps")
    m.put(70, 48, 5, 4, h=-10.2, say="a shelf of rock, 10 metres above the floor of the cavern")
    for x, y, w, d in ((80, 41, 6, 1), (85, 42, 1, 5), (86, 46, 5, 1), (90, 47, 1, 3), (91, 49, 3, 1)):
        m.put(x, y, w, d, h=-12, ceil=1.9, say="a crawl of a passage through fallen rock")
    m.put(94, 47, 10, 11, h=-12)                                                           # the winding floor
    for i in range(24):
        m.put(93 - i, 54, 1, 3, h=round(-12 - 8 * (i + 1) / 24, 2), say="the ore track, falling one metre in three")
    m.put(83, 52, 2, 2, h=round(-12 - 8 * 10 / 24, 2), say="a refuge hole cut in the side wall")
    m.put(72, 57, 2, 2, h=round(-12 - 8 * 21 / 24, 2), say="a refuge hole cut in the side wall")
    m.put(27, 54, 25, 3, h=-20)                                                            # the lower gallery
    m.put(43, 54, 3, 2, h=-20, say="old planks over a hole, wall to beam")
    m.put(43, 56, 3, 1, h=-20, say="planks lying on a thick beam")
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
    m.put(53, 12, 4, 3, h=-38, pool="lake", say="a bank under the lake, where a bird went down")
    m.put(56, 26, 7, 13, h=-20, say="the ledge")
    m.put(60, 22, 3, 4, h=-20, say="the ledge, over the water")
    n = 24                                                                                  # the cut path: 24 steps, south down the cleft and back north
    for i in range(14):
        m.put(61, 39 + i, 2, 1, h=round(-20 - 14 * (i + 1) / n, 2), say="the cut path down the cliff")
    m.put(60, 51, 1, 2, h=round(-20 - 14 * 15 / n, 2), say="the cut path down the cliff")
    m.put(58, 51, 2, 2, h=round(-20 - 14 * 16 / n, 2), say="the cut path down the cliff")
    for i in range(8):
        m.put(58, 50 - i, 2, 1, h=round(-20 - 14 * (17 + i) / n, 2), say="the cut path down the cliff")
    m.put(56, 43, 2, 2, h=-34, say="moss")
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
    m = Map(66, 32)
    w = dict(pool="gallery")
    m.put(26, 23, 6, 3, h=-37.2, ceil=2.4, **w)                                            # the mouth, in the lake's east wall
    m.put(32, 24, 8, 2, h=-37.2, ceil=2.2, **w)                                            # the first length
    m.put(40, 20, 7, 9, h=-37.2, ceil=2.4, **w)                                            # the sunk store
    m.put(42, 14, 2, 6, h=-37.2, ceil=2.2, **w)                                            # the blind branch
    m.put(47, 24, 5, 2, h=-37.2, ceil=2.2, **w)                                            # on to the well, with a bend in it
    m.put(52, 21, 2, 5, h=-37.2, ceil=2.2, **w)
    m.put(54, 21, 6, 2, h=-37.2, ceil=2.2, **w)
    for x, y, wd, d in AIR:
        m.put(x, y, wd, d, h=-37.2, ceil=3.6, say="air under the roof, and a white rag on the rope", **w)
    return m


AIR = [(34, 24, 2, 2), (44, 26, 3, 3), (52, 22, 2, 2)]


# ---------- the plan: the rooms by number, what stands where, and how it can be played ----------
ROOMS = {
    "mine": [[1, 22, 37, 13, 11], [2, 30, 24, 12, 12], [4, 37, 34, 5, 2], [5, 37, 36, 5, 6], [6, 38, 42, 12, 10], [7, 52, 42, 18, 4], [8, 72, 39, 8, 7], [9, 70, 48, 5, 4], [10, 80, 41, 14, 9],
             [11, 94, 47, 10, 11], [12, 70, 54, 24, 3], [13, 52, 46, 18, 15], [14, 46, 54, 6, 3], [15, 43, 54, 3, 3], [14, 27, 54, 16, 3], [25, 60, 21, 3, 4], [26, 45, 20, 22, 16], [26, 45, 36, 7, 4], [27, 42, 33, 3, 2]],
    "vale": [[16, 56, 22, 7, 17], [17, 58, 39, 5, 14], [18, 5, 22, 51, 36], [19, 29, 33, 4, 4], [20, 6, 6, 16, 16], [21, 34, 4, 26, 20], [28, 30, 58, 2, 3]],
    "drown": [[22, 26, 23, 14, 3], [23, 40, 20, 7, 9], [23, 42, 14, 2, 6], [24, 47, 21, 13, 5]],
}
MARKS = {
    "mine": [["hid", 38, 24], ["foe", 42, 49], ["foe", 44, 43], ["foe", 47, 50], ["hid", 71, 49], ["hid", 102, 49], ["hid", 83, 52], ["foe", 48, 27], ["foe", 49, 34], ["foe", 53, 34], ["foe", 62, 24], ["foe", 47, 54], ["foe", 36, 54],
             ["trap", 40, 40], ["trap", 62, 42], ["trap", 96, 55], ["trap", 44, 54], ["work", 45, 33], ["work", 58, 21], ["work", 99, 51], ["work", 64, 42], ["stair", 30, 34], ["stair", 40, 34], ["stair", 26, 55],
             ["ore", 55, 42], ["ore", 61, 42], ["ore", 73, 51], ["ore", 58, 47], ["ore", 48, 54], ["ore", 43, 55], ["key", 47, 26], ["prize", 61, 22], ["prize", 45, 51], ["prize", 76, 41], ["prize", 56, 52], ["bed", 73, 39]],
    "vale": [["foe", 30, 29], ["foe", 48, 27], ["foe", 24, 13], ["trap", 13, 13], ["prize", 11, 13], ["prize", 32, 33], ["prize", 30, 35], ["bed", 61, 27], ["stair", 62, 30], ["stair", 61, 5], ["stair", 30, 60]],
    "drown": [["hid", 41, 21], ["hid", 42, 27], ["hid", 45, 22], ["hid", 43, 24], ["prize", 41, 28], ["prize", 42, 14], ["stair", 26, 24], ["stair", 59, 21]],
}
COVER = {"mine": [(31, 25, 1, 1), (41, 44, 1, 1), (45, 44, 1, 1), (48, 45, 1, 1), (41, 49, 1, 1), (45, 49, 1, 1), (48, 49, 1, 1), (56, 43, 2, 1), (65, 43, 1, 1), (76, 41, 1, 2), (72, 50, 1, 1), (98, 49, 3, 2),
                  (57, 45, 1, 9), (57, 57, 1, 2), (51, 26, 8, 2), (59, 26, 2, 2), (46, 32, 1, 1), (64, 29, 1, 2), (50, 34, 3, 1)],
         "vale": [(46, 24, 7, 1)], "drown": [(40, 27, 1, 2)]}
NAMES = {"mine": "The mine, at 0, -12 and -20", "vale": "The sunken valley, at -34", "drown": "The drowned gallery, at -37"}
NOTES = {"mine": "The clearing is at 0, the upper level at -12, and the cavern's floor and the lower gallery at -20.", "vale": "The ledge is at -20. Square (x, y) here is (x - 36, y + 19) in the building.",
         "drown": "It runs east from the lake, under the shaft and the hall, to the well."}
CROP = {"mine": (21, 19, 105, 62), "vale": (3, 3, 63, 61), "drown": (25, 13, 62, 30)}
GLYPH = {"foe": "!", "hid": "?", "trap": "^", "work": "&", "stair": ">", "ore": "$", "key": "k", "prize": "*", "bed": "b"}
STATE = {"safiya": "up", "paid": "no", "gate": "barred", "key": "no", "box": "down", "planks": "whole", "wall": "whole", "corvus": "alive", "pick": "no", "ore": "no"}
LINKS = [
    [1, 3, {}], [3, 2, {}], [3, 4, {}], [4, 5, {}], [5, 6, {}], [6, 7, {}], [7, 8, {}], [8, 9, {}], [8, 10, {}], [10, 11, {}], [11, 12, {}], [12, 13, {}],
    [9, 13, {}], [13, 7, {}, "climb"], [7, 13, {}, "oneway", "a fall of 8 metres on to burnt timbers, about 130 health"], [13, 14, {"wall": "broken"}], [14, 15, {}], [14, 16, {}],
    [16, 17, {}], [17, 18, {}], [16, 18, {}], [16, 21, {}, "oneway", "a leap of 14 metres into deep water"], [18, 19, {}], [18, 20, {}], [18, 21, {}], [18, 28, {}], [21, 22, {}], [22, 23, {}], [23, 24, {}], [24, 25, {}], [25, 26, {}],
    [4, 27, {}], [26, 27, {"gate": "open"}], [1, 29, {"safiya": "beaten", "ore": "six"}, "oneway", "finished"]]
ACTS = [
    {"at": 4, "do": "buy leave to dig through the bars: the gate stays shut", "if": {"paid": "no", "safiya": "up"}, "set": {"paid": "yes"}},
    {"at": 7, "do": "take Meeli's pick out of the vein", "if": {"pick": "no"}, "set": {"pick": "yes"}},
    {"at": 11, "do": "kill Corvus", "if": {"corvus": "alive"}, "set": {"corvus": "dead"}},
    {"at": 11, "do": "throw the brake", "if": {"wall": "whole"}, "set": {"wall": "broken"}},
    {"at": 12, "do": "go eight metres along the track with Corvus alive, and he throws it", "if": {"wall": "whole", "corvus": "alive", "paid": "no"}, "set": {"wall": "broken"}},
    {"at": 26, "do": "beat Safiya and take her key", "if": {"safiya": "up"}, "set": {"safiya": "beaten", "key": "yes"}},
    {"at": 26, "do": "wind up the box", "if": {"safiya": "beaten", "box": "down"}, "set": {"box": "up"}},
    {"at": 26, "do": "open the box", "if": {"key": "yes", "box": "up"}, "set": {"box": "open"}},
    {"at": 26, "do": "take off the chain and lift the bar", "if": {"gate": "barred", "key": "yes"}, "set": {"gate": "open"}},
    {"at": 7, "do": "cut six pieces of iron from the staging", "if": {"ore": "no", "pick": "yes"}, "set": {"ore": "six"}},
    {"at": 13, "do": "cut six pieces of iron in the cavern and the gallery", "if": {"ore": "no", "pick": "yes"}, "set": {"ore": "six"}},
    {"at": 14, "do": "the planks break under an alit, or under you", "if": {"planks": "whole"}, "set": {"planks": "broken"}}]
PLAY = {"start": 1, "exit": 1, "goal": 29, "state": STATE, "links": LINKS, "acts": ACTS, "needed": ["beat Safiya and take her key"]}


def V(x, y, w, d):
    return x - 36, y + 19, w, d


# every space in one building: name, x, y, w, d, floor, top
BOXES = [["1", 22, 37, 13, 11, 0, 9], ["way in", 34, 36, 2, 1, 0, 2.2], ["2 and 3", 30, 24, 12, 12, -17, 2.5], ["4", 37, 34, 5, 2, -12, -9.6], ["5", 37, 36, 5, 6, -12, -10], ["6", 38, 42, 12, 10, -12, -9.4],
         ["6, way out", 50, 45, 2, 2, -12, -10], ["7 and 13", 52, 42, 18, 19, -20, -5], ["7, east end", 70, 42, 2, 2, -12, -9.8], ["8", 72, 39, 8, 7, -12, -9.4], ["9, steps", 74, 46, 1, 2, -11.4, -8.4],
         ["9", 70, 48, 5, 4, -10.2, -6], ["10", 80, 41, 14, 9, -12, -10.1], ["11", 94, 47, 10, 11, -12, -7], ["12", 70, 54, 24, 3, -20, -9.4], ["12, first hole", 83, 52, 2, 2, -15.4, -13.2],
         ["12, second hole", 72, 57, 2, 2, -19, -16.8], ["14", 27, 54, 25, 3, -20, -17.2], ["15", 43, 54, 3, 3, -28, -20],
         ["16", *V(56, 22, 7, 17), -20, -8], ["17", *V(58, 39, 5, 14), -34, -17.4], ["18", *V(4, 4, 52, 54), -34, -8], ["21", *V(34, 4, 28, 22), -40, -8], ["20", *V(6, 6, 16, 16), -34, -30], ["19", *V(29, 33, 4, 4), -34, -30],
         ["28", *V(30, 58, 2, 3), -34, -31.8], ["sky hole, north", *V(24, 12, 6, 6), -8, 7], ["sky hole, west", *V(12, 40, 5, 5), -8, 6], ["sky hole, over the lake", *V(44, 10, 6, 5), -8, 4],
         ["22", 26, 23, 14, 3, -37.2, -33.6], ["23", 40, 20, 7, 9, -37.2, -33.6], ["23, blind branch", 42, 14, 2, 6, -37.2, -35], ["24", 47, 21, 13, 5, -37.2, -33.6], ["25", 60, 21, 3, 4, -39, -12],
         ["26", 45, 20, 22, 16, -12, -4], ["26, south-west corner", 45, 36, 7, 4, -12, -4], ["27", 42, 33, 3, 2, -12, -9.6]]
OPEN = [["1", "way in"], ["way in", "2 and 3"], ["2 and 3", "4"], ["4", "5"], ["4", "27"], ["2 and 3", "5"], ["2 and 3", "27"], ["27", "26"], ["5", "6"], ["6", "6, way out"], ["6, way out", "7 and 13"], ["7 and 13", "7, east end"], ["7, east end", "8"],
        ["8", "9, steps"], ["9, steps", "9"], ["9", "7 and 13"], ["8", "10"], ["10", "11"], ["11", "12"], ["12", "7 and 13"], ["12", "12, first hole"], ["12", "12, second hole"], ["7 and 13", "14"], ["14", "15"], ["14", "16"],
        ["16", "17"], ["16", "21"], ["16", "18"], ["17", "18"], ["18", "21"], ["18", "20"], ["18", "19"], ["18", "28"], ["18", "sky hole, north"], ["18", "sky hole, west"], ["21", "sky hole, over the lake"], ["18", "sky hole, over the lake"],
        ["21", "22"], ["22", "23"], ["23", "23, blind branch"], ["23", "24"], ["24", "25"], ["25", "26"], ["26", "26, south-west corner"], ["2 and 3", "7 and 13"]][:-1]


def plan(maps):
    levels = [{"name": NAMES[k], "rooms": ROOMS[k], "ways": [], "marks": [[m, x + .5, y + .5] for m, x, y in MARKS[k]]} for k in ROOMS]
    d = {"id": "ninth-shaft", "name": "Ninth Shaft", "levels": levels, "boxes": BOXES, "open": OPEN, **PLAY}
    (HERE / "plan.json").write_text(json.dumps({"dungeons": [d]}, indent=1) + "\n")
    back = {**d, "id": "ninth-shaft-from-red-chimney", "name": "Ninth Shaft, by way of Red Chimney", "start": 28}
    (HERE / "plan-from-red-chimney.json").write_text(json.dumps({"dungeons": [back]}, indent=1) + "\n")


def section():
    """Two cuts from west to east, seen from the south: the north side of the building, and the south side. Drawn from BOXES."""
    ground = {"north": [(-34, 9), (-10, 8), (16, 6), (29, 3), (42, 4), (66, 7), (106, 8)], "south": [(-34, 7), (-10, 6), (14, 4), (21, 0), (35, 0), (42, 2), (66, 5), (106, 6)]}
    rows = {"north": ["18", "21", "sky hole, north", "sky hole, over the lake", "20", "22", "23", "24", "2 and 3", "4", "27", "26", "25"],
            "south": ["18", "sky hole, west", "19", "17", "16", "1", "14", "15", "6", "7 and 13", "9", "8", "10", "12", "12, first hole", "12, second hole", "11"]}
    box = {b[0]: b for b in BOXES}
    X, out = (lambda x: x + 36), ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 144 132" role="img" aria-label="Section of Ninth Shaft"><style>text{font:2.3px sans-serif;fill:#14211e}.t{font-size:2.8px;font-weight:700}.r{fill:#fff;stroke:#14211e;stroke-width:.35}.g{fill:#e6e0d2}.w{fill:#9cc3d6;opacity:.75}.h{stroke:#8fa596;stroke-width:.15}</style><rect width="144" height="132" fill="#fff"/>']
    for n, (side, names) in enumerate(rows.items()):
        Y = (lambda z, o=18 + 66 * n: o - z)
        out.append(f'<text class="t" x="2" y="{Y(13)}">{"North side: the lake, the drowned gallery, the shaft, the hall and the well" if side == "north" else "South side: the valley, the ledge, the gallery, the cavern and the track"}</text>')
        out.append('<path class="g" d="M' + " L".join(f"{X(x)} {Y(z)}" for x, z in ground[side]) + f' L142 {Y(-42)} L2 {Y(-42)}Z"/>')
        for z in range(-40, 1, 10):
            out.append(f'<path class="h" d="M2 {Y(z)}H142"/><text x="0" y="{Y(z) - .3}">{z}</text>')
        for k in names:
            _, x, y, w, d, lo, hi = box[k]
            if k == "12":
                pts = [(x, -20), (x + w, -12), (x + w, -9.4), (x, -17.4)]
                out.append('<path class="r" d="M' + " L".join(f"{X(a)} {Y(b)}" for a, b in pts) + 'Z"/>')
            else:
                out.append(f'<rect class="r" x="{X(x)}" y="{Y(hi):g}" width="{w}" height="{hi - lo:g}"/>')
            if k in ("21", "22", "23", "24", "25"):
                out.append(f'<rect class="w" x="{X(x)}" y="{Y(min(-34.6, hi)):g}" width="{w}" height="{min(-34.6, hi) - lo:g}"/>')
            if "hole" not in k:
                out.append(f'<text x="{X(x) + .4}" y="{Y((lo + hi) / 2) + .8:g}">{k}</text>')
    (HERE / "ninth-shaft-section.svg").write_text("\n".join(out) + "\n</svg>\n")


def sheets(maps):
    """The three levels on one-metre squares, for design.md."""
    out = []
    for k, (x0, y0, x1, y1) in CROP.items():
        m = maps[k]
        cover = {(x + i, y + j) for x, y, w, d in COVER.get(k, []) for i in range(w) for j in range(d)}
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
                row += (marks.get((x, y)) or num.get((x, y)) or ("C" if (x, y) in cover else "," if "pool" in c or "water" in say else '"' if say.startswith("ferns") else "/" if "stair" in say or "path" in say or "track" in say else "_" if "planks" in say else "o" if "timbers" in say or "cavern" in say and "staging" not in say else "=" if "staging" in say or "platform" in say else "~" if "crawl" in say else ":" if k == "vale" and c["h"] > -33 else ".")) if c and not c.get("wall") else "T" if c and "trunk" in say else "#" if near else " "
            L.append(f"{y:4} {row}".rstrip())
        out.append(f"### {NAMES[k]}\n\n{NOTES[k]}\n\n```text\n" + "\n".join(L) + "\n```\n")
    f = HERE / "design.md"
    if f.exists():
        f.write_text(re.sub(r"(<!-- maps:start -->\n).*?(<!-- maps:end -->)", lambda q: q[1] + "\n" + "\n".join(out) + "\n" + q[2], f.read_text(), flags=re.S))


def main():
    maps = {"mine": mine(), "vale": vale(), "drown": drown()}
    grid = {k: v.out() for k, v in maps.items()}
    js = "const GRID = {\n" + ",\n".join(f'{k}: {{ legend: {json.dumps(g["legend"])},\n  tiles: `{g["tiles"]}` }}' for k, g in grid.items()) + "};\n"
    f = HERE / "plain.js"
    if "--play" in sys.argv and f.exists():
        f.write_text(re.sub(r"(/\* tiles:start.*?\*/\n).*?(/\* tiles:end \*/)", lambda q: q[1] + js + q[2], f.read_text(), flags=re.S))
    txt = []
    for k, g in grid.items():
        txt.append(f"{k}\n" + "\n".join(f"  {c}  {v.get('h', '')}  {v.get('say', '')}{' water ' + v['pool'] if 'pool' in v else ''}{' solid' if v.get('wall') else ''}" for c, v in g["legend"].items()))
        txt.append("     " + "".join(str(i // 10 % 10) if i % 10 == 0 else " " for i in range(106)) + "\n" + "\n".join(f"{i:4} {r}" for i, r in enumerate(g["tiles"].split("\n")[1:])))
    plan(maps)
    sheets(maps)
    section()
    (HERE / "maps.txt").write_text("\n\n".join(txt) + "\n")


if __name__ == "__main__":
    main()
