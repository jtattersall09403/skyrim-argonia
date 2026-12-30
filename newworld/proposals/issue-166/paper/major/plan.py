"""Writes plan.json for the plan checker. The numbers of the rooms are the design's. Nothing here is written from the answer: each chain is written out
state by state from what the water, the heat and the sap do.

    python3 plan.py && ~/.argonia/venv/bin/python -m tools.newworld.dungeon_plan check newworld/proposals/issue-166/paper/major/plan.json

w     the ring the water stands at (0 none)          p     the ring the sheet is at          hot, soft   the water is hot, the sheet is molten
b     the boat: 0 on the sheet, 1 2 3 stuck to the wall at that ring, 4 loose under the sheet, 5 hanging at the ninth cup
tap   the tap of the trough has been opened          The trough is molten when tap, hot and w is 2 or 3. That's a sum, and never a thing that's stored,
so nothing can have come out of it before somebody is there to see it. 4s is the sheet, 4p is the pillar."""
import json
from itertools import product
from pathlib import Path

L = [  # what is drawn, in metres, each map with its own corner at 0,0
    ("The river bank, ground at 29 metres", [["1", 1, 1, 46, 21], ["1b", 14, 1, 17, 12]], [[[2, 19], [22, 19]], [[22, 17], [22, 12]]], [["foe", 19, 18], ["foe", 26, 19], ["foe", 15, 16], ["foe", 35, 11], ["prize", 20, 13], ["stair", 22, 11]]),
    ("The upper road and the tapping room, 28 metres falling to 24", [["2", 2, 9, 26, 4], ["2b", 13, 3, 6, 5], ["3", 28, 4, 17, 14], ["3p", 34, 8, 6, 6]], [[[16, 8], [16, 9]], [[28, 11], [29, 11]]], [["hid", 16, 5], ["trap", 22, 11], ["work", 35, 4], ["work", 37, 4], ["work", 39, 4], ["stair", 43, 16], ["prize", 16, 3]]),
    ("Under the tapping room, 20 metres", [["3a", 1, 2, 4, 6], ["3p", 6, 2, 6, 6], ["3c", 14, 3, 9, 4]], [[[4, 5], [6, 5]], [[11, 5], [14, 5]]], [["hid", 9, 4], ["stair", 1, 6], ["stair", 22, 5]]),
    ("The skin loft, 18 metres", [["5", 2, 2, 20, 12]], [], [["hid", 12, 4], ["hid", 15, 11], ["trap", 20, 9], ["key", 20, 8], ["prize", 21, 12]]),
    ("The well and the road round it, 18 metres falling to 1", [["4s", 44, 38, 11], ["4", 22, 35, 13, 7], ["5a", 54, 37, 4, 3], ["6", 26, 20, 15, 14], ["7", 36, 6, 17, 11], ["7b", 32, 9, 4, 3], ["8", 65, 11, 4.7], ["9", 47, 20, 14, 15], ["10", 58, 34, 4, 9], ["12", 73, 38, 8.6], ["13", 58, 22, 17, 8], ["23", 50, 44, 28, 17], ["10b", 42, 52, 7, 4], ["15", 28, 49, 10, 7], ["16", 2, 47, 15, 10], ["21", 31, 42, 3, 3], ["22", 42, 25, 5, 2], ["17", 20, 58, 6, 4]],
     [[[28, 35], [28, 33]], [[44, 22], [44, 16]], [[52, 11], [61, 11]], [[61, 38], [65, 38]], [[73, 30], [73, 23]], [[59, 23], [53, 23]], [[35, 47], [35, 49]], [[28, 53], [17, 53]], [[34, 43], [34.5, 43]], [[15, 57], [21, 59]], [[26, 60], [44, 60], [44, 56]]],
     [["work", 30, 37], ["work", 30, 39], ["work", 41, 39], ["work", 34, 43], ["trap", 36, 22], ["hid", 39, 13], ["hid", 50, 13], ["bed", 33, 10], ["trap", 57, 11], ["hid", 65, 11], ["key", 65, 12], ["foe", 79, 36], ["key", 75, 40], ["trap", 73, 26], ["trap", 56, 47], ["trap", 53, 50], ["hid", 9, 52], ["key", 10, 52], ["work", 4, 49], ["work", 22, 60], ["stair", 15, 56], ["prize", 36, 54], ["prize", 31, 43], ["prize", 44, 25], ["prize", 66, 58], ["hid", 62, 54], ["hid", 70, 56], ["stair", 32, 44]]),
    ("The cutters' gate, under the top landing, 12 metres", [["14", 1, 1, 9, 3]], [], [["stair", 2, 2], ["work", 9, 2]]),
    ("The hole under the road, 6 metres", [["6b", 1, 1, 6, 5]], [], [["hid", 3, 2], ["trap", 5, 4], ["stair", 6, 3]]),
    ("The bottom of the well, 0", [["11", 16, 22, 11], ["20", 9, 1, 15, 7], ["18", 31, 11, 6, 15], ["19", 38, 17, 6, 11]], [[[16, 8], [16, 12]], [[26, 22], [31, 22]], [[36, 22], [38, 22]], [[16, 32], [16, 36]]],
     [["hid", 18, 31], ["hid", 21, 29], ["hid", 23, 24], ["key", 19, 28], ["foe", 16, 14], ["work", 6, 17], ["work", 25, 17], ["work", 6, 27], ["prize", 16, 25], ["work", 39, 26], ["trap", 38, 25], ["foe", 34, 13], ["prize", 16, 1], ["prize", 18, 1], ["stair", 11, 4]]),
]
UP = [1, 2, 3]
links = [["1", "2"], ["2", "2b"], ["2", "3"], ["3", "4"],                       # the pit of room 3 is played by itself, below
         ["4", "4s", {"soft": 0}], ["4s", "5a", {"p": 3, "soft": 0}], ["5a", "5"],         # the vine draws itself up while the sheet is molten
         ["4", "6", {"d1": 1}], ["6", "7"], ["6", "6b", {}, "oneway"], ["6b", "7", {}, "oneway"], ["7", "7b"], ["7", "8", {"drum": 1}], ["7", "9"], ["9", "10"],
         ["10", "23", {}, "oneway"], ["23", "10", {}, "oneway"],
         ["10", "11", {"w": 0, "p": UP, "fight": 0}], ["10", "12", {"d2": 1, "gate": 1}], ["12", "13", {"jet": 1}], ["13", "9"],
         ["10", "4s", {"g1": 1, "p": 1, "soft": 0}], ["4s", "22", {"p": 1, "soft": 0}],
         ["4", "14"], ["14", "4s", {"g2": 1, "p": 2, "soft": 0}], ["14", "11", {"g2": 1, "w": 0, "p": 3, "fight": 0}],            # the cutters' rope, to the bottom
         ["14", "15", {"g2": 1, "b": 2, "p": [0, 1, 3], "w": [0, 1, 2]}],                                            # by the boat
         ["4s", "15", {"p": 2, "soft": 0}], ["15", "16", {"d3": 1}], ["16", "17", {"great": 1}], ["17", "10", {"great": 1}],
         ["4", "21", {"b": 5, "soft": 0, "p": [0, 1], "w": [0, 1]}], ["21", "4", {}, "oneway"], ["15", "4", {}, "oneway"],
         ["11", "18", {"great": 1, "fight": 0}], ["11", "20", {"boss": 1}], ["20", "out", {}, "oneway"],
         # every fall and push off an edge. The sheet is always somewhere below, so nobody falls past it
         ["4", "4s", {"soft": 0}, "oneway"], ["5a", "4s", {"soft": 0}, "oneway"], ["14", "4s", {"g2": 1, "soft": 0, "p": [0, 1]}, "oneway"], ["10", "4s", {"g1": 1, "soft": 0, "p": 0}, "oneway"], ["10", "11", {"g1": 1, "w": 0, "p": [2, 3], "fight": 0}, "oneway"],
         ["21", "4s", {"soft": 0, "p": [0, 1]}, "oneway"], ["21", "11", {"w": 0, "p": [2, 3], "fight": 0}, "oneway"], ["15", "4s", {"soft": 0, "p": [0, 1]}, "oneway"], ["15", "11", {"w": 0, "p": 3, "fight": 0}, "oneway"], ["22", "4s", {"soft": 0, "p": 0}, "oneway"], ["22", "11", {"w": 0, "p": [2, 3], "fight": 0}, "oneway"],
         # built to be impossible, and played as if somebody managed it
         ["4s", "4p", {}, "climb"], ["11", "4p", {"w": 0, "fight": 0}, "climb"], ["4p", "4s", {"soft": 0}, "oneway"], ["4p", "11", {"w": 0, "p": UP}, "oneway"],
         ["4s", "15", {"p": [0, 1]}, "climb"], ["11", "15", {"w": 0, "p": 3, "fight": 0}, "climb"], ["14", "15", {"g2": 1, "w": [0, 1, 2]}, "climb"],
         ["4s", "5a", {"p": [0, 1, 2]}, "climb"], ["4s", "21", {"p": [0, 1]}, "climb"], ["11", "21", {"w": 0, "p": [2, 3], "fight": 0}, "climb"], ["4s", "22", {"p": 0}, "climb"], ["11", "22", {"w": 0, "p": [2, 3], "fight": 0}, "climb"],
         ["10", "17", {}, "climb"], ["17", "10", {}, "oneway"]]
