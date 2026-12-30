"""The Vaults of Gemin on squares of one metre: one source for plan.json, grid.json, the drawings and the maps in design.md.

    ~/.argonia/venv/bin/python newworld/proposals/issue-166/paper/souls/make_plan.py

x runs east, y runs south, z is height in metres (the path outside is 0). A room is [area, x, y, w, h, z] or an oval."""
import json, sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).parent


def oval(cx, cy, a, b):
    return {(x, y) for x in range(cx - a, cx + a) for y in range(cy - b, cy + b)
            if ((x + .5 - cx) / a) ** 2 + ((y + .5 - cy) / b) ** 2 <= 1}


THROAT = (40, 15, 8, 13)
SLOT = (40, 13, 8, 2)          # behind the falling water: a wall of rock parts it from the pool up to -36, and above that only water does
LEVELS = [
    {"name": "Outside and the first level, the drip", "z": -6, "rooms": [
        ["1", 12, -32, 22, 18, 0], ["2", 19, -14, 3, 12, (0, -6)], ["3", "oval", 21, 6, 10, 8, -6], ["3a", 31, 5, 4, 2, -6],
        ["6", 35, -3, 10, 12, -6], ["4a", 20, 14, 2, 4, -6], ["4", 18, 18, 6, 4, -6], ["4b", 6, 19, 12, 2, -6], ["4c", 6, 21, 2, 19, -6],
        ["4d", 20, 22, 2, 1, -6], ["4h", "oval", 20, 27, 4, 4, -6], ["4e", 24, 19, 1, 2, -6], ["4g", 25, 15, 8, 13, -6], ["5", 3, 40, 10, 10, -7],
        ["5a", 13, 44, 18, 3, (-7, -18)]],
     "holes": [(36, -1, 3, 3)], "water": [(28, -32, 6, 6)],
     "marks": [["work", 33, -30, "the bars where the river goes in"], ["work", 33, -27, "under the high bank: where you come out"], ["bed", 10, 47, "a bed of old sacking"], ["foe", 14, 9, "spider in the web"], ["foe", 16, 0, "spider in the web"], ["foe", 28, 4, "spider in the web"],
               ["foe", 40, 6, "spider"], ["foe", 43, 0, "spider"], ["foe", 31, 25, "spider in the funnel"],
               ["trap", 6, 30, "swinging stone"], ["trap", 20, 27, "boards over a hole"], ["trap", 24, 45, "a wire at the height of a throat"], ["trap", 31, 26, "thread from the lid to a rattle of bones"],
               ["prize", 32, 26, "chest: lamp oil, lantern"], ["prize", 19, 30, "a bag on the far side"], ["work", 37, -2, "hoist"], ["work", 32, 6, "bar, this side of the door"], ["key", 4, 45, "first niche: four rattles"]]},
    {"name": "The second level, the fall", "z": -18, "rooms": [
        ["7", 31, 30, 3, 17, -18], ["7a", 28, 38, 3, 3, -18], ["8", 34, 15, 20, 20, -18], ["8c", 44, 35, 6, 8, -18], ["9", 15, 22, 12, 12, -22], ["9a", 27, 30, 4, 2, -18],
        ["10", 54, 23, 12, 3, -18], ["10a", 56, 18, 4, 4, -18], ["10b", 61, 18, 4, 4, -18], ["10c", 56, 27, 4, 4, -18], ["10d", 61, 27, 4, 4, -18],
        *[[n, x, y, 1, 1, -18] for n, x, y in (("10ad", 57, 22), ("10bd", 62, 22), ("10cd", 57, 26), ("10dd", 62, 26))],
        ["10s", 66, 23, 3, 23, (-18, -32)], ["21", 39, 4, 10, 9, -14], ["21a", 49, 10, 3, 5, (-14, -18)], ["20", *SLOT, "open"]],
     "holes": [THROAT, SLOT, (28, 39, 1, 1)], "water": [],
     "marks": [*[["foe", 34, 17 + 2 * i, "drowned, one of six in a line"] for i in range(6)], ["foe", 38, 16, "drowned, alone"], ["foe", 31, 44, "drowned, in the wall walk"],
               ["hid", 17, 24, "drowned, lying in the water"], ["hid", 24, 31, "drowned, lying in the water"], ["hid", 18, 33, "drowned, lying in the water"],
               ["foe", 58, 29, "Merrit Orle"], ["foe", 59, 28, "Dagh"], ["hid", 57, 20, "Tem, behind the door"], ["prize", 63, 19, "strongbox"], ["key", 64, 30, "second niche: three rattles"],
               ["trap", 59, 24, "a cord across the way"], ["foe", 45, 8, "the Keeper"], ["work", 44, 7, "the wheel, on its post"], ["work", 49, 11, "bar, this side of the door"], ["work", 40, 11, "carving: two heads under falling water"], ["work", 46, 35, "the clay patch the Lodger breaks"]]},
    {"name": "The third level, the hum", "z": -32, "rooms": [
        ["11", 52, 46, 17, 3, -32], ["11a", 52, 44, 3, 2, -32], ["11b", 48, 51, 7, 2, -32], ["11c", 52, 49, 3, 2, -32], ["12", 30, 28, 30, 16, -32], ["13", 24, 38, 6, 5, -25], ["15a", 27, 1, 3, 32, -32],
        ["15b", 30, 1, 1, 3, -32], ["15", 31, -4, 10, 10, -32], ["14", 60, 32, 16, 3, -32], ["14a", 76, 30, 6, 7, -32], ["12s", 34, 44, 3, 16, (-32, -44)], ["shaft", *THROAT, "open"]],
     "holes": [THROAT], "water": [],
     "marks": [["foe", 40, 36, "runner in the west quiet patch"], ["foe", 49, 33, "runner in the middle quiet patch"], ["foe", 55, 39, "runner in the east quiet patch"],
               ["hid", 61, 33, "runner that comes in behind you"], ["hid", 29, 40, "Vant, seven metres up"], ["bed", 25, 41, "the hidden bed"], ["work", 28, 39, "slab at the top of the chimney"],
               ["key", 80, 33, "third niche: the Orma Shoes"], ["trap", 79, 34, "the shoes stop the pipe"], ["work", 37, 1, "hoist"]]},
    {"name": "The fourth level, under water", "z": -44, "rooms": [
        ["16", 33, 60, 10, 8, -44], ["16a", 43, 62, 10, 3, -50], ["17", 53, 56, 10, 10, -44], ["17a", 59, 28, 4, 28, -50], ["18", 58, 12, 10, 16, -44], ["18a", 48, 12, 10, 3, -50],
        ["20", *SLOT, "-52 to -14"], ["19", 38, 16, 15, 18, -52], ["19s", 48, 34, 3, 17, (-44, -32)]],
     "holes": [], "water": [(43, 62, 10, 3), (59, 28, 4, 28), (48, 12, 10, 3), SLOT, (38, 16, 15, 18)],
     "marks": [["foe", 48, 63, "slaughterfish"], ["foe", 61, 50, "slaughterfish"], ["foe", 60, 41, "slaughterfish"], ["foe", 54, 13, "slaughterfish"],
               ["foe", 52, 63, "the crocodile, by the middle steps"], ["work", 62, 51, "the drain: where the river goes"], ["work", 60, 45, "first pocket of air"], ["work", 62, 37, "second pocket of air: Ress"], ["trap", 53, 12, "roots across the middle"], ["work", 65, 22, "the ball in its well"], ["key", 65, 14, "fourth niche: three rattles"],
               ["work", 67, 19, "the water gate"], ["work", 47, 13, "steps out of the water, foot of the climb"]]},
    {"name": "The fifth level, the silence", "z": -50, "rooms": [
        ["22", 68, 18, 14, 3, (-46, -50)], ["23", 82, -2, 4, 23, -50], ["24", 84, -23, 22, 21, -50], ["24a", 80, -22, 4, 3, -50], ["26a", 76, -34, 4, 13, -50], ["26b", 72, -40, 4, 7, -50], ["26s", 52, -42, 20, 3, (-62, -50)],
        ["28", 49, -10, 4, 26, (-57, -41)]],
     "holes": [], "water": [],
     "marks": [["trap", 83, 9, "break in the kerb"], ["hid", 85, 9, "air-root in its hole"], ["hid", 100, -12, "air-root inside the hollow shelves"], ["trap", 105, -8, "the steward's niche"], ["key", 104, -22, "fifth niche: three rattles"],
               ["work", 81, -21, "carving: two heads under falling water"], ["work", 77, -30, "where its head can reach you"], ["work", 78, -25, "a dead runner, dropped"], ["work", 50, 15, "the mouth of its bore, over the pool"]]},
    {"name": "The vault", "z": -62, "rooms": [["25", "oval", 58, -28, 24, 18, -62], ["27", 29, -30, 5, 4, -62]],
     "holes": [], "water": [],
     "marks": [["foe", 52, -16, "the Lodger, walking its round"], ["work", 46, -34, "first rain-mouth, its pillar and chain"], ["work", 70, -34, "second rain-mouth"], ["work", 70, -22, "third rain-mouth"], ["work", 46, -22, "fourth rain-mouth"],
               ["work", 51, -13, "the heap of spoil under its bore"], ["work", 34, -28, "the clay it breaks as it dies"],
               ["prize", 32, -30, "the Conclave's chest"], ["prize", 32, -27, "Vant's pack"], ["prize", 30, -27, "three tablets"]]},
    {"name": "The old way up, lower half", "z": -62, "rooms": [
        ["b1", 15, -30, 14, 4, (-53, -62)], ["b2", 11, -30, 4, 16, (-53, -44)], ["b3", 15, -18, 10, 4, (-44, -38)]],
     "holes": [], "water": [], "marks": [["work", 28, -29, "the first skin, as wide as the tunnel"]]},
    {"name": "The old way up, upper half", "z": -38, "rooms": [
        ["b4", 25, -28, 3, 14, (-30, -38)], ["b5", 25, -31, 18, 3, (-30, -19)],
        ["b6", 43, -31, 3, 16, (-19, -10)], ["b7", 37, -15, 9, 2, (-5, -10)], ["b8", 35, -27, 2, 14, (3, -5)]],
     "holes": [], "water": [], "marks": [["work", 35, -27, "the crust of dry clay"]]},
]
RACKS = [(88, -20, 2, 15), (94, -20, 2, 15), (100, -20, 2, 15)]           # the tablet hall: three metres high
# Heights in metres where they aren't 3. The rest of a room's box comes from its squares and its floor.
HIGH = {"1": 20, "3": 5, "4b": 8, "4c": 8, "4h": 5, "4d": 3, "4g": 2.4, "4e": 2.4, "5": 4, "6": 4, "8": 14, "8c": 13, "9": 7, "21": 4, "28": 5, "12": 11, "13": 2.6, "14": 4.5, "14a": 5, "15": 5, "15a": 4.5, "15b": 4.5,
        "16": 4, "16a": 4.5, "17": 4, "17a": 4.5, "18": 5, "18a": 4.5, "19": 16, "24": 7, "25": 18, "27": 6, "b1": 4, "b2": 4, "b5": 2.5, "b6": 2.5, "b7": 2, "b8": 2}
