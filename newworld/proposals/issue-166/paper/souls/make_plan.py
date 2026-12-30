"""The Vaults of Gemin on squares of one metre: one source for plan.json, grid.json, the drawings and the maps in design.md.

    ~/.argonia/venv/bin/python newworld/proposals/issue-166/paper/souls/make_plan.py

x runs east, y runs south, both by the true compass (the entrance faces south), z is height in metres (the path outside is 0, and the only water height in the province is -1.5). A room is [area, x, y, w, h, z] or an oval."""
import json, sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent


def oval(cx, cy, a, b):
    return {(x, y) for x in range(cx - a, cx + a) for y in range(cy - b, cy + b)
            if ((x + .5 - cx) / a) ** 2 + ((y + .5 - cy) / b) ** 2 <= 1}


THROAT = (62, 42, 8, 13)
SLOT = (62, 55, 8, 2)          # behind the falling water: a wall of rock parts it from the pool up to -36, and above that only water does
LEVELS = [
    {"name": "Outside and the first level, the drip", "z": -6, "rooms": [
        ["1", 76, 84, 22, 18, 0], ["2", 88, 72, 3, 12, (-6, 0)], ["3", "oval", 89, 64, 10, 8, -6], ["3a", 75, 63, 4, 2, -6], ["6", 65, 61, 10, 12, -6], ["4a", 88, 52, 2, 4, -6], ["4", 86, 48, 6, 4, -6],
        ["4b", 92, 49, 12, 2, -6], ["4c", 102, 30, 2, 19, -6], ["4d", 88, 47, 2, 1, -6], ["4h", "oval", 90, 43, 4, 4, -6], ["4e", 85, 49, 1, 2, -6], ["4g", 77, 42, 8, 13, -6], ["5", 97, 20, 10, 10, -7],
        ["5a", 79, 23, 18, 3, (-18, -7)]],
     "holes": [(71, 68, 3, 3)], "water": [(76, 96, 6, 6)],
     "marks": [
        ["work", 76, 99, "the bars where the river goes in"], ["work", 76, 96, "under the high bank: where you come out"], ["bed", 99, 22, "a bed of old sacking"], ["foe", 95, 60, "spider in the web"],
        ["foe", 93, 69, "spider in the web"], ["foe", 81, 65, "spider in the web"], ["foe", 69, 63, "spider"], ["foe", 66, 69, "spider"],
        ["foe", 78, 44, "spider in the funnel"], ["trap", 103, 39, "swinging stone"], ["trap", 89, 42, "boards over a hole"], ["trap", 85, 24, "a wire at the height of a throat"],
        ["trap", 78, 43, "thread from the lid to a rattle of bones"], ["prize", 77, 43, "chest: lamp oil, lantern"], ["prize", 90, 39, "a bag on the far side"], ["work", 72, 71, "hoist"],
        ["work", 77, 63, "bar, this side of the door"], ["key", 105, 24, "first niche: four rattles"]]},
    {"name": "The second level, the fall", "z": -18, "rooms": [
        ["7", 76, 23, 3, 17, -18], ["7a", 79, 29, 3, 3, -18], ["8", 56, 35, 20, 20, -18], ["8c", 60, 27, 6, 8, -18], ["9", 83, 36, 12, 12, -22], ["9a", 79, 38, 4, 2, -18], ["10", 44, 44, 12, 3, -18],
        ["10a", 50, 48, 4, 4, -18], ["10b", 45, 48, 4, 4, -18], ["10c", 50, 39, 4, 4, -18], ["10d", 45, 39, 4, 4, -18], ["10ad", 52, 47, 1, 1, -18], ["10bd", 47, 47, 1, 1, -18], ["10cd", 52, 43, 1, 1, -18],
        ["10dd", 47, 43, 1, 1, -18], ["10s", 41, 24, 3, 23, (-32, -18)], ["21", 61, 57, 10, 9, -14], ["21a", 58, 55, 3, 5, (-18, -14)], ["20", 62, 55, 8, 2, "open"]],
     "holes": [(62, 42, 8, 13), (62, 55, 8, 2), (81, 30, 1, 1)], "water": [],
     "marks": [
        ["foe", 75, 52, "drowned, one of six in a line"], ["foe", 75, 50, "drowned, one of six in a line"], ["foe", 75, 48, "drowned, one of six in a line"], ["foe", 75, 46, "drowned, one of six in a line"],
        ["foe", 75, 44, "drowned, one of six in a line"], ["foe", 75, 42, "drowned, one of six in a line"], ["foe", 71, 53, "drowned, alone"], ["foe", 78, 25, "drowned, in the wall walk"],
        ["hid", 92, 45, "drowned, lying in the water"], ["hid", 85, 38, "drowned, lying in the water"], ["hid", 91, 36, "drowned, lying in the water"], ["foe", 55, 45, "Tem, on watch at the door"], ["foe", 52, 45, "Dagh, with a basket"], ["foe", 51, 41, "Merrit Orle, in the pit"], ["work", 54, 45, "the lamp with a lid"], ["work", 50, 42, "Orle's lamp"], ["prize", 46, 50, "strongbox, and the empty square beside it"], ["work", 51, 50, "four bedrolls, one tied up"], ["key", 45, 39, "second niche: three rattles"],
        ["foe", 64, 61, "the Keeper"], ["work", 65, 62, "the wheel, on its post"], ["work", 60, 58, "bar, this side of the door"],
        ["work", 69, 58, "carving: two heads under falling water"], ["work", 63, 34, "the clay patch the Lodger breaks"]]},
    {"name": "The third level, the hum", "z": -32, "rooms": [
        ["11", 41, 21, 17, 3, -32], ["11a", 55, 24, 3, 2, -32], ["11b", 55, 17, 7, 2, -32], ["11c", 55, 19, 3, 2, -32], ["12", 50, 26, 30, 16, -32], ["13", 80, 27, 6, 5, -25], ["15a", 80, 37, 3, 32, -32],
        ["15b", 79, 66, 1, 3, -32], ["15", 69, 64, 10, 10, -32], ["14", 34, 35, 16, 3, -32], ["14a", 28, 33, 6, 7, -32], ["12s", 73, 10, 3, 16, (-44, -32)], ["shaft", 62, 42, 8, 13, "open"]],
     "holes": [(62, 42, 8, 13)], "water": [],
     "marks": [
        ["foe", 69, 33, "runner in the west quiet patch"], ["foe", 60, 36, "runner in the middle quiet patch"], ["foe", 54, 30, "runner in the east quiet patch"], ["hid", 48, 36, "runner that comes in behind you"],
        ["hid", 80, 29, "Vant, seven metres up"], ["bed", 84, 28, "the hidden bed"], ["work", 81, 30, "slab at the top of the chimney"], ["key", 29, 36, "third niche: the Orma Shoes"],
        ["trap", 30, 35, "the shoes stop the pipe"], ["work", 72, 68, "hoist"]]},
    {"name": "The fourth level, under water", "z": -44, "rooms": [
        ["16", 67, 2, 10, 8, -44], ["16a", 57, 5, 10, 3, -50], ["17", 47, 4, 10, 10, -44], ["17a", 47, 14, 4, 28, -50], ["18", 42, 42, 6, 16, -44], ["18w", 48, 42, 7, 12, -50], ["18v", 48, 54, 4, 4, -50], ["18a", 52, 55, 10, 3, -50], ["20", 62, 55, 8, 2, "-52 to -14"],
        ["19", 57, 36, 15, 18, -52], ["19s", 59, 19, 3, 17, (-32, -44)]],
     "holes": [], "water": [(57, 5, 10, 3), (47, 14, 4, 28), (48, 42, 7, 12), (48, 54, 4, 4), (52, 55, 10, 3), (62, 55, 8, 2), (57, 36, 15, 18)],
     "marks": [
        ["foe", 61, 6, "slaughterfish"], ["foe", 48, 19, "slaughterfish"], ["foe", 49, 28, "slaughterfish"], ["foe", 55, 56, "slaughterfish"],
        ["foe", 57, 6, "the crocodile, by the middle steps"], ["work", 47, 18, "the drain: where the river goes"], ["work", 49, 24, "first pocket of air"], ["work", 47, 32, "second pocket of air: Ress"],
        ["trap", 56, 57, "roots across the middle"], ["work", 44, 47, "the ball in its well"], ["work", 48, 49, "wide steps, and the crocodile after the wheel"], ["work", 48, 57, "narrow steps, beside dive three"], ["work", 49, 43, "the far end: where to throw"], ["key", 44, 55, "fourth niche: three rattles"], ["work", 42, 50, "the water gate"],
        ["work", 62, 56, "steps out of the water, foot of the climb"]]},
    {"name": "The fifth level, the silence", "z": -50, "rooms": [
        ["22", 28, 49, 14, 3, (-50, -46)], ["23", 24, 49, 4, 23, -50], ["24", 4, 72, 22, 21, -50], ["24a", 26, 89, 4, 3, -50], ["26a", 30, 91, 4, 13, -50], ["26b", 34, 103, 4, 7, -50], ["26c", 34, 110, 3, 3, -50], ["26s", 38, 109, 20, 3, (-50, -62)],
        ["28", 57, 54, 4, 26, (-41, -57)]],
     "holes": [], "water": [],
     "marks": [
        ["trap", 26, 60, "break in the kerb"], ["hid", 24, 60, "air-root in its hole"], ["hid", 9, 81, "air-root inside the hollow shelves"], ["trap", 4, 77, "the steward's niche"],
        ["key", 5, 91, "fifth niche: three rattles"], ["work", 28, 90, "carving: two heads under falling water"], ["work", 32, 99, "where its head can reach you"], ["work", 31, 94, "a dead runner"], ["work", 35, 111, "the bench where people waited to be called"],
        ["work", 59, 54, "the mouth of its bore, over the pool"]]},
    {"name": "The vault", "z": -62, "rooms": [
        ["25", "oval", 52, 98, 24, 18, -62], ["27", 76, 96, 5, 4, -62]],
     "holes": [], "water": [],
     "marks": [
        ["foe", 57, 85, "the Lodger, walking its round"], ["work", 63, 103, "first rain-mouth"], ["work", 63, 109, "its pillar and chain"], ["work", 44, 103, "second rain-mouth"], ["work", 44, 108, "its chain, in the side of the stair"], ["work", 44, 91, "third rain-mouth"], ["work", 44, 85, "its pillar and chain"], ["work", 63, 85, "the fourth's pillar and chain"], ["work", 48, 80, "slots in the floor, where the rain goes"],
        ["work", 63, 91, "fourth rain-mouth"], ["work", 58, 82, "the heap of spoil under its bore"], ["work", 75, 97, "the clay it breaks as it dies"], ["prize", 77, 99, "the Conclave's chest"],
        ["prize", 77, 96, "Vant's pack"], ["prize", 79, 96, "three tablets"]]},
    {"name": "The old way up, lower half", "z": -62, "rooms": [
        ["b1", 81, 96, 14, 4, (-62, -53)], ["b2", 95, 84, 4, 16, (-44, -53)], ["b3", 85, 84, 10, 4, (-38, -44)]],
     "holes": [], "water": [],
     "marks": [
        ["work", 81, 98, "the first skin, as wide as the tunnel"]]},
    {"name": "The old way up, upper half", "z": -38, "rooms": [
        ["b4", 82, 84, 3, 14, (-38, -30)], ["b5", 67, 98, 18, 3, (-19, -30)], ["b6", 64, 85, 3, 16, (-10, -19)], ["b7", 64, 83, 9, 2, (-10, -5)], ["b8", 73, 83, 2, 14, (-5, 3)]],
     "holes": [], "water": [],
     "marks": [
        ["work", 74, 96, "the crust of dry clay"]]},
]
RACKS = [(20, 75, 2, 15), (14, 75, 2, 15), (8, 75, 2, 15)]           # the tablet hall: three metres high
# Heights in metres where they aren't 3. The rest of a room's box comes from its squares and its floor.
HIGH = {"1": 20, "3": 5, "4b": 8, "4c": 8, "4h": 5, "4d": 3, "4g": 2.4, "4e": 2.4, "5": 4, "6": 4, "8": 14, "8c": 13, "9": 7, "21": 4, "28": 5, "12": 11, "13": 2.6, "14": 4.5, "14a": 5, "15": 5, "15a": 4.5, "15b": 4.5,
        "16": 4, "16a": 4.5, "17": 4, "17a": 4.5, "18": 5, "18a": 4.5, "18w": 11, "18v": 11, "19": 16, "24": 7, "25": 18, "27": 6, "b1": 4, "b2": 4, "b5": 2.5, "b6": 2.5, "b7": 2, "b8": 2}
