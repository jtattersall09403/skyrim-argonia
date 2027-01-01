"""The Vaults of Gemin on squares of one metre: one source for plan.json, grid.json and the drawings.

    ~/.argonia/venv/bin/python newworld/proposals/issue-166/paper/souls/make_plan.py

x runs east, y runs south, both by the true compass (the entrance faces south), z is height in metres (the path outside is 0, and the only water height in the province is -1.5). A room is [area, x, y, w, h, z] or an oval."""
import json, sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent


def oval(cx, cy, a, b):
    return {(x, y) for x in range(cx - a, cx + a) for y in range(cy - b, cy + b)
            if ((x + .5 - cx) / a) ** 2 + ((y + .5 - cy) / b) ** 2 <= 1}


THROAT = (62, 42, 8, 12)
SLOT = (62, 55, 8, 2)          # the climb, in a shaft of its own behind the falling water
BARRIER = [("rock", 62, 54, 8, 1, -52, -19), ("stone bars, a hand apart", 62, 54, 8, 1, -19, -4)]     # all there is between the waterfall and the climb: `barrier` checks that it has no gap
LEVELS = [
    {"name": "Outside and the first level, the drip", "z": -6, "rooms": [
        ["1", 76, 84, 22, 28, 0], ["2", 88, 72, 3, 12, (-6, 0)], ["3", "oval", 89, 64, 10, 8, -6], ["3a", 75, 63, 4, 2, -6], ["6", 65, 61, 10, 12, -6], ["4a", 88, 52, 2, 4, -6], ["4", 86, 48, 6, 4, -6],
        ["4b", 92, 49, 12, 2, -6], ["4c", 102, 30, 2, 19, -6], ["4d", 88, 47, 2, 1, -6], ["4h", "oval", 90, 43, 4, 4, -6], ["4e", 85, 49, 1, 2, -6], ["4g", 77, 42, 8, 13, -6], ["5", 97, 20, 10, 10, -7],
        ["5a", 79, 23, 18, 3, (-18, -7)]],
     "holes": [(71, 68, 3, 3), (88, 41, 4, 4)], "water": [(76, 84, 6, 18), (78, 102, 3, 10)],
     "marks": [
        ["work", 76, 100, "the bars where the river goes in"], ["work", 85, 67, "the hole in the roof: where you come out"], ["bed", 99, 22, "a bed of old sacking"], ["foe", 95, 60, "spider in the roof"],
        ["foe", 93, 69, "spider in the roof"], ["foe", 81, 65, "spider in the roof"], ["foe", 69, 63, "spider"], ["foe", 66, 69, "spider"],
        ["foe", 79, 45, "spider, between the door and the chest"], ["trap", 103, 39, "swinging stone"], ["trap", 89, 40, "stone spikes in the roof, over the bag"], ["trap", 85, 24, "a cord low across the stair, and a stone ball"],
        ["prize", 77, 43, "chest: lamp oil, lantern"], ["prize", 90, 39, "a bag on the far side"], ["work", 72, 71, "hoist"],
        ["work", 77, 63, "bar, this side of the door"], ["key", 105, 24, "first niche: four rattles"]]},
    {"name": "The second level, the fall", "z": -18, "rooms": [
        ["7", 76, 23, 3, 17, -18], ["7n", 75, 29, 1, 2, -18], ["8", 56, 35, 20, 20, -18], ["9", 83, 36, 12, 12, -26], ["9a", 79, 38, 4, 2, -18], ["10", 44, 44, 12, 3, -18],
        ["10a", 50, 48, 4, 4, -18], ["10b", 45, 48, 4, 4, -18], ["10c", 50, 39, 4, 4, -18], ["10d", 45, 39, 4, 4, -18], ["10ad", 52, 47, 1, 1, -18], ["10bd", 47, 47, 1, 1, -18], ["10cd", 52, 43, 1, 1, -18],
        ["10dd", 47, 43, 1, 1, -18], ["10s", 41, 24, 3, 23, (-32, -18)], ["21", 61, 57, 9, 7, -14], ["21a", 58, 55, 3, 5, (-18, -14)], ["20", 62, 55, 8, 2, "open"]],
     "holes": [(62, 42, 8, 12), (62, 55, 8, 2)], "bars": [(62, 54, 8, 1)], "water": [(83, 36, 12, 12)],
     "marks": [
        ["foe", 75, 52, "drowned, one of six in a line"], ["foe", 75, 50, "drowned, one of six in a line"], ["foe", 75, 48, "drowned, one of six in a line"], ["foe", 75, 46, "drowned, one of six in a line"],
        ["foe", 75, 44, "drowned, one of six in a line"], ["foe", 75, 42, "drowned, one of six in a line"], ["foe", 71, 53, "drowned, alone"], ["foe", 78, 25, "drowned, walking"], ["hid", 75, 29, "drowned, in a niche"],
        ["hid", 92, 45, "drowned, lying in the water"], ["hid", 85, 38, "drowned, lying in the water"], ["hid", 91, 36, "drowned, lying in the water"], ["foe", 52, 45, "digger on watch"], ["foe", 46, 49, "digger"], ["foe", 51, 41, "the diggers' leader"], ["hid", 52, 47, "after the wheel: digger with a pick"], ["work", 54, 45, "lamp with a lid"], ["prize", 46, 50, "strongbox"], ["work", 51, 50, "bedrolls"], ["key", 45, 39, "second niche: three rattles"],
        ["foe", 65, 60, "the Keeper"], ["work", 65, 62, "the wheel"], ["work", 60, 58, "bar, this side of the door"],
        ["work", 68, 63, "a drawing: the long thing under the water"], ["work", 71, 50, "where the giant centipede comes up out of the hole, beside the bars"]]},
    {"name": "The third level, the hum", "z": -32, "rooms": [
        ["11", 41, 21, 17, 3, -32], ["11a", 55, 24, 3, 2, -32], ["11b", 55, 17, 7, 2, -32], ["11c", 55, 19, 3, 2, -32], ["12", 50, 26, 30, 16, -32], ["13", 80, 27, 6, 5, -25], ["15a", 80, 37, 3, 32, -32],
        ["15b", 79, 66, 1, 3, -32], ["15", 69, 64, 10, 10, -32], ["14", 34, 36, 16, 3, -32], ["14a", 28, 33, 6, 7, -32], ["12s", 73, 10, 3, 16, (-44, -32)], ["shaft", 62, 42, 8, 12, "open"]],
     "holes": [(62, 42, 8, 12)], "water": [],
     "marks": [
        ["foe", 72, 31, "centipede in the quiet patch by the stair"], ["foe", 60, 36, "centipede in the middle quiet patch"], ["foe", 54, 30, "centipede in the west quiet patch"], ["hid", 40, 37, "centipede under the shed skins"],
        ["hid", 80, 29, "Vant, seven metres up"], ["bed", 84, 28, "the hidden bed"], ["key", 29, 36, "third niche: the Orma Shoes"],
        ["trap", 30, 35, "the shoes stop the pipe"], ["work", 72, 68, "hoist"]]},
    {"name": "The fourth level, which starts under water", "z": -44, "rooms": [
        ["16", 67, 2, 10, 8, -44], ["16a", 57, 5, 10, 3, -48], ["17", 41, 4, 16, 10, -44], ["17a", 47, 14, 4, 28, -48], ["17r", 51, 31, 3, 5, -44.6], ["18", 42, 42, 6, 16, -44], ["18w", 48, 42, 8, 12, -48], ["18v", 48, 54, 4, 4, -48], ["18a", 52, 55, 10, 3, -48], ["20", 62, 55, 8, 2, "-52 to -14"],
        ["19", 57, 36, 15, 18, -52], ["19s", 59, 19, 3, 17, (-32, -44)]],
     "holes": [], "water": [(57, 5, 10, 3), (47, 5, 10, 4), (47, 9, 2, 5), (47, 14, 4, 28), (48, 42, 8, 12), (48, 54, 4, 4), (52, 55, 10, 3), (62, 55, 8, 2), (57, 36, 15, 18)],
     "marks": [
        ["foe", 61, 5, "slaughterfish"], ["foe", 47, 27, "slaughterfish"], ["foe", 47, 38, "slaughterfish"], ["foe", 54, 44, "slaughterfish"],
        ["foe", 49, 6, "the crocodile, by the wide steps"], ["work", 47, 18, "the drain: where the river goes"], ["work", 50, 24, "the ledge under the water, below the weed"], ["work", 47, 11, "the channel under the landing's edge, from the pool to the tunnel"], ["work", 52, 32, "dry shelf: Ress"],
        ["work", 44, 46, "the ball in its well"], ["work", 48, 49, "the steps, and the crocodile after the wheel"], ["key", 44, 55, "fourth niche: three rattles"], ["work", 42, 50, "the water gate"],
        ["work", 62, 56, "steps out of the water, foot of the climb. Later, buried in stone from the hall"]]},
    {"name": "The fifth level, the silence", "z": -50, "rooms": [
        ["22", 28, 49, 14, 3, (-50, -46)], ["23", 24, 49, 4, 23, -50], ["24", 4, 72, 22, 21, -50], ["24a", 26, 89, 4, 3, -50], ["26a", 30, 91, 4, 13, -50], ["26b", 34, 103, 4, 7, -50], ["26c", 34, 110, 3, 3, -50], ["26s", 38, 109, 20, 3, (-50, -62)]],
     "holes": [], "water": [],
     "marks": [
        ["trap", 26, 60, "break in the kerb"], ["hid", 24, 60, "air-root in its hole"], ["hid", 9, 81, "air-root inside the hollow shelves"], ["key", 5, 91, "fifth niche: three rattles"], ["work", 32, 99, "where its head can reach you"], ["work", 35, 111, "the stone seat"]]},
    {"name": "The vault", "z": -62, "rooms": [
        ["25", "oval", 52, 98, 24, 18, -62], ["27", 76, 96, 5, 4, -62]],
     "holes": [], "water": [],
     "marks": [
        ["foe", 57, 85, "the giant centipede, walking its round"], ["work", 63, 103, "first rain-mouth"], ["work", 63, 109, "its pillar and chain"], ["work", 44, 103, "second rain-mouth"], ["work", 42, 108, "its chain, in the side of the stair"], ["work", 44, 91, "third rain-mouth"], ["work", 44, 85, "its pillar and chain"], ["work", 63, 85, "the fourth's pillar and chain"], ["work", 48, 80, "slots in the floor, where the rain goes"],
        ["work", 63, 91, "fourth rain-mouth"], ["work", 65, 84, "the mouth of its tunnel"], ["work", 75, 97, "the clay it breaks as it dies"], ["prize", 77, 99, "the Conclave's chest"],
        ["prize", 79, 96, "old tablets"]]},
    {"name": "The old way up", "z": -62, "rooms": [
        ["b1", 81, 96, 18, 4, (-62, -51)], ["b2", 99, 80, 4, 20, (-39, -51)], ["b3", 85, 80, 14, 4, (-30.5, -39)], ["b4", 64, 80, 21, 3, (-18, -30.5)], ["b4b", 64, 79, 3, 1, -18], ["b5", 64, 76, 21, 3, (-18, -8.5)], ["b5b", 82, 75, 3, 1, -8.5],
        ["b6", 76, 73, 9, 2, (-4.5, -8.5)], ["b7", 76, 66, 2, 7, (-1, -4.5)], ["b8", 78, 66, 8, 2, -1]],
     "holes": [], "water": [],
     "marks": [
        ["work", 81, 98, "the first skin, as wide as the tunnel"], ["work", 85, 67, "the hole in the roof of the round room, five metres over its floor"]]},
]
RACKS = [(24, 75, 2, 14), (20, 75, 2, 15), (14, 75, 2, 15), (8, 75, 2, 15)]           # the hall of shelves: from the floor to the roof, and one row stands against the east wall
# Heights in metres where they aren't 3. The rest of a room's box comes from its squares and its floor.
HIGH = {"1": 20, "3": 5, "4b": 8, "4c": 8, "4h": 5, "4d": 3, "4g": 2.4, "4e": 2.4, "5": 4, "6": 4, "8": 14, "9": 11, "21": 4, "12": 11, "13": 2.6, "14": 5.6, "14a": 6, "15": 6, "15a": 5.4, "15b": 6,
        "16": 4, "16a": 4.5, "17": 4, "17a": 4.5, "17r": 2.1, "18": 5, "18a": 4.5, "18w": 9, "18v": 9, "19": 16, "24": 7, "25": 18, "27": 6, "b1": 4, "b2": 4, "b3": 3.5, "b4b": 3, "b5": 2.5, "b5b": 2.5, "b6": 2.5, "b7": 2.2, "b8": 2}
