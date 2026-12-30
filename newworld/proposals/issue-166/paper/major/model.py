"""The machine and the doors of Bled Root as data, for the plan checker, and how hard its puzzles are.

    python3 model.py      the shortest answer to each puzzle, and how often play at random gets there"""
import random
from collections import deque

# w: where the water stands. hot, soft. p: where the sheet is. b: the boat (0 with the sheet, 1-3 stuck to the wall at a ring, 4 hanging on its line). tied: its line
START = {"w": 0, "hot": 0, "soft": 0, "p": 3, "b": 0, "tied": 0, "fell": 0, "ka": 0, "kb": 0, "d1": 0, "g2": 0, "bar": 0, "bara": 0, "panel": 0, "bronze": 0, "horn": 0, "drum": 0, "od": 0, "boss": 0}


def ride(s):
    """Where the boat is once molten sap has moved."""
    if s["b"] in (0, 4):
        s["b"] = 4 if s["tied"] and s["p"] <= 1 else 0
    return s


def machine():
    """Every state of the well with what the four handles do to it, as acts that name the whole state."""
    out = []
    keys = ("w", "hot", "soft", "p", "b", "tied")
    first = tuple(START[k] for k in keys)
    seen, todo = {first}, [first]
    while todo:
        t = todo.pop()
        s = dict(zip(keys, t))
        nx = []
        if s["w"] < 3:
            n = s | {"w": s["w"] + 1, "hot": 1}
            if s["soft"] or s["p"] <= n["w"]:
                n = ride(n | {"soft": 1, "p": n["w"]})
            nx.append(("4", "up", n, {}))
        if s["hot"] and s["w"]:
            n = s | {"w": s["w"] - 1}
            if s["soft"]:
                n["p"] = n["w"]
            if not n["w"]:
                n |= {"hot": 0, "soft": 0}
            nx.append(("4", "down", ride(n) if s["soft"] else n, {}))
        if s["hot"] and s["w"]:
            nx.append(("4", "cold", s | {"hot": 0, "soft": 0}, {}))
        if not s["soft"] and s["w"]:
            if s["p"]:
                nx.append(("S", "pull the plug", s | {"w": 0, "hot": 0}, {}))
            nx.append(("17", "pull the plug from below", s | {"w": 0, "hot": 0}, {}))
        if s["soft"] and s["w"]:   # the molten sap comes down with the water, and the last of it sets on the grating
            nx.append(("17", "pull the plug from below", ride(s | {"w": 0, "hot": 0, "soft": 0, "p": 0}), {}))
        if not s["soft"] and s["p"]:
            if s["b"] == 0 and not s["tied"]:
                nx.append(("S", "stick the boat to the wall", s | {"b": s["p"]}, {"horn": 1}))
            if s["b"] == s["p"]:
                nx.append(("S", "knock the boat loose", s | {"b": 0}, {}))
            if s["p"] == 3 and s["b"] == 0:
                nx.append(("S", "untie the boat" if s["tied"] else "tie the boat", s | {"tied": 1 - s["tied"]}, {}))
        for at, do, n, need in nx:
            u = tuple(n[k] for k in keys)
            setto = {k: n[k] for k in keys if n[k] != s[k]}
            if n["soft"] and n["p"] == 3:
                setto["fell"] = 1
            out.append({"at": at, "do": do, "if": s | need | ({"boss": 0} if at in "4" else {}), "set": setto})
            if u not in seen:
                seen.add(u)
                todo.append(u)
    return out