BOTH = {"20": (-52, -10), "shaft": (-36, -18)}                      # floor and top of the two shafts
EXTRA = [["hoist shaft", 36, -1, 3, 3, -27, -6], ["chimney", 28, 39, 1, 1, -22.4, -18], ["bowl shaft", 19, 26, 2, 2, -15, -6], ["air slot", 41, 17, 6, 0.4, -4, 6], ["drain", 63, 50, 5, 2, -52, -47], ["bore.a", 43, 43, 4, 2, -18, -8], ["bore.b", 43, 45, 4, 4, -60, -8], ["bore.c", 43, -7, 4, 52, -60, -56], ["bore.d", 47, -7, 2, 2.2, -60, -53], ["rain pipe", 47, -25, 0.5, 0.5, -44, -4], ["river in.1", 34, -31, 13.5, 1, -3, -1.5], ["river in.2", 46.5, -30, 1, 44, -4, -2], ["river in.3", 44, 14, 3.5, 1, -4, -2.5]]
OPEN = [["1", "2"], ["2", "3"], ["3", "3a"], ["3a", "6"], ["3", "4a"], ["4a", "4"], ["4", "4b"], ["4b", "4c"], ["4", "4c"], ["4", "4d"], ["4d", "4h"], ["4", "4h"], ["4", "4e"], ["4e", "4g"], ["4", "4g"], ["4h", "bowl shaft"], ["9", "bowl shaft"],
        ["4c", "5"], ["5", "5a"], ["5a", "7"], ["7", "7a"], ["7a", "chimney"], ["7", "9a"], ["9", "9a"], ["7", "8"], ["8", "10"], ["8", "21a"], ["21", "21a"], ["8", "20"], ["21", "20"], ["21a", "20"], ["8", "shaft"], ["20", "shaft"], ["8", "river in.3"], ["river in.1", "river in.2"], ["river in.2", "river in.3"], ["river in.2", "rain pipe"], ["rain pipe", "25"], ["1", "river in.1"], ["19", "28"], ["25", "28"], ["8", "air slot"], ["17a", "drain"], ["8", "8c"], ["8c", "bore.a"], ["bore.a", "bore.b"], ["bore.b", "bore.c"], ["bore.c", "bore.d"], ["bore.d", "28"],
        *[["10", x] for x in ("10ad", "10bd", "10cd", "10dd", "10s", "10a", "10b", "10c", "10d")], ["10a", "10ad"], ["10b", "10bd"], ["10c", "10cd"], ["10d", "10dd"], ["10s", "11"], ["11", "11a"], ["11", "11c"], ["11a", "12"], ["11a", "11c"],
        ["11b", "11c"], ["19s", "11b"], ["19s", "19"], ["19", "shaft"], ["12", "shaft"], ["12", "13"], ["13", "chimney"], ["12", "15a"], ["15a", "15b"], ["15", "15b"], ["15", "hoist shaft"], ["6", "hoist shaft"],
        ["12", "14"], ["14", "14a"], ["12", "12s"], ["12s", "16"], ["16", "16a"], ["16a", "17"], ["17", "17a"], ["17a", "18"], ["18", "18a"], ["18a", "20"], ["18", "22"], ["22", "23"], ["23", "24"], ["24", "24a"], ["24a", "26a"], ["26a", "26b"], ["26b", "26s"], ["24a", "25"], ["26a", "25"], ["26b", "25"], ["26s", "25"], ["24", "26a"],
        ["25", "27"], ["27", "b1"], ["b1", "b2"], ["b2", "b3"], ["b3", "b4"], ["b4", "b5"], ["b5", "b6"], ["b6", "b7"], ["b7", "b8"], ["b8", "1"]]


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