BOTH = {"20": (-52, -10), "shaft": (-36, -18)}                      # floor and top of the two shafts
EXTRA = [
    ["hoist shaft", 71, 68, 3, 3, -26, -6], ["bowl shaft", 88, 41, 4, 4, -15, -6], ["air slot", 63, 52.6, 6, 0.4, -4, 6], ["bore.a", 63, 43, 6, 10, -54, -52],
    ["bore.c", 63, 43, 4, 18, -66, -53.5], ["bore.d", 63, 61, 4, 22, -62.5, -50], ["crack.1", 46, 43, 17, 0.5, -67, -65], ["crack.2", 46, 20, 0.5, 23.5, -68, -65.5], ["river in.1", 62.5, 100, 13.5, 1, -3, -1.5], ["river in.2", 62.5, 56, 1, 44, -4, -2],
    ["river in.3", 62.5, 53, 3.5, 3, -4, -2.5], ["drain", 42, 18, 5, 2, -80, -47], ["tank", 46, 92, 15, 11.5, -41.7, -38.5], ["bowl 1", 62, 102, 4, 4, -43.5, -42.2], ["bowl 2", 43, 102, 4, 4, -43.5, -42.2],
    ["bowl 3", 43, 90, 4, 4, -43.5, -42.2], ["bowl 4", 62, 90, 4, 4, -43.5, -42.2], ["bowl pipe", 62.5, 90, 0.5, 16, -42.2, -41.7], ["bowl pipe s", 43, 103.5, 19.5, 0.5, -42.2, -41.7], ["bowl pipe n", 43, 91.5, 19.5, 0.5, -42.2, -41.7],
    ["clock pipe", 20, 103.5, 23, 0.5, -42.2, -41.7], ["clock pipe n", 20, 96, 0.5, 7.5, -42.2, -41.7], ["clock jar", 19.5, 93.6, 2, 2.4, -50, -41.7], ["vault drain", 44, 20, 1, 61, -64, -62.4], ["shutter", 65.6, 54.9, 0.3, 1.2, -2.5, 0],
    ["quay hole", 48, 43, 8, 5, -50, -48], ["second landing's water", 47, 5, 10, 4, -48, -44], ["the channel", 47, 9, 2, 5, -48, -44], ["pit", 51, 40, 2, 2, -19.5, -18], ["pond", 76, 84, 6, 28, -3.5, 0], ["slots", 63, 54, 6, 1, -47, -46], ["old bed", 82, 94, 16, 6, -1.5, 0]]
