"""The squares of Ninth Shaft, one a metre: writes them into plain.js between its markers, and writes plan.json, plan-from-red-chimney.json and the section drawing.

    ~/.argonia/venv/bin/python tiles.py            (from anywhere)

Heights are metres, with the grass at the head of the shaft at 0. x runs east, y south. The shaft, the mine and the flooded tunnel use the building's own squares. A square (x, y) of the
valley is (x - 36, y + 19) in the building. Rooms have the numbers of the places on the page (../../pages/plain.js); the archer's ledge is 8a and the path down the cliff is 14a."""
import math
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


OPEN_AIR = {"pool": "drop"}                                                                 # no water: a floor far below that's seen from the edge, so the page draws it on the floor above as well


def shaft():
    """The clearing, the stair round the inside of the shaft, the burnt beams at its foot and the landing."""
    m = Map(106, 64)
    m.put(22, 37, 13, 11, h=0, say="wet grass")                                          # the clearing
    m.put(30, 24, 12, 12, h=-17, say="burnt timbers, 5 metres below the landing", **OPEN_AIR)   # the shaft
    # the stair down the inside of it, two wide: 28 squares in 4 flights (about 56 treads), a flat square at each corner
    n, h = 0, 0.0
    flights = [[(x, 34, 1, 2) for x in (35, 34, 33, 32)], [(30, 34, 2, 2)], [(30, y, 2, 1) for y in range(33, 25, -1)], [(30, 24, 2, 2)],
               [(x, 24, 1, 2) for x in range(32, 40)], [(40, 24, 2, 2)], [(40, y, 2, 1) for y in range(26, 34)]]
    for f in flights:
        for sq in f:
            if len(f) > 1:
                n += 1
                h = round(-12 * n / 28, 2)
            m.put(*sq, h=h, say="steps" if len(f) > 1 else "timber landing on the stair")
    m.put(36, 34, 1, 2, wall=1)                                                            # rock, between the top of the stair and the landing
    m.put(34, 36, 2, 1, h=0, say="the top of the stair")
    m.put(37, 34, 5, 2, h=-12, say="the landing")
    return m