HARD = {"soft": 0}
HIGH = [2, 3]
FALL = "a fall"
LINKS = [
    ["1", "2", {}], ["2", "2b", {}], ["2", "3", {}], ["3", "4", {}],
    ["4", "S", HARD], ["4", "U", {"w": [0, 1], "p": HIGH}], ["U", "K", {"w": 0, "p": HIGH, "boss": [0, 2]}],
    ["S", "5", HARD | {"p": 3}], ["S", "6", HARD | {"p": 1, "d1": 1}],
    ["S", "15", HARD | {"p": 2}], ["S", "14", HARD | {"p": 2, "g2": 1}], ["4", "14", {"g2": 1}],
    ["14", "15", {"b": 2, "w": [0, 1, 2], "p": [0, 1, 3]}], ["15", "16", {}],
    ["6", "6b", {}], ["6", "7", {}], ["7", "8", {"drum": 1}], ["6", "9", {}], ["9", "10", {}], ["10", "10b", {}],
    ["10", "23", {}], ["23", "12", {"bara": 1}],
    ["10b", "K", {"bar": 1, "w": 0, "p": [1, 2, 3], "boss": [0, 2]}],
    ["K", "12", {"p": 1, "w": 0, "boss": [0, 2]}],
    ["16", "17", {"od": 1}, "oneway", "a chute, polished, that comes out through a roof"], ["17", "K", {"bronze": 1, "w": 0, "p": [1, 2, 3]}],
    ["10b", "K", {"bar": 1, "boss": 1}, "oneway", "it swings shut behind you while they're awake"], ["U", "K", {"p": HIGH, "boss": 1}, "oneway", "a drop of three metres at the foot of the slope while they're awake: the red floor there has gone"],
    ["17", "S", {"bronze": 1, "p": 0}], ["10b", "S", {"bar": 1, "p": 0}],
    ["K", "20", {"boss": 2}], ["20", "end", {}],
    ["S", "21", {"b": 4, "soft": 0}], ["21", "4", {"panel": 1, "w": [0, 1]}],
    ["W", "U", {"w": 1, "hot": 0, "p": HIGH}], ["14", "W", {"g2": 1, "w": 2, "hot": 0, "p": 3}], ["W", "22", {"w": 2, "hot": 0, "p": 3}],
    # falls
    ["5", "4", {"p": [0, 1, 2]}, "oneway", "a fall of five metres on to the slope"],
    ["14", "K", {"w": 0, "p": 3, "g2": 1, "boss": [0, 2]}, "oneway", FALL], ["15", "K", {"w": 0, "p": 3, "boss": [0, 2]}, "oneway", FALL],
    ["14", "S", {"p": [0, 1], "g2": 1, "soft": 0}, "oneway", FALL], ["15", "S", {"p": [0, 1], "soft": 0}, "oneway", FALL], ["21", "S", {"p": [0, 1], "soft": 0}, "oneway", FALL],
    ["14", "W", {"w": 1, "hot": 0, "p": 3, "g2": 1}, "oneway", FALL], ["15", "W", {"w": [1, 2], "hot": 0, "p": 3}, "oneway", FALL],
    # built to be impossible
    ["U", "15", {"w": 0, "p": 3}, "climb"], ["U", "14", {"w": 0, "p": 3, "g2": 1}, "climb"], ["U", "6", {"w": 0, "p": HIGH, "d1": 1}, "climb"], ["U", "21", {"w": 0, "p": 3}, "climb"],
    ["S", "15", {"p": [0, 1], "soft": 0}, "climb"], ["S", "5", {"p": [0, 1, 2], "soft": 0}, "climb"], ["S", "21", {"p": [0, 1], "soft": 0}, "climb"], ["S", "6", {"p": 0, "d1": 1, "soft": 0}, "climb"], ["17", "16", {"od": 1}, "climb"],
]
ACTS = [
    {"at": "K", "do": "take key A, that fell out of the ceiling", "if": {"fell": 1, "ka": 0, "w": 0}, "set": {"ka": 1}},
    {"at": "S", "do": "unlock the low door with key A", "if": {"ka": 1, "d1": 0, "p": 1, "soft": 0}, "set": {"d1": 1}},
    {"at": "10b", "do": "lift the bar of the round door", "if": {"bar": 0}, "set": {"bar": 1}},
    {"at": "12", "do": "beat Counts-the-Cups, take the horn", "if": {"horn": 0}, "set": {"horn": 1}},
    {"at": "12", "do": "lift the bar to the river", "if": {"bara": 0}, "set": {"bara": 1}},
    {"at": "7", "do": "stop the drum", "if": {"horn": 1, "drum": 0}, "set": {"drum": 1}},
    {"at": "8", "do": "take the scrapers' key", "if": {"kb": 0}, "set": {"kb": 1}},
    {"at": "4", "do": "unlock the slipway", "if": {"kb": 1, "g2": 0}, "set": {"g2": 1}},
    {"at": "16", "do": "beat the Old Drinker", "if": {"od": 0, "hot": 1, "w": 2}, "set": {"od": 1}},
    {"at": "17", "do": "lift the bar of the bronze door", "if": {"bronze": 0}, "set": {"bronze": 1}},
    {"at": "17", "do": "shut the spring", "if": {"horn": 1, "w": 0, "p": [1, 2, 3], "boss": 0}, "set": {"boss": 1}},
    {"at": "K", "do": "beat Listens-Below", "if": {"boss": 1}, "set": {"boss": 2}},
    {"at": "21", "do": "lift the bar at the back of the ninth cup", "if": {"panel": 0}, "set": {"panel": 1}},
]
NEEDED = ["up", "down", "cold", "pull the plug", "take key A, that fell out of the ceiling", "unlock the low door with key A", "lift the bar of the round door", "beat Counts-the-Cups, take the horn", "stop the drum", "take the scrapers' key",
          "unlock the slipway", "stick the boat to the wall", "beat the Old Drinker", "lift the bar of the bronze door", "shut the spring", "beat Listens-Below"]