OPEN = [["1", "2"], ["2", "3"], ["3", "3a"], ["3a", "6"], ["3", "4a"], ["4a", "4"], ["4", "4b"], ["4b", "4c"], ["4", "4c"], ["4", "4d"], ["4d", "4h"], ["4", "4h"], ["4", "4e"], ["4e", "4g"], ["4", "4g"], ["4h", "bowl shaft"], ["9", "bowl shaft"],
        ["4c", "5"], ["5", "5a"], ["5a", "7"], ["7", "9a"], ["9", "9a"], ["7", "8"], ["8", "10"], ["8", "21a"], ["21", "21a"], ["8", "20"], ["21", "20"], ["21a", "20"], ["8", "shaft"], ["20", "shaft"], ["8", "river in.3"], ["river in.1", "river in.2"], ["river in.2", "river in.3"], ["1", "river in.1"], ["7", "7n"], ["17a", "17r"], ["air slot", "river in.3"], ["8", "air slot"], ["17a", "drain"], ["19", "bore.a"], ["bore.a", "bore.c"], ["bore.c", "bore.d"], ["bore.c", "crack.1"], ["crack.1", "crack.2"], ["crack.2", "drain"], ["bore.d", "25"],
        *[["10", x] for x in ("10ad", "10bd", "10cd", "10dd", "10s", "10a", "10b", "10c", "10d")], ["10a", "10ad"], ["10b", "10bd"], ["10c", "10cd"], ["10d", "10dd"], ["10s", "11"], ["11", "11a"], ["11", "11c"], ["11a", "12"], ["11a", "11c"],
        ["11b", "11c"], ["19s", "11b"], ["19s", "19"], ["19", "shaft"], ["12", "shaft"], ["12", "13"], ["12", "15a"], ["15a", "15b"], ["15", "15b"], ["15", "hoist shaft"], ["6", "hoist shaft"],
        ["12", "14"], ["14", "14a"], ["12", "12s"], ["12s", "16"], ["16", "16a"], ["16a", "17"], ["17", "17a"], ["17a", "18"], ["18", "18w"], ["18w", "quay hole"], ["18", "quay hole"], ["17a", "quay hole"], ["17", "second landing's water"], ["16a", "second landing's water"], ["17a", "second landing's water"], ["the channel", "second landing's water"], ["the channel", "17a"], ["the channel", "17"], ["18", "18v"], ["18w", "18v"], ["17a", "18w"], ["18v", "18a"], ["10c", "pit"], ["1", "old bed"], ["1", "pond"], ["pond", "old bed"], ["pond", "river in.1"], ["slots", "19"], ["slots", "20"], ["shutter", "river in.3"], ["shutter", "8"], ["shutter", "20"], ["26b", "26c"], ["26c", "25"], ["26c", "26s"], ["25", "vault drain"], ["drain", "vault drain"], ["24", "clock jar"], ["clock jar", "clock pipe n"], ["clock pipe n", "clock pipe"], ["clock pipe", "bowl 2"], ["clock pipe", "bowl pipe s"], ["bowl pipe", "bowl pipe s"], ["bowl pipe", "bowl pipe n"], ["tank", "bowl pipe s"], ["tank", "bowl pipe n"], *[["25", f"bowl {i}"] for i in (1, 2, 3, 4)], *[[p, f"bowl {i}"] for p in ("bowl pipe", "bowl pipe s", "bowl pipe n") for i in (1, 2, 3, 4)], ["18a", "20"], ["18", "22"], ["22", "23"], ["23", "24"], ["24", "24a"], ["24a", "26a"], ["26a", "26b"], ["26b", "26s"], ["24a", "25"], ["26a", "25"], ["26b", "25"], ["26s", "25"], ["24", "26a"],
        ["25", "27"], ["27", "b1"], ["b1", "b2"], ["b2", "b3"], ["b3", "b4"], ["b4", "b4b"], ["b4b", "b5"], ["b5", "b5b"], ["b5b", "b6"], ["b6", "b7"], ["b7", "b8"], ["b8", "3"]]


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
RUNNING = [["the pond", 76, 84, 6, 28, -3.5, -1.5], ["through the bars", 62.5, 100, 13.5, 1, -3, -2], ["the channel", 62.5, 56, 1, 44, -4, -2.6], ["the lip", 62.5, 53, 3.5, 3, -4, -3.2], ["the fall", 62, 52, 8, 2, -36, -4], ["the pool", 62, 42, 8, 12, -52, -45], ["slots in the foot of the wall", 63, 54, 6, 1, -47, -45], ["the foot of the climb", 62, 55, 8, 2, -52, -45],
           ["dive three", 52, 55, 10, 3, -48, -45], ["the channel at the gate landing, its south end", 48, 54, 4, 4, -48, -45], ["the same, the wide part", 48, 42, 8, 12, -48, -45], ["dive two", 47, 14, 4, 28, -48, -45], ["the drain's sill", 42, 18, 5, 2, -80, -47]]