def mine():
    m = Map(106, 64)
    m.put(42, 33, 3, 2, h=-12)                                                             # the recess, with the gate at its far end
    m.put(45, 20, 22, 16, h=-12)                                                           # the hall
    m.put(45, 36, 7, 4, h=-12)                                                             # and its south-west corner, where the steps start
    for i in range(5):
        m.put(47, 36 - i, 2, 1, h=round(-11.4 + .6 * i, 2), say="steps")
    m.put(45, 22, 4, 10, h=-9, noclimb=1, say="a timber platform, 3 metres up, boarded in underneath, with the boards leaning out")
    m.put(45, 20, 4, 2, wall=1)                                                            # rock, between the platform and the north wall
    m.put(60, 21, 3, 3, h=-39, pool="well", ceil=33, say="the hauling well, black water 22.6 metres down")
    for x, y, h in ((60, 21, -38), (61, 21, -38), (61, 22, -38.2), (61, 23, -38.2), (62, 21, -37.1), (62, 22, -36.2), (62, 23, -35.2)):    # up from the bed on foot, for somebody whose armour sinks
        m.put(x, y, 1, 1, h=h, pool="well", ceil=round(-6 - h, 1), say="steps cut in the rock, under the water")
    m.put(60, 24, 1, 1, h=-33.2, pool="well", ceil=28, say="a stone sill at the foot of the well, a metre and a half above the water")
    m.put(61, 24, 1, 1, h=-33.7, pool="well", ceil=28, say="the sill, going down in steps")
    m.put(62, 24, 1, 1, h=-34.2, pool="well", ceil=28, say="the lowest dry step of the sill")
    m.put(37, 36, 2, 3, h=-12)                                                             # the crooked passage: south, east, south
    m.put(39, 37, 3, 2, h=-12)
    m.put(40, 39, 2, 3, h=-12)
    m.put(38, 42, 12, 10, h=-12)                                                           # the bunk room
    m.put(50, 45, 2, 2, h=-12)                                                             # and out of them
    for y in range(42, 61):                                                                # the churn, worked out, floor at -20
        for x in range(52, 70):
            if abs((x - 60.5) / 9) ** 3 + abs((y - 51) / 9.6) ** 3 <= 1:
                m.put(x, y, 1, 1, h=-20, **OPEN_AIR, **({"say": "burnt timbers, some of them on end: the lower staging, where it fell"} if y < 53 else {}))
    lean = dict(h=-12, noclimb=1, say="old staging, 8 metres above the floor of the cavern")
    m.put(52, 43, 2, 4, **lean)
    m.put(52, 42, 18, 2, **lean)
    m.put(70, 42, 2, 2, h=-12)
    m.put(72, 39, 8, 7, h=-12)                                                             # the foreman's old room
    m.put(74, 46, 1, 1, h=-11.4, say="steps")
    m.put(74, 47, 1, 1, h=-10.8, say="steps")
    m.put(70, 48, 5, 4, h=-10.2, say="a shelf of rock, 10 metres above the floor of the cavern")
    for x, y, w, d in ((80, 41, 3, 1), (82, 42, 1, 5), (83, 46, 6, 1), (88, 47, 1, 3), (89, 49, 5, 1)):   # it turns four times
        m.put(x, y, w, d, h=-12, ceil=1.9, say="a crawl of a passage through fallen rock")
    m.put(94, 47, 10, 11, h=-12)                                                           # the winding floor
    for i in range(24):
        m.put(93 - i, 54, 1, 3, h=round(-12 - 8 * (i + 1) / 24, 2), say="the ore track, falling one metre in three")
    m.put(83, 52, 2, 2, h=round(-12 - 8 * 10 / 24, 2), say="a refuge hole cut in the side wall")
    m.put(72, 57, 2, 2, h=round(-12 - 8 * 21 / 24, 2), say="a refuge hole cut in the side wall")
    m.put(27, 54, 25, 3, h=-20)                                                            # the lower gallery
    m.put(43, 54, 3, 2, h=-20, say="old planks over a hole")
    return m


