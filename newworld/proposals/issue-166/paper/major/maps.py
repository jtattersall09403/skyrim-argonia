"""Every map on squares of one metre, and every room as boxes in one building, from base.json and the changes below.

    python3 maps.py     writes maps.txt and boxes.json, which plan.py puts in plan.json

One building: x to the east and y to the south from the north-west corner of the map of the well, heights in metres above the bottom of the well."""
import json
from pathlib import Path

here = Path(__file__).parent
base = json.loads((here / "base.json").read_text())
M = {}
for m, b in base.items():
    fl = [r.split(" ") for r in b["floors"]]
    w = max(map(len, b["rows"] + fl))
    M[m] = {"name": b["name"], "c": [list(r.ljust(w)) for r in b["rows"]], "k": [list(r.ljust(w)) for r in b["kinds"]], "f": [[None if v == "." else float(v) for v in r] + [None] * (w - len(r)) for r in fl]}


def put(m, x, y, w, h, char, floor):
    """A rectangle of one kind of floor. `floor` is a height, or a function of x and y."""
    g = M[m]
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            g["c"][yy][xx] = g["k"][yy][xx] = char
            g["f"][yy][xx] = None if char in "# " else floor(xx, yy) if callable(floor) else float(floor)


def mark(m, *at):
    for x, y, c in at:
        M[m]["c"][y][x] = c


# --- what changed in the second round
W = M["well"]
for y in range(41, 50):   # the south-west of the well as it was: the ninth cup and the high doorway
    for x in range(28, 40):
        if W["k"][y][x] in "qmM" or W["c"][y][x] == "$":
            put("well", x, y, 1, 1, "#", 0)
for y in range(39, 48):   # the slot, where the boats go up and down
    end = next(x for x in range(33, 44) if W["k"][y][x] == "o")
    put("well", 33, y, end - 33, 1, "S", 3)
put("well", 30, 42, 3, 3, "q", 9.5)
put("well", 33, 48, 2, 1, "m", 13)
put("well", 30, 49, 10, 7, "M", 13)
put("well", 18, 52, 12, 2, "s", lambda x, y: 9.5 + (x - 17) * 3.5 / 12)
mark("well", (30, 43, "$"), (38, 54, "$"), (29, 52, "+"))
put("well", 42, 25, 5, 1, "j", 6)
put("well", 44, 26, 1, 1, "j", 6)
mark("well", (43, 25, "$"))
put("well", 19, 58, 6, 4, "D", 4)   # the foot of the slide, with a drain, and the way from it
for y in range(57, 63):
    for x in range(18, 50):
        if y < len(W["c"]) and W["k"][y][x] == " " and W["c"][y][x] == " ":
            put("well", x, y, 1, 1, "#", 0)
put("well", 25, 60, 20, 1, "v", lambda x, y: 4 - (x - 24) * .1)
put("well", 44, 56, 1, 4, "v", lambda x, y: 1.9 - (60 - y) * .2)
mark("well", (21, 58, "!"), (16, 56, ">"), (20, 60, ">"), (4, 49, "!"), (10, 52, "X"), (62, 54, "X"), (70, 56, "X"), (66, 58, "$"))
for y, r in enumerate(W["c"]):
    for x, c in enumerate(r):
        if c == "k" and W["k"][y][x] in "TM":
            r[x] = W["k"][y][x]
for y in range(47, 57):   # the great key isn't lying about any more
    for x in range(3, 18):
        if W["c"][y][x] == "X" and (x, y) != (10, 52):
            W["c"][y][x] = W["k"][y][x]
put("well", 28, 42, 1, 7, "h", 13)   # the way from the cell to the rungs that come up in the landing
mark("well", (28, 42, ">"))
D = M["deep"]
mark("deep", *[(x, y, D["k"][y][x]) for y in range(14, 31) for x in range(27, 44) if D["c"][y][x] in "!|x" and D["k"][y][x] not in " #"])
put("deep", 30, 10, 8, 5, "#", 0)   # the spring house, four metres further north than it was, and clear of the road
put("deep", 31, 11, 6, 4, ".", 0)
put("deep", 30, 26, 8, 5, "#", 0)
put("deep", 38, 26, 6, 1, ".", 0)
put("deep", 38, 27, 6, 1, ".", 0)
put("deep", 44, 25, 1, 4, "#", 0)
put("deep", 37, 28, 8, 1, "#", 0)
put("deep", 9, 1, 15, 7, "K", -1.5)   # the hollow is down two steps
mark("deep", (16, 1, "$"), (18, 1, "k"))
mark("deep", (39, 26, "!"), (34, 13, "x"))
M["gate"] = {"name": "The cutters' gate, under the top landing", "c": [list(" " * 14) for _ in range(5)], "k": [list(" " * 14) for _ in range(5)], "f": [[None] * 14 for _ in range(5)]}
put("gate", 0, 0, 12, 5, "#", 0)
put("gate", 1, 1, 9, 3, "c", 12)
mark("gate", (1, 1, ">"), (10, 2, "+"))
for y in range(M["bank"]["c"].__len__()):   # four on the bank, and not six
    for x, c in enumerate(M["bank"]["c"][y]):
        if c == "x" and (x, y) in ((31, 16), (15, 15), (16, 15)):
            M["bank"]["c"][y][x] = "."