STOPPED = [["the pond, brimming", 76, 84, 6, 28, -3.5, -0.8], ["the old bed, under the path", 82, 94, 16, 6, -1.5, -0.9], ["the real stream, outside the clearing", 98, 94, 27, 6, -2, -1.5]]
RAIN = [["the tank in the roof, filled by drips", 46, 92, 15, 11.5, -41.7, -39], ["the ring of pipes", 43, 103.5, 19.5, 0.5, -42.2, -41.8], ["the four bowls", 62, 102, 4, 4, -43.5, -42.3], ["the vault's floor", 28, 80, 48, 36, -62, -61.9], ["slots under the north wall", 44, 20, 1, 61, -64, -62.5], ["the hole with no bottom", 42, 18, 5, 2, -80, -64]]
CLOCK = [["the second bowl, brimming", 43, 102, 4, 4, -43.5, -41.8], ["the pipe over the gallery", 20, 103.5, 23, 0.5, -42.2, -41.9], ["the same, turning north", 20, 96, 0.5, 7.5, -42.2, -42], ["the jar behind the tablet hall", 19.5, 93.6, 2, 2.4, -50, -43]]

POOL = [["the pool, once the clay is broken", 62, 42, 8, 12, -52, -45], ["the hole in its bed", 63, 43, 6, 10, -54, -52], ["the lowest part of the giant's tunnel", 63, 43, 4, 18, -66, -62], ["a crack in the rock", 46, 43, 17, 0.5, -67, -66], ["the same crack, turning north", 46, 20, 0.5, 23.5, -68, -66.5], ["the hole with no bottom", 42, 18, 5, 2, -80, -68]]