links = [x if len(x) > 2 else [*x, {}] for x in links]

acts = []
for w, p, hot, soft, b in product(range(4), range(4), (0, 1), (0, 1), range(6)):
    if w > p or (soft and not (hot and w == p and w)) or (hot and not w) or (hot and w == p and not soft):
        continue   # these can't be: hot water touching the sheet melts it
    now = {"w": w, "p": p, "hot": hot, "soft": soft, "b": b}
    n = min(3, w + 1)
    q, melts = (n if w == p else p), w == p or n == p
    rejoin = b == 4 and melts or b == 5 and melts and q >= 2                 # wood comes up through molten sap
    acts.append({"at": "4", "do": "hot", "if": now | {"cork": 0}, "set": {"w": n, "p": q, "hot": 1, "soft": int(melts), **({"b": 0} if rejoin else {})}})
    if w:
        acts.append({"at": "4", "do": "cold", "if": now, "set": {"hot": 0, "soft": 0}})
        down = {"w": 0, "hot": 0, "soft": 0, "p": 0 if soft else p}
        for at, need in (("4", {"chain": 1}), ("17", {})):
            for tied in (0, 1):
                acts.append({"at": at, "do": "drain" if at == "4" else "drain, from the slide", "if": now | need | {"tied": tied}, "set": down | ({"b": 5} if soft and tied and b == 0 and p == 3 else {})})
