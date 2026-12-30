"""Draws Gandranen on squares of one metre, joins it to puzzle.py, and writes plan.json, map.json and maps.txt beside it.

    ~/.argonia/venv/bin/python newworld/proposals/issue-166/paper/major/build.py

x runs east and y south. A square is x..x+1, y..y+1. Every wall is whole squares. Heights are metres, 0 being the dome's floor."""
import heapq, json, math, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import puzzle as pz

LEVELS = [("Crown, 14 metres up", 14), ("Upper level, 8 metres up", 8), ("Main level, the dome's floor", 0), ("Low level, 8 metres down", -8), ("Tomb level, 16 metres down", -16)]
CX, CY, RD = 60, 50, 11
near = lambda h: min((abs(b - h), i) for i, (_, b) in enumerate(LEVELS))[1]
cells = {}      # (level, x, y) -> [height, room, sign]
def put(x, y, h, room, sign="."): cells[near(h), x, y] = [round(h, 2), room, sign]
def rect(room, x, y, w, d, h, sign="."):
    for i in range(x, x + w):
        for j in range(y, y + d): put(i, j, h, room, sign)
def run(room, pts, h0, h1, wide=2, sign="s"):
    """A sloping way, two squares wide, along corner points; pts are the low corner of its square."""
    line = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        line += [(x0 + (x1 - x0) * k // n, y0 + (y1 - y0) * k // n) for k in range(n)]
    line.append(pts[-1])
    for k, (x, y) in enumerate(line):
        h = h0 + (h1 - h0) * k / max(1, len(line) - 1)
        for i in range(wide):
            for j in range(wide):
                for li in range(5):      # a square belongs to the first part of the way that crosses it
                    if (li, x + i, y + j) in cells and cells[li, x + i, y + j][1] == room and abs(cells[li, x + i, y + j][0] - h) < 1.5: break
                else: put(x + i, y + j, h, room, sign)
    return len(line) - 1

# ---- main level and the dome
def polar(x, y):
    dx, dy = x + .5 - CX, y + .5 - CY
    return math.hypot(dx, dy), math.degrees(math.atan2(dy, dx)) % 360
SECT = {"west": (100, 211), "north": (246, 287), "east": (318, 420)}
def sector(a):
    for n, (lo, hi) in SECT.items():
        if lo <= a <= hi or lo <= a + 360 <= hi: return n
for x in range(CX - RD, CX + RD):
    for y in range(CY - RD, CY + RD):
        r, a = polar(x, y)
        if r <= RD:
            put(x, y, 0, "2 floor")
            n = sector(a) if r >= 8 else None
            cells[1, x, y] = [8, f"2 gallery {n}", "."] if n else [8, "2 void", " "]
rect("1", 44, 61, 12, 24, 8)
for y in range(61, 85):
    for x in range(44, 56):
        for li in range(5): cells.pop((li, x, y), None)
        put(x, y, 8 * (84 - y) / 23, "1", "s")
rect("1", 52, 59, 3, 2, 8); rect("1 ledge", 38, 59, 6, 3, 8); 
for x, y in ((52, 59), (53, 59), (54, 59)):
    if polar(x, y)[0] <= RD: cells[1, x, y] = [8, "2 gallery west", "."]
rect("3 porch", 71, 47, 5, 6, 0); rect("4 porch", 44, 47, 5, 6, 0)
rect("3 ledge", 71, 47, 5, 6, 8); rect("4 ledge", 44, 47, 5, 6, 8)
rect("3 pit", 76, 43, 14, 14, -8); rect("4 pit", 30, 43, 14, 14, -8)
for li in (0, 1, 2):
    for x0, n in ((76, "3 void"), (30, "4 void")):
        for x in range(x0, x0 + 14):
            for y in range(43, 57):
                if li or n == "4 void": cells[li, x, y] = [LEVELS[li][1], n, " "]
rect("9", 91, 44, 14, 12, 0); rect("9", 90, 49, 1, 2, 0, "+")
rect("10", 13, 43, 16, 14, 0); rect("10", 29, 49, 1, 2, 0, "+")
rect("7", 53, 24, 15, 13, 0); rect("7", 59, 38, 2, 1, 0); rect("7", 59, 37, 2, 1, 0, "+")
rect("11", 53, 8, 15, 13, 0); rect("11", 59, 21, 2, 3, 0); rect("11", 59, 22, 2, 1, 0, "G")
rect("8", 57, 65, 16, 13, 0); rect("8", 59, 61, 2, 4, 0); rect("8", 66, 78, 2, 3, 0, "x")
# ---- upper level and the crown
rect("20", 91, 42, 18, 16, 8); rect("20", 90, 49, 1, 2, 8, "G")
rect("20", 91, 56, 2, 2, 5.5); rect("20", 93, 56, 1, 2, 6.7, "s"); rect("20", 90, 56, 1, 1, 5.5, "=")
rect("21", 13, 43, 16, 14, 8); rect("21", 29, 49, 1, 2, 8, "+")
rect("5", 34, 24, 14, 12, 8); rect("5", 45, 36, 2, 10, 8); rect("5", 47, 44, 3, 2, 8); rect("5", 47, 44, 1, 2, 8, "+")
rect("6", 29, 59, 8, 8, 14); rect("6", 34, 57, 2, 2, 14)
way = {}
way["10 to 5"] = run("5 stair", [(20, 41), (20, 30), (32, 30)], 0, 8)
way["11 to the north gallery"] = run("11 stair", [(68, 17), (69, 17), (69, 34), (60, 34)], 0, 8); rect("11 stair", 59, 34, 2, 5, 8); rect("11 stair", 59, 38, 2, 1, 8, "+")
way["12, the book tunnel"] = run("12", [(69, 42), (72, 42), (72, 14), (64, 14), (64, 22)], 8, -8)
rect("2 gallery east", 71, 47, 1, 6, 8, "#"); rect("2 gallery east", 71, 49, 1, 2, 8, "+")
# ---- low level
rect("14", 36, 38, 2, 5, -8)
for a in ((32, 26, 24, 2), (32, 36, 24, 2), (32, 26, 2, 12), (54, 26, 2, 12), (43, 26, 2, 12)): rect("14", *a, -8)
rect("14", 56, 30, 2, 2, -8)
rect("15", 24, 26, 8, 2, -8); rect("15", 18, 24, 6, 7, -8)
rect("13", 58, 24, 13, 13, -8); rect("13", 71, 30, 13, 2, -8); rect("13", 82, 30, 2, 13, -8)
# ---- the tomb
rect("3 pit", 82, 57, 2, 1, -8, "+")
way["pit to 16"] = run("16 stair", [(82, 58), (82, 80)], -8, -16)
rect("16", 74, 82, 18, 14, -16); rect("16", 71, 88, 3, 2, -16)
rect("17", 54, 82, 17, 14, -16); rect("17", 51, 88, 3, 2, -16, "%")
rect("18", 36, 82, 15, 12, -16); rect("18", 33, 87, 3, 2, -16)
rect("19", 16, 82, 17, 14, -16)
n = 0
well = [(56, 46), (62, 46), (62, 52), (56, 52), (56, 46)]
for li in (2, 3, 4):
    for x in range(56, 64):
        for y in range(46, 54):
            if li > 2: cells[li, x, y] = [LEVELS[li][1], "22 void", " "]
    
way["22, the tablet stair"] = 0
seq = []
for turn in (well, well[:3] + [(60, 52)]):      # the second turn is shorter and steeper, and ends beside the way out
    for (x0, y0), (x1, y1) in zip(turn, turn[1:]):
        k = max(abs(x1 - x0), abs(y1 - y0)); seq += [(x0 + (x1 - x0) * i // k, y0 + (y1 - y0) * i // k) for i in range(k)]
seq += [(60, 52)]
for k, (x, y) in enumerate(seq):
    h = -k / 3 if k < 24 else -8 - 8 * (k - 24) / (len(seq) - 25)
    for i in (0, 1):
        for j in (0, 1):
            li = 3 if k < 24 else 4
            cells[li, x + i, y + j] = [round(h, 2), "22", "s"]
way["22, the tablet stair"] = len(seq) - 1
rect("22", 56, 48, 6, 4, -16); rect("22", 56, 52, 4, 2, -16)
rect("22", 56, 60, 11, 15, -16); rect("22", 59, 54, 2, 6, -16)
rect("22", 58, 58, 4, 2, -16)
rect("23", 14, 60, 40, 20, -16); rect("23", 54, 68, 2, 4, -16, "+")
rect("24", 4, 66, 8, 10, -16); rect("24 cutting", 8, 76, 2, 13, -16, "%"); rect("24 cutting", 10, 87, 6, 2, -16, "%")
way["24 to daylight"] = run("24 way out", [(6, 64), (6, 40)], -16, 0)
# ---- things that stand, wait or work: kind, name, x, y, height, faces, what
LEGEND = {}
T = []
def thing(kind, name, x, y, h, note="", mark=None): T.append({"kind": kind, "name": name, "x": x, "y": y, "h": h, "note": note, "mark": mark})
exec((HERE / "things.py").read_text())

def grid():
    out = []
    for li, (name, base) in enumerate(LEVELS):
        cs = {(x, y): v for (l, x, y), v in cells.items() if l == li}
        x0, x1, y0, y1 = min(x for x, _ in cs) - 1, max(x for x, _ in cs) + 1, min(y for _, y in cs) - 1, max(y for _, y in cs) + 1
        rows = []
        for y in range(y0, y1 + 1):
            row = ""
            for x in range(x0, x1 + 1):
                if (x, y) in cs: row += cs[x, y][2] if cs[x, y][2] != " " else ":"
                else: row += "#" if any((x + i, y + j) in cs for i in (-1, 0, 1) for j in (-1, 0, 1)) else " "
            rows.append(row)
        for t in T:
            if t["mark"] and near(t["h"]) == li and (t["x"], t["y"]) in cs or (t["mark"] and t.get("h") == base and x0 <= t["x"] <= x1 and y0 <= t["y"] <= y1):
                r = rows[t["y"] - y0]; rows[t["y"] - y0] = r[:t["x"] - x0] + t["mark"] + r[t["x"] - x0 + 1:]
        out.append({"name": name, "height": base, "x0": x0, "y0": y0, "rows": rows})
    return out

SOLID = {(near(t["h"]), t["x"], t["y"]) for t in T if t["mark"] in ("o", "c", "S")}
STANDABLE = {k: v for k, v in cells.items() if v[2] not in " #" and k not in SOLID}
def heap(state):
    """The floors that the books and the pans make, by where the books are."""
    x = {}
    books, pans = state
    for i in range(CX - RD, CX + RD):
        for j in range(CY - RD, CY + RD):
            if polar(i, j)[0] <= RD and books == "C": x[1, i, j] = 8
    e, w = {"level": (0, 0), "east down": (-8, 8), "west down": (8, -8)}[pans]
    for x0, h, on, near_x in ((76, e, books == "E", 76), (30, w, books == "W", 43)):
        for i in range(x0, x0 + 14):
            for j in range(43, 57):
                top = h
                if on: top = h + min(6, .5 * math.hypot(i + .5 - (83 if x0 == 76 else 37), j + .5 - 43))     # sloping up from the north door, six metres deep at the far side
                x[near(h), i, j] = round(top, 2)
    return x
def dist(a, b, state=("C", "level"), jump=1.3, drop=None):
    """Metres from a to b, each (x, y, height), over what can be walked. A drop of up to `drop` metres may be taken where one is allowed."""
    where = {}
    for (l, x, y), v in STANDABLE.items(): where.setdefault((x, y), set()).add(v[0])
    for (l, x, y), h in heap(state).items():
        if state[0] == "C" and (x - CX + .5) ** 2 + (y - CY + .5) ** 2 <= RD ** 2 and h == 8: where.setdefault((x, y), set()).discard(0)
        if x >= 76 and x < 90 or 30 <= x < 44: where[x, y] = ({v for v in where.get((x, y), ()) if v < h - 3} | {h})
        else: where.setdefault((x, y), set()).add(h)
    start = (a[0], a[1], min(where[a[0], a[1]], key=lambda h: abs(h - a[2])))
    goal = (b[0], b[1], min(where[b[0], b[1]], key=lambda h: abs(h - b[2])))
    q, seen = [(0, start)], {}
    while q:
        d, n = heapq.heappop(q)
        if n in seen: continue
        seen[n] = d
        if n == goal: return round(d, 1)
        x, y, h = n
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if (i or j) and (x + i, y + j) in where:
                    if i and j and ((x + i, y) not in where or (x, y + j) not in where): continue
                    for g in where[x + i, y + j]:
                        if abs(g - h) <= jump or (drop and 0 < h - g <= drop): heapq.heappush(q, (d + math.hypot(i, j), (x + i, y + j, g)))
    return None

def main():
    g = grid()
    (HERE / "maps.txt").write_text("\n\n".join(f"{l['name']} (x from {l['x0']}, y from {l['y0']})\n" + "\n".join(l["rows"]) for l in g) + "\n")
    hs = [{"level": LEVELS[near(v[0])][0], "x": x, "y": y, "h": v[0], "room": v[1]} for (l, x, y), v in sorted(cells.items()) if v[2] == "s"]
    rooms = {}
    for (l, x, y), v in sorted(cells.items()): rooms.setdefault(f"{v[1]}", []).append([l, x, y])
    (HERE / "map.json").write_text(json.dumps({"square_metres": 1, "legend": LEGEND, "levels": g, "slopes": hs, "rooms": rooms, "things": T}, separators=(",", ":")) + "\n")
    doc = HERE / "design.md"
    text = doc.read_text()
    a, z = text.index("<!-- maps:start -->"), text.index("<!-- maps:end -->")
    doc.write_text(text[:a] + "<!-- maps:start -->\n" + "".join(f"\n**{l['name']}** (top left square is x {l['x0']}, y {l['y0']})\n\n```text\n" + "\n".join(r.rstrip() for r in l["rows"]) + "\n```\n" for l in g) + "\n" + text[z:])
    draw = []
    for li, (name, base) in enumerate(LEVELS):
        rs, seen = [], set()
        for (l, x, y), v in sorted(cells.items()):
            r = v[1]
            if l != li or r in seen: continue
            seen.add(r)
            pts = [(a, b) for (m, a, b), w in cells.items() if m == li and w[1] == r]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            if r.startswith("2 "):
                if "2" not in seen: rs.append([2, CX, CY, RD]); seen.add("2")
                continue
            no = r.split()[0]; no = int(no) if no.isdigit() else no
            rs.append([no if no not in [q[0] for q in rs] else f"{no}a", min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1])
        ks = {"foe": "foe", "hidden": "hid", "trap": "trap", "work": "work", "key": "key", "prize": "prize", "bed": "bed"}
        draw.append({"name": name, "rooms": rs, "marks": [[ks[t["kind"]], t["x"] + .5, t["y"] + .5] for t in T if t["kind"] in ks and near(t["h"]) == li]})
    d = {"id": "gandranen", "name": "Gandranen", "start": 1, "exit": 1, "goal": 24, "state": pz.state, "levels": draw, "links": pz.links, "acts": pz.acts, "needed": pz.needed}
    (HERE / "plan.json").write_text(json.dumps({"dungeons": [d]}, indent=1) + "\n")
    print("ways", way)

if __name__ == "__main__": main()
