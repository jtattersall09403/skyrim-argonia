"""The machine and the doors of Bled Root as data, for the plan checker, and how hard its puzzles are.

    python3 model.py      the shortest answer to each puzzle, how often play at random gets there, and what happens if each refused crossing is let through

w: how many steps up the water stands. hot, soft. p: which step the sheet is at.
b: the raft. 0 with the sheet (or aground), 1 to 3 stuck to its rail at a step, 4 hanging on its line. tied: its line."""
import random
from collections import deque
from pathlib import Path

from heights import RAFT, RINGS, SHEET, WATER

START = {"w": 0, "hot": 0, "soft": 0, "p": 3, "b": 0, "tied": 0, "fell": 0, "ka": 0, "kb": 0, "d1": 0, "g2": 0, "bar": 0, "bara": 0, "panel": 0, "bronze": 0, "horn": 0, "drum": 0, "od": 0, "boss": 0}
WELL = ("w", "hot", "soft", "p", "b", "tied")


def ride(s):
    """Where the raft is once molten sap has moved: its line is short, and holds it above the sheet at 6."""
    if s["b"] in (0, 4):
        s["b"] = 4 if s["tied"] and SHEET[s["p"]] < RAFT[4] else 0
    return s


def machine():
    """Every state of the Split with what each handle does to it, as acts that name the whole state."""
    out, first = [], tuple(START[k] for k in WELL)
    seen, todo = {first}, [first]
    while todo:
        s = dict(zip(WELL, todo.pop()))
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
            nx.append(("4", "cold", s | {"hot": 0, "soft": 0}, {}))
        dry = s | {"w": 0, "hot": 0}
        if s["w"] and not s["soft"]:
            if RINGS[s["p"]]:
                nx.append(("S", "pull a ring", dry, {}))
            if s["b"] == 4:
                nx.append(("R", "pull a ring", dry, {}))
            if s["w"] == 1 and s["p"] in (1, 3):
                nx.append(("21", "pull a ring", dry, {}))
            nx.append(("17", "pull the plug from below", dry, {}))
        if s["w"] and s["soft"]:   # the sap comes down with the water, and sets on the red floor
            nx.append(("17", "pull the plug from below", ride(dry | {"soft": 0, "p": 0}), {}))
        if not s["soft"] and s["p"]:
            if s["b"] == 0:
                nx.append(("S", "stick the raft to its rail", s | {"b": s["p"]}, {"horn": 1}))
            if s["b"] == s["p"]:
                nx.append(("S", "chip the raft loose", s | {"b": 0}, {}))
            if s["p"] == 3 and s["b"] in (0, 3):
                nx.append(("S", "untie the raft" if s["tied"] else "tie the raft", s | {"tied": 1 - s["tied"]}, {}))
        for at, do, n, need in nx:
            u = tuple(n[k] for k in WELL)
            setto = {k: n[k] for k in WELL if n[k] != s[k]}
            if n["soft"] and n["p"] == 3:
                setto["fell"] = 1
            out.append({"at": at, "do": do, "if": s | need | {"boss": 0}, "set": setto})
            if u not in seen:
                seen.add(u)
                todo.append(u)
    return out


