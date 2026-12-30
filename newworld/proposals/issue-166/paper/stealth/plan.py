"""Writes plan.json, for the plan checker, from floors.py and the links below.   ~/.argonia/venv/bin/python walk.py && ~/.argonia/venv/bin/python plan.py"""
import json
from pathlib import Path

here = Path(__file__).parent
walk = json.loads((here / "walk.json").read_text())
grids = walk["floors"]

LEVELS = [
    ("islet", [[1, 30, 30, 26], ["1a", 18, 18, 24, 24]], [[[21.9, 5.4], [22.7, 7.6]]], [["foe", 54.6, 34.3], ["foe", 28, 56], ["foe", 32, 56]]),
    ("thatch", [[2, 1, 0, 12, 29], ["2a", 6, 7, 4, 5]], [], [["trap", 8, 9.5], ["stair", 7, 1.5]]),
    ("loft", [[3, 12.5, 12.5, 11], ["3a", 11, 11, 3, 3], ["3b", 1, 18, 4, 3]], [[[0, 12.5], [2, 12.5]]], [["foe", 12.5, 21], ["work", 10.5, 12.5], ["bed", 3, 19.5], ["stair", 20.8, 3.6]]),
    ("ramp", [[4, 2, 3, 32, 12]], [[[3.5, 12.9], [6, 8], [12, 4], [18, 3.4], [24, 4], [30, 8], [32.5, 12.9]], [[6.7, 14.5], [10, 9.5], [18, 7.4], [26, 9.5], [29.3, 14.5]]], [["foe", 6.7, 14.4], ["trap", 6.5, 9], ["trap", 24.3, 5.2], ["work", 7.5, 15], ["work", 29, 15]]),
    ("sleep", [[5, 14.5, 14.5, 13], ["5a", 14.5, 14.5, 3.7], ["5b", 13, 13, 3, 3], [6, 33, 10, 7, 8]], [[[0, 14.5], [2, 14.5]], [[27, 14], [33, 14]], [[39.5, 10], [39.5, 8]]], [["foe", 14.5, 6.5], ["foe", 35.5, 14], ["foe", 14.5, 3.9], ["foe", 22, 7], ["foe", 7, 22], ["foe", 7, 7], ["work", 16.6, 14.5], ["stair", 39.5, 8.2]]),
    ("lower", [["6b", 14.5, 14.5, 13]], [], [["stair", 27, 13], ["stair", 7.8, 3.2]]),
    ("keep", [[7, 2, 3, 10, 6], [8, 2, 14, 10, 9], [9, 15, 3, 11, 20]], [[[3, 2], [3, 3]], [[4, 9], [4, 14]], [[12, 5], [15, 5]], [[12, 18.5], [15, 18.5]], [[25, 23], [25, 25]]],
     [["work", 9.5, 8.6], ["work", 9.5, 13], ["foe", 20.5, 9.4], ["foe", 18.4, 11], ["foe", 22.6, 11], ["foe", 16.5, 6.5], ["foe", 24.5, 4.5], ["prize", 25.2, 3.6], ["stair", 25, 24.5]]),
    ("vault", [[10, 10, 3, 12, 13], [12, 3, 6, 6, 7], [11, 8, 17, 15, 4], [13, 4, 22, 8, 7]], [[[21, 1], [21, 3]], [[16, 16], [16, 17]], [[9.5, 21], [9.5, 22]], [[1, 26], [4, 26]]],
     [["trap", 21, 2.2], ["foe", 16, 14], ["work", 11.5, 4.5], ["key", 17.5, 17.5], ["prize", 10.6, 14.5], ["trap", 13.5, 20.6], ["trap", 20.5, 20.6], ["prize", 5.4, 27.4], ["hid", 6.5, 23.5], ["hid", 10.5, 24.5], ["hid", 9.5, 27.8], ["hid", 5, 24.6], ["hid", 7.5, 28], ["hid", 11, 26.5], ["stair", 1.6, 26]]),
]
levels = [{"name": grids[k]["title"], "rooms": r, "ways": w, "marks": m, "grid": grids[k]["rows"]} for k, r, w, m in LEVELS]