def ground(x, y):
    """The land over the vaults: the clearing is at 0, and a low hill begins at its south and east edges."""
    return 0 if 12 <= x <= 34 and -32 <= y <= -14 else 6


def section(bs):
    """The building from the south, everything pressed flat: x across, height up. And from the east."""
    s, out = 7, []
    hues = {"1": "#cfe3c8", "8": "#d9c9a6", "shaft": "#b9d4e2", "20": "#b9d4e2", "river in": "#5b9fc0", "drain": "#5b9fc0", "19": "#9fc3d6", "25": "#d8b8b0"}
    W, H = 0, (12 + 64) * s + 60
    for title, ax, wd, lo, hi, dx in (("Seen from the south (west on the left)", 1, 3, 0, 120, 40), ("Seen from the east (south on the left)", 2, 4, -70, 70, 40 + 120 * s + 60)):
        X = lambda v: dx + ((v - lo) if ax == 1 else (hi - v)) * s
        Z = lambda z: 40 + (12 - z) * s
        out.append(f'<text x="{dx}" y="20" font-size="15">{title}</text>')
        g0 = f'M{dx} {Z(6)}' + (f'H{X(12)}V{Z(0)}H{X(34)}V{Z(6)}H{X(120)}' if ax == 1 else f'H{X(-14)}V{Z(0)}H{X(-32)}V{Z(6)}H{X(-70)}')
        out.append(f'<path d="{g0}" fill="none" stroke="#4d6b3c" stroke-width="3"/>')
        for b in sorted(bs, key=lambda b: -b[wd] * (b[6] - b[5])):
            n, a, l, f, top = b[0], b[ax], b[wd], b[5], min(b[6], 6)
            x = X(a) if ax == 1 else X(a + l)
            out.append(f'<rect x="{x:.0f}" y="{Z(top):.0f}" width="{l * s:.0f}" height="{(top - f) * s:.0f}" fill="{hues.get(n, hues.get(n.split(".")[0], "#eee5d0"))}" fill-opacity=".7" stroke="#5a4c38"/>')
            if "." not in n or n.endswith(".2"):
                out.append(f'<text x="{x + 3:.0f}" y="{Z(f) - 3:.0f}" font-size="9">{n.split(".")[0]}</text>')
        for z, name in ((0, "the path, 0"), (-18, "second level, -18"), (-32, "third, -32"), (-45, "the water, -45"), (-47, "an hour after, -47"), (-62, "vault, -62")):
            out.append(f'<path d="M{dx} {Z(z)}h{(hi - lo) * s}" stroke="#3a7" stroke-opacity=".5" stroke-dasharray="4 5"/><text x="{dx + 2}" y="{Z(z) - 2}" font-size="9" fill="#275">{name}</text>')
        if ax == 1:
            before = [(28, -1), (34, -1.5), (47, -3), (44, -4), (44, -45), (52, -46), (60, -47), (63, -47), (68, -52), (76, -54)]
            after = [(28, -1), (20, -1.4), (12, -2.2), (2, -6)]
            for pts, col in ((before, "#1467a0"), (after, "#c2571a")):
                out.append(f'<path d="M' + "L".join(f"{X(a):.0f} {Z(b):.0f}" for a, b in pts) + f'" fill="none" stroke="{col}" stroke-width="3" stroke-opacity=".8"/>')
            out.append(f'<text x="{X(77):.0f}" y="{Z(-54):.0f}" font-size="11" fill="#1467a0">the river, running</text><text x="{X(1):.0f}" y="{Z(-8):.0f}" font-size="11" fill="#c2571a">the river, after the wheel</text>')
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
    for k, x, y, _ in lv["marks"]:
        assert (x, y) in g, (lv["name"], k, x, y)
        g[(x, y)] = SIGN[k]
    wall = {(x + i, y + j) for x, y in g for i in (-1, 0, 1) for j in (-1, 0, 1)} - set(g)
    return g, wall