HARD, HIGH, CALM = {"soft": 0}, [2, 3], {"boss": [0, 2]}
FALL = "a fall"
SHUTS = "it swings shut behind you while they're awake"
LINKS = [
    ["1", "2", {}], ["2", "2b", {}], ["2", "3", {}], ["3", "4", {}],
    ["4", "S", HARD | CALM], ["4", "U", {"w": [0, 1], "p": HIGH} | CALM], ["U", "K", {"w": 0, "p": HIGH} | CALM],
    ["4", "U", {"boss": 1}, "oneway", SHUTS], ["U", "K", {"boss": 1}],
    ["S", "K", {"p": 0}], ["S", "5", HARD | {"p": 3}], ["S", "6", HARD | {"p": 1, "d1": 1}],
    ["S", "15", HARD | {"p": 2}], ["4", "14", {"g2": 1}],
    ["14", "15", {"b": 2, "w": [0, 1, 2], "p": [0, 1, 3]}], ["15", "16", {}],
    ["6", "6b", {}], ["6", "7", {}], ["7", "8", {"drum": 1}], ["6", "9", {}], ["9", "10", {}], ["10", "10b", {}],
    ["10", "23", {}], ["23", "12", {"bara": 1}],
    ["10b", "K", {"bar": 1, "w": 0} | CALM], ["10b", "K", {"bar": 1, "boss": 1}, "oneway", SHUTS],
    ["K", "12", {"p": 1, "w": 0} | CALM],
    ["16", "17", {"od": 1}, "oneway", "a chute, polished, that comes out through a roof"], ["17", "K", {"bronze": 1, "w": 0} | CALM], ["17", "K", {"bronze": 1, "boss": 1}, "oneway", SHUTS],
    ["K", "20", {"boss": 2}], ["20", "end", {}],
    ["S", "R", {"b": 4, "p": 1, "soft": 0}], ["R", "S", {"b": 4, "p": 0, "soft": 0}, "oneway", FALL], ["R", "21", {"b": 4}], ["21", "4", {"panel": 1, "w": [0, 1]}],
    ["W", "U", {"w": 1, "hot": 0, "p": HIGH}], ["14", "W", {"g2": 1, "w": 2, "hot": 0, "p": 3}],
    ["5", "4", {"p": [0, 1, 2]}, "oneway", "a fall of five metres on to the slope"],
    ["14", "K", {"w": 0, "p": 3, "g2": 1} | CALM, "oneway", FALL], ["15", "K", {"w": 0, "p": 3} | CALM, "oneway", FALL], ["14", "R", {"g2": 1, "b": 4}, "oneway", FALL], ["15", "R", {"b": 4}, "oneway", FALL],
    ["14", "S", {"p": [0, 1], "g2": 1, "soft": 0}, "oneway", FALL], ["15", "S", {"p": [0, 1], "soft": 0}, "oneway", FALL], ["21", "S", {"p": [0, 1], "soft": 0}, "oneway", FALL], ["21", "K", {"w": 0, "p": 3}, "oneway", FALL],
    ["14", "W", {"w": 1, "hot": 0, "p": 3, "g2": 1}, "oneway", FALL], ["15", "W", {"w": [1, 2], "hot": 0, "p": 3}, "oneway", FALL], ["21", "W", {"w": 1, "hot": 0, "p": 3}, "oneway", FALL],
    # built to be impossible to climb
    ["U", "15", {"w": 0, "p": 3}, "climb"], ["U", "14", {"w": 0, "p": 3, "g2": 1}, "climb"], ["U", "6", {"w": 0, "p": HIGH, "d1": 1}, "climb"], ["U", "21", {"w": 0, "p": 3}, "climb"],
    ["S", "15", {"p": [0, 1], "soft": 0}, "climb"], ["S", "5", {"p": [0, 1, 2], "soft": 0}, "climb"], ["S", "21", {"p": [0, 1], "soft": 0}, "climb"], ["S", "6", {"p": 0, "d1": 1, "soft": 0}, "climb"], ["17", "16", {"od": 1}, "climb"],
]
SAP = "Half a second in it, and you're dead"
# every crossing that looks possible and that the plan refuses: from, to, when, (what changes on the way), what the player sees stopping them,
# how long they have, and how long it takes at a sprint of 7.1 metres a second. A sprinting jump is taken as 6.7 metres
REFUSED = [
    ("running over the hard sheet at 12 while the hot water's still on its way up", "4", "15", {"p": 2, "w": 1, "soft": 0}, {"w": 2, "hot": 1, "soft": 1}, "A chain has to be held till the water stops. When you let go the water sinks back, and the chain goes up with a clank", "None: your hand's on the chain", "35 metres, 4.9 s"),
    ("the same, with the raft stuck and the sheet coming up from 6", "4", "15", {"b": 2, "p": 1, "soft": 1, "g2": 1}, {"w": 2, "p": 2}, "The same", "None", "38 metres, 5.4 s"),
    ("over the raft, loose in the molten sheet at 12", "14", "15", {"p": 2, "soft": 1, "b": 0, "g2": 1}, {}, "The shed's wide gate hangs half a metre lower than its sill and opens outwards. The sap's leaning on it, and it won't move", "None: the gate's shut", "5.5 metres, 0.8 s"),
    ("over the raft, stuck at 12, with the molten sheet back round it", "14", "15", {"p": 2, "soft": 1, "b": 2, "g2": 1}, {}, "The same gate, and the same sap leaning on it", "None: the gate's shut", "5.5 metres, 0.8 s"),
    ("from the slope, through the molten sheet at 12", "4", "15", {"p": 2, "soft": 1}, {}, SAP, "0.5 s", "14 metres, 2 s"),
    ("jumping from the shed to the pier, over anything or nothing", "14", "15", {"g2": 1, "w": [0, 1, 2], "p": [0, 1, 3]}, {}, "A gate of ironwood stands across the pier's end, down to the water's edge, and bars run down both its sides. It has to be lifted by somebody who's standing at it. You hit it and fall", "None: it's solid", "5.5 metres, 0.8 s. A jump of 6.7 would clear the gap"),
    ("swimming the boiling water", "14", "15", {"w": 2, "hot": 1, "p": 3, "g2": 1}, {}, "It kills like the sap. And the same gate", "0.5 s", "5.5 metres of swimming, 2 s or more"),
    ("swimming the cold water to the hall", "W", "15", {"w": 2, "hot": 0, "p": 3}, {}, "The pier's edge is a metre over your head and leans out, and the gate's down", "As long as you like", "It's solid"),
    ("over the sheet at 12 while the trough's still hot", "4", "15", {"p": 2, "w": 2, "soft": 1}, {}, "Grey has to be held as well, and the trough goes clear before the sheet does. You can see the hall's glow go out", "None", "35 metres, 4.9 s"),
    ("from the raft on its line up to the pier", "R", "15", {"b": 4}, {}, "It hangs two and a half metres lower, and the gate's down", "As long as you like", "It's solid"),
    ("on to the unseen floor in the molten sheet", "4", "S", {"soft": 1}, {}, SAP, "0.5 s", "To the low door, 70 metres, 10 s"),
    ("pulling the lower ring from the sheet at 6", "S", "S", {"p": 1, "w": 1, "soft": 0, "b": 0}, {"w": 0, "hot": 0}, "It's at 13. A jump gets your hand to 11.4. If you got to it with a spell it would only swing: a plug that heavy wants somebody with their feet on something", "As long as you like", "It's out of reach"),
    ("under the sheet at 6 from the slope", "4", "K", {"p": 1, "w": 0, "boss": [0, 2]}, {}, "The sheet lies on the slope from wall to wall", "As long as you like", "It's solid"),
    ("the night gate with the sheet high", "K", "12", {"p": HIGH, "w": 0, "boss": [0, 2]}, {}, "It's down. The arm that holds it up has dropped with the water", "It drops in the plug's first second", "From the upper ring, 100 metres round by the landing, 14 s"),
    ("the river's door to the den from outside", "23", "12", {"bara": 0}, {}, "It has no handle on this side, and you hear the bar knock", "As long as you like", "It's solid"),
    ("the den through the water", "W", "12", {"w": 1, "hot": 0}, {}, "The arm floats, so the gate's up. The door behind it opens outwards, and the water leans on it", "As long as you like", "It's solid"),
    ("round by the round door with water behind it", "10b", "12", {"bar": 1, "w": 1, "p": 1}, {}, "The bar lifts. The door doesn't move, and water beads along its edge", "As long as you like", "It's solid"),
    ("the bronze door from the knot", "K", "17", {"w": 0, "bronze": 0, "boss": 0}, {}, "Its bar's on the far side", "As long as you like", "It's solid"),
    ("the wide gate from the sheet at 12", "S", "14", {"p": 2, "soft": 0}, {}, "Its foot's set in the gold", "As long as you like", "It's solid"),
    ("past the drum", "7", "8", {"drum": 0}, {}, "It fills the passage from wall to wall", "None", "3 metres, and it's solid"),
    ("down the lid with the sleeper alive", "16", "17", {"od": 0}, {}, "The lid's weight is on the chain round its neck", "As long as you like", "It's solid"),
]
ACTS = [
    {"at": "K", "do": "take key A, that fell out of the ceiling", "if": {"fell": 1, "ka": 0, "w": 0, "p": [1, 2, 3]}, "set": {"ka": 1}},
    {"at": "S", "do": "unlock the low door with key A", "if": {"ka": 1, "d1": 0, "p": 1, "soft": 0}, "set": {"d1": 1}},
    {"at": "10b", "do": "lift the bar of the round door", "if": {"bar": 0}, "set": {"bar": 1}},
    {"at": "12", "do": "beat Counts-the-Cups, take the horn", "if": {"horn": 0}, "set": {"horn": 1}},
    {"at": "12", "do": "lift the bar to the river", "if": {"bara": 0}, "set": {"bara": 1}},
    {"at": "7", "do": "stop the drum", "if": {"horn": 1, "drum": 0}, "set": {"drum": 1}},
    {"at": "8", "do": "take the scrapers' key", "if": {"kb": 0}, "set": {"kb": 1}},
    {"at": "4", "do": "unlock the wide gate", "if": {"kb": 1, "g2": 0}, "set": {"g2": 1}},
    {"at": "16", "do": "beat the Old Drinker", "if": {"od": 0, "hot": 1, "w": 2}, "set": {"od": 1}},
    {"at": "17", "do": "lift the bar of the bronze door", "if": {"bronze": 0}, "set": {"bronze": 1}},
    {"at": "17", "do": "shut the spring", "if": {"horn": 1, "w": 0, "boss": 0}, "set": {"boss": 1}},
    {"at": "K", "do": "beat Listens-Below", "if": {"boss": 1}, "set": {"boss": 2, "p": 0, "soft": 0, "hot": 0}},
    {"at": "21", "do": "lift the bar of the ninth cup's panel", "if": {"panel": 0}, "set": {"panel": 1}},
]
NEEDED = ["up", "down", "cold", "pull a ring", "tie the raft"] + [a["do"] for a in ACTS if "river" not in a["do"] and "ninth" not in a["do"]] + ["stick the raft to its rail"]
ALL = machine() + ACTS
AT = {}
for x in ALL:
    AT.setdefault((x["at"], tuple(x["if"][k] for k in WELL) if len(x["if"]) > 6 else None), []).append(x)


