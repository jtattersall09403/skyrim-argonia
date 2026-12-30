"""The puzzle of Gandranen as states: what each link and act needs. build.py joins it to the drawing and writes plan.json.

Books are at one stand: C dome, E east, W west, R roof. Pans follow them unless the tooth is in: E loaded = east pan down, west pan up."""
NOTC, LEVEL, ED, WD = ["E", "W", "R"], "level", "east down", "west down"

links = [
    [1, "2 gallery west", {}],
    ["2 gallery west", "2 gallery north", {"books": "C"}], ["2 gallery west", "2 gallery east", {"books": "C"}], ["2 gallery north", "2 gallery east", {"books": "C"}],
    ["2 gallery west", "2 floor", {"books": NOTC}, "oneway"], ["2 gallery north", "2 floor", {"books": NOTC}, "oneway"], ["2 gallery east", "2 floor", {"books": NOTC}, "oneway"],
    ["2 floor", "3 porch", {"books": NOTC}], ["2 floor", "4 porch", {"books": NOTC}], ["2 floor", 7, {"books": NOTC, "door7": "open"}], ["2 floor", 8, {"books": NOTC}],
    [8, 1, {}, "oneway"],
    # the west shaft
    ["2 gallery west", "4 ledge", {}],
    ["4 ledge", "4 porch", {"pans": [LEVEL, WD]}, "oneway"], ["4 ledge", "4 pit", {"pans": WD}, "oneway"], ["4 ledge", 10, {"pans": [LEVEL, WD]}, "oneway"],
    ["4 porch", 10, {"pans": [LEVEL, WD]}], ["4 porch", "4 pit", {"pans": [ED, WD]}], [10, "4 pit", {"pans": [ED, WD]}],
    ["4 ledge", 21, {"pans": ED}], [21, "4 porch", {"pans": [LEVEL, WD]}, "oneway"],
    ["4 ledge", 6, {"pans": ED, "books": "W"}], [21, 6, {"pans": ED, "books": "W"}], [6, "4 porch", {"pans": [LEVEL, WD]}, "oneway"], [6, 21, {"pans": ED}, "oneway"],
    # the east shaft
    ["2 gallery east", "3 ledge", {"door3": "open"}],
    ["3 ledge", "3 porch", {"pans": [LEVEL, ED]}, "oneway"], ["3 ledge", 20, {"pans": WD}, "oneway"], [20, "3 porch", {"pans": [LEVEL, ED], "ribbon": "yes"}, "oneway"],
    ["3 porch", 9, {"pans": [LEVEL, ED]}], ["3 porch", 9, {"pans": WD}], ["3 porch", "3 pit", {"pans": [ED, WD]}], [9, "3 pit", {"pans": [ED, WD]}],
    # the back ways
    [10, 5, {}], [5, "2 gallery west", {"bar5": "off"}], [7, 11, {"books": "C"}], [11, "2 gallery north", {"bar11": "off"}],
    ["2 gallery east", 12, {}], [12, 13, {}], [13, 14, {}], [14, 15, {}], [14, "4 pit", {}], [13, "3 pit", {}],
    # the tomb
    ["3 pit", 16, {"pans": ED, "books": ["C", "W", "R"], "door16": "open"}], ["3 pit", 16, {"king": [2, 3, 4], "door16": "open"}],
    [16, 17, {}], [17, 18, {"wall": "cut"}], [18, 19, {}],
    ["2 floor", 22, {"books": "R", "pans": LEVEL}], [22, 23, {"lift": "laid"}],
    [19, 24, {"king": 4}], [24, 1, {}, "oneway"], ["3 porch", "3 pit", {"king": 4}], ["4 porch", "4 pit", {"king": 4}],
]
# what is built to work one way, as if somebody had got up it all the same
links += [["3 porch", "3 ledge", {}, "climb"], ["4 porch", "4 ledge", {}, "climb"], ["2 floor", "2 gallery west", {"books": NOTC}, "climb"], ["2 floor", "2 gallery north", {"books": NOTC}, "climb"],
          ["2 floor", "2 gallery east", {"books": NOTC}, "climb"], ["3 porch", 20, {}, "climb"], ["4 porch", 21, {}, "climb"], [21, 6, {}, "climb"], ["4 ledge", 6, {}, "climb"], [1, 8, {}, "climb"]]
acts = []
def act(at, do, cond=None, set=None, add=None, once=False):
    a = {"at": at, "do": do}
    if cond: a["if"] = cond
    if set: a["set"] = set
    if add: a["add"] = add
    if once: a["once"] = True
    acts.append(a)

P = {"C": LEVEL, "R": LEVEL, "E": ED, "W": WD}
def call(at, to, how, cond=None):
    """Two acts: with the tooth out the pans follow the books, with it in they stay."""
    c = dict(cond or {})
    c.setdefault("books", [x for x in "CEWR" if x != to])
    act(at, f"{how}, pans free", c | {"tooth": ["away", "held", "dropped"]}, {"books": to, "pans": P[to]})
    act(at, f"{how}, pans held", c | {"tooth": "in"}, {"books": to})