def wet(bs):
    """Follow each run of water: every piece has to touch the last, never be higher than it, and lie in a room, a channel or a pipe over the whole of its bed."""
    touch = lambda a, b: min(a[1] + a[3], b[1] + b[3]) >= max(a[1], b[1]) and min(a[2] + a[4], b[2] + b[4]) >= max(a[2], b[2])
    bad = []
    for name, run in (("the river, running", RUNNING), ("the river, stopped", STOPPED), ("the pool, run out", POOL), ("the rain", RAIN), ("the clock", CLOCK)):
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
    hues = {"1": "#cfe3c8", "8": "#d9c9a6", "shaft": "#b9d4e2", "20": "#b9d4e2", "river in": "#5b9fc0", "18w": "#9fc3d6", "18v": "#9fc3d6", "vault drain": "#5b9fc0", "clock pipe": "#5b9fc0", "clock jar": "#5b9fc0", "tank": "#5b9fc0", "old bed": "#d8c79a", "drain": "#5b9fc0", "19": "#9fc3d6", "25": "#d8b8b0"}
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
        for z, name in ((0, "the path, 0"), (-18, "second level, -18"), (-32, "third, -32"), (-45, "the water, -45"), (-47, "after the wheel, -47"), (-62, "vault, -62")):
            out.append(f'<path d="M{dx} {Z(z)}h{(hi - lo) * s}" stroke="#3a7" stroke-opacity=".5" stroke-dasharray="4 5"/><text x="{dx + 2}" y="{Z(z) - 2}" font-size="9" fill="#275">{name}</text>')
        if ax == 1:
            before = [(79, -1.5), (76, -2), (63, -3), (66, -3.6), (66, -45), (58, -45), (50, -45), (49, -46.5), (44.5, -47), (44.5, -63)]
            after = [(79, -.8), (90, -.9), (98, -1), (118, -1.5)]
            for pts, col in ((before, "#1467a0"), (after, "#c2571a")):
                out.append('<path d="M' + "L".join(f"{X(a):.0f} {Z(b):.0f}" for a, b in pts) + f'" fill="none" stroke="{col}" stroke-width="3" stroke-opacity=".8"/>')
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
    for t in lv.get("bars", []):
        for c in rect(t):
            g.pop(c)
    for k, x, y, _ in lv["marks"]:
        assert (x, y) in g, (lv["name"], k, x, y)
        g[(x, y)] = SIGN[k]
    wall = {(x + i, y + j) for x, y in g for i in (-1, 0, 1) for j in (-1, 0, 1)} - set(g)
    return g, wall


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
# No way from the pool (19) to the foot of the climb (20), nor from the hall (8) to the Keeper's room (21): BARRIER stands between them from the bed of the pool to the roof, as `barrier` proves.
# The slots in its foot are a hand high. So the only way to the wheel is through 16, 17 and 18, as `main` proves.
PLAN = {
    "id": "gemin", "name": "The Vaults of Gemin", "start": "1", "goal": "out",
    "state": {"water": "running", "bar": "shut", "door": "shut", "keeper": "guarding", "lodger": "alive"},
    "links": [
        ["1", "2", {}], ["2", "3", {}], ["3", "4", {}], ["4", "5", {}], ["5", "7", {}], ["3", "6", {"bar": "open"}], ["6", "15", {}],
        ["4", "9", {}, "oneway", "the hole comes through the middle of the roof, five metres from any wall"], ["9", "7", {}], ["7", "8", {}], ["8", "10", {}], ["10", "11", {}], ["11", "12", {}],
        ["12", "13", {}], ["12", "14", {}], ["12", "15", {}], ["12", "16", {}],
        ["8", "19", {"water": "running"}, "oneway", "the hole goes through the floor. The rock under it leans away on three sides and the fourth is thin bars"], ["12", "19", {"water": "running"}, "oneway", "the floor sticks out over the pool"], ["19", "11", {}],
        ["16", "17", {}], ["17", "18", {}], ["18", "20", {"water": "running"}], ["20", "21", {"water": "running"}], ["21", "20", {"water": "running"}, "climb"], ["21", "8", {"door": "open"}],
        ["18", "22", T], ["22", "23", {}], ["23", "24", {}], ["24", "26", {}], ["26", "25", {}],
        ["25", "27", {"lodger": "dead"}], ["27", "3", {}, "oneway", "the hole is in the roof, four metres from the nearest wall, and the roof curves over"], ["1", "out", {"lodger": "dead"}],
        ["9", "4", {}, "climb"], ["19", "12", {"water": "running"}, "climb"], ["19", "8", {"water": "running"}, "climb"], ["12", "8", {}, "climb"], ["15", "6", {}, "climb"]],
    "acts": [
        {"at": "6", "do": "lift the bar", "if": {"bar": "shut"}, "set": {"bar": "open"}},
        {"at": "21", "do": "lift the bar of the sluice house door", "if": {"door": "shut"}, "set": {"door": "open"}},
        {"at": "21", "do": "beat the Keeper", "if": {"keeper": "guarding"}, "set": {"keeper": "beaten"}},
        {"at": "21", "do": "turn the wheel", "if": {"keeper": "beaten", "water": "running"}, "set": {"water": "turned"}},
        {"at": "25", "do": "kill the Lodger", "if": {"lodger": "alive", "water": "turned"}, "set": {"lodger": "dead"}}],
    "needed": ["beat the Keeper", "turn the wheel", "kill the Lodger"]}


def barrier(bs):
    """Nobody gets from the hall or the pool to the climb, which is also the way to the Keeper's open side: every half metre of the face between them, across and up, has rock or bars in it. The Keeper's room itself touches neither."""
    near, far = [b for b in bs if b[0] in ("8", "shaft", "19")], [b for b in bs if b[0] == "20"]
    for a in near:
        for b in far:
            x0, x1, z0, z1 = max(a[1], b[1]), min(a[1] + a[3], b[1] + b[3]), max(a[5], b[5]), min(a[6], b[6])
            if x1 <= x0 or z1 <= z0 or b[2] - (a[2] + a[4]) > 2:
                continue
            for i in range(int((x1 - x0) * 2)):
                for k in range(int((z1 - z0) * 2)):
                    x, z = x0 + .25 + i / 2, z0 + .25 + k / 2
                    if not any(t[1] <= x <= t[1] + t[3] and t[5] <= z <= t[6] and t[2] + t[4] <= b[2] for t in BARRIER):
                        raise SystemExit(f"a climber or a jumper gets from {a[0]} to {b[0]} at {x}, {z}")
    print("  rock or bars everywhere between the hall or the pool and the Keeper: no climb and no jump")


LEAN = 3 ** -.5                                         # a third of a right angle: metres to the side for each metre up


def leans(bs):
    """Every wall that stops a climber by leaning out over them: how far that takes it to the side, and that the rock behind it and the room under it have space for that."""
    def free(name, x, y, w, h, lo, hi, allowed):
        hit = [b[0] for b in bs if b[0].split(".")[0] not in allowed and min(b[1] + b[3], x + w) > max(b[1], x) and min(b[2] + b[4], y + h) > max(b[2], y) and min(b[6], hi) > max(b[5], lo)]
        if hit:
            raise SystemExit(f"{name}: no rock for the lean, {hit} is there")
    head, high = 1.9, 3                                 # the shell road is 4 m wide at the height of a head. Its feet lie further apart than that and its roof is narrower
    out = head * LEAN
    free("the shell road", 24 - out, 52, 4 + 2 * out, 20, -50, -50 + head, {"22", "23", "24"})
    clear = min(28 + (head - z) * LEAN - 27.5 - half for z, half in ((1.85, .15), (1.5, .3), (1.1, .35)))
    print(f"  the shell road leans in: {4 + 2 * out:.1f} m wide at the floor, 4 at {head} m, {4 - 2 * (high - head) * LEAN:.1f} at the roof. Somebody upright on the kerb has {clear:.2f} m beside them")
    quay, far_side = 3 * LEAN, 4 * LEAN
    print(f"  over the crocodile's hole: the quay's edge, 3 m over the low water, is cut back {quay:.2f} m, which leaves {2 - quay:.2f} m of stone beside the ball's well. The other walls lean in {far_side:.1f} m over their first 4 m, so {8 - far_side:.1f} m stay open between them and the quay")
    back = 3 * LEAN
    for side, x in (("west", 62 - back), ("east", 70)):
        free(f"the hole in the hall, {side}", x, 42, back, 12, -36, -21, {"8", "shaft", "12"})
    print(f"  the hole in the hall: its three edges hang {back:.2f} m over the rock below, in a floor 3 m thick")
    if clear < .1 or quay > 1.8 or 8 - far_side < 3:
        raise SystemExit("a wall that leans leaves no room")