def meets(c, s):
    return all(s[k] in v if isinstance(v, list) else s[k] == v for k, v in c.items())


def steps(at, s, links=LINKS):
    for a, b, c, *how in links:
        if "climb" not in how and (a == at or b == at and not how) and meets(c, s):
            yield "to " + (b if a == at else a), b if a == at else a, s
    for a in AT.get((at, None), []) + AT.get((at, tuple(s[k] for k in WELL)), []):
        if meets(a["if"], s):
            yield a["do"], a.get("to", at), s | a["set"]


def solve(at, s, goal, links=LINKS):
    i = lambda a, s: (a, tuple(s.values()))
    came, todo = {i(at, s): (None, None)}, deque([(at, s)])
    while todo:
        a, t = todo.popleft()
        if goal(a, t):
            path, k = [], i(a, t)
            while came[k][0]:
                path.append(came[k][1])
                k = came[k][0]
            return path[::-1]
        for do, b, u in steps(a, t, links):
            if i(b, u) not in came:
                came[i(b, u)] = (i(a, t), do)
                todo.append((b, u))


NEAR = {"4", "S", "R", "U", "K", "5", "14", "15", "16", "6", "9", "10", "10b", "12", "21", "W"}


def luck(at, s, goal, n, tries=3000):
    """How often somebody gets there who does anything at all."""
    won = 0
    for _ in range(tries):
        a, t = at, s
        for _ in range(n):
            _, a, t = random.choice([x for x in steps(a, t) if x[1] in NEAR])
            if goal(a, t):
                won += 1
                break
    return round(100 * won / tries, 2)