# --- the building
AT = {"well": (0, 0), "loft": (56, 31), "top": (-29, 28), "under": (-1, 34), "deep": (28, 16), "hole": (32, 20), "gate": (23, 37)}


def room(m, k, x, y, h):
    """The room a square belongs to, and how high its ceiling is above its floor."""
    if m == "top":
        return ("2b", 3) if k == "h" else ("2", 4) if k in "au" else ("3", 7) if k == "." else ("3p", 3.5)
    if m == "under":
        return ("3a", 3.3) if k == "." and x < 5 else ("3p", 3.5) if k == "." and x < 12 else ("3c", 2.5)
    if m == "deep":
        if k in "Kk":
            return ("20", 10) if k == "K" else ("20", 4)
        return ("10", 3) if y > 33 else ("4s", 32) if k in "db" else ("19", 5) if x > 36 else ("18", 5)
    if m == "well":
        if k == "2":
            return ("7b", 3) if x < 36 else ("8", 10) if x > 60 else ("7", 5) if y < 17 or x < 55 else ("8", 3)
        return {"t": ("4", 4), "l": ("4", 4) if x < 44 else ("5", 4), "o": ("4s", 32), "S": ("4s", 20), "C": ("7", .5), "r": ("6" if h > 12.2 else "9" if h > 6.3 else "10", 4 if h > 6.3 else 3.4), "e": ("10", 9 - h), "R": ("23", 18), "n": ("13", 3),
                "1": ("12", 6 if y > 28 else 3), "q": ("21", 2), "m": ("15", 2.2), "M": ("15", 3), "s": ("15", 2.5), "H": ("16", 9), "T": ("16", 9), "h": ("15", 2.2), "j": ("22", 2.3), "D": ("17", 3), "v": ("17", 2.2)}[k]
    return {"loft": ("5", 4), "hole": ("6b", 7), "gate": ("14", 2.5)}[m]


def boxes():
    out = []
    for m, (ox, oy) in AT.items():
        k, f = M[m]["k"], M[m]["f"]
        left = {(x, y) for y, r in enumerate(f) for x, v in enumerate(r) if v is not None and not (m == "well" and k[y][x] == "o")}
        while left:
            x, y = min(left, key=lambda p: (p[1], p[0]))
            r0 = room(m, k[y][x], x, y, f[y][x])
            fits = lambda a, b: (a, b) in left and room(m, k[b][a], a, b, f[b][a])[0] == r0[0] and abs(f[b][a] - f[y][x]) <= .75 and abs(room(m, k[b][a], a, b, f[b][a])[1] - r0[1]) < 2
            w = h = 1
            while fits(x + w, y):
                w += 1
            while all(fits(a, y + h) for a in range(x, x + w)):
                h += 1
            sq = [(a, b) for a in range(x, x + w) for b in range(y, y + h)]
            left -= set(sq)
            lo = min(f[b][a] for a, b in sq)
            hi = max(f[b][a] + room(m, k[b][a], a, b, f[b][a])[1] for a, b in sq)
            out.append([r0[0], x + ox, y + oy, w, h, round(lo, 1), round(hi, 1)])
    out += [["10", 55, 37, 3, 2, 6, 8.5], ["16", 15, 57, 5, 2, 6, 12], ["4", 23, 38, 1, 1, 12, 20], ["21", 30, 42, 1, 1, 11, 17.9], ["23", 66, 55, 5, 5, 9, 29], ["15", 28, 42, 1, 7, 13, 15.2], ["15", 28, 42, 1, 1, 13, 20], ["bore", 42, 3, 3, 14, 5.5, 8]]
    return out


def text():
    s = ["One square is one metre. # solid wood. x somebody who fights (one who is hidden: X). k key or found item. + door. | gate. ! chain, lever or wheel. $ chest or prize. > the way to another map. O solid cover. w something hanging that stops a look and nothing else.",
         "The second drawing of each map gives the height of the floor above the bottom of the well, in whole metres, by its last digit; - is below nought. On the map of the bank they're metres above the bank, which is at 29.", "The map of the bank is turned: its top is the building's east.", ""]
    for m in ("bank", "top", "under", "loft", "well", "gate", "hole", "deep"):
        g = M[m]
        rule = "    " + "".join(" " if i % 10 else str(i // 10) for i in range(len(g["c"][0])))
        hs = [["#" if c == "#" else " " if v is None else "-" if v < -.4 else str(int(v + .5) % 10) for c, v in zip(r, f)] for r, f in zip(g["c"], g["f"])]
        for head, rows in ((f"== {g['name']} ({m})", g["c"]), ("heights", hs)):
            s += [head, rule, *(f"{i:3} " + "".join(r).rstrip() for i, r in enumerate(rows)), ""]
    return "\n".join(s)


if __name__ == "__main__":
    (here / "maps.txt").write_text(text())
    (here / "boxes.json").write_text(json.dumps(boxes()))
