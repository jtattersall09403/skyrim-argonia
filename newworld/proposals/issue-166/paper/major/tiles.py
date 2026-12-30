"""The squares of the playable version, taken from plan.py, so that the two can't differ.

    python3 tiles.py     writes the maps into major.js, between the two marks

The building is cut into five drawings. On each, a square is a metre, and east and south are the plan's. OFF says how far each is shifted, so that it starts at nought."""
import json
from pathlib import Path

import heights as H
import plan

OFF = {"split": (14, 0), "low": (21, 1), "road": (-50, -34), "hole": (-2, -11), "cup": (-30, -32)}
WHERE = {"2": "road", "2b": "road", "3": "road", "4s": "road", "6": "low", "7": "low", "8": "low", "9": "low", "10": "low", "23": "low", "23f": "low", "6b": "hole", "21": "cup"}
SAY = {"2": "the road, sloping down to the west", "4s": "the stair, down to the west", "4a": "a stair, down to the west", "4b": "a stair, down to the west", "9": "the road", "10": "the strand"}
SKIP = {"17c", "23f"}
cells = {m: {} for m in OFF}      # map: (x, y) in the plan's numbers -> what the square is


def put(m, x, y, **k):
    cells[m][x, y] = k


for x, a, b in plan.SPLIT:
    for y in range(a, b):
        put("split", x, y, h=round(plan.slope(x), 2), ceil=31, s=1, pool="well", say="the red floor" if x < 26 else "the slope")
doors = {}
for no, lv, x, y, w, h, f, up, sign in plan.ROOMS:
    m = WHERE.get(no, "split")
    if no in SKIP or no == "14" and sign == "s" or sign == "P" or no == "21" and y < 33:
        continue
    for a in range(x, x + w):
        for b in range(y, y + h):
            z = round(f(a, b) if callable(f) else f, 2)
            q = dict(h=z, ceil=up)
            if (a, b) in cells[m] and cells[m][a, b].get("s"):
                continue
            if no in ("23", "23f") and z < H.LOWER + .4:
                q |= dict(pool="river", say="black water, four metres deep")
            if no in SAY:
                q["say"] = SAY[no]
            if m == "split" and sign == "+" or no == "12" and w == 1:
                q |= dict(noclimb=1, say="a doorway")
                doors.setdefault(no, []).append([a, b])
            put(m, a, b, **q)
for a in range(25, 34):       # the trough
    for b in range(4, 8):
        put("split", a, b, h=H.TROUGH, ceil=9, t=1, say="the trough")
stacks = ((1, 1, 4, 3), (1, 6, 2, 2), (5, 6, 3, 3), (7, 1, 2, 3), (11, 1, 5, 1), (11, 4, 2, 5), (15, 4, 2, 3), (15, 9, 2, 1), (1, 10, 3, 1), (9, 6, 1, 3))
for a, b, w, h in stacks:
    for q in range(a, a + w):
        for r in range(b, b + h):
            put("low", q, r, h=6, wall=1, say="stacked cups, floor to roof")
for a in (86, 87):            # the hollow's mouth, a metre deep
    put("road", a, 42, h=25.4, ceil=3)
for b in range(32, 36):       # the wood between the lobby and the shed
    cells["split"].pop((37, b))
for a in (17, 18, 19):        # the den's doorway, up to its round wall
    for b in (41, 42):
        put("split", a, b, h=cells["split"][18, 40]["h"], ceil=3, noclimb=1, say="a doorway")
for a in range(42, 57):        # the stair to the lobby, in steps that can be walked, up to its way out
    for b in range(33, 37):
        if (a, b) in cells["split"] and (b < 35 or a > 54):
            cells["split"][a, b]["h"] = round(min(18, 8 + (a - 41) * .58) if b < 35 else 16.7 + (b - 34) * .58, 2)
for x, y in list(cells["low"]):       # what's left of the road's floor stands over the river
    if -16 <= x < 2 and 48 <= y < 50:
        cells["low"][x, y]["noclimb"] = 1
# what stands in the Split at twelve metres and above the slope: seen from there, and not from underneath
MID = {}
for a in (32, 33):
    for b in range(21, 26):
        MID[a, b] = ("pier", 12)
    for b in range(26, 31):
        MID[a, b] = ("raft", 0)
MID[34, 30] = ("step", H.STEP)
for a in range(34, 38):
    for b in (28, 29):
        MID[a, b] = ("ramp", round(plan.ramp(34, H.STEP, 38, H.RAMP_FOOT)(a, b), 2))
POOL = [c for c in map(chr, range(0x41, 0x250)) if c.isalpha()]


def build():
    out = {}
    for m, g in cells.items():
        ox, oy = OFF[m]
        W, HH = max(x for x, _ in g) + ox + 2, max(y for _, y in g) + oy + 2
        assert min(x for x, _ in g) + ox >= 1 and min(y for _, y in g) + oy >= 1, (m, min(x for x, _ in g) + ox, min(y for _, y in g) + oy)
        key, rows = {}, [[" "] * W for _ in range(HH)]
        for (x, y), q in g.items():
            k = json.dumps(q, sort_keys=True)
            key.setdefault(k, POOL[len(key)])
            rows[y + oy][x + ox] = key[k]
        for y in range(HH):
            for x in range(W):
                if rows[y][x] == " " and any(0 <= y + j < HH and 0 <= x + i < W and rows[y + j][x + i] not in " #" for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    rows[y][x] = "#"
        out[m] = {"tiles": "\n".join("".join(r).rstrip() for r in rows), "legend": {v: json.loads(k) for k, v in key.items()}}
    mid = [[x + OFF["split"][0], y + OFF["split"][1], k, h] for (x, y), (k, h) in MID.items()]
    s = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    return "\n".join([f"const HTS = {s(dict(SHEET=H.SHEET, UNDER=H.UNDER, WATER=[-5, *H.WATER[1:]], RAFT=H.RAFT))};", f"const MID = {s(mid)};", "const M = {"] + [f"{m}: {{ tiles: `\n{v['tiles']}\n`,\n legend: {s(v['legend'])} }}," for m, v in out.items()] + ["};"])


if __name__ == "__main__":
    f = Path(__file__).with_name("major.js")
    d, a, b = f.read_text(), "/* tiles:start */\n", "\n/* tiles:end */"
    f.write_text(d[:d.index(a) + len(a)] + build() + d[d.index(b):])
    print({k: v for k, v in doors.items()})
    print({m: (max(x for x, _ in g) + OFF[m][0] + 2, max(y for _, y in g) + OFF[m][1] + 2) for m, g in cells.items()})