for ring, at, need in ((2, "4", {}), (3, "4", {}), (2, "14", {"g2": 1}), (1, "10", {"g1": 1})):
    acts.append({"at": at, "do": "stick the boat to the wall", "if": {"horn": 1, "b": 0, "p": ring} | need, "set": {"b": ring}})
for ring in UP:
    for at, need in (("4", {}), ("14", {"g2": 1}), ("10", {"g1": 1})):
        if at == "4" and ring > 1 or at == "14" and ring == 2 or at == "10" and ring == 1:
            for p in range(4):
                if at != "4" or p <= ring:
                    acts.append({"at": at, "do": "knock the boat loose", "if": {"b": ring, "p": p} | need, "set": {"b": 4 if p > ring else 0}})
pull = {"chain": 1, "w": 0, "hot": 0}
acts += [
    {"at": "4s", "do": "pull the caught chain", "if": {"p": 3, "soft": 0, "chain": 0}, "set": pull}, {"at": "4p", "do": "climb to the caught chain", "if": {"soft": 0, "chain": 0}, "set": pull},
    {"at": "4", "do": "tie the boat", "if": {"p": 3, "b": 0, "tied": 0}, "set": {"tied": 1}}, {"at": "4", "do": "untie the boat", "if": {"tied": 1, "b": [0, 5]}, "set": {"tied": 0, "b": 0}},
    {"at": "5", "do": "key A", "set": {"ka": 1}, "once": True}, {"at": "11", "do": "key B", "set": {"kb": 1}, "once": True}, {"at": "8", "do": "the scrapers' key", "set": {"third": 1}, "once": True},
    {"at": "4", "do": "open door 1", "if": {"ka": 1, "d1": 0}, "set": {"d1": 1}}, {"at": "4", "do": "open door 1 with the great key", "if": {"great": 1, "d1": 0}, "set": {"d1": 1}}, {"at": "6", "do": "unbolt door 1", "if": {"d1": 0}, "set": {"d1": 1}}, {"at": "10", "do": "open door 2", "if": {"kb": 1, "d2": 0}, "set": {"d2": 1}},
    {"at": "14", "do": "open the cutters' gate", "if": {"third": 1, "g2": 0}, "set": {"g2": 1}}, {"at": "15", "do": "open door 3", "if": {"third": 1, "d3": 0}, "set": {"d3": 1}}, {"at": "10", "do": "unbar the low gate", "if": {"g1": 0}, "set": {"g1": 1}},
    {"at": "12", "do": "beat Counts-the-Cups, take the horn", "if": {"horn": 0}, "set": {"horn": 1, "gate": 0}}, {"at": "12", "do": "patch the split pipe", "if": {"horn": 1, "jet": 0}, "set": {"jet": 1}}, {"at": "10", "do": "lift the gate", "if": {"gate": 0, "d2": 1}, "set": {"gate": 1}},
    {"at": "7", "do": "stop the drum", "if": {"horn": 1, "drum": 0}, "set": {"drum": 1}}, {"at": "16", "do": "open the tap of the trough", "if": {"tap": 0}, "set": {"tap": 1}},
    {"at": "16", "do": "beat the Old Drinker, take the great key", "if": {"tap": 1, "hot": 1, "w": [2, 3], "great": 0}, "set": {"great": 1}},
    {"at": "18", "do": "shut the spring", "if": {"horn": 1, "cork": 0}, "set": {"cork": 1, "fight": 1}}, {"at": "11", "do": "beat Listens-Below", "if": {"cork": 1, "boss": 0}, "set": {"boss": 1, "fight": 0}},
]
links.append(["18", "11", {"fight": 1}, "oneway"])
state = {k: 0 for k in "w p hot soft b tied chain ka kb third d1 d2 d3 g1 g2 horn jet drum tap great cork boss fight".split()} | {"gate": 1}
needed = ["hot", "cold", "drain", "pull the caught chain", "key A", "key B", "the scrapers' key", "open door 2", "open door 3", "open the cutters' gate", "beat Counts-the-Cups, take the horn", "patch the split pipe", "stop the drum", "open the tap of the trough",
          "stick the boat to the wall", "beat the Old Drinker, take the great key", "shut the spring", "beat Listens-Below"]
