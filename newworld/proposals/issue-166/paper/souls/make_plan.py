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


THROAT = (40, 14, 8, 14)
LEVELS = [
    {"name": "Outside and the first level, the drip", "z": -6, "rooms": [
        ["1", 12, -32, 22, 18, 0], ["2", 19, -14, 3, 12, "0 to -6"], ["3", "oval", 21, 6, 10, 8, -6], ["3a", 31, 5, 4, 2, -6],
        ["6", 35, -3, 10, 12, -6], ["4a", 20, 14, 2, 4, -6], ["4", 18, 18, 6, 4, -6], ["4b", 6, 19, 12, 2, -6], ["4c", 6, 21, 2, 19, -6],
        ["4d", 20, 22, 2, 1, -6], ["4h", "oval", 21, 27, 4, 4, -6], ["4e", 24, 19, 4, 2, -6], ["4g", 28, 16, 12, 12, -6], ["5", 3, 40, 10, 10, -7],
        ["5a", 13, 44, 18, 3, "-7 to -18"]],
     "holes": [(36, -1, 3, 3)], "water": [(28, -32, 6, 6)],
     "marks": [["bed", 16, -18, "the warden's mat"], ["work", 31, -27, "under the leaning bank: where you come out"], ["foe", 14, 9, "spider in the web"], ["foe", 16, 0, "spider in the web"], ["foe", 28, 4, "spider in the web"],
               ["foe", 40, 6, "spider"], ["foe", 43, 0, "spider"], ["foe", 37, 25, "spider in the funnel"],
               ["trap", 6, 30, "swinging stone"], ["trap", 21, 27, "rotten floor"], ["trap", 28, 45, "slimed tread"], ["trap", 39, 25, "cord from the lid to twenty bronze plates"],
               ["prize", 38, 26, "chest: lamp oil, lantern"], ["prize", 20, 30, "a bag on the far side"], ["work", 37, -2, "hoist"], ["work", 32, 6, "bar, this side of the door"], ["key", 4, 45, "first niche: four rattles"]]},
    {"name": "The second level, the fall", "z": -18, "rooms": [
        ["7", 31, 30, 3, 17, -18], ["7a", 28, 38, 3, 3, -18], ["8", 34, 14, 20, 20, -18], ["9", 15, 22, 12, 12, -22], ["9a", 27, 30, 4, 2, -18],
        ["10", 54, 23, 12, 3, -18], ["10a", 56, 18, 4, 4, -18], ["10b", 61, 18, 4, 4, -18], ["10c", 56, 27, 4, 4, -18], ["10d", 61, 27, 4, 4, -18],
        *[[n, x, y, 1, 1, -18] for n, x, y in (("10ad", 57, 22), ("10bd", 62, 22), ("10cd", 57, 26), ("10dd", 62, 26))],
        ["10s", 66, 23, 3, 23, "-18 to -32"], ["21", 39, 4, 10, 9, -18], ["21a", 40, 13, 8, 1, -18], ["28", 46, 34, 5, 9, -18]],
     "holes": [THROAT, (43, 10, 2, 2), (29, 39, 1, 1)], "water": [],
     "marks": [*[["foe", 34, 16 + 2 * i, "drowned, one of six in a line"] for i in range(6)], ["foe", 38, 15, "drowned, alone"], ["foe", 31, 44, "drowned, in the wall walk"],
               ["hid", 17, 24, "drowned, lying in the water"], ["hid", 24, 31, "drowned, lying in the water"], ["hid", 18, 33, "drowned, lying in the water"],
               ["foe", 58, 29, "Merrit Orle"], ["foe", 59, 28, "Dagh"], ["hid", 57, 20, "Tem, behind the door"], ["prize", 63, 19, "strongbox"], ["key", 64, 30, "second niche: three rattles"],
               ["trap", 59, 24, "a cord across the way"], ["foe", 46, 8, "the Keeper"], ["work", 44, 6, "the wheel, on its post"], ["work", 48, 34, "the clay patch the Old Listener breaks"]]},
    {"name": "The third level, the hum", "z": -32, "rooms": [
        ["11", 52, 46, 17, 3, -32], ["11a", 52, 44, 3, 2, -32], ["12", 30, 28, 30, 16, -32], ["13", 24, 38, 6, 5, -25], ["15a", 27, 1, 3, 32, -32],
        ["15b", 30, 1, 1, 3, -32], ["15", 31, -4, 10, 10, -32], ["14", 60, 32, 16, 3, -32], ["14a", 76, 30, 6, 7, -32], ["12s", 34, 44, 3, 18, "-32 to -44"], ["shaft", *THROAT, "open"]],
     "holes": [THROAT], "water": [],
     "marks": [["foe", 40, 36, "runner in the west quiet patch"], ["foe", 49, 33, "runner in the middle quiet patch"], ["foe", 55, 39, "runner in the east quiet patch"],
               ["hid", 68, 34, "runner under the skins"], ["hid", 29, 40, "Vant, seven metres up"], ["bed", 25, 41, "the hidden bed"], ["work", 28, 39, "slab at the top of the chimney"],
               ["key", 80, 33, "third niche: the Orma Shoes"], ["trap", 79, 34, "the shoes stop the pipe"], ["work", 37, 1, "hoist"]]},
    {"name": "The fourth level, under water", "z": -44, "rooms": [
        ["16", 31, 62, 10, 8, -44], ["16a", 41, 64, 10, 3, -49], ["17", 51, 58, 8, 10, -44], ["17a", 53, 30, 4, 28, -49], ["19", 38, 12, 15, 22, -52],
        ["20", 43, 10, 2, 2, "-45 to -18"], ["18a", 59, 62, 10, 3, -49], ["18", 69, 58, 10, 12, -44], ["22", 79, 63, 18, 3, "-44 to -56"]],
     "holes": [], "water": [(41, 64, 10, 3), (53, 30, 4, 28), (38, 12, 15, 22), (59, 62, 10, 3)],
     "marks": [["foe", 46, 65, "slaughterfish"], ["foe", 54, 38, "slaughterfish"], ["foe", 55, 52, "slaughterfish"], ["foe", 64, 63, "slaughterfish"],
               ["hid", 50, 65, "the crocodile under the edge"], ["trap", 62, 63, "root curtain"], ["trap", 66, 63, "root curtain"], ["key", 75, 58, "fourth niche: three rattles"],
               ["work", 78, 64, "the water gate"]]},
    {"name": "The fifth level, the silence", "z": -56, "rooms": [
        ["23", 97, 26, 4, 40, -56], ["24", 86, 6, 26, 20, -56], ["24a", 96, -30, 3, 36, "-56 to -60"], ["24b", 82, -30, 14, 3, -60],
        ["25", "oval", 58, -28, 24, 18, -60], ["27", 29, -30, 5, 4, -60], ["28v", 56, -10, 5, 5, -60]],
     "holes": [], "water": [],
     "marks": [["hid", 97, 56, "empty hole"], ["hid", 100, 46, "sitter in a hole"], ["hid", 97, 36, "empty hole"], ["trap", 98, 46, "break in the kerb"],
               ["work", 98, 64, "ringing stone"], ["foe", 98, 12, "sitter inside the hollow shelves"],
               ["trap", 98, -12, "fifth niche"], ["foe", 42, -28, "the Old Listener, its head in the west ring"], ["work", 40, -26, "ringing stone by the west ring"], ["work", 76, -30, "ringing stone by the east ring"],
               ["work", 58, -44, "ringing stone"], ["work", 64, -13, "ringing stone"], ["work", 34, -28, "the clay it breaks as it dies"], ["work", 58, -8, "the mouth of its bore"],
               ["prize", 32, -30, "the Conclave's chest"], ["prize", 32, -27, "Vant's pack"], ["prize", 30, -27, "three tablets"]]},
    {"name": "The old way up", "z": -60, "rooms": [
        ["b1", 0, 0, 14, 4, "-60 to -52"], ["b2", 14, 0, 4, 16, "-51 to -43"], ["b3", 0, 16, 18, 4, "-42 to -32"], ["b4", 0, 20, 3, 11, "-31 to -25"], ["b5", 0, 31, 19, 3, "-24 to -13"], ["b6", 17, 24, 2, 7, "-12 to -9"], ["b7", 6, 24, 11, 2, "-8 to -3"]],
     "holes": [], "water": [], "marks": [["work", 7, 24, "the crust of dry clay"]]},
]
RACKS = [(98, 8, 2, 14), (92, 8, 2, 14), (104, 14, 2, 10)]           # the tablet hall: three metres high
LOW = [(56, -40, 4, 1), (56, -17, 4, 1), (50, -34, 1, 4), (50, -26, 1, 4), (66, -34, 1, 4), (66, -26, 1, 4)]   # the vault: 1.2 m high