def text(lv):
    g, wall = grid(lv)
    xs, ys = [c[0] for c in wall], [c[1] for c in wall]
    x0, x1 = min(xs), max(xs)
    out = ["      " + "".join(str(abs(x) // 10 % 10) if x % 10 == 0 else " " for x in range(x0, x1 + 1)) + f"   (first column x = {x0})"]
    for y in range(min(ys), max(ys) + 1):
        out.append(f"{y:>4}  " + "".join(g.get((x, y), "#" if (x, y) in wall else " ") for x in range(x0, x1 + 1)).rstrip())
    return "\n".join(out)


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
PLAN = {
    "id": "gemin", "name": "The Vaults of Gemin", "start": "1", "goal": "out",
    "state": {"water": "running", "bar": "shut", "door": "shut", "slab": "shut", "keeper": "guarding", "lodger": "alive", "vant": "hiding"},
    "links": [
        ["1", "2", {}], ["2", "3", {}], ["3", "4", {}], ["4", "5", {}], ["5", "7", {}], ["3", "6", {"bar": "open"}], ["6", "15", {}],
        ["4", "9", {}, "oneway"], ["9", "7", {}], ["7", "8", {}], ["8", "10", {}], ["10", "11", {}], ["11", "12", {}],
        ["12", "13", {}], ["13", "7", {"slab": "open"}], ["12", "14", {}], ["12", "15", {}], ["12", "16", {}],
        ["8", "19", {}, "oneway"], ["12", "19", {}, "oneway"], ["21", "19", {}, "oneway"], ["19", "11", {}],
        ["16", "17", {}], ["17", "18", {}], ["18", "20", {}], ["20", "21", {}], ["21", "20", {}, "oneway"], ["21", "8", {"door": "open"}],
        ["18", "22", T], ["22", "23", {}], ["23", "24", {}], ["24", "26", {}], ["26", "25", {}], ["25", "28", {}], ["28", "19", {}, "oneway"],
        ["25", "27", {"lodger": "dead"}], ["27", "out", {}, "oneway"],
        ["19", "28", {}, "climb"], ["9", "4", {}, "climb"], ["19", "12", {}, "climb"], ["19", "8", {}, "climb"], ["12", "8", {}, "climb"], ["19", "20", {}, "climb"], ["8", "21", {}, "climb"], ["15", "6", {}, "climb"], ["1", "27", {}, "climb"]],
    "acts": [
        {"at": "6", "do": "lift the bar", "if": {"bar": "shut"}, "set": {"bar": "open"}},
        {"at": "21", "do": "lift the bar of the sluice house door", "if": {"door": "shut"}, "set": {"door": "open"}},
        {"at": "13", "do": "push the slab off the chimney", "if": {"slab": "shut"}, "set": {"slab": "open"}},
        {"at": "13", "do": "agree with Vant", "if": {"vant": "hiding"}, "set": {"vant": "friend"}},
        {"at": "13", "do": "kill Vant", "if": {"vant": ["hiding", "friend"]}, "set": {"vant": "dead"}},
        {"at": "21", "do": "beat the Keeper", "if": {"keeper": "guarding"}, "set": {"keeper": "beaten"}},
        {"at": "21", "do": "kill the Keeper", "if": {"keeper": "beaten"}, "set": {"keeper": "dead"}},
        {"at": "21", "do": "turn the wheel", "if": {"keeper": ["beaten", "dead"], "water": "running"}, "set": {"water": "turned"}},
        {"at": "25", "do": "kill the Lodger", "if": {"lodger": "alive", "water": "turned"}, "set": {"lodger": "dead"}}],
    "needed": ["beat the Keeper", "turn the wheel", "kill the Lodger"]}


def main():
    sys.path.insert(0, str(HERE.parents[4]))
    from tools.newworld import dungeon_plan
    levels, maps = [], []
    bs, joined = boxes()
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
        maps.append(f"**{lv['name']}** (floor {lv['z']} m)\n\n```text\n{text(lv)}\n```")
    (HERE / "plan.json").write_text(json.dumps({"dungeons": [PLAN | {"levels": levels, "boxes": bs, "open": joined}]}, indent=1) + "\n")
    (HERE / "grid.json").write_text(json.dumps({"levels": [
        {"name": lv["name"], "z": lv["z"], "rooms": [{"area": r[0], "z": f"{r[-1][0]} to {r[-1][1]}" if isinstance(r[-1], tuple) else r[-1], "squares": sorted(map(list, cells(r)))} for r in lv["rooms"]],
         "holes": lv["holes"], "water": lv["water"], "things": lv["marks"], "racks": [list(t) for t in RACKS] if i == 4 else []} for i, lv in enumerate(LEVELS)]}) + "\n")
    d = HERE / "design.md"
    if d.exists():
        a, b = "<!-- maps:start -->", "<!-- maps:end -->"
        t = d.read_text()
        d.write_text(t[:t.index(a) + len(a)] + "\n\n" + "\n\n".join(maps) + "\n\n" + t[t.index(b):])
    else:
        print("\n\n".join(maps))
    (HERE / "section.svg").write_text(section(bs))
    (HERE / "plan.svg").write_text(dungeon_plan.svg(PLAN | {"levels": levels}) + "\n")
    for what, li, p, q in [("reading room, stair to south door", 0, (20, -2), (20, 14)), ("round the edge of the bowl", 0, (20, 23), (19, 30)), ("desk hall, door to the chest", 0, (25, 19), (31, 26)), ("south door to the first niche", 0, (20, 14), (4, 45)), ("whole first level to the stair foot", 0, (20, -14), (30, 45)),
                           ("wall walk", 1, (31, 45), (33, 31)), ("fall hall, west to the cells door", 1, (34, 31), (54, 24)), ("cells to the stair foot", 1, (54, 24), (67, 45)), ("sluice house to the hall, by the door", 1, (45, 9), (50, 15)),
                           ("pipe walk", 2, (67, 46), (53, 44)), ("organ hall, door to the west door", 2, (53, 43), (30, 31)), ("organ hall, door to the stair down", 2, (53, 43), (35, 44)),
                           ("west door to the hoist", 2, (29, 31), (36, 3)), ("moult passage to the shoes", 2, (60, 33), (79, 33)), ("pool stair", 3, (49, 34), (49, 50)),
                           ("dive one", 3, (42, 63), (53, 63)), ("dive two", 3, (60, 56), (60, 27)), ("dive three", 3, (58, 13), (47, 13)), ("gate stair", 4, (68, 19), (81, 19)), ("shell road", 4, (83, 20), (83, -2)), ("tablet hall, west lane", 4, (85, -3), (84, -21)), ("the gallery", 4, (80, -21), (72, -39)), ("the stair down into the vault", 4, (71, -40), (52, -40)), ("bore", 4, (50, 15), (50, -10)),
                           ("vault, rain-mouth to rain-mouth, long way", 5, (46, -33), (70, -33)), ("the same, short way", 5, (46, -33), (46, -23)), ("vault, stair foot to the first rain-mouth", 5, (53, -39), (47, -34)), ("the old way up, lower half", 6, (28, -28), (24, -16)), ("the old way up, upper half", 7, (26, -15), (35, -26))]:
        m = walk(li, p, q)
        print(f"  {what}: {m} m" + (f"; creep {m / .67:.0f} s, walk {m / 1.14:.0f}, run {m / 5.29:.1f}, sprint {m / 7.14:.1f}" if m else ""))


if __name__ == "__main__":
    main()