SIX, GAP, LANES = 6, 1.4, [(74.5, 36.5), (57.5, 36.5), (57.5, 53.5), (59.5, 53.5), (59.5, 38.5), (72.5, 38.5), (72.5, 53.5), (74.5, 53.5)]      # the line's round: out along the walls, back on a second path two metres nearer the hole
WAKES, JOG, BLOW, SLOW = 1.5, 5.3, 59, 4                                                                                                             # metres, metres a second, health, seconds at a walk after a blow


def line():
    """The six who walk in a line: what it costs to follow the last one, and to run past them while the lamps are low."""
    ends = list(zip(LANES, LANES[1:] + LANES[:1]))
    legs = [abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in ends]
    whole, walk = sum(legs), 1.14

    def at(s):
        s %= whole
        for (a, b), n in zip(ends, legs):
            if s <= n:
                return a[0] + (b[0] - a[0]) * s / n, a[1] + (b[1] - a[1]) * s / n
            s -= n
    door = 17 + 8.5                                        # along the round, from the first corner to the diggers' doorway
    back = 17 + 17 + 2 + 8.5                               # and the same spot on the way back
    last = (SIX - 1) * GAP
    print(f"  the six: a round of {whole:.0f} m and {whole / walk:.0f} s; past the doorway for {last / walk:.0f} s, back again {(back - door) / walk:.0f} s after the first went by, and gone {(back - door + last) / walk:.0f} s after it")
    far = lambda p, q: ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5

    def play(route, speed, lead):
        """Walk a route of points past the line, whose first is `lead` metres along its round at the start. Returns the health lost, how many woke, and the seconds."""
        p, t, lost, slow, woken, next_blow, todo = route[0], 0, 0, 0, {}, {}, list(route[1:])
        while todo:
            t += .05
            v, q = walk if t < slow else speed, todo[0]
            d = far(p, q)
            p = todo.pop(0) if d <= v * .05 else (p[0] + (q[0] - p[0]) * v * .05 / d, p[1] + (q[1] - p[1]) * v * .05 / d)
            for i in range(SIX):
                w = woken.get(i) or at(lead + t * walk - i * GAP)
                if i not in woken and far(w, p) < WAKES:
                    next_blow[i] = t + .6
                if i in next_blow:
                    e = far(w, p)
                    woken[i] = w if e < 1.1 else (w[0] + (p[0] - w[0]) * JOG * .05 / e, w[1] + (p[1] - w[1]) * JOG * .05 / e)
                    if t >= next_blow[i] and e < 1.5:
                        lost, slow, next_blow[i] = lost + BLOW, t + SLOW, t + 2
        return lost, len(woken), t
    down = [(43, 45), (42.5, 24), (42.5, 22.5), (56.5, 22.5), (56.5, 26.5)]      # through the diggers' passage, down the stair and along to the hall of pipes
    follow = play([at(door - 10), (57.5, 36.5), (57.5, 45), (43, 45)], walk, door - 10 + last + 2.5)
    print(f"  following 2.5 m behind the last: {follow[0]} health, {follow[1]} woken, at the stair in {follow[2]:.0f} s")
    past = [play([(66, 37.5), (59.5, 39), (59.5, 45), *down], 7.1, door + k / 2) for k in range(int(last * 2) - 1)]
    print(f"  sprinting past them into the doorway: {min(n for _, n, _ in past)} to {max(n for _, n, _ in past)} wake, and all of those are behind you at the hall of pipes, where you can't run")
    along = play([(76, 38), (74.5, 36.5), (59, 36.5), (57.5, 45)], 7.1, 15)
    print(f"  sprinting along the whole line: {along[1]} wake, {along[0]} health")
    if follow[1] or min(n for _, n, _ in past) < 1 or along[1] < SIX:
        raise SystemExit("running past the line is no worse than following it")

    # Somebody who can't be bothered: a sprint from the passage's mouth along the edge of the hole to the diggers' doorway, begun at every second of the six's round and of the seventh's.
    ring = [(70.5, 53.5), (70.5, 41.5), (61.5, 41.5), (61.5, 53.5)]
    hops = [far(a, b) for a, b in zip(ring, ring[1:])]

    def seventh(t):
        s = t * walk % (2 * sum(hops))
        s = min(s, 2 * sum(hops) - s)
        for a, b, n in zip(ring, ring[1:], hops):
            if s <= n:
                return a[0] + (b[0] - a[0]) * s / n, a[1] + (b[1] - a[1]) * s / n
            s -= n
        return ring[-1]
    off = (door / walk - 1, (back + last) / walk + 1)       # the watch is in the side room from a second before the first comes until the last has come back
    found = {"into the watch, with nobody woken": [], "into the watch, with somebody woken": [], "past the watch, with somebody woken": [], "past the watch, with nobody woken": []}
    wakes = []
    way = [(76.3, 38.5), (71, 40.75), (61, 40.75), (60.8, 45), (56, 45)]
    for a in range(int(whole / walk)):
        for b in range(int(2 * sum(hops) / walk)):
            p, t, todo, up = way[0], 0, list(way[1:]), set()
            while todo:
                t += .05
                d = far(p, todo[0])
                p = todo.pop(0) if d <= 7.1 * .05 else (p[0] + (todo[0][0] - p[0]) * 7.1 * .05 / d, p[1] + (todo[0][1] - p[1]) * 7.1 * .05 / d)
                up |= {i for i in range(SIX) if far(at((a + t) * walk - i * GAP), p) < WAKES} | ({6} if far(seventh(b + t), p) < WAKES else set())
            away = off[0] <= (a + t) % (whole / walk) <= off[1]
            found[("past the watch" if away else "into the watch") + (", with somebody woken" if up else ", with nobody woken")].append(a)
            wakes.append(len(up))
    n = len(wakes)
    print(f"  sprinting along the edge of the hole, {n} starts, {t:.1f} s: " + "; ".join(f"{k} {100 * len(v) / n:.0f}%" for k, v in found.items()) + f"; most woken {max(wakes)}")
    clean = sorted(set(found["past the watch, with nobody woken"]))
    print(f"  the clean starts: the first of the six is then {clean[0] * walk - door:.0f} to {clean[-1] * walk - door:.0f} m past the doorway, and the last {clean[0] * walk - door - last:.0f} to {clean[-1] * walk - door - last:.0f} m" if clean else "  no clean start")
    if len(found["past the watch, with nobody woken"]) > .1 * n or clean and clean[-1] * walk - door - last > 7:
        raise SystemExit("somebody who sprints through the hall of the six without waiting for them gets away with it")