def vale():
    m, r = Map(66, 62), random.Random(9)
    m.put(4, 24, 52, 34, h=-34, say="open grass")
    m.put(4, 4, 30, 20, h=-34, say="open grass")
    m.put(34, 4, 28, 22, h=-40, pool="lake", say="the lake")
    m.put(34, 21, 22, 3, h=-35.2, pool="lake", say="shallows")
    for y in range(4, 24):
        m.put(34, y, 2, 1, h=-35.2, pool="lake", say="shallows")
    m.put(34, 24, 22, 2, h=-34, say="black sand")
    for i in range(6):                                                                      # for somebody whose armour sinks: the shore goes down to the bed, and fallen rock goes up from it to the mouth of the tunnel
        m.put(36, 20 - i, 8, 1, h=round(-35.9 - .7 * i, 2), pool="lake", say="the shore, sloping down to the bed of the lake")
    for i in range(4):
        m.put(61 - i, 4, 1, 3, h=round(-37.4 - .7 * i, 2), pool="lake", say="fallen rock, sloping up to the mouth of the tunnel")
    m.put(44, 15, 18, 11, h=-35.2, pool="lake", say="shallows, with the stones showing")       # under and round the north end of the ledge, further out than a running jump, so that nobody can jump in from up there
    m.put(44, 24, 12, 2, h=-34, say="black sand")
    for i in range(6):
        m.put(44, 14 - i, 12, 1, h=round(-35.9 - .7 * i, 2), pool="lake", say="the shore, sloping down to the bed of the lake")
    for x, y in ((38, 8), (45, 6), (40, 15), (53, 12)):                                     # where the birds stand, two metres deep
        m.put(x, y, 4, 3, h=-36.6, pool="lake", say="a bank under the lake, with the skeleton of a bird lying on it")
    m.put(56, 26, 7, 13, h=-20, say="the ledge")
    n = 24                                                                                  # the cut path: 24 steps, south down the cleft and back north
    for i in range(14):
        m.put(61, 39 + i, 2, 1, h=round(-20 - 14 * (i + 1) / n, 2), say="steps")
    m.put(60, 51, 1, 2, h=round(-20 - 14 * 15 / n, 2), say="steps")
    m.put(58, 51, 2, 2, h=round(-20 - 14 * 16 / n, 2), say="steps")
    for i in range(8):
        m.put(58, 50 - i, 2, 1, h=round(-20 - 14 * (17 + i) / n, 2), say="steps")
    m.put(56, 43, 2, 2, h=-34, say="open grass")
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
    m.put(31, 58, 1, 3, h=-34, ceil=1.9)                                                   # to Red Chimney
    for _ in range(46):                                                                     # the fern wood
        x, y = r.randint(5, 52), r.randint(26, 54)
        for i in range(r.randint(3, 6)):
            for j in range(r.randint(2, 4)):
                if m.c.get((x + i, y + j), {}).get("say") == "open grass" and not (26 <= x + i <= 35 and 30 <= y + j <= 39):
                    m.put(x + i, y + j, 1, 1, h=-34, ceil=1.3, say="ferns higher than a person: nothing is seen through them but under the fronds")
    for _ in range(40):
        x, y = r.randint(5, 53), r.randint(27, 55)
        if m.c[x, y].get("say", "").startswith(("open grass", "ferns")) and not (26 <= x <= 35 and 30 <= y <= 39) and not 29 <= x <= 32:
            m.put(x, y, 1, 1, h=-34, say="the trunk of a tree fern")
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
    for x, y, wd, d in AIR:                                                                 # the bed rises to 1.2 metres under the water, so that somebody who has sunk to it can walk up and breathe
        for j in range(y - 1, y + d + 1):
            for i in range(x - 1, x + wd + 1):
                if (i, j) in m.c:
                    m.put(i, j, 1, 1, h=-36.5, ceil=2.4, say="fallen rock, sloping up to the air", **w)
    for x, y, wd, d in AIR:
        m.put(x, y, wd, d, h=-35.8, ceil=3.6, say="air under the roof, and a white rag on the rope", **w)
    m.put(44, 28, 1, 1, h=-35.0, ceil=2.8, say="a step of rock under the water", **w)
    m.put(45, 28, 2, 1, h=-34.3, ceil=2.1, say="a dry ledge of rock", **w)                  # somewhere to fight the fish from
    return m


AIR = [(34, 24, 2, 2), (44, 26, 3, 3), (52, 22, 2, 2)]