OPEN = "2 2b|2 3|3 3p|3 3a|3a 3p|3p 3c|3c 4|4 4s|4s 5|4 6|6 7|6 9|6 6b|7 7b|7 8|7 9|9 10|10 23|10 4s|10 12|12 13|13 9|4s 22|4 14|14 4s|4s 15|15 16|15 4|16 17|17 10|4s 21|21 4|4s 18|18 19|4s 20|20 bore"
D = {"id": "bled-root", "name": "Bled Root", "levels": [{"name": n, "rooms": r, "ways": w, "marks": m} for n, r, w, m in L], "start": "1", "exit": "1", "goal": "out", "state": state, "links": links, "acts": acts, "needed": needed, "boxes": json.loads(Path(__file__).with_name("boxes.json").read_text()), "open": [x.split() for x in OPEN.split("|")]}

# The pit in room 3 is the same machine with two heights, and nothing that's done in it reaches anything else.
P = {"id": "bled-root-pit", "name": "Bled Root, the pit in the tapping room", "levels": [{"name": "Under the tapping room", "rooms": L[2][1], "ways": L[2][2], "marks": L[2][3]}], "start": "3", "exit": "3", "goal": "on", "state": {"w": 0, "hot": 0, "p": 0},
     "links": [["3", "3a", {}], ["3a", "3p", {"w": 0, "p": 1}], ["3p", "on", {}, "oneway"]],
     "acts": [{"at": "3", "do": "pit: hot", "set": {"w": 1, "hot": 1, "p": 1}}, {"at": "3", "do": "pit: cold", "if": {"w": 1}, "set": {"hot": 0}}, {"at": "3", "do": "pit: drain", "if": {"w": 1, "hot": 0}, "set": {"w": 0}}, {"at": "3", "do": "pit: drain", "if": {"w": 1, "hot": 1}, "set": {"w": 0, "hot": 0, "p": 0}}],
     "needed": ["pit: hot", "pit: cold", "pit: drain"]}
if __name__ == "__main__":
    Path(__file__).with_name("plan.json").write_text(json.dumps({"dungeons": [D, P]}, indent=1) + "\n")