REACH = 22                                              # metres: how far a noise of the player's carries (`v2/stealth.md`, line 150), one figure for the whole level


def heard():
    """How many of the centipedes hear a noise from each square of the hall of pipes, while the hum lasts and after it. Then how far the loud things are from whoever they bring: those further than REACH are sent by a switch of their own."""
    far = lambda p, q: ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5
    hall = [(x + .5, y + .5) for x in range(50, 80) for y in range(26, 42)]
    for when, spots in (("while the pipes hum", [[(72, 30.5)], [(60, 36)], [(54, 30)]]), ("after the wheel", [[(68, 30.5), (75, 27.6)], [(55, 32), (66, 35)], [(55, 32), (66, 35)]])):
        least = min(sum(all(far(c, s) <= REACH for s in two) for two in spots) for c in hall)
        print(f"  the hall of pipes, {when}: at least {least} of the three are within {REACH} m of every square, wherever they are on their round")
        if least < 1:
            raise SystemExit("somebody can make a noise in the hall of pipes that nobody hears")
    near = lambda pts: min(far((79, 45), (p[0] + (q[0] - p[0]) * k / 20, p[1] + (q[1] - p[1]) * k / 20)) for p, q in zip(pts, pts[1:]) for k in range(21))
    straight, round_ = near([(84, 50), (78.3, 42.8)]), near([(84, 50), (82.5, 43), (78.4, 42.6)])
    print(f"  the low hall: the straight way to the chest passes {straight:.1f} m from the spider and the way round by the walls {round_:.1f} m; it notices somebody creeping at 2")
    if straight > 2 or round_ < 2.1:
        raise SystemExit("the spider by the chest lies in the wrong place")
    for name, a, to in (("the stone spikes", (90, 41), [(95, 60), (93, 69), (81, 65), (79, 45)]), ("the block", (102.5, 38), [(95, 60), (93, 69), (81, 65), (79, 45)]), ("the shells", (25.5, 60), [(36, 93), (62, 97)])):
        print(f"  {name}: " + ", ".join(f"{far(a, b):.0f}" for b in to) + " m from whoever it brings")


# The ledge under the water, below the weed, and the steps and landings that join it up: `water` checks that it has no gap, and tiles.py draws it.
LEDGE = [(x, 7) for x in range(66, 55, -1)] + [(56, 8)] + [(50, y) for y in range(14, 48)] + [(50, y) for y in range(51, 56)] + [(x, 55) for x in range(51, 62)]
STEPS = {(56, y) for y in range(9, 14)} | {(x, 13) for x in range(51, 56)} | {(x, y) for x in (49, 50) for y in range(9, 14)} | {(x, y) for x in range(48, 54) for y in range(48, 51)}


def water():
    """The splash in the pool and the line past the crocodile, both from the plan."""
    far = lambda p, q: ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5
    door = (56.5, 26.5)
    out = far((66, 46), (60.5, 37.5)) / 1.1, (17 + walk(2, (59, 18), (56, 25))) / 7.1
    print(f"  the splash: {out[0]:.0f} s to swim to the pool's stair and {out[1]:.0f} s up it at a sprint to the door of the hall of pipes. The centipedes are {', '.join(f'{far(s, door):.0f}' for s in ((72, 30.5), (60, 36), (54, 30)))} m from that door")
    spare = min(-44.5 + 12.5 * (y - c) / (y - 42) + 32 - 5.2 for y in range(43, 55) for c in (26.5, 30, 30.5, 36))      # an eye just over the pool's water, the south edge of the hall's floor at y 42, and the head of a centipede at c
    print(f"  from anywhere in the pool the edge of the hall's floor hides every centipede, where it lies and at the door, by {spare:.1f} m or more")
    if spare <= 0:
        raise SystemExit("somebody in the pool sees a centipede put at the door")
    print(f"  the three at the door: {3 * 270} health, {3 * 270 / 45:.0f} blows with a sword, {3 * -(-270 // 98)} arrows or {3 * 270 / 90:.0f} spells. Following the line of the six costs nothing")
    body, narrow = [(47.2 + i / 10, 6.5) for i in range(47)], [(66, 7.3), (57, 7.3), (56.5, 8.5), (56.5, 13)]
    near = lambda pts: min(far(b, (p[0] + (q[0] - p[0]) * k / 20, p[1] + (q[1] - p[1]) * k / 20)) for b in body for p, q in zip(pts, pts[1:]) for k in range(21))
    a, b = near(narrow), near([(57, 6.5), (43, 6.5)])
    print(f"  the crocodile: {a:.1f} m from the way to the narrow steps, {b:.1f} m from the way to the wide ones; it wakes at 3")
    if a < 4 or b > 3:
        raise SystemExit("the crocodile lies in the wrong place")
    # The way that it swims after the wheel, when the water stands at -47: every piece touches the next, is at least a metre deep and is wider than the crocodile, which is 1 m.
    swim = [["its pool", 47, 5, 10, 4, -48], ["the channel", 47, 9, 2, 5, -48], ["the tunnel, beside the ledge", 47, 14, 3, 28, -48], ["the water by the quay, west of the ledge", 48, 42, 2, 6, -48], ["the hole", 48, 43, 2, 5, -50]]
    for p, q in zip(swim, swim[1:]):
        if min(p[1] + p[3], q[1] + q[3]) - max(p[1], q[1]) < 1.5 and min(p[2] + p[4], q[2] + q[4]) - max(p[2], q[2]) < 1.5:
            raise SystemExit(f"the crocodile can't get from {p[0]} to {q[0]}")
    print(f"  the crocodile's way to the quay: {', '.join(p[0] for p in swim)}. Never less than {min(-47 - p[5] for p in swim)} m of water or {min(min(p[3], p[4]) for p in swim)} m wide")
    # The way under the drips: a ledge 1.2 m under the water, from the first steps to the quay and on to the foot of the climb. It has no gap, and every fish lies off it.
    reach, todo = {LEDGE[0]}, [LEDGE[0]]
    while todo:
        x, y = todo.pop()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n in set(LEDGE) | STEPS and n not in reach:
                reach.add(n); todo.append(n)
    if set(LEDGE) - reach:
        raise SystemExit(f"the ledge under the weed has a gap at {sorted(set(LEDGE) - reach)[:3]}")
    fish = [(m[1], m[2]) for m in LEVELS[3]["marks"] if m[3] == "slaughterfish"]
    print(f"  the ledge under the weed: {len(LEDGE)} squares with no gap between steps, {-45 + 46.2:.1f} m under the surface. The fish lie {', '.join(f'{min(far(f, c) for c in LEDGE):.0f}' for f in fish)} m from it")