BOTH = {"20": (-52, -10), "shaft": (-36, -18)}                      # floor and top of the two shafts
EXTRA = [
    ["hoist shaft", 71, 68, 3, 3, -27, -6], ["chimney", 81, 30, 1, 1, -22.4, -18], ["bowl shaft", 89, 42, 2, 2, -15, -6], ["air slot", 63, 52.6, 6, 0.4, -4, 6], ["bore.a", 63, 25, 4, 2, -18, -8],
    ["bore.b", 63, 21, 4, 4, -60, -8], ["bore.c", 63, 25, 4, 52, -60, -56], ["bore.d", 61, 74.8, 2, 2.2, -60, -53], ["river in.1", 62.5, 100, 13.5, 1, -3, -1.5], ["river in.2", 62.5, 56, 1, 44, -4, -2],
    ["river in.3", 62.5, 55, 3.5, 1, -4, -2.5], ["drain", 42, 18, 5, 2, -80, -47], ["rain pipe", 62.5, 94.5, 0.5, 0.5, -42.2, -4], ["bowl 1", 62, 102, 4, 4, -43.5, -42.2], ["bowl 2", 43, 102, 4, 4, -43.5, -42.2],
    ["bowl 3", 43, 90, 4, 4, -43.5, -42.2], ["bowl 4", 62, 90, 4, 4, -43.5, -42.2], ["bowl pipe", 62.5, 90, 0.5, 16, -42.2, -41.7], ["bowl pipe s", 43, 103.5, 19.5, 0.5, -42.2, -41.7], ["bowl pipe n", 43, 91.5, 19.5, 0.5, -42.2, -41.7],
    ["clock pipe", 20, 103.5, 23, 0.5, -42.2, -41.7], ["clock pipe n", 20, 96, 0.5, 7.5, -42.2, -41.7], ["clock jar", 19.5, 93.6, 2, 2.4, -50, -41.7], ["vault drain", 44, 20, 1, 61, -64, -62.4], ["shutter", 65.6, 54.9, 0.3, 1.2, -2.5, 0],
    ["pit", 51, 40, 2, 2, -19.5, -18], ["pond", 76, 96, 6, 6, -3.5, 0], ["slots", 63, 54, 6, 1, -47, -46], ["old bed", 82, 94, 16, 6, -1.5, 0]]