# ---------- the plan: the rooms by number, what stands where, and how it can be played ----------
ROOMS = {
    "mine": [["1", 22, 37, 13, 11], ["2", 30, 24, 12, 12], ["3", 37, 34, 8, 2], ["4", 37, 36, 5, 6], ["5", 38, 42, 12, 10], ["6", 52, 42, 18, 4], ["8", 72, 39, 8, 7], ["8a", 70, 48, 5, 4], ["9", 80, 41, 14, 9],
             ["10", 94, 47, 10, 11], ["11", 70, 54, 24, 3], ["12", 52, 46, 18, 15], ["13", 27, 54, 25, 3], ["21", 60, 21, 3, 4], ["23", 45, 20, 22, 16]],
    "vale": [["14", 56, 26, 7, 13], ["14a", 58, 39, 5, 14], ["15", 5, 22, 51, 36], ["16", 29, 33, 4, 4], ["18", 6, 6, 16, 16], ["19", 34, 4, 26, 20], ["R", 31, 58, 1, 3]],
    "drown": [["20", 26, 23, 14, 3], ["20", 40, 20, 7, 9], ["20", 42, 14, 2, 6], ["20", 47, 21, 13, 5]],
}
MARKS = {
    "mine": [["hid", 37, 24], ["foe", 42, 49], ["foe", 44, 43], ["foe", 47, 50], ["hid", 72, 48], ["foe", 100, 52], ["foe", 83, 52], ["foe", 47, 30], ["foe", 59, 31], ["foe", 63, 31], ["foe", 62, 24], ["foe", 48, 54], ["foe", 36, 54],
             ["trap", 40, 39], ["trap", 62, 43], ["trap", 96, 55], ["trap", 44, 54], ["work", 44, 33], ["work", 58, 21], ["work", 99, 52], ["ore", 55, 42], ["ore", 61, 42], ["ore", 73, 50], ["ore", 102, 57], ["ore", 68, 50], ["ore", 43, 55],
             ["key", 46, 27], ["prize", 61, 22], ["prize", 46, 51], ["bed", 73, 39], ["bed", 45, 25], ["bed", 63, 33], ["bed", 65, 33]],
    "vale": [["foe", 30, 29], ["foe", 48, 27], ["foe", 26, 13], ["trap", 14, 13], ["prize", 11, 13], ["prize", 30, 35], ["stair", 61, 5], ["stair", 31, 60], ["work", 31, 57]],
    "drown": [["hid", 41, 21], ["hid", 42, 27], ["hid", 45, 22], ["hid", 43, 24], ["prize", 41, 27], ["prize", 42, 15]],
}
NAMES = {"mine": "The mine, at 0, -12 and -20", "vale": "The valley, at -34", "drown": "The flooded tunnel, at -37"}
STATE = {"safiya": "up", "gate": "barred", "key": "no", "box": "down", "wall": "whole", "cartman": "alive", "pick": "no", "hall": "quiet", "low door": "barred", "archer": "working"}
LINKS = [
    ["1", "2", {}], ["2", "3", {}], ["3", "4", {}], ["4", "5", {}], ["5", "6", {}], ["6", "8", {}], ["8", "8a", {}], ["8", "9", {}], ["9", "10", {}], ["10", "11", {}], ["11", "12", {}],
    ["8a", "12", {}], ["12", "6", {}, "climb"], ["6", "12", {}, "oneway", "a fall of 8 metres on to burnt posts, about 130 health"], ["2", "3", {}, "oneway", "a fall on to burnt beams, about 130 health from halfway, and a climb of 5 metres"], ["12", "13", {"wall": "broken"}], ["13", "14", {}],
    ["14", "15", {}], ["15", "16", {}], ["15", "18", {}], ["15", "19", {}], ["15", "R", {"low door": "open"}], ["19", "20", {}], ["20", "21", {}], ["21", "23", {}],
    ["3", "23", {"gate": "open"}], ["1", "out", {"safiya": "beaten"}, "oneway", "finished"]]
ACTS = [
    {"at": "6", "do": "take the pickaxe out of the first vein", "if": {"pick": "no"}, "set": {"pick": "yes"}},
    {"at": "6", "do": "dig, or cross with the three from the bunk room after you, and the archer comes out", "if": {"archer": "working"}, "set": {"archer": "shooting"}},
    {"at": "12", "do": "fall on to the posts or dig under the ledge, and the archer comes out", "if": {"archer": "working"}, "set": {"archer": "shooting"}},
    {"at": "8a", "do": "kill the archer at her work", "if": {"archer": "working"}, "set": {"archer": "dead"}},
    {"at": "8a", "do": "kill the archer at the edge", "if": {"archer": "shooting"}, "set": {"archer": "dead"}},
    {"at": "10", "do": "kill the man at the cart", "if": {"cartman": "alive"}, "set": {"cartman": "dead"}},
    {"at": "10", "do": "pull the brake", "if": {"wall": "whole"}, "set": {"wall": "broken"}},
    {"at": "11", "do": "come up the tunnel, or run down it past the man at the cart, and he lets it go", "if": {"wall": "whole", "cartman": "alive"}, "set": {"wall": "broken"}},
    {"at": "21", "do": "shoot the man with the torch who looks down the well, and the big one warns the hall", "if": {"hall": "quiet", "safiya": "up"}, "set": {"hall": "warned"}},
    {"at": "21", "do": "be seen in the well, or attack the diver", "if": {"hall": "quiet", "safiya": "up"}, "set": {"hall": "warned"}},
    {"at": "23", "do": "beat Safiya and take her key", "if": {"safiya": "up"}, "set": {"safiya": "beaten", "key": "yes"}},
    {"at": "23", "do": "wind up the box", "if": {"safiya": "beaten", "box": "down"}, "set": {"box": "up"}},
    {"at": "23", "do": "open the box", "if": {"key": "yes", "box": "up"}, "set": {"box": "open"}},
    {"at": "15", "do": "lift the bar of the plank door in the south wall", "if": {"low door": "barred"}, "set": {"low door": "open"}},
    {"at": "23", "do": "lift the bar, whether Safiya is dead or not", "if": {"gate": "barred"}, "set": {"gate": "open"}}]