def boss():
    """Running straight at the giant from the foot of the stair, and standing as far off as the vault allows."""
    far = lambda p, q: ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5
    foot, ring = (58.5, 110.5), [(62, 97), (57, 88), (45, 88), (36, 93), (36, 103), (46, 101), (57, 103)]
    near = [far(foot, p) for p in ring]
    floor = [(x + .5, y + .5) for x, y in oval(52, 98, 24, 18)]
    edge = [p for p in floor if sum((p[0] + i, p[1] + j) in set(floor) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 4]
    wide = max(far(a, b) for a in edge for b in edge)
    print(f"  the giant: {sum(far(a, b) for a, b in zip(ring, ring[1:] + ring[:1])) / 1.6:.0f} s a round. From the stair's foot it is {min(near):.0f} to {max(near):.0f} m away, {min(near) / 5.3:.1f} to {max(near) / 5.3:.1f} s at a run. The furthest two spots in the vault are {wide:.0f} m apart, {wide / 6:.0f} s for it at 6 m a second")


def main():
    sys.path.insert(0, str(HERE.parents[4]))
    from tools.newworld import dungeon_plan
    levels = []
    bs, joined = boxes()
    wet(bs)
    barrier(bs)
    leans(bs)
    line()
    heard()
    water()
    boss()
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
    for gone in ("16", "17", "18"):         # the fourth floor can't be skipped: with any of its rooms taken away, even a climber never gets to the wheel
        d = PLAN | {"levels": levels, "links": [k for k in PLAN["links"] if gone not in k[:2]]}
        reached = {n[0] for n in dungeon_plan.explore(d, climbing=True)}
        if "21" in reached:
            raise SystemExit(f"a climber gets to the Keeper without {gone}")
    print("  no climber gets to the wheel without 16, 17 and 18")
    (HERE / "plan.json").write_text(json.dumps({"dungeons": [PLAN | {"levels": levels, "boxes": bs, "open": joined, "water": {"running": RUNNING, "stopped": STOPPED, "pool": POOL, "rain": RAIN, "clock": CLOCK}}]}, indent=1) + "\n")
    (HERE / "grid.json").write_text(json.dumps({"levels": [
        {"name": lv["name"], "z": lv["z"], "rooms": [{"area": r[0], "z": f"{r[-1][0]} to {r[-1][1]}" if isinstance(r[-1], tuple) else r[-1], "squares": sorted(map(list, cells(r)))} for r in lv["rooms"]],
         "holes": lv["holes"], "water": lv["water"], "things": lv["marks"], "ledge": [list(c) for c in LEDGE] if i == 3 else [], "racks": [list(t) for t in RACKS] if i == 4 else []} for i, lv in enumerate(LEVELS)]}) + "\n")
    (HERE / "section.svg").write_text(section(bs))
    (HERE / "plan.svg").write_text(dungeon_plan.svg(PLAN | {"levels": levels}) + "\n")
    for what, li, p, q in [("reading room, stair to south door", 0, (89, 71), (89, 55)), ("round the edge of the bowl", 0, (89, 46), (90, 39)), ("desk hall, door to the chest", 0, (84, 50), (78, 43)), ("south door to the first niche", 0, (89, 55), (105, 24)), ("whole first level to the stair foot", 0, (89, 83), (79, 24)),
                           ("wall walk", 1, (78, 24), (76, 38)), ("fall hall, west to the cells door", 1, (75, 38), (55, 45)), ("cells to the stair foot", 1, (55, 45), (42, 24)), ("sluice house to the hall, by the door", 1, (64, 60), (59, 54)),
                           ("pipe walk", 2, (42, 23), (56, 25)), ("organ hall, door to the west door", 2, (56, 26), (79, 38)), ("the stair down to the nearest quiet patch", 2, (74, 25), (72, 31)), ("organ hall, door to the stair down", 2, (56, 26), (74, 25)),
                           ("west door to the hoist", 2, (80, 38), (73, 66)), ("moult passage to the shoes", 2, (49, 36), (30, 36)), ("pool stair", 3, (60, 35), (60, 19)),
                           ("dive one", 3, (67, 6), (56, 6)), ("dive two", 3, (49, 13), (49, 42)), ("dive three", 3, (51, 56), (62, 56)), ("gate stair", 4, (41, 50), (28, 50)), ("shell road", 4, (26, 49), (26, 71)), ("hall of shelves, between the two east rows", 4, (23, 73), (24, 90)), ("the gallery", 4, (29, 90), (37, 108)), ("the stair down into the vault", 4, (38, 109), (57, 109)),
                           ("vault, rain-mouth to rain-mouth, long way", 5, (63, 102), (39, 102)), ("the same, short way", 5, (63, 102), (63, 92)), ("vault, stair foot to the first rain-mouth", 5, (56, 108), (62, 103)), ("the old way up", 6, (81, 97), (85, 67))]:
        m = walk(li, p, q)
        print(f"  {what}: {m} m" + (f"; creep {m / .67:.0f} s, walk {m / 1.14:.0f}, run {m / 5.29:.1f}, sprint {m / 7.14:.1f}" if m else ""))


if __name__ == "__main__":
    main()