OPEN = [["1", "2"], ["2", "3"], ["3", "3a"], ["3a", "6"], ["3", "4a"], ["4a", "4"], ["4", "4b"], ["4b", "4c"], ["4", "4c"], ["4", "4d"], ["4d", "4h"], ["4", "4h"], ["4", "4e"], ["4e", "4g"], ["4", "4g"], ["4h", "bowl shaft"], ["9", "bowl shaft"],
        ["4c", "5"], ["5", "5a"], ["5a", "7"], ["7", "7a"], ["7a", "chimney"], ["7", "9a"], ["9", "9a"], ["7", "8"], ["8", "10"], ["8", "21a"], ["21", "21a"], ["8", "20"], ["21", "20"], ["21a", "20"], ["8", "shaft"], ["20", "shaft"], ["8", "river in.3"], ["river in.1", "river in.2"], ["river in.2", "river in.3"], ["river in.2", "rain pipe"], ["1", "river in.1"], ["19", "28"], ["25", "28"], ["8", "air slot"], ["17a", "drain"], ["8", "8c"], ["8c", "bore.a"], ["bore.a", "bore.b"], ["bore.b", "bore.c"], ["bore.c", "bore.d"], ["bore.d", "28"],
        *[["10", x] for x in ("10ad", "10bd", "10cd", "10dd", "10s", "10a", "10b", "10c", "10d")], ["10a", "10ad"], ["10b", "10bd"], ["10c", "10cd"], ["10d", "10dd"], ["10s", "11"], ["11", "11a"], ["11", "11c"], ["11a", "12"], ["11a", "11c"],
        ["11b", "11c"], ["19s", "11b"], ["19s", "19"], ["19", "shaft"], ["12", "shaft"], ["12", "13"], ["13", "chimney"], ["12", "15a"], ["15a", "15b"], ["15", "15b"], ["15", "hoist shaft"], ["6", "hoist shaft"],
        ["12", "14"], ["14", "14a"], ["12", "12s"], ["12s", "16"], ["16", "16a"], ["16a", "17"], ["17", "17a"], ["17a", "18"], ["18", "18w"], ["18", "18v"], ["18w", "18v"], ["17a", "18w"], ["18v", "18a"], ["10c", "pit"], ["1", "old bed"], ["1", "pond"], ["pond", "old bed"], ["pond", "river in.1"], ["slots", "19"], ["slots", "20"], ["shutter", "river in.3"], ["shutter", "8"], ["shutter", "20"], ["26b", "26c"], ["26c", "25"], ["26c", "26s"], ["25", "vault drain"], ["drain", "vault drain"], ["24", "clock jar"], ["clock jar", "clock pipe n"], ["clock pipe n", "clock pipe"], ["clock pipe", "bowl 2"], ["clock pipe", "bowl pipe s"], ["bowl pipe", "bowl pipe s"], ["bowl pipe", "bowl pipe n"], ["rain pipe", "bowl pipe"], ["rain pipe", "bowl pipe n"], *[["25", f"bowl {i}"] for i in (1, 2, 3, 4)], *[[p, f"bowl {i}"] for p in ("bowl pipe", "bowl pipe s", "bowl pipe n") for i in (1, 2, 3, 4)], ["18a", "20"], ["18", "22"], ["22", "23"], ["23", "24"], ["24", "24a"], ["24a", "26a"], ["26a", "26b"], ["26b", "26s"], ["24a", "25"], ["26a", "25"], ["26b", "25"], ["26s", "25"], ["24", "26a"],
        ["25", "27"], ["27", "b1"], ["b1", "b2"], ["b2", "b3"], ["b3", "b4"], ["b4", "b5"], ["b5", "b6"], ["b6", "b7"], ["b7", "b8"], ["b8", "1"]]