AWAY = ["at the bars", "in the cell", "at rest"]
state = {"kitchen door": "shut", "landing door": "shut", "ramp man": "sits", "hall": "sat", "Counts": "on his round", "key": "on its nail", "lock-room": "locked", "third lid": "shut"}
links = [
    [1, 2, {}], [2, 3, {}], [3, 4, {}], [4, 5, {}],
    [5, 6, {"ramp man": ["away", "dead"]}], [6, "6b", {}], ["6b", 7, {}], [7, 8, {}],
    [8, 9, {"hall": ["away", "dead"]}], [9, 10, {"hall": ["away", "dead"]}],
    [10, 11, {"Counts": AWAY + ["dead"]}], [10, 12, {"lock-room": "open"}],
    [11, 13, {"third lid": "open"}],
    [13, 14, {}, "oneway"], [14, 1, {}],                                                   # out by the chute, alone, and round again by water
    [13, 15, {"lock-room": "open", "Counts": ["in the cell", "at rest", "dead"]}, "oneway"],  # out by the chute, with the three of them
]
acts = [
    {"at": 5, "do": "open the sleeping coat's flue door", "if": {"kitchen door": "shut", "ramp man": "sits"}, "set": {"ramp man": "away"}},
    {"at": 8, "do": "open the kitchen's flue door", "if": {"kitchen door": "shut"}, "set": {"kitchen door": "open"}},
    {"at": 8, "do": "shut it again with nothing else open", "if": {"kitchen door": "open", "landing door": "shut"}, "set": {"kitchen door": "shut"}},
    {"at": 7, "do": "open the landing's flue door while the flue draws", "if": {"kitchen door": "open", "landing door": "shut"}, "set": {"landing door": "open"}},
    {"at": 7, "do": "shut the landing's flue door", "if": {"landing door": "open"}, "set": {"landing door": "shut"}},
    {"at": 8, "do": "shut the kitchen's flue door with the landing's open", "if": {"kitchen door": "open", "landing door": "open", "hall": "sat"}, "set": {"kitchen door": "shut", "hall": "away"}},
    {"at": 10, "do": "stand in the lit square", "if": {"Counts": "on his round", "lock-room": "locked"}, "set": {"Counts": "at the bars"}},
    {"at": 10, "do": "stand in the lit square with the lock-room open", "if": {"Counts": "on his round", "lock-room": "open"}, "set": {"Counts": "in the cell"}},
    {"at": 11, "do": "take the key", "if": {"key": "on its nail"}, "set": {"key": "held"}},
    {"at": 10, "do": "unlock the lock-room", "if": {"key": "held", "lock-room": "locked"}, "set": {"lock-room": "open"}},
    {"at": 11, "do": "lift the third lid", "if": {"third lid": "shut"}, "set": {"third lid": "open"}},
    {"at": 13, "do": "knock back", "if": {"Counts": "on his round"}, "set": {"Counts": "at rest"}},
    {"at": 11, "do": "wait in the gallery until they shout again", "if": {"Counts": "on his round"}, "set": {"Counts": "at the bars"}},
]
for r in (5, 6, "6b"):
    acts.append({"at": r, "do": "the ramp man goes back to his stool", "if": {"ramp man": "away"}, "set": {"ramp man": "sits"}})
for r in (1, 5, 6, "6b"):     # behind your back, once you have gone up the ramp or out of the fort
    acts.append({"at": r, "do": "somebody shuts the flue doors you left open", "if": {"hall": "sat"}, "set": {"landing door": "shut", "kitchen door": "shut"}})
for r in (1, 5, 6, "6b", 7, 8, 10):     # never while you are in the hall: there, it means you were seen, and it is a fight
    acts.append({"at": r, "do": "the hall settles again, with both doors shut", "if": {"hall": "away"}, "set": {"hall": "sat", "landing door": "shut", "kitchen door": "shut"}})
for r in (10, 11, 13):
    acts.append({"at": r, "do": "Counts goes back to his round", "if": {"Counts": "at the bars"}, "set": {"Counts": "on his round"}})

unseen = {"id": "fort-gysilla-unseen", "name": "Fort Gysilla, for somebody who kills nobody", "start": 1, "exit": 1, "goal": 15, "state": state, "levels": levels, "links": links, "acts": acts,
          "needed": ["open the sleeping coat's flue door", "open the kitchen's flue door", "open the landing's flue door while the flue draws", "shut the kitchen's flue door with the landing's open", "stand in the lit square", "take the key", "unlock the lock-room", "lift the third lid"]}
fight = [
    {"at": 5, "do": "kill the ramp man", "if": {"ramp man": ["sits", "away"]}, "set": {"ramp man": "dead"}},
    {"at": 7, "do": "fight the hall from the landing doorway", "if": {"hall": ["sat", "away"]}, "set": {"hall": "dead"}},
    {"at": 8, "do": "fight the hall from the kitchen", "if": {"hall": ["sat", "away"]}, "set": {"hall": "dead"}},
    {"at": 9, "do": "be caught in the hall, and win", "if": {"hall": "away"}, "set": {"hall": "dead"}},
    {"at": 10, "do": "fight the hall from the vault stair", "if": {"hall": "sat"}, "set": {"hall": "dead"}},
    {"at": 1, "do": "break in at the yard door and fight the hall", "if": {"hall": ["sat", "away"]}, "set": {"hall": "dead"}},
    {"at": 10, "do": "kill Counts-the-Lids", "if": {"Counts": ["on his round", "at the bars"]}, "set": {"Counts": "dead"}},
    {"at": 10, "do": "pick the lock-room's lock", "if": {"lock-room": "locked"}, "set": {"lock-room": "open"}},
]
anyone = {"id": "fort-gysilla", "name": "Fort Gysilla", "start": 1, "exit": 1, "goal": 15, "state": state, "levels": levels, "links": links + [[1, 9, {"hall": "dead"}], [7, 9, {"hall": "dead"}]], "acts": acts + fight, "needed": ["lift the third lid"]}
(here / "plan.json").write_text(json.dumps({"dungeons": [anyone, unseen]}, indent=1) + "\n")
print("plan.json written")
