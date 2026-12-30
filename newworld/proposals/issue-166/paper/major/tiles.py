"""Cuts Gandranen into the paper game's maps and writes their tiles into major.js between its marks.

    ~/.argonia/venv/bin/python newworld/proposals/issue-166/paper/major/tiles.py

Every map keeps the plan's own x and y, so a square is the same place on all of them. The dome and the two shafts are open from
top to bottom, so they are on more than one map; the rules in major.js keep their floors the same."""
import json, math, re
from pathlib import Path
import build as b
HERE = Path(__file__).parent
C = b.cells
def pick(f): return {(x, y): (v[0], v[1], v[2]) for (l, x, y), v in sorted(C.items()) if f(l, x, y, v[1], v[2])}
def stair(room): return {(x, y): (v[0], v[1], v[2]) for (l, x, y), v in C.items() if v[1] == room}
M = {}
up = pick(lambda l, x, y, r, s: l == 1 and r not in ("1", "1 ledge", "12", "5 stair", "11 stair") or r in ("1", "1 ledge", "6"))
up |= {k: v for k, v in stair("5 stair").items() if k[0] >= 22}
up |= {k: v for k, v in stair("11 stair").items() if k[1] >= 34}
up |= {k: v for k, v in stair("12").items() if k[1] >= 42}
for k, v in up.items():
    if v[1] in ("2 void", "3 void", "4 void"): up[k] = ({"2 void": 8, "3 void": 0, "4 void": 0}[v[1]], v[1], "B" if v[1] == "2 void" else "P")
M["up"] = up
main = pick(lambda l, x, y, r, s: l == 2 and r not in ("1", "12", "11 stair", "5 stair"))
main |= {k: v for k, v in stair("5 stair").items() if k[1] >= 30 and k[0] <= 21}
main |= {k: v for k, v in stair("11 stair").items() if k[0] >= 69 or k[1] < 34}
for x0, r in ((76, "3 void"), (30, "4 void")):
    for x in range(x0, x0 + 14):
        for y in range(43, 57): main[x, y] = (0, r, "P")
for k, v in main.items():
    if v[1] == "2 floor": main[k] = (0, v[1], "D" if math.hypot(k[0] + .5 - 60, k[1] + .5 - 50) <= b.RD else "a")
M["main"] = main
low = pick(lambda l, x, y, r, s: l == 3 and r not in ("16 stair", "12", "24 way out"))
low |= {k: v for k, v in stair("12").items() if 64 <= k[0] <= 65 and k[1] >= 22}
low |= {(x, 58): (-8, "3 pit", ".") for x in (82, 83)}
for (x, y), v in list(low.items()):
    if v[1] == "22 void": low[x, y] = (-16, "22 void", "V")
    if v[1] in ("3 pit", "4 pit") and 43 <= y < 57: low[x, y] = (-9 if x in (87, 88) and y in (54, 55) else -8, v[1], "P")
for y in range(47, 53):
    low[75, y] = (0, "3 sill", "i"); low[44, y] = (0, "4 sill", "i")
for y in (49, 50):
    low[90, y] = (0, "3 sill", "i"); low[29, y] = (0, "4 sill", "i")
M["low"] = low
tomb = pick(lambda l, x, y, r, s: l == 4) | stair("16 stair") | stair("24 way out") | {(x, y): v for (x, y), v in ((k[1:], (w[0], w[1], w[2])) for k, w in C.items() if k[0] == 4)}
for x in range(14, 18):
    for y in range(66, 74): tomb[x, y] = (-15 if x < 17 else -15.5, "23", ".")
M["tomb"] = tomb
M["tunnel"] = stair("12")
BASE = {"up": 8, "main": 0, "low": -8, "tomb": -16, "tunnel": 99}
NO = {"up": True}
POOL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789&*+=~^<>?!$@"
SAY = {"s": "slope or stair", "%": "rock", "B": "packed books", "P": "the hanging floor of the shaft", "D": "the dome's floor", "a": "arch", "V": "open well", "i": "sill", "L": "the bronze lid", "G": "gateway", "+": "doorway", "=": "low window"}
def write(m, cs):
    xs, ys = [x for x, _ in cs], [y for _, y in cs]
    keys, legend, rows = {}, {}, []
    for y in range(max(ys) + 2):
        row = ""
        for x in range(max(xs) + 2):
            if (x, y) not in cs:
                row += "#" if any((x + i, y + j) in cs for i in (-1, 0, 1) for j in (-1, 0, 1)) else " "
                continue
            h, r, s = cs[x, y]
            p = {"h": round(h * 2) / 2 if s == "s" else h}
            if s == "%": p["wall"] = 1
            if s in SAY: p["say"] = SAY[s]
            if m == "main" and r == "2 floor" and s in "DL": p["ceil"] = 20 if math.hypot(x + .5 - 60, y + .5 - 50) < 8 else 7.4
            if m == "up" and r in ("2 void",): p["ceil"] = 12
            if m == "up" and (r.startswith("2 g") or r in ("3 ledge", "4 ledge", "20", "21", "6")): p["noclimb"] = 1
            k = json.dumps(p, sort_keys=True)
            if k not in keys: keys[k] = "." if p == {"h": 0} else next(c for c in POOL if c not in keys.values()); legend[keys[k]] = p
            row += keys[k]
        rows.append(row.rstrip())
    legend.pop(".", None)
    return "tiles: `\n" + "\n".join(r or " " for r in rows) + "`,\n      legend: " + json.dumps(legend, separators=(",", ":")) + ","
if __name__ == "__main__":
    f = HERE / "major.js"
    t = f.read_text()
    for m, cs in M.items():
        t, n = re.subn(rf"/\*<{m}\*/.*?/\*{m}>\*/", lambda _: f"/*<{m}*/ " + write(m, cs) + f" /*{m}>*/", t, flags=re.S)
        assert n == 1, m
        print(m, len(cs), "squares")
    f.write_text(t)