def boxes():
    """Every room in one building: [name, x, y, w, h, floor, top]. A sloping room is cut into lengths of about 3 m, so that each box is close to the real shape."""
    out, ends = [], {}
    for lv in LEVELS:
        for r in lv["rooms"]:
            n, z = r[0], r[-1]
            x, y, w, h = (r[2] - r[4], r[3] - r[5], 2 * r[4], 2 * r[5]) if r[1] == "oval" else r[1:5]
            if n in ends:
                continue
            up = HIGH.get(n, 3)
            if n in BOTH:
                out.append([n, x, y, w, h, *BOTH[n]]); ends[n] = [n]
            elif isinstance(z, tuple):
                long, k = max(w, h), max(2, round(max(w, h) / 3))
                step, names = long / k, []
                for i in range(k):
                    za, zb = (z[0] + (z[1] - z[0]) * j / k for j in (i, i + 1))
                    names.append(f"{n}.{i + 1}")
                    out.append([names[-1], *([round(x + i * step, 2), y, round(step, 2), h] if w > h else [x, round(y + i * step, 2), w, round(step, 2)]), round(min(za, zb), 2), round(max(za, zb) + up, 2)])
                ends[n] = names
            else:
                out.append([n, x, y, w, h, z, z + up]); ends[n] = [n]
    out += EXTRA
    ends |= {e[0]: [e[0]] for e in EXTRA}
    joined = [[a, b] for v in ends.values() for a, b in zip(v, v[1:])]
    for a, b in OPEN:
        joined += [[p, q] for p in (ends[a] if a == "26s" else {*ends[a][:2], *ends[a][-2:]}) for q in {*ends[b][:2], *ends[b][-2:]}]
    return out, sorted(joined)