# by hand: the reader has to be at the stand. The dome's own stand is under the fall, so it is written where the reader runs to
call("4 ledge", "W", "read the west stand")
call("3 porch", "E", "read the east stand")
call("3 porch", "C", "read the dome stand and run east")
call("4 porch", "C", "read the dome stand and run west")
call(7, "C", "read the dome stand and run north", {"books": NOTC, "door7": "open"})
call(8, "C", "read the dome stand and run south")
# by the ribbon: the stand has to be in sight and within 26 metres
R = {"ribbon": "yes"}
for at in ("2 floor",): call(at, "E", "ribbon to the east stand", R | {"books": ["W", "R"]})
for at in (20, 9): call(at, "E", "ribbon to the east stand", R)
for at in (21, "2 gallery east"): call(at, "W", "ribbon to the west stand", R)
for at in ("2 gallery west", "2 gallery north", "2 gallery east"): call(at, "C", "ribbon to the dome stand", R)
for at in ("2 gallery west", "2 gallery north", "2 gallery east", "2 floor"): call(at, "R", "ribbon to the roof stand", R | {"book": "hung"})
# keys and doors
act(10, "first small key", None, None, {"keys": 1}, True)
act("3 pit", "second small key", {"pans": [LEVEL, WD]}, None, {"keys": 1}, True)
act(11, "third small key", None, None, {"keys": 1}, True)
act("2 gallery east", "unlock the east ledge", {"door3": "shut", "keys": {"min": 1}}, {"door3": "open"}, {"keys": -1})
act("2 floor", "unlock the copying room", {"door7": "shut", "keys": {"min": 1}, "books": NOTC}, {"door7": "open"}, {"keys": -1})
act("3 pit", "unlock the tomb stair", {"door16": "shut", "keys": {"min": 1}, "pans": ED, "books": ["C", "W", "R"]}, {"door16": "open"}, {"keys": -1})
act(5, "lift the bar in the bindery", None, {"bar5": "off"}, None, True)
act(11, "lift the bar in the locked stacks", None, {"bar11": "off"}, None, True)
# things
act(20, "take the ribbon from the Cataloguer", None, {"ribbon": "yes"}, None, True)
act(11, "take the tooth", {"tooth": "away"}, {"tooth": "held"})
act(9, "put the tooth in the wheel", {"tooth": "held", "pans": ED}, {"tooth": "in"})
for b in "CEWR": act(9, f"pull the tooth out, books at {b}", {"tooth": "in", "books": b}, {"tooth": "held", "pans": P[b]})
act(21, "let down the roof stand", {"stand": "high"}, {"stand": "low"})
act(6, "take the last volume", {"book": "no"}, {"book": "held", "tooth": "dropped", "pans": WD})
act(9, "pick the tooth up off the floor", {"tooth": "dropped"}, {"tooth": "held"})
for g in ("west", "north", "east"): act(f"2 gallery {g}", "hang the last volume on the roof stand", {"book": "held", "stand": "low", "books": "C"}, {"book": "hung"})
# orders
act(16, "take CUT", {"cut": "home"}, {"cut": "held"})
act(17, "take KILL off the stone", {"kill": "laid"}, {"kill": "off"})
act(17, "lay CUT", {"kill": "off", "cut": "held"}, {"cut": "laid", "wall": "cut"})
act(19, "pull LIFT out with the ribbon", {"lift": "home", "ribbon": "yes"}, {"lift": "held"})
act(22, "lay LIFT", {"lift": "held"}, {"lift": "laid"})
# the king
act(23, "empty the throne", {"king": 0, "ribbon": "yes"}, {"king": 1})
act(23, "beat him on his feet", {"king": 1}, {"king": 2})
for a, w in (("3 porch", "east"), ("4 porch", "west")):
    act(a, "drop the library on him", {"king": 2, "books": "R", "ribbon": "yes"}, {"king": 3, "books": "C", "pans": LEVEL})
    act(a, "last until the chain is cut", {"king": 3, "books": "C"}, {"king": 4})
state = {"books": "C", "pans": LEVEL, "keys": 0, "door3": "shut", "door7": "shut", "door16": "shut", "bar5": "on", "bar11": "on", "ribbon": "no", "tooth": "away",
         "stand": "high", "book": "no", "cut": "home", "kill": "laid", "wall": "whole", "lift": "home", "king": 0}
needed = ["first small key", "second small key", "third small key", "unlock the east ledge", "unlock the copying room", "unlock the tomb stair", "take the ribbon from the Cataloguer",
          "take the tooth", "put the tooth in the wheel", "let down the roof stand", "take the last volume", "hang the last volume on the roof stand", "take CUT",
          "take KILL off the stone", "lay CUT", "pull LIFT out with the ribbon", "lay LIFT", "empty the throne", "beat him on his feet", "drop the library on him", "last until the chain is cut"]