ALL = machine() + ACTS


def meets(c, s):
    return all(s[k] in v if isinstance(v, list) else s[k] == v for k, v in c.items())


WELL = ("w", "hot", "soft", "p", "b", "tied")
AT = {}
for x in ALL:
    AT.setdefault((x["at"], tuple(x["if"][k] for k in WELL) if len(x["if"]) >= len(WELL) and all(k in x["if"] for k in WELL) else None), []).append(x)


def steps(at, s):
    for a, b, c, *how in LINKS:
        if "climb" not in how and meets(c, s):
            if a == at:
                yield "to " + b, b, s
            elif b == at and not how:
                yield "to " + a, a, s
    for a in AT.get((at, None), []) + AT.get((at, tuple(s[k] for k in WELL)), []):
        if meets(a["if"], s):
            yield a["do"], at, s | a["set"]


def solve(at, s, goal, ban=()):
    i = lambda a, s: (a, tuple(s.values()))
    came, todo = {i(at, s): (None, None)}, deque([(at, s)])
    while todo:
        a, t = todo.popleft()
        if goal(a, t):
            path, k = [], i(a, t)
            while came[k][0]:
                path.append(came[k][1])
                k = came[k][0]
            return path[::-1], len(came)
        for do, b, u in steps(a, t):
            if do not in ban and i(b, u) not in came:
                came[i(b, u)] = (i(a, t), do)
                todo.append((b, u))


def luck(at, s, goal, n, tries=20000):
    """How often somebody gets there who does anything at all, only never walks straight back out."""
    won = 0
    for _ in range(tries):
        a, t = at, s
        for _ in range(n):
            m = [x for x in steps(a, t) if x[1] in NEAR]
            _, a, t = random.choice(m)
            if goal(a, t):
                won += 1
                break
    return 100 * won / tries


NEAR = {"4", "S", "U", "K", "5", "14", "15", "16", "6", "9", "10", "10b", "12", "21", "W", "22"}
if __name__ == "__main__":
    random.seed(1)
    late = START | {"fell": 1, "ka": 1, "d1": 1, "bar": 1}
    horn = late | {"horn": 1, "kb": 1, "g2": 1, "drum": 1}
    for name, at, s, goal in [
        ("1 the key in the ceiling", "4", START, lambda a, t: t["ka"]),
        ("2 a floor at the low door", "4", START | {"fell": 1, "ka": 1}, lambda a, t: a == "6"),
        ("3 the night gate, from the sheet at the top", "4", late | {"bar": 0}, lambda a, t: a == "12"),
        ("4 a floor at the hall, from the den", "12", horn | {"p": 1}, lambda a, t: a == "16"),
        ("5 the hall, hot, from inside it", "16", horn | {"p": 2, "w": 2}, lambda a, t: a == "16" and t["hot"] and t["w"] == 2),
        ("5 the same, with the sheet at the top", "4", horn, lambda a, t: a == "16" and t["hot"] and t["w"] == 2),
        ("ninth cup", "4", late, lambda a, t: a == "21"),
        ("deep cupboard", "4", horn, lambda a, t: a == "22"),
    ]:
        path, seen = solve(at, s, goal)
        acts = [x for x in path if not x.startswith("to ")]
        print(f"{name}: {len(path)} moves, {len(acts)} at the machine: {', '.join(path)} | at random in 30, 60, 120: {[luck(at, s, goal, n, 4000) for n in (30, 60, 120)]}")