# The water: [where, x, y, w, h, its bed, its surface], in the order in which it runs. `wet` checks it against the rooms.
RUNNING = [["the pond", 76, 96, 6, 6, -3.5, -1.5], ["through the bars", 62.5, 100, 13.5, 1, -3, -2], ["the channel", 62.5, 56, 1, 44, -4, -2.6], ["the lip", 62.5, 55, 3.5, 1, -4, -3.2], ["the fall, over the wall between them", 62, 54, 8, 2, -36, -4], ["the pool", 62, 42, 8, 12, -52, -45], ["slots in the foot of the wall", 63, 54, 6, 1, -47, -45], ["the foot of the climb", 62, 55, 8, 2, -52, -45],
           ["dive three", 52, 55, 10, 3, -50, -45], ["the channel at the gate landing, its south end", 48, 54, 4, 4, -50, -45], ["the same, the wide part", 48, 42, 7, 12, -50, -45], ["dive two", 47, 14, 4, 28, -50, -45], ["the drain's sill", 42, 18, 5, 2, -80, -47]]
STOPPED = [["the pond, brimming", 76, 96, 6, 6, -3.5, -0.8], ["the old bed, under the path", 82, 94, 16, 6, -1.5, -0.9], ["the real stream, outside the clearing", 98, 94, 27, 6, -2, -1.5]]
RAIN = [["the channel, standing full", 62.5, 56, 1, 44, -4, -2], ["the pipe down", 62.5, 94.5, 0.5, 0.5, -42.2, -4], ["the ring of pipes", 62.5, 90, 0.5, 16, -42.2, -41.8], ["the four bowls", 62, 102, 4, 4, -43.5, -42.3], ["the vault's floor", 28, 80, 48, 36, -62, -61.9], ["slots under the north wall", 44, 20, 1, 61, -64, -62.5], ["the hole with no bottom", 42, 18, 5, 2, -80, -64]]
CLOCK = [["the second bowl, brimming", 43, 102, 4, 4, -43.5, -41.8], ["the pipe over the gallery", 20, 103.5, 23, 0.5, -42.2, -41.9], ["the same, turning north", 20, 96, 0.5, 7.5, -42.2, -42], ["the jar behind the tablet hall", 19.5, 93.6, 2, 2.4, -50, -43]]


def wet(bs):
    """Follow each run of water: every piece has to touch the last, never be higher than it, and lie in a room, a channel or a pipe over the whole of its bed."""
    touch = lambda a, b: min(a[1] + a[3], b[1] + b[3]) >= max(a[1], b[1]) and min(a[2] + a[4], b[2] + b[4]) >= max(a[2], b[2])
    bad = []
    for name, run in (("the river, running", RUNNING), ("the river, stopped", STOPPED), ("the rain", RAIN), ("the clock", CLOCK)):
        for a, b in zip(run, run[1:]):
            if not touch(a, b):
                bad.append(f"{name}: no water between {a[0]} and {b[0]}")
            if b[6] > a[6]:
                bad.append(f"{name}: it runs uphill from {a[0]} to {b[0]}")
        for w in run:
            if "outside" in w[0]:
                continue
            z, steps = w[5] + .1, lambda v: range(max(1, int(v / .5)))
            for i in steps(w[3]):
                for k in steps(w[4]):
                    x, y = w[1] + min(.25, w[3] / 2) + i * .5, w[2] + min(.25, w[4] / 2) + k * .5
                    if not any(b[1] <= x <= b[1] + b[3] and b[2] <= y <= b[2] + b[4] and b[5] <= z <= b[6] for b in bs):
                        bad.append(f"{name}: {w[0]} runs through solid rock at {x}, {y}, {z:.1f}")
        print(f"  {name}: {len(run)} pieces, from {run[0][6]} to {run[-1][6]}")
    if bad:
        raise SystemExit("\n".join(bad))


