"""`python -m tools.places idles <place>... [--out DIR] [--write] [--rooms <space>,...]`: what the people of a built place have to do where they
stop - Skyrim's own idle markers, stood from the place's walking mesh and the real shapes of its things - and its point
sounds.

A person at a stop with a ring uses the idle markers inside the ring, and with none there only stands. Skyrim's towns
hold 1.5 markers a resident (life.FLOOR_IDLE; docs/research/skyrim/town-life.md, rule 33), each played at a thing:
measured over the 3,305 markers of the held source places, one that warms hands stands 98 to 231 units from its fire's
middle and one that looks goods over 71 to 118 from the piece's, both facing it (half within 10 degrees).

Where one stands is found, never tried and moved: the floor the arrival reaches (people_mesh's island) round each
thing is sampled, and a point is kept only when a body fits (CLEAR from the mesh's end), the thing's nearest surface at
a hand's height is within reach, nothing stands between, and it is APART from every spot a person already keeps to,
every door's arrival and every other marker. The best is the one whose thing is nearest a hand. The kinds are what the
space holds: a lit fire, a shelf, counter, stall or crate, a shrine, altar or Hist, a crop row; the open floor for
sweeping; a view over an open edge for looking far. No space has more than MOST of one kind.

Rows go to each space's `refs.jsonl` with the id `<place>.IDLE...`. `--write` stands them in the spaces that have none of this
tool's rows yet; a space that has them stays as it is unless `--rooms` asks for it, and its rows are then stood anew. The sounds are SOUNDS' (setting-things.md, Point
sounds): embers at a lit fire, a boat's lapping at a landing, an inn's bed, each a SOUN ref at its thing."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

STEP = 12.0
CELL = 4096.0      # a world cell's side
CLEAR = 6.0        # from the mesh's end, which itself lies a body's radius off every solid
APART = 80.0       # a body and its swing from the next person's spot
DOORWAY = 110.0    # nobody plays where people come in
WADE = 20.0        # nobody stands idle in water deeper than this (a paddy's is shallower)
MOST = 2           # of one kind in one room (outdoors: of one kind within one person's ring)
WAKES = {"work", "eat", "wander", "visit", "relax", "sandbox"}
HAND = (20.0, 130.0)

# kind: (base, the thing it plays at, how far its nearest surface is from the body, indoors or out)
THINGS = [
    ("warm", {"in": "Skyrim.esm:0E8644", "out": "Skyrim.esm:04240B"},
     re.compile(r"campfire|firepit|hearthfire|fireplace|fire(?!wood|fly|work)|brazier|cookingspit|cookingpot|cookfire", re.I), (28.0, 90.0)),
    ("pray", {"in": "Skyrim.esm:05EF7A", "out": "Skyrim.esm:05EF7A"},
     re.compile(r"shrine|altar|hist(?!shoot|sap|egg)", re.I), (30.0, 110.0)),
    ("browse", {"in": "Skyrim.esm:0A2BBF", "out": "Skyrim.esm:0A2BBF"},
     re.compile(r"stall|counter|shelf|shelves|market|display|cupboard|wardrobe|dresser|crate|barrel|cabinet|bookcase|rack(?!et)", re.I), (18.0, 48.0)),
    ("farm", {"out": "Skyrim.esm:08F17B"}, re.compile(r"saltrice|crop|paddy|wheat|cabbage|leek|potatoplant|gourd", re.I), (18.0, 70.0)),
]
OPEN = {"sweep": "Skyrim.esm:064106", "arms": "Skyrim.esm:101995", "look": "Skyrim.esm:016C95", "drink": "Skyrim.esm:097539",
        "read": "Skyrim.esm:07872B"}
SAYS = {"warm": "warms their hands at the {}", "pray": "prays before the {}", "browse": "looks over the {}",
        "farm": "works the {}", "sweep": "sweeps the open floor", "arms": "stands with folded arms and watches the {}",
        "look": "looks out over the open edge", "drink": "drinks standing among the guests", "read": "reads from a book in hand"}
# what a body does at a job, for a stop whose trade the THINGS above do not play: stood one by one with --labour
LABOUR = {"kneel": ("Skyrim.esm:10CD33", "kneels and works at the {} with both hands"),          # Riften's fishery hands
          "gather": ("Skyrim.esm:08B82C", "bends to the {} and lifts from it"),
          "farm": ("Skyrim.esm:08F17B", "hoes and bends to the {}"), "sweep": ("Skyrim.esm:064106", "sweeps the {}"),
          "chop": ("Skyrim.esm:08B832", "cuts at the {} with an axe"), "mine": ("Skyrim.esm:0613A6", "breaks the {} with a pickaxe"),
          "watch": ("Skyrim.esm:101995", "stands over the {} with folded arms")}
SOUNDS = {"embers": "Skyrim.esm:0355A4", "lap": None, "tavern in": None, "tavern out": None}
PER_KIND = 8          # a city of Skyrim holds 13 to 72 point sounds of all kinds (setting-things.md)
SOUND_EDID = {"lap": "AMBWaterBoatLapExteriorSmallLP", "tavern in": "AMBTavernInteriorA2DLP", "tavern out": "AMBTavernExteriorLP",
              "drip": "AMBDungeonCaveDripsA2DLP", "draught": "AMBDungeonFortWindRadius2DLP"}


def _name(P, r) -> str:
    b = P["bases"].get(r.get("base")) or {}
    return f"{b.get('edid') or ''} {Path(str(b.get('model') or '').replace(chr(92), '/')).stem}"


def _plain(P, r) -> str:
    b = P["bases"].get(r.get("base")) or {}
    return str(b.get("name") or b.get("edid") or "thing")


class Floor:
    """The floor of one space that the arrival reaches: points on it, and how far each is from where it ends."""
    water = None        # outdoors: the water's height at a point (x, y), or None where there is none

    def __init__(self, ctx, comp, home, space: str):
        from tools.places import reach as R
        self.navs = [n for n in ctx["navs"].values() if n.space in (space, f"ANP_{space}")]   # a room's cell is built as ANP_<room>
        self.space, self.R, self.cells = space, R, None
        self.tri, self.seg = [], []
        for n in self.navs:
            g = n._geom()
            at = [i for i in range(len(g[3])) if comp.get((n.fk, i)) == home]
            if at:
                self.tri.append(np.stack([g[0][at], g[1][at], g[2][at]], axis=1))
                self.seg.append(R._boundary(n))
        self.tri = np.concatenate(self.tri) if self.tri else np.zeros((0, 3, 3))
        self.seg = np.concatenate(self.seg) if self.seg else np.zeros((0, 6))

    def edge(self, p) -> np.ndarray:
        """The nearest point where the floor ends: the foot of the wall."""
        a, b, q = self.seg[:, :2], self.seg[:, 3:5], np.asarray(p[:2], float)
        k = np.clip(((q - a) * (b - a)).sum(1) / np.maximum(((b - a) ** 2).sum(1), 1e-6), 0, 1)
        at = a + (b - a) * k[:, None]
        return at[np.argmin(np.hypot(*(at - q).T))]

    def near(self, c, r: float) -> "Floor":
        """The part of this floor within r of a point (in plan): a city's whole floor is not read for each stop."""
        import copy
        f, c = copy.copy(self), np.asarray(c[:2], float)
        t = self.tri[:, :, :2]
        f.tri = self.tri[((t.min(axis=1) <= c + r) & (t.max(axis=1) >= c - r)).all(axis=1)] if len(t) else self.tri
        a, b = self.seg[:, :2], self.seg[:, 3:5]
        f.seg = self.seg[((np.minimum(a, b) <= c + r) & (np.maximum(a, b) >= c - r)).all(axis=1)] if len(a) else self.seg
        return f

    def points(self, lo, hi, z=None, dz=90.0) -> np.ndarray:
        """Points of the floor on a STEP grid inside a plan box (and near a level)."""
        t = self.tri
        if not len(t):
            return np.zeros((0, 3))
        a, b = t.min(axis=1), t.max(axis=1)
        on = (b[:, 0] >= lo[0]) & (a[:, 0] <= hi[0]) & (b[:, 1] >= lo[1]) & (a[:, 1] <= hi[1])
        if z is not None:
            on &= (b[:, 2] >= z - dz) & (a[:, 2] <= z + dz)
        out = []
        for A, B, C in t[on]:
            x0, y0 = np.floor(np.maximum(np.minimum(np.minimum(A, B), C)[:2], lo) / STEP)
            x1, y1 = np.ceil(np.minimum(np.maximum(np.maximum(A, B), C)[:2], hi) / STEP)
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) * STEP, np.arange(y0, y1 + 1) * STEP)
            g = np.stack([X.ravel(), Y.ravel()], axis=1)
            M = np.array([B[:2] - A[:2], C[:2] - A[:2]]).T
            if not len(g) or abs(np.linalg.det(M)) < 1e-6:
                continue
            uv = np.linalg.solve(M, (g - A[:2]).T).T
            uv = uv[(uv >= 0).all(axis=1) & (uv.sum(axis=1) <= 1)]
            if len(uv):
                out.append(A + uv[:, :1] * (B - A) + uv[:, 1:] * (C - A))
        p = np.concatenate(out) if out else np.zeros((0, 3))
        if self.water is not None and len(p):
            lie = [self.water(float(x), float(y)) for x, y, _ in p]
            p = p[[w is None or w - z <= WADE for w, z in zip(lie, p[:, 2])]]
        return p[[tuple(c) in self.cells for c in (p[:, :2] // CELL).astype(int).tolist()]] if self.cells and len(p) else p

    def clear(self, p) -> float:
        return self.R._clear(self.seg, p)


class Shapes:
    """The space's pieces as posed clouds, and what of them stands between a body and a thing."""
    def __init__(self, P, rows):
        from tools.places import shape, xform
        self.rows = [r for r in rows if r.get("pos") and (P["bases"].get(r["base"]) or {}).get("model")]
        self._c: dict = {}
        self.tree = None
        self.P, self.shape, self.xform = P, shape, xform

    def cloud(self, r) -> np.ndarray:
        k = r["id"]
        if k not in self._c:
            m = self.P["bases"][r["base"]]["model"]
            self._c[k] = self.shape.posed({"model": m, "m": self.xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale") or 1)}).P
        return self._c[k]

    def _tree(self):
        if self.tree is None:
            from scipy.spatial import cKDTree
            c = [(r["id"], self.cloud(r)) for r in self.rows]
            c = [(i, x) for i, x in c if len(x)]
            self.all = np.concatenate([x for _, x in c]) if c else np.zeros((1, 3))
            self.owner = [i for i, x in c for _ in range(len(x))] or [None]
            self.tree = cKDTree(self.all[:, :2])
        return self.tree

    def between(self, p, q, mine: str) -> bool:
        """Something other than the thing itself crosses the line from p to q at the height of a chest."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        d = q[:2] - p[:2]
        n = float(np.hypot(*d))
        if n < 1:
            return False
        for i in self._tree().query_ball_point((p[:2] + q[:2]) / 2, n / 2 + 9):
            c = self.all[i]
            if self.owner[i] != mine and p[2] + 55 < c[2] < p[2] + 100:
                t = float((c[:2] - p[:2]) @ d) / n
                if 4 < t < n - 10 and abs((c[0] - p[0]) * d[1] - (c[1] - p[1]) * d[0]) / n < 9:
                    return True
        return False


def _plays(P, base: str, r) -> bool:
    """Whether the life check too takes `r` for what this marker plays at (tools/places/life.py NEEDS)."""
    from tools.places import life
    mark = {"Skyrim.esm:0A2BBF": "BrowseIdleMarker", "Skyrim.esm:0E8644": "WarmHandsIdleMarker"}.get(base, "")
    return all(thing.search(life.edid(P, r)) for pat, thing, _, _ in life.NEEDS if mark and pat.search(mark))


def _facing(p, q) -> float:
    """The z turn (radians, clockwise from north) that looks from p to q."""
    return math.atan2(q[0] - p[0], q[1] - p[1])


def stops(folk: list[dict], refs: dict) -> dict[str, list[dict]]:
    """{space: [{who, pos, ring, kind}]} of every stop a waking person keeps with a ring to move in."""
    got: dict = {}
    for p in folk:
        for s in p.get("routine") or []:
            at = s.get("at") or {}
            if s.get("kind") not in WAKES:
                continue
            r = refs.get(at.get("ref"))
            pos = at.get("pos") or (r or {}).get("pos")
            got.setdefault(at.get("space"), []).append({"who": p["id"], "pos": pos, "ring": float(at.get("radius") or 0), "kind": s["kind"],
                                                         "role": p.get("role")})
    return got


def taken_spots(P, folk, refs) -> dict[str, list]:
    """Where bodies already stand: people's exact stops, the seats and beds, the doors' arrivals."""
    from tools.places import life
    from tools.places.draft import fires
    got: dict = {}
    for space, rows in stops(folk, refs).items():
        for s in rows:
            if s["pos"] and s["ring"] < life.ROAM:
                got.setdefault(space, []).append((s["pos"], APART))
    for r in P["refs"]:
        d = r.get("door") or {}
        if d.get("to_pos"):
            got.setdefault(d.get("to_space"), []).append((d["to_pos"], DOORWAY))
        if r.get("pos") and life.btype(P, r) in ("Furniture", "FURN"):
            got.setdefault(r["space"], []).append((r["pos"], 62.0))
        # out of doors nobody stands nearer a fire's stones than the draft check's own distance (fires.stand_faults)
        if r.get("pos") and r["space"] == "exterior" and r.get("kind") != "light" and fires.HEARTH.search(life.edid(P, r)):
            b = np.abs(np.asarray((P["bases"].get(r["base"]) or {}).get("bounds") or [[0] * 3], float))[:, :2].max()
            got.setdefault("exterior", []).append((r["pos"], fires.STAND_CLEAR + 2 + float(b) * float(r.get("scale") or 1)))
    return got


def _free(p, taken) -> bool:
    return all(math.dist(p[:2], t[:2]) >= a or abs(p[2] - t[2]) > 100 for t, a in taken)


def at_thing(P, floor: Floor, shapes: Shapes, r, reach, taken, near=None, fits=lambda s: True) -> dict | None:
    """The best free floor before a thing: {pos, face, gap}. `fits`: what else the spot has to pass."""
    from scipy.spatial import cKDTree
    c = shapes.cloud(r)
    if not len(c):
        return None
    lo, hi = c.min(axis=0), c.max(axis=0)
    pts = floor.points(lo[:2] - reach[1], hi[:2] + reach[1], float(lo[2]), 110.0)
    if near is not None and len(pts):
        pts = pts[np.hypot(*(pts[:, :2] - np.asarray(near["pos"][:2])).T) <= near["ring"]]
    got = []
    for z in {round(float(v) / 40) for v in pts[:, 2]} if len(pts) else ():
        at = pts[np.round(pts[:, 2] / 40) == z]
        h = c[(c[:, 2] > at[0, 2] + HAND[0]) & (c[:, 2] < at[0, 2] + HAND[1])]
        if not len(h):
            continue
        d, i = cKDTree(h[:, :2]).query(at[:, :2])
        for k in np.flatnonzero((d >= reach[0]) & (d <= reach[1])):
            got.append((abs(d[k] - (reach[0] + reach[1]) / 2.5), tuple(at[k]), tuple(h[i[k]])))
    got.sort(key=lambda g: (round(g[0]), g[1]))
    for _, p, q in got[:400]:
        if _free(p, taken) and floor.clear(p) >= CLEAR and not shapes.between(p, q, r["id"]) and fits(s := {"pos": p, "face": _facing(p, q)}):
            return s
    return None


def at_open(floor: Floor, taken, lo, hi, want: float, seed: str, look=None, edge=False, walls=None) -> dict | None:
    """A free point of open floor, the clearest within `want` of room; or, with `edge`, one at an open edge with the view
    beyond it empty."""
    pts = floor.points(np.asarray(lo, float), np.asarray(hi, float))
    if not len(pts):
        return None
    order = sorted(range(len(pts)), key=lambda i: hashlib.md5(f"{seed}{int(pts[i][0])},{int(pts[i][1])}".encode()).hexdigest())
    best = None
    for i in order[:500]:
        p = pts[i]
        if not _free(p, taken):
            continue
        c = floor.clear(p)
        if edge:
            if not 4 <= c <= 30:
                continue
            for a in range(0, 360, 30):
                u = np.array([math.sin(math.radians(a)), math.cos(math.radians(a))])
                if floor.clear(np.append(p[:2] + u * (c + 4), p[2])) > 6 or len(floor.points(p[:2] + u * 60 - 6, p[:2] + u * 60 + 6)):
                    continue
                if any(len(floor.points(p[:2] + u * s - 14, p[:2] + u * s + 14)) for s in (100, 160, 240, 400)):
                    continue
                from tools.places.people_mesh import _crosses
                if walls is not None and _crosses(walls, p[:2], p[:2] + u * 700):
                    continue
                return {"pos": tuple(p), "face": math.radians(a)}
            continue
        if best is None or min(c, want) > best[0]:
            best = (min(c, want), p)
            if c >= want:
                break
    if best is None or best[0] < min(20.0, want):
        return None
    p = best[1]
    q = look if look is not None else (np.asarray(lo) + np.asarray(hi)) / 2
    return {"pos": tuple(p), "face": _facing(p, q)}


def wanted(people: int) -> int:
    from tools.places import life
    return max(2, math.ceil(life.FLOOR_IDLE * people))


def room(P, ctx, comp, home, space: str, folk_here: int, taken: list, inn: bool) -> tuple[list[dict], int]:
    """The markers of one room: (rows' makings, how many were wanted)."""
    rows = [r for r in _live(P) if r["space"] == space]
    floor, shapes = Floor(ctx, comp, home, space), Shapes(P, rows)
    want = min(wanted(folk_here), 8)
    got: list = []
    if not len(floor.tri):
        return got, want
    lo, hi = floor.tri.min(axis=(0, 1))[:2], floor.tri.max(axis=(0, 1))[:2]
    taken = list(taken)

    def put(kind, base, spot, thing=""):
        if spot is None:
            return False
        got.append({"kind": kind, "base": base, "space": space, **spot, "thing": thing})
        taken.append((spot["pos"], APART))
        return True
    for kind, bases, words, reach in THINGS[:3]:
        n = 0
        for r in sorted(rows, key=lambda r: r["id"]):
            if n >= (1 if kind == "pray" else MOST) or len(got) >= want:
                break
            if words.search(_name(P, r)) and _plays(P, next(iter(bases.values())), r) and _lit(P, r) and put(kind, bases["in"], at_thing(P, floor, shapes, r, reach, taken), _plain(P, r)):
                n += 1
    books = sum(1 for r in rows if re.search("book", _name(P, r), re.I))
    turn = (["drink", "drink"] if inn else []) + (["read"] if books >= 4 else []) + ["sweep", "arms", "sweep"]
    for kind in turn:
        if len(got) >= want:
            break
        put(kind, OPEN[kind], at_open(floor, taken, lo, hi, 44.0, f"{space}{kind}"), "room")
    return got, want


def _live(P) -> list[dict]:
    from tools.places import life
    return [r for r in life._live(P["refs"]) if not str(r["id"]).split(".")[-1].startswith((*MINE, "SWARM"))]


def _lit(P, r) -> bool:
    from tools.places import life
    return life.btype(P, r) not in ("Light", "LIGH", "IdleMarker", "IDLM", "Sound", "SOUN")


def own_cells(pid: str, rows: list[dict]) -> set[tuple[int, int]]:
    """The world cells the place carries without this tool's rows. A person standing about never takes a place into a
    cell more: that cell's walking mesh would be the place's to write from then on, beside every neighbour's."""
    from tools.places import life
    f = life.PLACES / pid / "land.jsonl"
    land = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []
    return {(int(r["pos"][0] // CELL), int(r["pos"][1] // CELL)) for r in rows} | {tuple(r["cell"]) for r in land if r.get("cell")}


def outdoors(P, ctx, comp, home, here: list[dict], taken: list) -> tuple[list[dict], int]:
    """Markers inside the rings people keep outdoors: each ring gets two of its own kinds where it holds none yet."""
    from tools.places import shut_in
    rows = [r for r in _live(P) if r["space"] == "exterior" and r.get("pos")]
    from tools.places import check
    whole = Floor(ctx, comp, home, "exterior")
    whole.cells = own_cells(P["id"], rows)
    whole.water = check.built_ground(ctx).water
    solids = shut_in.solids(ctx)
    got: list = []
    taken = list(taken)
    rings: dict = {}
    for s in here:
        if s["pos"] and s["ring"] >= 128:
            rings.setdefault((round(s["pos"][0] / 64), round(s["pos"][1] / 64)), {**s, "n": set()})["n"].add(s["who"])
    want = 0
    for k in sorted(rings):
        s = rings[k]
        need = 2 + (len(s["n"]) > 2)
        want += need
        c, ring = np.asarray(s["pos"], float), min(s["ring"], 512.0)
        inside = [g for g in got if math.dist(g["pos"][:2], c[:2]) <= ring]
        near = [r for r in rows if math.dist(r["pos"][:2], c[:2]) <= ring + 200 and abs(r["pos"][2] - c[2]) < 300]
        shapes = Shapes(P, near)
        floor, walls = whole.near(c, ring + 600), None
        spot = {"pos": c, "ring": ring - 12}

        def put(kind, base, at, thing=""):
            if at is None or math.dist(at["pos"][:2], c[:2]) > ring or abs(at["pos"][2] - c[2]) > 220:
                return False
            g = {"kind": kind, "base": base, "space": "exterior", **at, "thing": thing}
            got.append(g)
            inside.append(g)
            taken.append((at["pos"], APART))
            return True
        for kind, bases, words, reach in THINGS:
            for r in sorted(near, key=lambda r: math.dist(r["pos"][:2], c[:2])):
                if len(inside) >= need or any(g["kind"] == kind for g in inside):
                    break
                if words.search(_name(P, r)) and _plays(P, next(iter(bases.values())), r) and _lit(P, r) and len(shapes.cloud(r)) < 200000:
                    put(kind, bases["out"], at_thing(P, floor, shapes, r, reach, taken, spot), _plain(P, r))
        for kind in ("look", "sweep", "arms"):
            if len(inside) >= need:
                break
            if any(g["kind"] == kind for g in inside):
                continue
            if walls is None:
                walls = shut_in.walls_near(solids, c, ring + 800)
            put(kind, OPEN[kind], at_open(floor, taken, c[:2] - ring, c[:2] + ring, 40.0, f"{k}{kind}", c[:2], kind == "look", walls), "street")
    return got, want


def sounds(P, ctx) -> list[dict]:
    """Point sounds at the things that make them: a landing's boats, an inn's bed, a lit fire outdoors."""
    from tools.places import life
    rows = _live(P)
    out, n = [], {}
    cat = _sound_bases()
    inns = {s["at"]["space"] for p in P["folk"] if p.get("role") == "innkeeper" for s in p["routine"] if s["kind"] == "work" and s.get("at")}

    def put(kind, base, r, dz, why):
        if base is None or n.get(kind, 0) >= PER_KIND or any(o["base"] == base and o["space"] == r["space"] and
                                                       math.dist(o["pos"][:2], r["pos"][:2]) < 1200 for o in out):
            return
        n[kind] = n.get(kind, 0) + 1
        out.append({"kind": kind, "base": base, "space": r["space"], "pos": (r["pos"][0], r["pos"][1], r["pos"][2] + dz), "face": 0.0, "why": why})
    heard = {(r["base"], r["space"]) for r in P["refs"] if life.btype(P, r) in ("Sound", "SOUN")
             and not str(r["id"]).split(".")[-1].startswith(MINE)}
    for r in sorted(rows, key=lambda r: r["id"]):
        if not r.get("pos") or not _lit(P, r):
            continue
        name = _name(P, r)
        if r["space"] == "exterior" and re.search(r"boat(?!shoe)|canoe|(?<!c)raft(?!shoe)|coaster|barge|jetty|landing|quay|dock", name, re.I) and abs(r["pos"][2]) < 160:
            put("lap", cat.get("lap"), r, 0.0, "water lapping at the " + _plain(P, r))
        elif re.search(r"fxfirewithembers|brazier|campfire|cookfire|hearthfire", name, re.I) and (SOUNDS["embers"], r["space"]) not in heard:
            put("embers", SOUNDS["embers"], r, 10.0, "embers in the fire")
        d = r.get("door") or {}
        if d.get("to_space") in inns and r["space"] == "exterior":
            put("tavern out", cat.get("tavern out"), r, 60.0, "the inn heard at its street door")
    for s in sorted({r["space"] for r in rows if re.search(r"cavern|cave|cellar|crypt|grotto|roomofhands", str(r["space"]), re.I)}):
        rr = [r["pos"] for r in rows if r["space"] == s and r.get("pos")]
        put("drip", cat.get("drip"), {"space": s, "pos": [float(v) for v in np.mean(rr, axis=0)]}, 100.0, "water dripping from the roof")
    for s in sorted({r["space"] for r in rows if re.search(r"gaol|vault|tower|dungeon|oubliette|keep$", str(r["space"]), re.I)}):
        rr = [r["pos"] for r in rows if r["space"] == s and r.get("pos")]
        put("draught", cat.get("draught"), {"space": s, "pos": [float(v) for v in np.mean(rr, axis=0)]}, 100.0, "wind in the old stone")
    for s in sorted(inns):
        rr = [r for r in rows if r["space"] == s and r.get("pos") and life.btype(P, r) in ("Furniture", "FURN")]
        if rr:
            c = np.mean([r["pos"] for r in rr], axis=0)
            put("tavern in", cat.get("tavern in"), {"space": s, "pos": [float(v) for v in c]}, 60.0, "the inn's own murmur")
    if ctx is not None and not n.get("lap"):   # no boat or landing: the water's edge nearest where people stop
        from tools.places import check
        ground = check.built_ground(ctx)
        spots = {tuple(round(v / 512) for v in s["at"]["pos"][:2]): s["at"]["pos"] for p in P["folk"] for s in p.get("routine") or []
                 if (s.get("at") or {}).get("space") == "exterior" and s["at"].get("pos")}
        for _, at in sorted(spots.items())[:40]:
            edge = bank(ground, at)
            if edge is not None and n.get("lap", 0) < 2:
                put("lap", cat.get("lap"), {"space": "exterior", "pos": edge}, 0.0, "water lapping at the bank")
    return out


def bank(ground, at, far: float = 1400.0) -> list | None:
    """The nearest standing water to a spot, at its surface; None with none within `far`, or only far below or above it."""
    for d in np.arange(64.0, far, 64.0):
        for a in range(0, 360, 15):
            x, y = at[0] + d * math.sin(math.radians(a)), at[1] + d * math.cos(math.radians(a))
            z = ground.water(x, y)
            if z is not None and ground.wet(x, y, 8.0) and abs(z - at[2]) < 500:
                return [float(x), float(y), float(z)]
    return None


MINE = ("IDLE", "SOUND")      # a day spawner (SWARM...) is the builder's own choice for the place: never laid or taken here
def _sound_bases() -> dict:
    """{kind: base} of the vanilla markers, their ids read from the game's own records by editor id."""
    from tools.argonia_world import esm
    from tools.places.extract import find_plugin, search_dirs
    from tools.places.stock.records import place_key
    want = {v: k for k, v in SOUND_EDID.items()}
    return {want[r.edid]: place_key(r.key) for r in esm.Plugin.read(find_plugin("Skyrim.esm", search_dirs()), {"SOUN"}).records() if r.edid in want}


def rows_of(pid: str, made: list[dict], what: str) -> list[dict]:
    out, used = [], set()
    for m in made:
        at = f"{m['space']}|{m['base']}|{round(m['pos'][0] / 4)}|{round(m['pos'][1] / 4)}"
        key = hashlib.md5(at.encode()).hexdigest()[:10].upper()
        if key in used:     # the same spot of another floor: its height tells it apart
            key = hashlib.md5(f"{at}|{round(m['pos'][2] / 4)}".encode()).hexdigest()[:10].upper()
        used.add(key)
        why = m.get("why") or f"someone here {SAYS[m['kind']].format(m['thing'].lower() if m['thing'] in ('room', 'street') else m['thing'])}"
        out.append({"space": m["space"], "row": {
            "id": m.get("id") or f"{pid}.{what}{key}", "base": m["base"], "kind": "sound" if what == "SOUND" else "marker",
            "pos": [round(float(v), 1) for v in m["pos"]], "rot": [0.0, 0.0, round(float(m["face"]) % math.tau, 4)], "scale": 1.0,
            "layer": "place", "flags": [], "seat": m.get("seat") or {"mode": "free", "dz": 0.0}, "why": why, "tier": "AGENT_INVENTED"}})
    return out


def make(pid: str, ctx) -> tuple[list[dict], list[str]]:
    from tools.places import check as C, life, people_mesh
    P = life.load(pid)
    comp = C.components(ctx["navs"], C.door_pairs(ctx))
    home = people_mesh.arrival_island(ctx, comp)
    refs = {r["id"]: r for r in P["refs"]}
    where, taken = stops(P["folk"], refs), taken_spots(P, P["folk"], refs)
    ground = C.built_ground(ctx)
    for s in where.get("exterior", []):                  # a stop outdoors written with no height stands on the ground
        if s["pos"] is not None and len(s["pos"]) == 2:
            s["pos"] = [*s["pos"], ground.height(*s["pos"]) or 0.0]
    inns = {s["at"]["space"] for p in P["folk"] if p.get("role") == "innkeeper" for s in p["routine"] if s["kind"] == "work" and s.get("at")}
    made, said = [], []
    for space, here in sorted((k, v) for k, v in where.items() if k):
        folk = {s["who"] for s in here if s["ring"] >= 128 or space != "exterior"}
        if not folk:
            continue
        got, want = outdoors(P, ctx, comp, home, here, taken.get(space, [])) if space == "exterior" else \
            room(P, ctx, comp, home, space, len(folk), taken.get(space, []), space in inns)
        made += got
        kinds = ", ".join(f"{k} {sum(g['kind'] == k for g in got)}" for k in dict.fromkeys(g["kind"] for g in got))
        said.append(f"  {space}: {len(folk)} people, {len(got)} of {want}: {kinds or 'none stood: no free floor'}")
    return rows_of(pid, made, "IDLE") + rows_of(pid, sounds(P, ctx), "SOUND"), said


def island_at(ctx, comp, space: str, pos, home):
    """The mesh island a stop itself stands on (a ship's deck is one of its own), `home` where no floor is under it."""
    best = (90.0, home)
    for n in ctx["navs"].values():
        if n.space in (space, f"ANP_{space}"):
            for i, (a, b, c) in enumerate(zip(*n._geom()[:3])):
                m = (np.asarray(a) + b + c) / 3
                d = math.dist(m, pos)
                if d < best[0]:
                    best = (d, comp.get((n.fk, i), home))
    return best[1]


def usable(pid: str, space: str, base: str):
    """Whether a piece of furniture can be used at a spot by the room's own judge (use_space.faults: a way in to it, floor under its feet)."""
    from tools.places import use_space, xform
    from tools.places.draft.io import catalogue_bases
    from tools.places.look.scene import Scene
    b = catalogue_bases({base})[base]
    there = [q for q in Scene(pid, None, space=space).pieces if q.get("base") != base]
    return lambda s: not use_space.faults({"id": "labour", "kind": "furniture", "edid": b.get("edid"), "model": b["model"], "base": base,
                                           "m": xform.matrix(list(s["pos"]), [0.0, 0.0, s["face"]], 1.0)}, there)


def labour(pid: str, ctx, asks: list[list[str]]) -> tuple[list[dict], list[str]]:
    """One labour marker inside the ring of one stop each: an ask is the person's id, the hour the stop starts, the kind, and the
    thing: an id of the stop's space to face (`<id>|<what it is called>`), or plain words for what lies about them. The row says whom it is `for`. The floor is found as every marker's is: free,
    clear of the mesh's end, nearest the thing; what plays idleness in the same ring is told, for the ring to leave out."""
    from tools.places import check as C, life, people_mesh
    P = life.load(pid)
    comp = C.components(ctx["navs"], C.door_pairs(ctx))
    home = people_mesh.arrival_island(ctx, comp)
    refs = {r["id"]: r for r in P["refs"]}
    ground = C.built_ground(ctx)
    made, said = [], []
    for who, start, kind, thing in asks:
        thing, _, called = thing.partition("|")
        p = next(x for x in P["folk"] if x["id"] == who)
        s = next(x for x in p["routine"] if x["start"] == int(start))
        at = s["at"]
        space, ring = at["space"], float(at["radius"])
        # a stop that has the whole room for its ring is taken round the thing the person works at
        pos = list(at.get("pos") or refs[at.get("ref") or thing]["pos"])
        if len(pos) == 2:
            pos.append(ground.height(*pos) or 0.0)
        mine = [t for t in taken_spots(P, [x for x in P["folk"] if x is not p], refs).get(space, [])]
        mine += [(r["pos"], APART) for r in life._live(P["refs"]) if r["space"] == space and life.btype(P, r) in ("IdleMarker", "IDLM")
                 and r.get("pos") and ".LABOUR" not in r["id"]]
        mine += [(m["pos"], APART) for m in made if m["space"] == space]
        floor = Floor(ctx, comp, island_at(ctx, comp, space, pos, home), space)
        r = refs.get(thing)
        if space == "exterior":
            floor.water = lambda x, y: ground.water(x, y) if ground.wet(x, y, 0.0) else None
        rows = [x for x in _live(P) if x["space"] == space and x.get("pos") and math.dist(x["pos"][:2], pos[:2]) < ring + 1200]
        spot, fits = None, usable(pid, space, LABOUR[kind][0]) if kind == "mine" else lambda s: True      # a pickaxe's marker is furniture
        if r is not None and (P["bases"].get(r["base"]) or {}).get("model"):
            spot = at_thing(P, floor.near(pos, ring + 200), Shapes(P, rows), r, (14.0, 90.0), mine, {"pos": pos, "ring": ring - 4}, fits)
        if spot is None:
            pts = floor.near(pos, ring + 200).points(np.asarray(pos[:2]) - ring, np.asarray(pos[:2]) + ring, pos[2], 120.0)
            pts = [q for q in pts if math.dist(q[:2], pos[:2]) <= ring - 4 and _free(q, mine) and floor.clear(q) >= CLEAR]
            to = r["pos"] if r is not None else pos
            pts.sort(key=lambda q: (round(math.dist(q[:2], to[:2]) / 12), tuple(q)))
            if kind == "mine":     # the rock is the wall: he looks at it, the floor he came over behind him
                turns = [k * math.pi / 8 for k in (0, 1, -1, 2, -2)]
                spot = next((s for q in pts for t in turns if fits(s := {"pos": tuple(q), "face": (_facing(q, floor.edge(q)) + t) % math.tau})), None)
            elif pts:
                spot = {"pos": tuple(pts[0]), "face": _facing(pts[0], to) if math.dist(pts[0][:2], to[:2]) > 8 else 0.0}
        if spot is None:
            said.append(f"  {p['name']} {start}: no free floor in the ring of {ring:.0f}")
            continue
        if space == "exterior" and 0 < (ground.height(*spot["pos"][:2]) or spot["pos"][2]) - spot["pos"][2] < 60:     # the mesh cuts under a slope
            spot["pos"] = (*spot["pos"][:2], ground.height(*spot["pos"][:2]))
        base, says = LABOUR[kind]
        told = called or (_plain(P, r) if r is not None else thing)
        made.append({"kind": kind, "base": base, "space": space, **spot, "thing": told, "why": f"{p['name']} {says.format(told)}", "for": p["id"],
                     "id": f"{pid}.LABOUR{hashlib.md5(f'{p["id"]}{start}{kind}{len(made)}'.encode()).hexdigest()[:8].upper()}"})
        idle = [x["id"].split(".")[-1] for x in life._live(P["refs"]) if x["space"] == space and x.get("base") == OPEN["arms"] and x.get("pos")
                and math.dist(x["pos"][:2], pos[:2]) <= ring]
        said.append(f"  {p['name']} {start}: {kind} at {[round(float(v)) for v in spot['pos']]}, {math.dist(spot['pos'][:2], pos[:2]):.0f} from the stop"
                    + (f"; folded arms in the same ring: {', '.join(idle)}" if idle else ""))
    out = rows_of(pid, made, "LABOUR")
    for r, m in zip(out, made):
        r["row"].update({"kind": "furniture" if m["kind"] == "mine" else "marker", "for": m["for"]})
    return out, said


def write_labour(pdir: Path, rows: list[dict]) -> None:
    """The labour markers added to their spaces' rows: nothing else of them changes."""
    from tools.places import hands
    for space in {r["space"] for r in rows}:
        f = pdir / "spaces" / space / "refs.jsonl"
        new = [r["row"] for r in rows if r["space"] == space]
        old = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        hands.write_rows(f, [r for r in old if r["id"] not in {n["id"] for n in new}] + new)


def write(pdir: Path, rows: list[dict], again: set[str] = frozenset()) -> None:
    """The rows put into the spaces that have none of this tool's yet, and into those asked for (`again`)."""
    from tools.places import hands
    by: dict = {}
    for r in rows:
        by.setdefault(r["space"], []).append(r["row"])
    for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        old = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        kept = [r for r in old if not str(r["id"]).split(".")[-1].startswith(MINE)]
        if len(kept) < len(old) and f.parent.name not in again:
            continue
        new = kept + by.get(f.parent.name, [])
        if new != old:
            hands.write_rows(f, new)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places idles", description=__doc__.split("\n\n")[0])
    ap.add_argument("places", nargs="+")
    ap.add_argument("--out")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--rooms", default="", help="the spaces whose markers and sounds are stood anew (exterior for the streets)")
    ap.add_argument("--labour", action="append", nargs=4, default=[], metavar=("PERSON", "START", "KIND", "THING"),
                    help=f"a marker of work ({', '.join(LABOUR)}) in the ring of one person's stop, facing a thing of its space")
    o = ap.parse_args(argv)
    from tools.places import check as C, life, reach as R
    shared: dict = {}
    for pid in o.places:
        out, said = R.built_out(pid, Path(o.out) if o.out else None, C.B.OUT)
        if out is None:
            print(f"idles: {said}")
            return 2
        if o.labour:
            rows, lines = labour(pid, C.load(pid, out, shared), o.labour)
            print("\n".join(lines))
            if o.write:
                write_labour(life.PLACES / pid, rows)
            continue
        rows, lines = make(pid, C.load(pid, out, shared))
        n = [sum(r["row"]["kind"] == k for r in rows) for k in ("marker", "sound")]
        folk = sum(1 for x in (life.PLACES / pid / "people.jsonl").read_text().splitlines() if x.strip() and '"role":"guard"' not in x)
        print(f"{pid}: {n[0]} idle markers for {folk} residents (Skyrim's measure {math.ceil(life.FLOOR_IDLE * folk)}), {n[1]} point sounds")
        print("\n".join(lines))
        if o.write:
            write(life.PLACES / pid, rows, set(filter(None, o.rooms.split(","))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