PLAY = {"start": "1", "exit": "1", "goal": "out", "state": STATE, "links": LINKS, "acts": ACTS, "needed": ["beat Safiya and take her key"]}


def V(x, y, w, d):
    return x - 36, y + 19, w, d


# every space in one building: name, x, y, w, d, floor, top
BOXES = [["1", 22, 37, 13, 11, 0, 9], ["way in", 34, 36, 2, 1, 0, 2.2], ["2", 30, 24, 12, 12, -17, 2.5], ["3", 37, 34, 5, 2, -12, -9.6], ["4", 37, 36, 5, 6, -12, -9.4], ["5", 38, 42, 12, 10, -12, -9.4],
         ["5, way out", 50, 45, 2, 2, -12, -10], ["6 and 12", 52, 42, 18, 19, -20, -5], ["6, east end", 70, 42, 2, 2, -12, -9.8], ["8", 72, 39, 8, 7, -12, -9.4], ["8a, steps", 74, 46, 1, 2, -11.4, -8.4],
         ["8a", 70, 48, 5, 4, -10.2, -6], ["9", 80, 41, 14, 9, -12, -10.1], ["10", 94, 47, 10, 11, -12, -7], ["11", 70, 54, 24, 3, -20, -9.4], ["11, first hole", 83, 52, 2, 2, -15.4, -13.2],
         ["11, second hole", 72, 57, 2, 2, -19, -16.8], ["13", 27, 54, 25, 3, -20, -17.2], ["13, the hole", 43, 54, 3, 2, -31, -20],
         ["14", *V(56, 26, 7, 13), -20, -8], ["14a", *V(58, 39, 5, 14), -34, -17.4], ["15", *V(4, 4, 52, 54), -34, -8], ["19", *V(34, 4, 28, 22), -40, -8], ["18", *V(6, 6, 16, 16), -34, -30], ["16", *V(29, 33, 4, 4), -34, -30],
         ["R", *V(31, 58, 1, 3), -34, -32.1], ["sky hole, north", *V(24, 12, 6, 6), -8, 7], ["sky hole, west", *V(12, 40, 5, 5), -8, 6], ["sky hole, over the lake", *V(44, 10, 6, 5), -8, 4],
         ["20, mouth", 26, 23, 14, 3, -37.2, -32.2], ["20, wide room", 40, 20, 7, 9, -37.2, -32.2], ["20, dead end", 42, 14, 2, 6, -37.2, -35], ["20, last part", 47, 21, 13, 5, -37.2, -32.2], ["21 and 22", 60, 21, 3, 4, -39, -12],
         ["23", 45, 20, 22, 16, -12, -4], ["23, south-west corner", 45, 36, 7, 4, -12, -4], ["3, the gate", 42, 33, 3, 2, -12, -9.6]]
OPEN = [["1", "way in"], ["way in", "2"], ["2", "3"], ["3", "4"], ["3", "3, the gate"], ["2", "4"], ["2", "3, the gate"], ["3, the gate", "23"], ["4", "5"], ["5", "5, way out"], ["5, way out", "6 and 12"], ["6 and 12", "6, east end"], ["6, east end", "8"],
        ["8", "8a, steps"], ["8a, steps", "8a"], ["8a", "6 and 12"], ["8", "9"], ["9", "10"], ["10", "11"], ["11", "6 and 12"], ["11", "11, first hole"], ["11", "11, second hole"], ["6 and 12", "13"], ["13", "13, the hole"], ["13", "14"],
        ["14", "14a"], ["14", "19"], ["14", "15"], ["14a", "15"], ["15", "19"], ["15", "18"], ["15", "16"], ["15", "R"], ["15", "sky hole, north"], ["15", "sky hole, west"], ["19", "sky hole, over the lake"], ["15", "sky hole, over the lake"],
        ["19", "20, mouth"], ["20, mouth", "20, wide room"], ["20, wide room", "20, dead end"], ["20, wide room", "20, last part"], ["20, last part", "21 and 22"], ["21 and 22", "23"], ["23", "23, south-west corner"], ["2", "6 and 12"]][:-1]