def section(bs):
    """The building from the south, everything pressed flat: x across, height up. And from the east."""
    s, out = 7, []
    hues = {"1": "#cfe3c8", "8": "#d9c9a6", "shaft": "#b9d4e2", "20": "#b9d4e2", "river in": "#5b9fc0", "18w": "#9fc3d6", "18v": "#9fc3d6", "vault drain": "#5b9fc0", "clock pipe": "#5b9fc0", "clock jar": "#5b9fc0", "rain pipe": "#5b9fc0", "old bed": "#d8c79a", "drain": "#5b9fc0", "19": "#9fc3d6", "25": "#d8b8b0"}
    W, H = 0, (12 + 80) * s + 60
    for title, ax, wd, lo, hi, dx in (("Seen from the south (west on the left)", 1, 3, 0, 120, 40), ("Seen from the east (south on the left)", 2, 4, -5, 125, 40 + 120 * s + 60)):
        X = lambda v: dx + ((v - lo) if ax == 1 else (hi - v)) * s
        Z = lambda z: 40 + (12 - z) * s
        out.append(f'<text x="{dx}" y="20" font-size="15">{title}</text>')
        g0 = f'M{dx} {Z(6)}H{X(76)}V{Z(0)}H{X(98)}V{Z(-1)}H{X(120)}' if ax == 1 else f'M{dx} {Z(0)}H{X(84)}V{Z(6)}H{X(-5)}'
        out.append(f'<path d="{g0}" fill="none" stroke="#4d6b3c" stroke-width="3"/>')
        for b in sorted(bs, key=lambda b: -b[wd] * (b[6] - b[5])):
            n, a, l, f, top = b[0], b[ax], b[wd], b[5], min(b[6], 6)
            x = X(a) if ax == 1 else X(a + l)
            out.append(f'<rect x="{x:.0f}" y="{Z(top):.0f}" width="{l * s:.0f}" height="{(top - f) * s:.0f}" fill="{hues.get(n, hues.get(n.split(".")[0], "#eee5d0"))}" fill-opacity=".7" stroke="#5a4c38"/>')
            if "." not in n or n.endswith(".2"):
                out.append(f'<text x="{x + 3:.0f}" y="{Z(f) - 3:.0f}" font-size="9">{n.split(".")[0]}</text>')
        for z, name in ((0, "the path, 0"), (-18, "second level, -18"), (-32, "third, -32"), (-45, "the water, -45"), (-47, "an hour after, -47"), (-62, "vault, -62")):
            out.append(f'<path d="M{dx} {Z(z)}h{(hi - lo) * s}" stroke="#3a7" stroke-opacity=".5" stroke-dasharray="4 5"/><text x="{dx + 2}" y="{Z(z) - 2}" font-size="9" fill="#275">{name}</text>')
        if ax == 1:
            before = [(79, -1.5), (76, -2), (63, -3), (66, -3.6), (66, -45), (58, -45), (50, -45), (49, -46.5), (44.5, -47), (44.5, -63)]
            after = [(79, -.8), (90, -.9), (98, -1), (118, -1.5)]
            for pts, col in ((before, "#1467a0"), (after, "#c2571a")):
                out.append(f'<path d="M' + "L".join(f"{X(a):.0f} {Z(b):.0f}" for a, b in pts) + f'" fill="none" stroke="{col}" stroke-width="3" stroke-opacity=".8"/>')
            out.append(f'<text x="{X(18):.0f}" y="{Z(-58):.0f}" font-size="11" fill="#1467a0">the river, running</text><text x="{X(94):.0f}" y="{Z(2):.0f}" font-size="11" fill="#c2571a">the river, after the wheel</text>')
        W = dx + (hi - lo) * s + 20
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Georgia, serif"><rect width="{W}" height="{H}" fill="#f8f2e4"/>' + "".join(out) + "</svg>\n"


def cells(r):
    return oval(*r[2:6]) if r[1] == "oval" else {(x, y) for x in range(r[1], r[1] + r[3]) for y in range(r[2], r[2] + r[4])}


def rect(t):
    return {(x, y) for x in range(t[0], t[0] + t[2]) for y in range(t[1], t[1] + t[3])}


SIGN = {"foe": "E", "hid": "H", "trap": "T", "work": "W", "key": "N", "prize": "P", "bed": "B"}


def grid(lv):
    g = {}
    for r in lv["rooms"]:
        for c in cells(r):
            g[c] = "."
    for t in lv["water"]:
        for c in rect(t):
            g[c] = "~"
    for t in lv["holes"]:
        for c in rect(t):
            g[c] = "v"
    for t in (RACKS if lv["name"].startswith("The fifth") else []):
        for c in rect(t):
            g[c] = "="
    for k, x, y, _ in lv["marks"]:
        assert (x, y) in g, (lv["name"], k, x, y)
        g[(x, y)] = SIGN[k]
    wall = {(x + i, y + j) for x, y in g for i in (-1, 0, 1) for j in (-1, 0, 1)} - set(g)
    return g, wall