LATE = START | {"fell": 1, "ka": 1, "d1": 1}
HORN = LATE | {"horn": 1, "bar": 1, "drum": 1, "kb": 1, "g2": 1, "tied": 1, "b": 4, "p": 1}
PUZZLES = {
    "1 the key in the ceiling": ("4", START, lambda a, t: t["ka"]),
    "2 a floor at the low door": ("4", START | {"fell": 1, "ka": 1}, lambda a, t: a == "6"),
    "3 the night gate": ("4", LATE, lambda a, t: a == "12"),
    "4 the hall": ("4", HORN, lambda a, t: a == "16" and t["hot"] and t["w"] == 2),
}
pulls = lambda path: [x for x in path if not x.startswith("to ")]
if __name__ == "__main__":
    random.seed(1)
    for name, (at, s, goal) in PUZZLES.items():
        path = solve(at, s, goal)
        print(f"{name}: {len(path)} moves, {len(pulls(path))} of them acts: {', '.join(path)} | at random in 30, 60, 120: {[luck(at, s, goal, n) for n in (30, 60, 120)]}")
    base = [len(solve(*PUZZLES[k])) for k in ("3 the night gate", "4 the hall")]
    whole = solve("1", START, lambda a, t: a == "end")
    print("\nthe whole dungeon:", len(whole), "moves", ", ".join(whole))
    rows = ["| What looks possible | What stops you, as you see it | How long you have | How long it takes at a sprint | If it were let through: moves for the night gate, the hall, and the whole way | What could be left out |", "|---|---|---|---|---|---|",
            f"| *As it stands* | | | | *{base[0]}, {base[1]}, {len(whole)}* | *Nothing* |"]
    for name, a, b, c, change, why, has, takes in REFUSED:
        AT.setdefault((a, None), []).append({"at": a, "to": b, "do": "to " + b, "if": c, "set": change})
        n = [len(solve(*PUZZLES[k])) for k in ("3 the night gate", "4 the hall")] + [len(e := solve("1", START, lambda a, t: a == "end"))]
        rows.append(f"| {name[0].upper() + name[1:]} | {why}. | {has} | {takes} | {', '.join(map(str, n))} | {'; '.join(x for x in NEEDED if x not in e) or 'Nothing'} |")
        AT[a, None].pop()
    print("\n".join(rows))
    f = Path(__file__).with_name("answers.md")
    d, a, b = f.read_text(), "<!-- refused -->\n", "\n<!-- /refused -->"
    if a in d:
        f.write_text(d[:d.index(a) + len(a)] + "\n".join(rows) + d[d.index(b):])