def plan():
    levels = [{"name": NAMES[k], "rooms": ROOMS[k], "ways": [], "marks": [[m, x + .5, y + .5] for m, x, y in MARKS[k]]} for k in ROOMS]
    d = {"id": "ninth-shaft", "name": "Ninth Shaft", "levels": levels, "boxes": BOXES, "open": OPEN, **PLAY}
    (HERE / "plan.json").write_text(json.dumps({"dungeons": [d]}, indent=1) + "\n")
    back = {**d, "id": "ninth-shaft-from-red-chimney", "name": "Ninth Shaft, coming back by way of Red Chimney", "start": "R",
            "state": {**STATE, "low door": "open", "wall": "broken"}}                          # the door is barred on the valley's side, and nobody reaches that side without the plank wall broken or the gate open
    (HERE / "plan-from-red-chimney.json").write_text(json.dumps({"dungeons": [back]}, indent=1) + "\n")


def section():
    """Two cuts from west to east, seen from the south: the north side of the building, and the south side. Drawn from BOXES."""
    ground = {"north": [(-34, 9), (-10, 8), (16, 6), (29, 3), (42, 4), (66, 7), (106, 8)], "south": [(-34, 7), (-10, 6), (14, 4), (21, 0), (35, 0), (42, 2), (66, 5), (106, 6)]}
    rows = {"north": ["15", "19", "sky hole, north", "sky hole, over the lake", "18", "20, mouth", "20, wide room", "20, last part", "2", "3", "3, the gate", "23", "21 and 22"],
            "south": ["15", "sky hole, west", "16", "14a", "14", "1", "13", "13, the hole", "5", "6 and 12", "8a", "8", "9", "11", "11, first hole", "11, second hole", "10"]}
    box = {b[0]: b for b in BOXES}
    X, out = (lambda x: x + 36), ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 144 132" role="img" aria-label="Section of Ninth Shaft"><style>text{font:2.3px sans-serif;fill:#14211e}.t{font-size:2.8px;font-weight:700}.r{fill:#fff;stroke:#14211e;stroke-width:.35}.g{fill:#e6e0d2}.w{fill:#9cc3d6;opacity:.75}.h{stroke:#8fa596;stroke-width:.15}</style><rect width="144" height="132" fill="#fff"/>']
    for n, (side, names) in enumerate(rows.items()):
        Y = (lambda z, o=18 + 66 * n: o - z)
        out.append(f'<text class="t" x="2" y="{Y(13)}">{"North side: the lake, the flooded tunnel, the shaft, the hall and the well" if side == "north" else "South side: the valley, the ledge, the lower tunnel, the cavern and the cart track"}</text>')
        out.append('<path class="g" d="M' + " L".join(f"{X(x)} {Y(z)}" for x, z in ground[side]) + f' L142 {Y(-42)} L2 {Y(-42)}Z"/>')
        for z in range(-40, 1, 10):
            out.append(f'<path class="h" d="M2 {Y(z)}H142"/><text x="0" y="{Y(z) - .3}">{z}</text>')
        for k in names:
            _, x, y, w, d, lo, hi = box[k]
            if k == "11":
                pts = [(x, -20), (x + w, -12), (x + w, -9.4), (x, -17.4)]
                out.append('<path class="r" d="M' + " L".join(f"{X(a)} {Y(b)}" for a, b in pts) + 'Z"/>')
            else:
                out.append(f'<rect class="r" x="{X(x)}" y="{Y(hi):g}" width="{w}" height="{hi - lo:g}"/>')
            if k in ("19", "20, mouth", "20, wide room", "20, last part", "21 and 22"):
                out.append(f'<rect class="w" x="{X(x)}" y="{Y(min(-34.6, hi)):g}" width="{w}" height="{min(-34.6, hi) - lo:g}"/>')
            if "hole" not in k:
                out.append(f'<text x="{X(x) + .4}" y="{Y((lo + hi) / 2) + .8:g}">{k}</text>')
    (HERE / "ninth-shaft-section.svg").write_text("\n".join(out) + "\n</svg>\n")