def text(lv):
    g, wall = grid(lv)
    xs, ys = [c[0] for c in wall], [c[1] for c in wall]
    x0, x1 = min(xs), max(xs)
    out = ["      " + "".join(str(abs(x) // 10 % 10) if x % 10 == 0 else " " for x in range(x0, x1 + 1)) + f"   (first column x = {x0})"]
    for y in range(min(ys), max(ys) + 1):
        out.append(f"{y:>4}  " + "".join(g.get((x, y), "#" if (x, y) in wall else " ") for x in range(x0, x1 + 1)).rstrip())
    return "\n".join(out)


def walk(li, a, b):
    """Metres on foot from square a to square b of one level, diagonals counted, holes shut."""
    g, _ = grid(LEVELS[li])
    import heapq
    q, best = [(0, a)], {a: 0}
    while q:
        d, c = heapq.heappop(q)
        if c == b:
            return round(d, 1)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                n = (c[0] + i, c[1] + j)
                if n in g and g[n] not in "v=" and (c[0] + i, c[1]) in g and (c[0], c[1] + j) in g:
                    e = d + (i * i + j * j) ** .5
                    if e < best.get(n, 1e9):
                        best[n] = e
                        heapq.heappush(q, (e, n))


T = {"water": "turned"}
PLAN = {
    "id": "gemin", "name": "The Vaults of Gemin", "start": "1", "goal": "out",
    "state": {"water": "running", "bar": "shut", "door": "shut", "slab": "shut", "keeper": "guarding", "lodger": "alive", "vant": "hiding"},
    "links": [
        ["1", "2", {}], ["2", "3", {}], ["3", "4", {}], ["4", "5", {}], ["5", "7", {}], ["3", "6", {"bar": "open"}], ["6", "15", {}],
        ["4", "9", {}, "oneway", "the hole comes through the middle of the roof, five metres from any wall"], ["9", "7", {}], ["7", "8", {}], ["8", "10", {}], ["10", "11", {}], ["11", "12", {}],
        ["12", "13", {}], ["13", "7", {"slab": "open"}], ["12", "14", {}], ["12", "15", {}], ["12", "16", {}],
        ["8", "19", {}, "oneway", "the rock leans out over the shaft all round, by a metre and a half"], ["12", "19", {}, "oneway", "the same shaft, leaning out over the pool"], ["21", "19", {}, "oneway", "a wall of rock that leans out parts the pool from the foot of the climb"], ["19", "11", {}],
        ["16", "17", {}], ["17", "18", {}], ["18", "20", {}], ["20", "21", {}], ["21", "20", {}, "oneway", "a jump into the foot of the climb. The way back up is the climb, which has its own link"], ["21", "8", {"door": "open"}],
        ["18", "22", T], ["22", "23", {}], ["23", "24", {}], ["24", "26", {}], ["26", "25", {}], ["25", "28", {}], ["28", "19", {}, "oneway", "the wall under the mouth of the bore leans out over the pool"],
        ["25", "27", {"lodger": "dead"}], ["27", "out", {}, "oneway", "the bank leans out over the pond, and the crust can only be broken from inside"],
        ["19", "28", {}, "climb"], ["9", "4", {}, "climb"], ["19", "12", {}, "climb"], ["19", "8", {}, "climb"], ["12", "8", {}, "climb"], ["19", "20", {}, "climb"], ["8", "21", {}, "climb"], ["15", "6", {}, "climb"]],
    "acts": [
        {"at": "6", "do": "lift the bar", "if": {"bar": "shut"}, "set": {"bar": "open"}},
        {"at": "21", "do": "lift the bar of the sluice house door", "if": {"door": "shut"}, "set": {"door": "open"}},
        {"at": "13", "do": "push the slab off the chimney", "if": {"slab": "shut"}, "set": {"slab": "open"}},
        {"at": "13", "do": "agree with Vant", "if": {"vant": "hiding"}, "set": {"vant": "friend"}},
        {"at": "13", "do": "kill Vant", "if": {"vant": ["hiding", "friend"]}, "set": {"vant": "dead"}},
        {"at": "21", "do": "beat the Keeper", "if": {"keeper": "guarding"}, "set": {"keeper": "beaten"}},
        {"at": "21", "do": "kill the Keeper", "if": {"keeper": "beaten"}, "set": {"keeper": "dead"}},
        {"at": "21", "do": "turn the wheel", "if": {"keeper": ["beaten", "dead"], "water": "running"}, "set": {"water": "turned"}},
        {"at": "25", "do": "kill the Lodger", "if": {"lodger": "alive", "water": "turned"}, "set": {"lodger": "dead"}}],
    "needed": ["beat the Keeper", "turn the wheel", "kill the Lodger"]}


def main():
    sys.path.insert(0, str(HERE.parents[4]))
    from tools.newworld import dungeon_plan
    levels, maps = [], []
    bs, joined = boxes()
    wet(bs)
    for i, lv in enumerate(LEVELS):
        g, _ = grid(lv)
        first = next(iter(g))
        seen, todo = {first}, deque([first])
        while todo:
            x, y = todo.popleft()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in g and n not in seen:
                    seen.add(n); todo.append(n)
        apart = {r[0] for r in lv["rooms"] if not cells(r) & seen}
        print(lv["name"], len(g), "squares", "; not joined on this level: " + ", ".join(sorted(apart)) if apart or len(seen) < len(g) else "")
        own = [(r[0], cells(r)) for r in lv["rooms"]]
        for a, ca in own:
            for b, cb in own:
                if a < b and ca & cb:
                    print("  overlap", a, b)
        rooms = [[r[0], r[2] - r[4], r[3] - r[5], 2 * r[4], 2 * r[5]] if r[1] == "oval" else r[:5] for r in lv["rooms"]]
        levels.append({"name": lv["name"], "rooms": rooms, "ways": [], "marks": [m[:3] for m in lv["marks"]]})
        maps.append(f"**{lv['name']}** (floor {lv['z']} m)\n\n```text\n{text(lv)}\n```")
    (HERE / "plan.json").write_text(json.dumps({"dungeons": [PLAN | {"levels": levels, "boxes": bs, "open": joined, "water": {"running": RUNNING, "stopped": STOPPED, "rain": RAIN, "clock": CLOCK}}]}, indent=1) + "\n")
    (HERE / "grid.json").write_text(json.dumps({"levels": [
        {"name": lv["name"], "z": lv["z"], "rooms": [{"area": r[0], "z": f"{r[-1][0]} to {r[-1][1]}" if isinstance(r[-1], tuple) else r[-1], "squares": sorted(map(list, cells(r)))} for r in lv["rooms"]],
         "holes": lv["holes"], "water": lv["water"], "things": lv["marks"], "racks": [list(t) for t in RACKS] if i == 4 else []} for i, lv in enumerate(LEVELS)]}) + "\n")
    d = HERE / "design.md"
    if d.exists():
        a, b = "<!-- maps:start -->", "<!-- maps:end -->"
        t = d.read_text()
        d.write_text(t[:t.index(a) + len(a)] + "\n\n" + "\n\n".join(maps) + "\n\n" + t[t.index(b):])
    else:
        print("\n\n".join(maps))
    (HERE / "section.svg").write_text(section(bs))
    (HERE / "plan.svg").write_text(dungeon_plan.svg(PLAN | {"levels": levels}) + "\n")
    for what, li, p, q in [("reading room, stair to south door", 0, (89, 71), (89, 55)), ("round the edge of the bowl", 0, (89, 46), (90, 39)), ("desk hall, door to the chest", 0, (84, 50), (78, 43)), ("south door to the first niche", 0, (89, 55), (105, 24)), ("whole first level to the stair foot", 0, (89, 83), (79, 24)),
                           ("wall walk", 1, (78, 24), (76, 38)), ("fall hall, west to the cells door", 1, (75, 38), (55, 45)), ("cells to the stair foot", 1, (55, 45), (42, 24)), ("sluice house to the hall, by the door", 1, (64, 60), (59, 54)),
                           ("pipe walk", 2, (42, 23), (56, 25)), ("organ hall, door to the west door", 2, (56, 26), (79, 38)), ("organ hall, door to the stair down", 2, (56, 26), (74, 25)),
                           ("west door to the hoist", 2, (80, 38), (73, 66)), ("moult passage to the shoes", 2, (49, 36), (30, 36)), ("pool stair", 3, (60, 35), (60, 19)),
                           ("dive one", 3, (67, 6), (56, 6)), ("dive two", 3, (49, 13), (49, 42)), ("dive three", 3, (51, 56), (62, 56)), ("gate stair", 4, (41, 50), (28, 50)), ("shell road", 4, (26, 49), (26, 71)), ("tablet hall, west lane", 4, (24, 72), (25, 90)), ("the gallery", 4, (29, 90), (37, 108)), ("the stair down into the vault", 4, (38, 109), (57, 109)), ("bore", 4, (59, 54), (59, 79)),
                           ("vault, rain-mouth to rain-mouth, long way", 5, (63, 102), (39, 102)), ("the same, short way", 5, (63, 102), (63, 92)), ("vault, stair foot to the first rain-mouth", 5, (56, 108), (62, 103)), ("the old way up, lower half", 6, (81, 97), (85, 85)), ("the old way up, upper half", 7, (83, 84), (74, 95))]:
        m = walk(li, p, q)
        print(f"  {what}: {m} m" + (f"; creep {m / .67:.0f} s, walk {m / 1.14:.0f}, run {m / 5.29:.1f}, sprint {m / 7.14:.1f}" if m else ""))


if __name__ == "__main__":
    main()