def cells(r):
    return oval(*r[2:6]) if r[1] == "oval" else {(x, y) for x in range(r[1], r[1] + r[3]) for y in range(r[2], r[2] + r[4])}


def rect(t):
    return {(x, y) for x in range(t[0], t[0] + t[2]) for y in range(t[1], t[1] + t[3])}


SIGN = {"foe": "E", "hid": "H", "trap": "T", "work": "W", "key": "N", "prize": "P", "bed": "B"}


def grid(lv, last):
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
    for t in (RACKS + LOW if last else []):
        for c in rect(t):
            g[c] = "=" 
    for k, x, y, _ in lv["marks"]:
        assert (x, y) in g, (lv["name"], k, x, y)
        g[(x, y)] = SIGN[k]
    wall = {(x + i, y + j) for x, y in g for i in (-1, 0, 1) for j in (-1, 0, 1)} - set(g)
    return g, wall


def text(lv, last):
    g, wall = grid(lv, last)
    xs, ys = [c[0] for c in wall], [c[1] for c in wall]
    x0, x1 = min(xs), max(xs)
    out = ["      " + "".join(str(abs(x) // 10 % 10) if x % 10 == 0 else " " for x in range(x0, x1 + 1)) + f"   (first column x = {x0})"]
    for y in range(min(ys), max(ys) + 1):
        out.append(f"{y:>4}  " + "".join(g.get((x, y), "#" if (x, y) in wall else " ") for x in range(x0, x1 + 1)).rstrip())
    return "\n".join(out)


def walk(li, a, b):
    """Metres on foot from square a to square b of one level, diagonals counted, holes shut."""
    g, _ = grid(LEVELS[li], li == 4)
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
    "state": {"water": "running", "bar": "shut", "slab": "shut", "keeper": "guarding", "listener": "alive", "vant": "hiding"},
    "links": [
        ["1", "2", {}], ["2", "3", {}], ["3", "4", {}], ["4", "5", {}], ["5", "7", {}], ["3", "6", {"bar": "open"}], ["6", "15", {}],
        ["4", "9", {}, "oneway"], ["9", "7", {}], ["7", "8", {}], ["8", "10", {}], ["10", "11", {}], ["11", "12", {}],
        ["12", "13", {}], ["13", "7", {"slab": "open"}], ["12", "14", {}], ["12", "15", {}], ["12", "16", {}],
        ["8", "19", {}, "oneway"], ["12", "19", {}, "oneway"], ["21", "19", {}, "oneway"], ["16", "17", {}], ["17", "18", {}], ["17", "19", {}],
        ["19", "20", {}], ["20", "21", {}], ["21", "8", T], ["18", "22", T], ["22", "23", {}], ["23", "24", {}], ["24", "25", {}],
        ["25", "27", {"listener": "dead"}], ["27", "out", {}, "oneway"],
        ["9", "4", {}, "climb"], ["19", "12", {}, "climb"], ["19", "8", {}, "climb"], ["12", "8", {}, "climb"], ["15", "6", {"bar": "shut"}, "climb"], ["1", "27", {}, "climb"], ["8", "25", T, "climb"], ["25", "8", T, "climb"]],
    "acts": [
        {"at": "6", "do": "lift the bar", "if": {"bar": "shut"}, "set": {"bar": "open"}},
        {"at": "13", "do": "push the slab off the chimney", "if": {"slab": "shut"}, "set": {"slab": "open"}},
        {"at": "13", "do": "agree with Vant", "if": {"vant": "hiding"}, "set": {"vant": "friend"}},
        {"at": "13", "do": "kill Vant", "if": {"vant": ["hiding", "friend"]}, "set": {"vant": "dead"}},
        {"at": "21", "do": "beat the Keeper", "if": {"keeper": "guarding"}, "set": {"keeper": "beaten"}},
        {"at": "21", "do": "kill the Keeper", "if": {"keeper": "beaten"}, "set": {"keeper": "dead"}},
        {"at": "21", "do": "turn the wheel", "if": {"keeper": ["beaten", "dead"], "water": "running"}, "set": {"water": "turned"}},
        {"at": "25", "do": "kill the Old Listener", "if": {"listener": "alive"}, "set": {"listener": "dead"}}],
    "needed": ["beat the Keeper", "turn the wheel", "kill the Old Listener"]}


def main():
    sys.path.insert(0, str(HERE.parents[4]))
    from tools.newworld import dungeon_plan
    levels, maps = [], []
    for i, lv in enumerate(LEVELS):
        g, _ = grid(lv, i == 4)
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
        maps.append(f"**{lv['name']}** (floor {lv['z']} m)\n\n```text\n{text(lv, i == 4)}\n```")
    (HERE / "plan.json").write_text(json.dumps({"dungeons": [PLAN | {"levels": levels}]}, indent=1) + "\n")
    (HERE / "grid.json").write_text(json.dumps({"levels": [
        {"name": lv["name"], "z": lv["z"], "rooms": [{"area": r[0], "z": r[-1], "squares": sorted(map(list, cells(r)))} for r in lv["rooms"]],
         "holes": lv["holes"], "water": lv["water"], "things": lv["marks"], "racks": [list(t) for t in RACKS + LOW] if i == 4 else []} for i, lv in enumerate(LEVELS)]}) + "\n")
    d = HERE / "design.md"
    if d.exists():
        a, b = "<!-- maps:start -->", "<!-- maps:end -->"
        t = d.read_text()
        d.write_text(t[:t.index(a) + len(a)] + "\n\n" + "\n\n".join(maps) + "\n\n" + t[t.index(b):])
    else:
        print("\n\n".join(maps))
    (HERE / "plan.svg").write_text(dungeon_plan.svg(PLAN | {"levels": levels}) + "\n")
    for what, li, p, q in [("reading room, stair to south door", 0, (20, -2), (20, 14)), ("round the edge of the bowl", 0, (21, 22), (20, 30)), ("desk hall, door to the chest", 0, (28, 19), (37, 26)), ("south door to the first niche", 0, (20, 14), (4, 45)), ("whole first level to the stair foot", 0, (20, -14), (30, 45)),
                           ("wall walk", 1, (31, 45), (33, 31)), ("fall hall, west to the cells door", 1, (34, 31), (54, 24)), ("cells to the stair foot", 1, (54, 24), (67, 45)),
                           ("pipe walk", 2, (67, 46), (53, 44)), ("organ hall, door to the west door", 2, (53, 43), (30, 31)), ("organ hall, door to the stair down", 2, (53, 43), (35, 44)),
                           ("west door to the hoist", 2, (29, 31), (36, 3)), ("moult passage to the shoes", 2, (60, 33), (79, 33)), ("first landing to the pool", 3, (35, 62), (50, 30)),
                           ("second landing to the gate", 3, (58, 63), (78, 64)), ("shell road", 4, (98, 65), (98, 26)), ("tablet hall", 4, (98, 25), (97, 6)), ("quiet walk", 4, (97, 5), (82, -28)), ("vault, door to the west ring", 4, (82, -29), (42, -29)), ("vault, ring to ring", 4, (74, -29), (43, -29)),
                           ("the old way up", 5, (0, 1), (8, 24)), ("sluice house to the hall's cells door", 1, (48, 11), (48, 5)), ("pool to the second landing", 3, (50, 32), (54, 57)), ("second landing to the third", 3, (58, 63), (70, 63))]:
        m = walk(li, p, q)
        print(f"  {what}: {m} m" + (f"; creep {m / .67:.0f} s, walk {m / 1.14:.0f}, run {m / 5.29:.1f}, sprint {m / 7.14:.1f}" if m else ""))


if __name__ == "__main__":
    main()