ROUND = [(63.5, 31.5), (64.5, 30.5), (64.5, 24.5), (63.2, 22.5)]                                 # the Khajiit's way from the bench to the east lip of the well
STANDS, PACE, LIT = (4, 5), 1.14, 4                                                        # seconds at the bench and at the lip, metres a second, and how near the lip his torch counts as lighting the rim
STEPS = {"the top step, on the west": (60, -33.2), "the middle step": (61, -33.7), "the lowest step": (62, -34.2)}


def torch():
    """The Khajiit at the top of the well: how long the rim is dark and bright, whether an arrow from the dry steps reaches him, and how far down the west wall his torch shows."""
    way = sum(math.dist(a, b) for a, b in zip(ROUND, ROUND[1:]))
    dark, bright = 2 * (way - LIT) / PACE + STANDS[0], 2 * LIT / PACE + STANDS[1]
    print(f"the Khajiit's round: {way:.1f} m each way, dark {dark:.1f} s, bright {bright:.1f} s, {dark + bright:.1f} in all")
    assert round(dark) == 14 and round(bright) == 12
    f = (HERE / "plain.js").read_text()
    drawn = [tuple(map(float, q)) for q in re.findall(r"\[([\d.]+), ([\d.]+), ([\d.]+)\]", re.search(r'"pole".*?patrol: \[(.*?)\]\.map', f)[1] + "]")]
    there = [(x - .5, y - .5) for x, y in ROUND]
    assert [q[:2] for q in drawn] == [(round(x, 2), round(y, 2)) for x, y in there + there[-2:0:-1]] and (drawn[0][2], drawn[3][2]) == STANDS and f"pace: {PACE}" in f
    lip, top, (mx, _my) = 63, -12, ROUND[-1]
    for name, (x0, floor) in STEPS.items():
        for x in (x0 + .3, x0 + .7):
            for y in (24.3, 24.7):                                                         # the eye, 1.6 m over the step. The lip hides what's behind the plane x = 63 below the top
                ex, eye, body = x, floor + 1.6, (mx - .25, mx)                             # the front of him, which is over the lip, and his middle
                seen = []
                for b in body:
                    low = top if b <= lip else eye + (top - eye) * (b - ex) / (lip - ex)
                    seen.append(max(0, low - top))
                assert seen[0] == 0, (name, seen)
            print(f"  from {name}, x {x:.1f}: the whole front of him, which faces the well. Nothing stands between it and the eye")
    for what, x, z in (("his eyes", mx, top + 1.7), ("the torch, held out in front of him", mx - .4, top + 1.3)):
        down = top - 22.6 if x <= lip else z - (z - top) * (x - 60) / (x - lip)
        print(f"  {what}: nothing stands between them and the west wall down to {max(down, top - 22.6):.1f}, and the water is at -34.6")
        assert down <= -34


def main():
    grid = {k: f().out() for k, f in (("shaft", shaft), ("mine", mine), ("vale", vale), ("drown", drown))}
    js = "const GRID = {\n" + ",\n".join(f'{k}: {{ legend: {json.dumps(g["legend"])},\n  tiles: `{g["tiles"]}` }}' for k, g in grid.items()) + "};\n"
    f = HERE / "plain.js"
    f.write_text(re.sub(r"(/\* tiles:start.*?\*/\n).*?(/\* tiles:end \*/)", lambda q: q[1] + js + q[2], f.read_text(), flags=re.S))
    plan()
    section()
    torch()


if __name__ == "__main__":
    main()
