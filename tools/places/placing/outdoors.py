"""An outdoor space read as the placing tool reads a room: the same Scene, the same Space, so the sets, the solver
and the bodies are the ones indoors.

A space is said by the kit's own names and by its use, never by a position:

    {"space": "fish court", "zones": ["Fish court"], "use": "market", "holder": "...", "palette": "...", "things": [...]}

Its fabric is the land and every built piece, cut to the space and a margin round it. What stands loose in it (a
tree, a rock, a thing of ours) is a piece. What the ground is, cell by cell, is read from what is truly underfoot
and from the kit's own survey (layout_site.Site: its streets, walks, door grounds, drains and seats, each with the
clearance the kit keeps):

    bed        a yard's or court's paving, a quay's apron, open earth: a thing may stand here
    pavement   a street's section beside its cartway: a thing may stand here while a clear way stays past it
    kept       a cartway, a walk, a door's ground, a stoop, a stair, a cover, and all outside the space
    water      the ground is under the water's surface there

The features a set asks to be near are read from the same ground: `way in`, `door`, `pitch`, `water edge`, `house
wall`, `seam`, `cover`, `tree`.
"""
from __future__ import annotations

import gzip
import hashlib
import inspect
import json
import math
import os
import pickle
import re
from pathlib import Path

import numpy as np

from . import fast
from . import survey as survey_mod
from .body import Body
from .geom import Rays, in_parts
from .scene import UNITS, Piece, Scene
from .space import Kept

MARGIN = 4.0             # how far past the space its surroundings are read
UP, DOWN = 4.6, 4.0      # how far over and under its ground
BACK = 2.9            # behind a stall, to the middle of its seller's working ground (skyrim_markets.json, "behind")
BODY = 0.3            # from the middle of a person to what stands beside them
RING = 48             # units a seller moves about their spot: Skyrim's stall sellers sit at a marker or keep within 100 of it
BUYER = 2.0           # the least open ground before a stall, so its buyers stand there
YARD = 10.0           # how far behind a zone its own yard may reach
EDGE = 2.5            # and at its other sides
SIDE = 5.5            # how far past its cartway a street's own ground reaches: its pavement and an arcade behind that
READ = "1"               # raised when `gather` takes its fabric another way: every space is then read again
PART = 24.0              # the longest side of a part surveyed at once
STOREY = 2.5         # m between two floors: a space over or under another by this has its own ground
MERGED = re.compile(r"^(Fixed|Watch|Delta|Arena)")       # laid ground in one model with its steps, kerbs or walls: known by its shape alone (an arena's sand lies in one with its seats)
FALL = 0.06             # the kit's own: a stall or a cart tolerates a 6% fall (ground_dress)
CLEAR = 0.6              # half the clear way a pavement keeps past what stands on it (1.2 m)
WALLED = 1.2             # m a draft's outline of a street or space ends short of the walls about it
SPOT = 64 / UNITS        # m about where a person stands or walks that nothing new takes
PERSON = 0.46            # half a person's own width
BED, PAVEMENT, KEPT, WATER, NONE = 1, 2, 3, 4, 0
WORDS = {BED: "bed", PAVEMENT: "pavement", KEPT: "kept", WATER: "water", NONE: "no ground"}


def clip(tri: np.ndarray, own: np.ndarray, lo, hi) -> tuple[np.ndarray, np.ndarray]:
    """The triangles cut to a box, each cut part still on its own triangle's plane, with its owner."""
    for ax in range(3):
        for sign, at in ((1.0, lo[ax]), (-1.0, hi[ax])):
            if not len(tri):
                return tri, own
            d = (tri[:, :, ax] - at) * sign          # inside where it is not under nought
            n = (d >= 0).sum(1)
            keep, one, two = n == 3, n == 1, n == 2
            parts, owners = [tri[keep]], [own[keep]]
            for sel, lone_in in ((one, True), (two, False)):
                if not sel.any():
                    continue
                t, e = tri[sel], d[sel]
                k = np.argmax((e >= 0) if lone_in else (e < 0), axis=1)     # the corner alone on its side
                r = np.arange(len(t))
                a, b, c = t[r, k], t[r, (k + 1) % 3], t[r, (k + 2) % 3]
                da, db, dc = e[r, k], e[r, (k + 1) % 3], e[r, (k + 2) % 3]
                ab = a + (b - a) * (da / (da - db))[:, None]
                ac = a + (c - a) * (da / (da - dc))[:, None]
                if lone_in:
                    parts.append(np.stack((a, ab, ac), 1))
                    owners.append(own[sel])
                else:
                    parts += [np.stack((ab, b, c), 1), np.stack((ab, c, ac), 1)]
                    owners += [own[sel]] * 2
            tri, own = np.concatenate(parts), np.concatenate(owners)
    return tri, own


class Stored:
    """A space's cut fabric and its survey, held on disk until a built piece in it, its outline or the code that
    reads it changes: a space read again after a change of its dressing opens no built model."""

    def __init__(self, place: str, row: dict, sc, origin, lo, hi, area):
        refs = sc.refs if isinstance(sc.refs, dict) else {r["id"]: r for r in sc.refs}
        h = hashlib.sha1()
        h.update(Path(survey_mod.__file__).read_bytes())
        h.update("".join([READ, *map(inspect.getsource, (clip, about, stem))]).encode())
        h.update(repr((place, np.round(origin, 2).tolist(), area.wkt, np.round(lo, 2).tolist(), np.round(hi, 2).tolist())).encode())
        from tools.places import assets
        for p in sorted((p for p in sc.pieces if p.get("m") is not None and p.get("model")
                         and (p.get("kit") or (refs.get(p["id"]) or {}).get("kit"))
                         and not FX.search(str(p.get("edid") or ""))), key=lambda p: p["id"]):
            M = np.asarray(p["m"], float)
            at = (M[:3, 3] - origin) / UNITS
            if (at >= lo - 34).all() and (at <= hi + 34).all():
                f = p.get("file") and Path(p["file"]).stat()
                info = dict(glb=f.st_size, tris=f.st_mtime_ns) if f else assets.mesh_info(str(p["model"]).lower())
                h.update(f"{p['id']}|{info.get('glb')}|{info.get('tris')}|{np.round(M, 3).tolist()}".encode())
        for x in np.linspace(lo[0], hi[0], 12):
            for y in np.linspace(lo[1], hi[1], 12):
                h.update(repr(sc.ground.height(float(x * UNITS + origin[0]), float(y * UNITS + origin[1]))).encode())
        slug = re.sub(r"[^a-z0-9]+", "-", str(row.get("space") or "space").lower()).strip("-")
        self.dir = Path.home() / ".argonia" / "cache" / "placing" / "outdoors" / place / slug
        self.key = h.hexdigest()[:16]

    def read(self, what: str):
        f = self.dir / f"{what}-{self.key}.pickle"
        if (z := f.with_suffix(".pickle.gz")).exists():
            with gzip.open(z, "rb") as h:
                return pickle.load(h)
        return pickle.loads(f.read_bytes()) if f.exists() else None

    def write(self, what: str, value) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        for old in self.dir.glob(f"{what}-*.pickle*"):       # one reading a space: the last one stands for no space now
            old.unlink()
        tmp = self.dir / f"{what}-{self.key}.{os.getpid()}.part"
        with gzip.open(tmp, "wb", compresslevel=1) as h:     # a survey is 243 MB plain, 29 MB so, in 3 s: 90 spaces took 7.5 GB
            pickle.dump(value, h, protocol=5)
        tmp.replace(self.dir / f"{what}-{self.key}.pickle.gz")


class KeptGround(Kept):
    """All the ground nothing may stand on, as one kept thing: a thing's own outline looked up on the cells."""

    def __init__(self, ground: "Ground"):
        super().__init__("the ground kept free", "ground", np.zeros(3), np.zeros(3))
        self.ground, self.shape, self.words = ground, True, None

    def near(self, lo, hi) -> bool:
        return True

    def holds_body(self, body, at, yaw: float) -> int:
        """How many of the outline's own points stand on ground that is kept, for the shape turned `yaw` there."""
        g = self.ground
        xy = outline_points(body)
        c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        ij = np.floor((xy @ np.array([[c, n], [-n, c]]) + np.asarray(at[:2]) - g.lo) / g.cell).astype(int)
        inside = ((ij >= 0) & (ij < g.kind.shape)).all(1)
        q = ij[inside]
        k = g.kind[q[:, 0], q[:, 1]]
        bad = (k == KEPT) | (k == WATER)
        foot = np.floor((np.asarray(body.feet, float)[:, :2] @ np.array([[c, n], [-n, c]]) + np.asarray(at[:2]) - g.lo) / g.cell).astype(int)
        foot = foot[((foot >= 0) & (foot < g.kind.shape)).all(1)]
        fi, fj = foot[:, 0], foot[:, 1]
        off = foot[(g.kind[fi, fj] == NONE) & ~g.graze()[fi, fj]]     # no ground at all: only its feet need some, for its belly may lean over a plinth
        n = int(bad.sum()) + int((~inside).sum()) + len(off)
        if n and len(at) > 2 and len(q):
            z = g.z[q[:, 0], q[:, 1]]
            up = at[2] + body.lo[2] - (float(np.nanmedian(z)) if np.isfinite(z).any() else 0.0)
            if up > 2.2 or up > 0.5 and not (bad & (k != NONE)).any():      # it hangs over the ground, or over a stall and no way
                return 0
        if n:
            what = g.names[int(np.bincount(g.name[q[bad, 0], q[bad, 1]]).argmax())] if bad.any() else "outside the space"
            self.words = f"on {what}"
        return n


    def refuses(self, body, spots: np.ndarray, yaws: np.ndarray) -> list:
        """What it would stand on at each of many spots [(x, y)] with its turn there, "" where it may stand: `holds_body`'s
        answer and its words, asked of all of them at once."""
        g, out = self.ground, [""] * len(spots)
        plan, feet = outline_points(body), np.asarray(body.feet, float)[:, :2]
        nx, ny = g.kind.shape
        kind, name, graze = g.kind.ravel(), g.name.ravel(), g.graze().ravel()
        most = max(1, 2_000_000 // max(len(plan), 1))
        for yaw in np.unique(yaws):
            c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            turn, all_ = np.array([[c, n], [-n, c]]), np.flatnonzero(yaws == yaw)

            def cells(p, which):
                q = np.floor(((p @ turn)[None] + spots[which][:, None] - g.lo) / g.cell).astype(int)
                here = (q[..., 0] >= 0) & (q[..., 0] < nx) & (q[..., 1] >= 0) & (q[..., 1] < ny)
                return np.where(here, q[..., 0] * ny + q[..., 1], 0), here
            for a in range(0, len(all_), most):
                which = all_[a:a + most]
                q, here = cells(plan, which)
                k = kind[q]
                bad = here & ((k == KEPT) | (k == WATER))
                f, there = cells(feet, which)
                off = there & (kind[f] == NONE) & ~graze[f]
                for i in np.flatnonzero(bad.any(1) | ~here.all(1) | off.any(1)):
                    out[which[i]] = "on " + (g.names[int(np.bincount(name[q[i, bad[i]]]).argmax())] if bad[i].any() else "outside the space")
        return out


def outline_points(body) -> np.ndarray:
    """The plan of a shape's lower two metres (what a walker would meet), as points a few centimetres apart in its
    own frame: measured once, turned and moved for every place it is asked about."""
    got = getattr(body, "_outline", None)
    if got is None:
        p = fast.points(np.asarray(body.tris, "f"), 0.04)
        p = p[p[:, 2] < body.lo[2] + 1.9]
        got = body._outline = (fast.cells(np.floor(p[:, :2] / 0.04).astype(int)) + 0.5) * 0.04
    return got


class Ground:
    """What is underfoot over a space, on the survey's own cells."""
    _graze = None

    def graze(self) -> np.ndarray:
        """The cells a wall or a post runs through at the edge of ground a thing may stand on: no floor is read in them, and a jar
        set against that wall reaches into half of one. What stands in the wall itself is its triangles' to say."""
        if self._graze is None:
            ok = np.pad((self.kind == BED) | (self.kind == PAVEMENT), 1)
            self._graze = (self.kind == NONE) & (ok[:-2, 1:-1] | ok[2:, 1:-1] | ok[1:-1, :-2] | ok[1:-1, 2:])
        return self._graze

    def __init__(self, lo, shape, cell):
        self.lo, self.cell = np.asarray(lo, float), cell
        self.kind = np.zeros(shape, np.uint8)
        self.z = np.full(shape, np.nan)
        self.name = np.zeros(shape, np.int32)
        self.names = ["outside the space"]

    def call(self, word: str) -> int:
        if word not in self.names:
            self.names.append(word)
        return self.names.index(word)

    def level(self, xy) -> float:
        ij = np.floor((np.asarray(xy, float) - self.lo) / self.cell).astype(int)
        ij = ij[((ij >= 0) & (ij < self.kind.shape)).all(1)]
        z = self.z[ij[:, 0], ij[:, 1]] if len(ij) else np.array([np.nan])
        return float(np.nanmedian(z)) if np.isfinite(z).any() else -1e9

    def centres(self, m) -> np.ndarray:
        ij = np.argwhere(m)
        return np.column_stack((self.lo + (ij + 0.5) * self.cell, self.z[m]))


def about(tri: np.ndarray, own: np.ndarray, area, reach: float) -> tuple[np.ndarray, np.ndarray]:
    """Only the triangles within `reach` of the space's own shape: a lane that bends reads no house past its walls."""
    import shapely as sh
    c = tri.mean(1)
    big = np.ptp(tri[:, :, :2], axis=1).max(1) > 1.0
    keep = big | sh.contains_xy(area.buffer(reach), c[:, 0], c[:, 1])
    if big.any():       # a long face stays only where its own box comes near
        a = area.buffer(reach)
        lo, hi = tri[big][:, :, :2].min(1), tri[big][:, :, :2].max(1)
        keep[np.flatnonzero(big)] = sh.intersects(sh.box(lo[:, 0], lo[:, 1], hi[:, 0], hi[:, 1]), a)
    return tri[keep], own[keep]


def stem(p: dict) -> str:
    return re.split(r"[\\/]", str(p.get("model") or ""))[-1].rsplit(".", 1)[0]


def role_of(name: str, prefix: str) -> str:
    """The kit's own word for a built piece: its stem less the city's prefix and the hash of a merged copy."""
    return re.sub(r"_[0-9a-f]{6,}$", "", name[len(prefix):]) if name.startswith(prefix) else name


class Zones(dict):
    """The kit's zones by name, and `roads`: its streets, each {line, width}, in the kit's metres."""
    roads: dict = {}


def zones_of(site_dir: Path) -> Zones:
    got = Zones({z["name"]: z for z in json.loads((site_dir / "survey" / "spaces.json").read_text())["zones"]})
    got.roads = streets_in(site_dir)
    return got


def streets_in(site_dir: Path) -> dict:
    """The city's streets: {name: {line [[x, y, z]], width of the cartway}}. The kit's `land.width` says how wide each is."""
    from . import scene as scene_mod
    lines = json.loads((site_dir / "survey" / "district.json").read_text())["roads"]
    scene_mod.kit(site_dir)
    from land import width
    return {k: dict(line=[[float(v) for v in p[:3]] for p in line], width=float(width(k))) for k, line in lines.items()}


def stretch(road: dict, a: float, b: float, side: float):
    """The street from `a` to `b` metres along it, out to `side` past its cartway: its two pavements and what opens on
    them, the space under an arcade among them."""
    import shapely as sh
    from shapely.ops import substring
    line = substring(sh.LineString([p[:2] for p in road["line"]]), a, b)
    return line.buffer(road["width"] / 2 + side, cap_style="flat", join_style="mitre", mitre_limit=2.0)


def walked_by(site_dir: Path, area, step: float = 1.5) -> np.ndarray:
    """Points of the kit's own streets and walks in the space, at their own height: where its people surely stand."""
    import shapely as sh
    lines = list(json.loads((site_dir / "survey" / "district.json").read_text())["roads"].values()) \
        + list(json.loads((site_dir / "survey" / "walks.json").read_text()).values())
    out = []
    for line in lines:
        for a, b in zip(line[:-1], line[1:]):
            a, b = np.asarray(a[:3], float), np.asarray(b[:3], float)
            n = max(1, int(np.linalg.norm(b - a) / step))
            out += [a + (b - a) * i / n for i in range(n + 1)]
    out = np.array(out)
    near = area.buffer(MARGIN - 1.0)
    return out[sh.contains_xy(near, out[:, 0], out[:, 1])]


def yard(zone, roads: list):
    """A zone with the ground that goes on behind it, away from the street that passes, as far as YARD (a wall is no
    walked ground, so the reading stops there by itself), and EDGE of it at its other sides. Never past the street."""
    import shapely as sh
    from shapely import affinity
    lines = []
    for r in roads:
        q = np.asarray([p[:2] for p in r], float)
        if len(q) > 1:           # a street that ends by it bounds it still: drawn on past its end
            a, b = q[0] - q[1], q[-1] - q[-2]
            q = np.vstack((q[0] + a / max(np.linalg.norm(a), 1e-9) * 2 * YARD, q, q[-1] + b / max(np.linalg.norm(b), 1e-9) * 2 * YARD))
            lines.append(sh.LineString(q))
    wide = zone.buffer(EDGE, join_style="mitre")
    if not lines:
        return wide
    c = zone.centroid
    near = min(lines, key=lambda q: q.distance(c))
    foot = near.interpolate(near.project(c))
    d = np.array([c.x - foot.x, c.y - foot.y])
    d /= max(np.linalg.norm(d), 1e-9)
    wide = sh.union_all([wide, *(affinity.translate(zone, *(d * k)) for k in np.arange(0.5, YARD + 0.1, 0.5))]).buffer(0.3).buffer(-0.3)
    left = wide.difference(sh.union_all([q.buffer(0.05) for q in lines]))
    return max(getattr(left, "geoms", [left]), key=lambda q: q.intersection(zone).area)


def posts_of(sp, placed: dict, things: list, origin) -> list:
    """Where each holder of a stall stands to sell, from the stall as it was placed: behind its counter on the ground
    there, facing across it. [{who, stall, pos (the world's), heading}]: a person's work and meals at the stall are kept
    there. A stall the kit or a hand built may be sold from either side: its seller has the shut side at their back."""
    out = []
    built = {r["role"] for r in sp.scene.programme["reserves"] if r.get("built")}
    for t in things:
        p = placed.get(t["id"])
        if p is None or not t.get("holder") or t.get("role") != "market stall":
            continue
        lo, hi, turn = float(p.body.lo[1]), float(p.body.hi[1]), 0.0
        if t.get("fills") in built:
            before, behind = open_before(sp.fab_rays, [p.at], p.yaw, (p.body.size[0], hi - lo))[0]
            if before < behind:
                hi, turn = -lo, 180.0
        way = -1.0 if turn else 1.0
        for back in np.arange(hi * 0.65, hi + 1.0, 0.05):          # the first ground behind the counter a body's width clear
            q = np.asarray(p.world([0.0, way * float(back), 0.0]))
            edge = np.asarray(p.world([0.0, way * (float(back) - 1.0), 0.0])) - q      # and off the counter itself, so that the walk reaches it
            if p.rays().cast(np.array([[*q[:2], q[2] + h] for h in (0.5, 0.75, 1.0)]), edge / np.linalg.norm(edge), 1.0)[0].min() < BODY:
                continue
            ring = [[0.0, 0.0], *([0.25 * math.cos(k * math.pi / 4), 0.25 * math.sin(k * math.pi / 4)] for k in range(8))]
            o = np.array([[q[0] + x, q[1] + y, q[2] + 0.35] for x, y in ring])
            if not np.isfinite(p.rays().cast(o, (0.0, 0.0, 1.0), 1.5)[0]).any():
                break
        out.append(dict(who=t["holder"], stall=t["id"], heading=round(-(p.yaw + turn + 180.0) % 360, 1),
                        pos=[round(float(q[0]) * UNITS + float(origin[0]), 1), round(float(q[1]) * UNITS + float(origin[1]), 1),
                             round(sp.ground.level(np.asarray(q)[None, :2]) * UNITS + float(origin[2]), 1)]))
    return out


def stand(place: str, posts: list) -> list:
    """Those people's work spot, and every stop of their day that was at it, moved to where their stall now is: behind
    its counter, facing who buys, and kept there (a wide ring lets the game stand them in the street before it)."""
    f = Path(__file__).parents[3] / "newworld" / "places" / place / "people.jsonl"
    want = {p["who"]: dict(pos=p["pos"], radius=RING, facing=p["heading"]) for p in posts}
    lines, moved = f.read_text().splitlines(keepends=True), []
    for n, line in enumerate(lines):
        row = json.loads(line) if line.strip() else {}
        work = row.get("work") or {}
        if row.get("id") in want and work.get("space") == "exterior" and any(work.get(k) != v for k, v in want[row["id"]].items()):
            old = work["pos"]
            for at in [work, *(r["at"] for r in row.get("routine") or [])]:
                if at.get("pos") == old:
                    at.update(want[row["id"]])
            lines[n] = json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
            moved.append(row["name"])
    if moved:
        f.write_text("".join(lines))
    return moved


def outline_of(row: dict, zones: dict):
    """The space's own ground in the kit's metres: its zones, and any outline it gives for ground no zone names."""
    import shapely as sh
    parts = []
    for n in row.get("zones") or []:
        if n not in zones:
            raise SystemExit(f"outdoors: no zone '{n}': {', '.join(sorted(zones))}")
        parts.append(sh.geometry.shape(zones[n]["geometry"]).buffer(0))
    parts += [sh.Polygon(o) for o in row.get("outlines_kit") or []]
    if row.get("street"):
        if row["street"] not in zones.roads:
            raise SystemExit(f"outdoors: no street '{row['street']}': {', '.join(sorted(zones.roads))}")
        road = zones.roads[row["street"]]
        g = stretch(road, *(row.get("between") or (0.0, 1e4)), SIDE)
        line = sh.LineString([p[:2] for p in road["line"]])
        far = np.r_[0.0, np.cumsum([math.dist(a[:2], b[:2]) for a, b in zip(road["line"], road["line"][1:])])]

        def level(z) -> bool:           # a yard nine metres under a high street has none of the street's pavement
            it = sh.geometry.shape(z["geometry"]).buffer(0).intersection(g)
            return not it.is_empty and abs(z["centre"][2] - np.interp(line.project(it.centroid), far, [p[2] for p in road["line"]])) < STOREY
        g = g.difference(sh.union_all([sh.geometry.shape(z["geometry"]).buffer(0.3) for z in zones.values() if level(z)]))    # a zone's ground is its own row's
        parts += [q for q in getattr(g, "geoms", [g]) if q.distance(line) < 0.5]
    if not parts:
        raise SystemExit(f"outdoors: the space '{row.get('space')}' names no zone")
    g = sh.union_all(parts).buffer(0.4).buffer(-0.4)
    for gap in (1.0, 2.0, 3.0, 4.5):      # the two sides of a lane or a street with its way between them are one space
        if g.geom_type != "Polygon" and not row.get("apart"):
            g = g.buffer(gap, join_style="mitre").buffer(-gap, join_style="mitre")
    return g if g.geom_type == "Polygon" else max(g.geoms, key=lambda q: q.area) if not row.get("apart") else g


def with_fronts(lay: dict, place: str) -> dict:
    """The description with the fronts of its houses, where it asks for them (fronts.py), and the goods it is short of (goods.py)."""
    from . import goods
    if not lay.get("fronts") or lay.get("draft"):       # a builder's own list says what each of its doors has outside
        return goods.add(lay, place)
    from tools.places import layout

    from . import compose, fronts
    homes = homes_in(lay, place, layout.kit_site(place))
    homes.sort(key=lambda h: (h[1][0] + h[1][1], h[0]))       # along the lane, so that neighbours come one after another
    return goods.add(fronts.add(lay, place, list(dict.fromkeys(r for r, _ in homes)), compose.sets()), place)


def homes_in(row: dict, place: str, site: dict) -> list:
    """[(room, its door in the world)]: the houses whose doors open on the space."""
    import shapely as sh

    from . import fronts
    work, p0 = Path(site["dir"]), np.asarray(site["project"], float)
    zones = zones_of(work)
    area = outline_of(row, zones).buffer(3.2)
    z = [zones[n]["centre"][2] for n in row.get("zones") or []]
    if row.get("street"):
        z = [p[2] for p in zones.roads[row["street"]]["line"]]
    out = [(r, p, (np.array(p) - p0) / UNITS) for r, p in fronts.doors_of(place, work)]
    ground = {n: sh.geometry.shape(v["geometry"]) for n, v in zones.items()}

    def its(q):        # a house at the meeting of two spaces is dressed once, with the one its door is nearest to
        if row.get("street"):          # a zone's houses are the zone's; what is left opens on the street
            return min(v.distance(sh.Point(q[:2])) for v in ground.values()) > 3.2 if ground else True
        return min(ground, key=lambda n: (round(ground[n].distance(sh.Point(q[:2])), 2), n)) in (row.get("zones") or [])
    return [(r, p) for r, p, q in out if area.contains(sh.Point(q[:2])) and r not in (row.get("not_fronts") or []) and its(q)
            and (not z or min(abs(q[2] - v) for v in z) < 2.5)]


def draft_of(place: str, row: dict | None = None):
    """The city's draft, where our world does not hold the place yet, or the one the description says it is read from."""
    from . import drafted
    if (row or {}).get("draft"):
        return drafted.Draft(Path(row["draft"]))
    if (Path(__file__).parents[3] / "newworld" / "places" / place / "place.json").exists():
        return None
    root = drafted.folder(place)
    return drafted.Draft(root) if root else None


def with_frames(lay: dict, place: str) -> tuple[dict, dict]:
    """The description with each stall the kit built standing as the thing its goods are laid on (`fills` the built
    stall, no piece of ours), and those stalls' shapes, cut out of the built pieces they are part of."""
    from . import drafted
    draft = draft_of(place, lay)
    asked = {t.get("fills") for t in lay.get("things") or [] if isinstance(t, dict)}
    if not draft or lay.get("standing"):
        return _standing(lay, place, asked)
    site = draft.site(draft.rows(lay.get("zones") or []), (0.0, 0.0), 0.0)
    built = {r["role"]: r for r, _ in site.reserves() if r["built"] and r["role"] in asked}
    found: dict = {k: [] for k in built}
    for p in draft.look().pieces if built else ():
        t = drafted.tris_of(p["file"])
        M = np.asarray(p["m"], float)
        q = ((np.asarray(t, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3] - draft.project) / UNITS).reshape(-1, 3, 3)
        lo, hi = q.min((0, 1)), q.max((0, 1))
        for role, r in built.items():
            c = np.array(r["position"][:2])
            if (lo[:2] < c + 3).all() and (hi[:2] > c - 3).all():
                found[role].append(drafted.frame_of(q, r)[1])
    shapes, things = {}, []
    for role, parts in found.items():
        if not sum(map(len, parts)):
            raise SystemExit(f"outdoors: nothing is built at '{role}' of '{lay.get('space')}', which the draft says stands there")
        shapes[(f"built:{role}", None)] = Body.measure(role, np.concatenate(parts))
    for t in lay.get("things") or []:
        role = t.get("fills") if isinstance(t, dict) else None
        things.append(dict(t, base=f"built:{role}", built=True) if role in built else t)
    return dict(lay, things=things), shapes


def _standing(lay: dict, place: str, asked: set) -> tuple[dict, dict]:
    """The same for a city taken in: `standing` says which placed piece each such stall is ({role: ref id})."""
    from tools.places.look import outline
    from tools.places.look.scene import Scene as Look
    want = {k: v for k, v in (lay.get("standing") or {}).items() if k in asked}
    if not want:
        return lay, {}
    sc = Look(place, None, space="exterior")
    by = {p["id"]: p for p in [*sc.pieces, *sc.world]}
    shapes = {}
    for role, i in want.items():
        if i not in by:
            raise SystemExit(f"outdoors: '{role}' of '{lay.get('space')}' is said to be {i}, and nothing of that id stands there")
        shapes[(f"built:{role}", None)] = Body.measure(role, np.asarray(outline.model_tris(by[i]["model"]), float).reshape(-1, 3, 3) / UNITS)
    return dict(lay, things=[dict(t, base=f"built:{t['fills']}", built=True) if isinstance(t, dict) and t.get("fills") in want else t
                             for t in lay.get("things") or []]), shapes


USED = re.compile(r"stall|counter", re.I)


def used(base: str) -> bool:
    """Whether the run itself stands somebody at such a thing (a stall and its seller): only then may the thing be placed again over the
    spot. Every other person's spot is kept clear whatever stands near it: a second run put blocks on a mason beside his own bench."""
    from tools.places.draft_bundle import catalogue
    return bool(USED.search(str((catalogue().get(base) or {}).get("edid"))))


def spots_of(people: list, refs) -> np.ndarray:
    """Where the place's people stand and walk out of doors, in the world's units: each stop of a day, a work place or a
    patrol, and each spot marked for whoever idles there."""
    out = [r["pos"] for r in refs if ".IDLE" in r["id"] and r.get("kind") == "marker" and not r.get("removed")]

    def walk(v):
        if isinstance(v, dict):
            if v.get("space") == "exterior" and v.get("pos"):
                out.append(v["pos"])
            for q in v.values():
                walk(q)
        elif isinstance(v, list):
            for q in v:
                walk(q)
    walk(people)
    return np.unique(np.asarray(out, float).reshape(-1, 3), axis=0)


def gather(place: str, row: dict, ops=None, without=(), look=None) -> Scene:
    """The space `row` says, as it stands. `look`: the place's scene already read, where many spaces are filled."""
    import shapely as sh
    from shapely import affinity

    from tools.places import interiors, layout, layout_site
    from tools.places.look import outline
    from tools.places.look.scene import Scene as Look

    from . import drafted
    from . import scene as scene_mod
    draft = draft_of(place, row)
    if draft:                    # drafted by its kit, not yet taken in: read from its own folder
        rows = draft.rows(row.get("zones") or [])
        work, project = draft.root.parent, draft.project
        area_kit = sh.union_all([*(draft.zone(r) for r in rows), *(sh.box(*draft.m([*b[:2], 0])[:2], *draft.m([*b[2:], 0])[:2]) for b in row.get("ground") or [])])
        area_kit = area_kit.buffer(0.4).buffer(-0.4).buffer(WALLED, join_style="mitre", mitre_limit=2.0)       # up to the walls: a draft's outline is its way, a pace short of them
    else:
        site = layout.kit_site(place)
        if site is None or not site["dir"]:
            raise SystemExit(f"outdoors: {place} has neither a kit survey nor a draft with spaces.json on this machine")
        work, project = Path(site["dir"]), np.asarray(site["project"], float)
        area_kit = outline_of(row, zones_of(work))
        if row.get("fronts"):       # a street of house fronts goes up to each of its houses' own walls
            from .fronts import REACH
            doors = [(np.array(p) - project) / UNITS for _r, p in homes_in(row, place, site)]
            area_kit = sh.union_all([area_kit, *(sh.Point(q[:2]).buffer(REACH) for q in doors)]).buffer(0.5).buffer(-0.5)
            area_kit = max(getattr(area_kit, "geoms", [area_kit]), key=lambda q: q.area)
        if row.get("ground") == "the yard about it":
            area_kit = yard(area_kit, list(json.loads((work / "survey" / "district.json").read_text())["roads"].values()))
    x0, y0, x1, y1 = area_kit.bounds
    mid = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    world = project[:2] + mid * UNITS
    if draft:
        sc = look or (Look(place, ops or None, space="exterior") if row.get("draft") else draft.look())     # its spaces read from the draft, its pieces as they are taken in
        zones = []
        trod = draft.trod(rows)
        heights = [float(draft.m([0, 0, r["ground"]])[2]) for r in rows]
    else:
        sc = look or scene_mod.look_of(place, "exterior", ops)          # the one reading of the city a run makes
        trod = walked_by(work, area_kit)
        zones = [z["centre"] for n, z in zones_of(work).items() if n in (row.get("zones") or [])]
        heights = [z[2] for z in zones] or [p[2] for p in trod]
        if row.get("level") is not None:       # said, in the kit's metres, where nothing of the kit's names the height
            heights = [float(row["level"])]
        if not heights:             # no zone and no walk: the ground of the kit's own stall the space is made round
            by = {p["id"]: p for p in [*sc.pieces, *sc.world]}
            heights = [(float(by[i]["m"][2][3]) - project[2]) / UNITS for i in (row.get("standing") or {}).values() if i in by]
    if not heights:
        raise SystemExit(f"outdoors: no zone, street or walk of the kit runs in '{row.get('space')}': its height is unknown")
    z0 = float(np.median(heights))
    origin = np.array([world[0], world[1], project[2] + z0 * UNITS])
    lo = np.array([x0 - mid[0] - MARGIN, y0 - mid[1] - MARGIN, -DOWN])
    hi = np.array([x1 - mid[0] + MARGIN, y1 - mid[1] + MARGIN, UP])
    area = affinity.translate(area_kit, -mid[0], -mid[1])

    gone = set(without)
    refs = sc.refs if isinstance(sc.refs, dict) else {r["id"]: r for r in sc.refs}
    tris, owner, owners, pieces, doors, unread, near = [], [], [], [], [], [], []

    def take(t, name):
        t = np.asarray(t, float).reshape(-1, 3, 3)
        keep = ((t.max(1) >= lo) & (t.min(1) <= hi)).all(1)
        if keep.any():
            tris.append(t[keep])
            owner.append(np.full(int(keep.sum()), len(owners), np.int32))
            owners.append(name)
    store = Stored(place, row, sc, origin, lo, hi, area_kit)
    held = store.read("fabric")
    wide = (np.concatenate((lo[:2], hi[:2])) * UNITS + np.tile(origin[:2], 2)).tolist()
    if held is None:
        take((layout.ground_tris(sc.ground, wide) - origin) / UNITS, "the land")
    for p in [*sc.pieces, *sc.world]:
        if p.get("m") is None or not p.get("model") or p["id"] in gone or p["id"].split(".")[-1] in gone:
            continue
        M = np.asarray(p["m"], float).copy()
        at = (M[:3, 3] - origin) / UNITS
        if (at < lo - 34).any() or (at > hi + 34).any():     # no kit piece reaches farther from its own origin
            continue
        b = p.get("bounds")
        if b is not None and (((np.asarray(b[1]) - origin) / UNITS < lo).any() or ((np.asarray(b[0]) - origin) / UNITS > hi).any()):
            continue
        built = bool(p.get("kit") or (refs.get(p["id"]) or {}).get("kit"))
        if FX.search(str(p.get("edid") or "")):       # a mist, a smoke or a flame is no body, a kit's own fire least of all: its pot hangs in it
            continue
        if built and held is not None:
            if p.get("kind") == "door" and (at > lo).all() and (at < hi).all():
                doors.append(dict(id=p["id"], at=[float(v) for v in at], name=stem(p)))
            continue
        t = drafted.tris_of(p["file"]) if p.get("file") else outline.model_tris(p["model"])
        if t is None or not len(t):
            unread.append(f"{p['id']} ({p['model']})")
            continue
        M[:3, 3] -= origin
        q = np.asarray(t, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        q = (q / UNITS).reshape(-1, 3, 3)
        if (q.reshape(-1, 3).max(0) < lo).any() or (q.reshape(-1, 3).min(0) > hi).any():
            continue
        q, _ = clip(q, np.zeros(len(q), np.int8), lo, hi)      # a mist or a great tree is only what of it is here
        if not len(q):
            continue
        if built:
            take(q, stem(p))
            if p.get("kind") == "door":
                doors.append(dict(id=p["id"], at=[float(v) for v in (M[:3, 3] / UNITS)], name=stem(p)))
        elif not interiors.soft(p):
            M[:3, :] /= UNITS
            near.append(p)
            pieces.append(Piece(p["id"], str(p.get("edid") or p.get("base")), p.get("base"), p["model"], M, q.astype("f"),
                                layout=(refs.get(p["id"]) or {}).get("layout")))
    if held is None:
        fabric, own = clip(*about(np.concatenate(tris), np.concatenate(owner), area, MARGIN), lo, hi)
        fabric = fabric.astype("f")
        store.write("fabric", (fabric, own, owners))
    else:
        fabric, own, owners = held
    if draft:
        s = draft.site(rows, mid, z0)
    else:
        scene_mod.kit(work)
        s = layout_site.Site({"dir": str(work), "shift": [float(mid[0]), float(mid[1]), z0]}, lo, hi)
        for p in s.pitches:         # a neighbour's pitch is its own to fill: this space leaves it clear
            if p.get("zone") not in (row.get("zones") or []):
                (x, y), (w, d), a = p["position"][:2], p["size"], p["position"][3]
                shape = affinity.translate(affinity.rotate(sh.box(-w / 2, -d / 2, w / 2, d / 2), a, origin=(0, 0), use_radians=True), x, y)
                s.kept.append((f"pitch/{p['role']} of {p.get('zone')}", shape, 0.3))
    reserves = []
    asked = {t.get("fills") for t in row.get("things") or [] if isinstance(t, dict)}
    sizes = row.get("sizes")        # taken in from its builder: his rows are how he filled its spots, so only what stands there already is asked
    for r, actor in s.reserves() if sizes is None else ():
        x, y, z, a = r["position"]
        w = [actor[0] - x, actor[1] - y]          # its seller stands behind it: its front looks the other way
        if -math.sin(a) * w[0] + math.cos(a) * w[1] < 0:
            a += math.pi
        reserves.append(dict(role=r["role"], position=[x, y, z, a], extent=[*r["extent"][:2], 2.0],
                             access=[*actor, 0.0], built=bool(r.get("built")), trade=r.get("trade")))
        if r.get("built") and r["role"] in asked:       # a stall that stands is a thing of its own here, no part of the paving under it
            mine, _ = drafted.frame_of(fabric, reserves[-1])
            fabric, own = fabric[~mine], own[~mine]
    for role, i in (row.get("standing") or {}).items():      # one of the kit's own stalls: a thing here, no part of the paving
        q = next((q for q in [*sc.pieces, *sc.world] if q["id"] == i), None)
        if q is None:
            raise SystemExit(f"outdoors: '{role}' is said to be {i}, and nothing of that id stands in {place}")
        M = np.asarray(q["m"], float)
        x, y, z = (M[:3, 3] - origin) / UNITS
        a = math.atan2(M[1, 0], M[0, 0])
        reserves.append(dict(role=role, position=[float(x), float(y), float(z), a], extent=[3.0, 1.3, 2.0], built=True, trade=None,
                             access=[float(x) - 1.2 * math.sin(a), float(y) + 1.2 * math.cos(a), float(z), 0.0]))
        if sizes is not None:
            reserves[-1] = dict(role=role, position=reserves[-1]["position"], extent=sizes[role], built=True, trade=None)
        near_ = np.linalg.norm(fabric.mean(1)[:, :2] - [x, y], axis=1) < 2.5
        mine = near_ & (np.asarray([n == stem(q) for n in owners])[own])
        fabric, own = fabric[~mine], own[~mine]
        pieces = [k for k in pieces if k.id != i]
    out = Scene(place, str(row.get("space") or "exterior"), fabric, None, own, owners, pieces, {},
                programme=dict(reserves=reserves, uses=list(row.get("uses") or [])), work=work, origin=origin,
                unread=unread, doors=[])
    for b in row.get("lanes") or []:        # the free side of a pier, a bridge or a stair, end to end
        x0, y0, x1, y1 = ((np.asarray(b, float) - np.tile(origin[:2], 2)) / UNITS).tolist()
        s.kept.append(("lane/the free side of a narrow way", sh.box(x0, y0, x1, y1), 0.0))
    if draft and any(r.get("one_way_in") for r in rows):       # a tent, a cave of a room: no one crosses it, they come in and go out by the one way
        row = {**row, "one_way_in": True}
    out.site, out.area, out.row, out.exits = s, area, row, doors
    out.store, out.look, out.refs = store, near, refs
    from . import fronts
    out.homes = [] if draft else [(r, [float(v) for v in (np.array(p) - origin) / UNITS]) for r, p in fronts.doors_of(place, work)]
    from tools.places.draft import roadway
    out.approaches = [((S[k] - origin[:2]) / UNITS, h[k] / UNITS) for S, h in roadway.corridors(place)
                      if (k := ((S > origin[:2] + (lo[:2] - 8) * UNITS) & (S < origin[:2] + (hi[:2] + 8) * UNITS)).all(1)).any()]
    out.draft = [str(r.get("use") or "") for r in rows] if draft else None
    out.prefix, out.water = "" if draft else site["prefix"], lambda x, y: sc.ground.water(x * UNITS + origin[0], y * UNITS + origin[1])
    f = Path(__file__).parents[3] / "newworld" / "places" / place / "people.jsonl"
    spots = (spots_of([json.loads(q) for q in f.read_text().splitlines() if q.strip()] if f.exists() else [], refs.values()) - origin) / UNITS
    out.spots = spots[((spots >= lo) & (spots <= hi)).all(1)]
    mine = np.array([r["pos"][:2] for r in refs.values() if r.get("layout") == row.get("space") and r.get("pos") and used(r["base"])], float).reshape(-1, 2)
    mine = (mine - origin[:2]) / UNITS
    for p in out.spots:       # a seller's spot at a stall of this space is the stall's own
        if not len(mine) or np.linalg.norm(mine - p[:2], axis=1).min() > 1.5:
            s.kept.append(("spot/where someone stands", sh.Point(p[:2]), SPOT))
    walks = drafted.walks_of(place, area.buffer(SIDE + MARGIN), (lambda p: draft.m(p)[:2] - np.asarray(mid, float)[:2]) if draft
                             else lambda p: (np.asarray(p, float)[:2] - origin[:2]) / UNITS)
    s.kept += walks
    if row.get("street") and (row.get("country") or (row.get("growth") or {}).get("bank")):       # the land a road through open country is seen against, on both its sides (growth.py)
        road, ends = zones_of(work).roads[row["street"]], row.get("between") or (0.0, 1e4)
        wide_, core = (affinity.translate(stretch(road, *ends, q), -mid[0], -mid[1]) for q in (SIDE + MARGIN - 0.2, 0.8))
        out.verge = wide_.difference(sh.union_all([core, *(g for _n, g, _p in walks)]))
        out.land = lambda x, y: (sc.ground.height(x * UNITS + origin[0], y * UNITS + origin[1]) - origin[2]) / UNITS
    out.deep = lambda x, y: under_water(sc.ground, x * UNITS + origin[0], y * UNITS + origin[1])
    out.water_z = (float(sc.ground.water(*origin[:2]) or 0.0) - origin[2]) / UNITS
    marks = [np.asarray(z[:3], float) for z in zones] + [p for p in trod if (-DOWN < p[2] - z0 < UP if draft else abs(p[2] - z0) < 1.5)]
    if not marks or draft:               # no walk of the kit's comes here: a person stands a pace inside each corner of the outline
        inner = area_kit.buffer(-1.0)
        inner = area_kit if inner.is_empty else max(getattr(inner, "geoms", [inner]), key=lambda q: q.area)
        marks += [np.array([x, y, z0]) for x, y in list(inner.simplify(0.5).exterior.coords)[:-1]]
    out.marks = {("arrival" if n == 0 else f"trod {n}"): [float(v) for v in q - [*mid, z0]] for n, q in enumerate(marks)}
    return out


def under_water(ground, x: float, y: float) -> bool:
    """Whether water stands on the land here. The sea's own level is 0, which is a level and not its lack."""
    land, water = ground.height(x, y), ground.water(x, y)
    return land is not None and water is not None and land < water


def read(sc: Scene):
    """The space surveyed: a Space whose ground is known cell by cell, with its features and what it keeps free."""
    import shapely as sh
    from scipy import ndimage

    from tools.places import layout, layout_site

    from . import drafted
    from .space import Space
    from .survey import CELL, TREAD, Survey
    sv = sc.store.read("survey-treads2")
    if sv is None:
        sv = Survey(sc.fabric, None, sc.marks, wide=TREAD)
        rays, sv.rays = sv.rays, None
        sc.store.write("survey-treads2", sv)
        sv.rays = rays
    else:
        sv.rays = Rays(sc.fabric)
    if sc.row.get("looks_to") == "street":
        _face_street(sc)
    _face_buyers(sc, sv.rays)
    sp = Space(sc, sv)
    for q in sp.reserves:
        q["open"] = True
    g = Ground(sv.lo[:2], sv.shape[:2], CELL)
    rays = Rays(sc.fabric)
    site = {"prefix": sc.prefix}
    for f in sv.surfaces:                      # the walked ground, each cell by what is underfoot
        if f.kind != "floor":
            continue
        c = sv.centre(f.ij)
        _t, prim, _n = rays.cast(np.column_stack((c, f.zs + 0.1)), (0.0, 0.0, -1.0), 0.4)
        g.z[f.ij[:, 0], f.ij[:, 1]] = f.zs
        who = np.where(prim >= 0, sc.owner[prim], -1)
        kinds = np.zeros(len(who), np.uint8)
        names = np.zeros(len(who), np.int32)
        for w in np.unique(who):
            m = who == w
            name = "the land" if w < 0 else sc.owners[w]
            if sc.draft and name != "the land":     # the draft says what its open ground is: a street is passed along
                street = all(u in drafted.OPEN for u in sc.draft)
                kinds[m] = PAVEMENT if street else BED
                names[m] = g.call("a street's pavement" if street else "the paving")
                continue
            what = None if name == "the land" else layout.bed_name({"model": name + ".nif"}, site)
            if name == "the land" or what is None:
                kinds[m] = BED
                names[m] = g.call("open earth" if name == "the land" else role_of(name, sc.prefix))
            elif layout.STREET.search(role_of(name, sc.prefix)):
                kinds[m] = PAVEMENT
                names[m] = g.call("a street's pavement")
            else:
                laid = _level(f.ij[m], f.zs[m], g) if MERGED.match(role_of(name, sc.prefix)) else np.zeros(int(m.sum()), bool)
                kinds[m] = np.where(laid, BED, KEPT)
                names[m] = np.where(laid, g.call("the paving"), g.call(f"a built piece no thing beds on ({role_of(name, sc.prefix)})"))
        g.kind[f.ij[:, 0], f.ij[:, 1]] = kinds
        g.name[f.ij[:, 0], f.ij[:, 1]] = names
    here = np.argwhere(g.kind > 0)
    c = g.lo + (here + 0.5) * CELL
    g.beyond = g.kind.copy()             # what is underfoot outside the space too: its street's walls stand there (growth.py)
    out = ~sh.contains_xy(sc.area.buffer(0.05), c[:, 0], c[:, 1])
    g.kind[here[out, 0], here[out, 1]] = np.where(g.kind[here[out, 0], here[out, 1]] == WATER, WATER, KEPT)
    g.name[here[out, 0], here[out, 1]] = 0
    g.cart = np.zeros(g.kind.shape, bool)
    for name, shape, margin in sc.site.kept:       # the kit's own kept ground, with the clearance it keeps
        s_ = shape.buffer(margin)
        bx = s_.bounds
        m = (c[:, 0] >= bx[0]) & (c[:, 0] <= bx[2]) & (c[:, 1] >= bx[1]) & (c[:, 1] <= bx[3])
        if not m.any():
            continue
        idx = np.flatnonzero(m)
        idx = idx[sh.contains_xy(s_, c[idx, 0], c[idx, 1])]
        if name.startswith("road/"):
            g.cart[here[idx, 0], here[idx, 1]] = True
        g.kind[here[idx, 0], here[idx, 1]] = KEPT
        g.name[here[idx, 0], here[idx, 1]] = g.call(layout_site.plain(name))
    for f in sv.surfaces:                          # nothing is proposed where nothing may stand
        if f.kind == "floor":
            k = g.kind[f.ij[:, 0], f.ij[:, 1]]
            f.stood = f.stood & ((k == BED) | (k == PAVEMENT))
    sp.ground = g
    sp.square_to = _square(sp)
    kept = KeptGround(g)
    sp.kept = [k for k in sp.kept if k.kind not in ("person", "way")] + [kept]     # its walking is the walk proof's to judge
    sp.clear_of = kept.refuses
    # the cells a person walks, and where that ground meets the space's own edge: its ways in
    walk = np.zeros(g.kind.shape, bool)
    for f in sv.surfaces:
        if f.kind == "floor":
            walk[f.ij[:, 0], f.ij[:, 1]] = True
    solid = _solid(sp, walk)
    sp.walked = walk & ~solid
    sp.features_out = sc.features = _features(sp, ndimage)
    got = sc.features.setdefault("way in", [])
    for w in (getattr(sc, "row", None) or {}).get("ways") or []:       # his own ends of it: a pier's tip is a way in by boat
        p = (np.asarray(w, float) - sc.origin) / UNITS
        if all(np.linalg.norm(np.subtract(q, p)[:2]) > 1.5 for q in got):
            got.append(tuple(float(v) for v in p))
    for n, p in enumerate(sc.features.get("way in", [])):
        sc.marks[f"way in {n + 1}"] = p
    sp.shuts_off, sp.fall = _shuts(sp), FALL
    return sp


def _face_street(sc):
    """The pitches turned where they stand to look at the street that passes, their sellers behind them: so Skyrim's
    own markets stand (newworld/sources/life/skyrim_markets.json: open before, about three metres to what is behind)."""
    from shapely.geometry import Point
    roads = [s for name, s, _m in sc.site.kept if name.startswith("road/")]
    for r in sc.programme["reserves"]:
        if not roads:
            continue
        x, y, z, a = r["position"]
        ahead, behind = (min(s.distance(Point(x + k * math.sin(a), y - k * math.cos(a))) for s in roads) for k in (2.0, -2.0))
        if behind < ahead:
            r["position"] = [x, y, z, a + math.pi]
            if r.get("access"):
                r["access"] = [2 * x - r["access"][0], 2 * y - r["access"][1], *r["access"][2:]]


def open_before(rays, at, yaw: float, size, most: float = 4.0) -> np.ndarray:
    """How far a buyer's ground runs before a stall and a seller's behind it, for each spot of `at` [(x, y, z)]: from
    its front and its back edge, the nearest wall or piece at a body's height across its breadth. [[before, behind]]."""
    at, a = np.asarray(at, float).reshape(-1, 3), math.radians(yaw)
    front, side = np.array([math.sin(a), -math.cos(a), 0.0]), np.array([math.cos(a), math.sin(a), 0.0])
    out = []
    for d in (front, -front):
        got = [rays.cast(at + d * size[1] / 2 + side * k * size[0] + [0.0, 0.0, h], d, most)[0] for k in (-0.35, 0.0, 0.35) for h in (0.5, 1.2)]
        out.append(np.minimum(np.min(got, axis=0), most))
    return np.stack(out, axis=1)


def _face_buyers(sc, rays):
    """A pitch whose front looks into a wall is turned where it stands: nobody can buy across it, and whoever comes
    meets its seller's back (Gideon F023). Every stall of Skyrim's five cities has open ground on its buyers' side
    (skyrim_markets.json, `clear`)."""
    for r in sc.programme["reserves"]:
        if r.get("built"):
            continue
        x, y, z, a = r["position"]
        before, behind = open_before(rays, [[x, y, z]], math.degrees(a), r["extent"])[0]
        if before < BUYER and behind > before:
            r["position"] = [x, y, z, a + math.pi]
            if r.get("access"):
                r["access"] = [2 * x - r["access"][0], 2 * y - r["access"][1], *r["access"][2:]]


def _square(sp):
    """The turn a free thing takes where it stands: its back to the nearest house wall within six metres, else the
    way the nearest pitch looks, else along the space's own longest edge."""
    faces = [f for f in sp.survey.faces if f.tall and f.length > 1.0]
    a, tan = np.array([f.a for f in faces]).reshape(-1, 2), np.array([f.tan for f in faces]).reshape(-1, 2)
    long_ = np.array([f.length for f in faces])
    turn = [math.degrees(math.atan2(f.into[1], f.into[0])) + 90.0 for f in faces]
    ring = np.asarray(sp.scene.area.minimum_rotated_rectangle.exterior.coords)
    side = np.diff(ring, axis=0)[:2]
    s = side[np.argmax(np.linalg.norm(side, axis=1))]
    edge = math.degrees(math.atan2(s[1], s[0]))
    pitches = [(np.array(r["position"][:2]), math.degrees(r["position"][3])) for r in sp.reserves if r["kind"] == "object"]

    def at(c) -> float:
        c = np.asarray(c, float)[:2]
        if len(faces):
            u = np.clip(((c - a) * tan).sum(1), 0, long_)
            d = np.linalg.norm(a + tan * u[:, None] - c, axis=1)
            if d.min() < 6.0:
                return turn[int(np.argmin(d))]
        near = min(pitches, key=lambda q: np.linalg.norm(q[0] - c), default=None)
        return near[1] if near is not None and np.linalg.norm(near[0] - c) < 6.0 else edge
    return at


def with_stock(lay: dict, place: str) -> dict:
    """The description with each stall's goods cast from what its own seller sells (the role `stock`): the holder's
    rows of the traders' list. A holder with no row has no goods, and a set that needs them says so."""
    from .gives import drawn, for_show, light_to_draw
    rows = None
    out = []
    for t in lay.get("things") or []:
        who = t.get("holder") if isinstance(t, dict) else None
        if who and "stock" not in (t.get("cast") or {}):
            if rows is None:
                f = Path(__file__).parents[3] / "newworld" / "story" / "data" / "db" / "trader_item.jsonl"
                rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
            stock = light_to_draw(for_show([r["item_id"] for r in rows if r["person_id"] == who]), drawn)
            if not stock:
                raise SystemExit(f"layout: {who} holds a stall in '{lay.get('space')}' and the traders' list of {place} gives them nothing")
            t = dict(t, cast={**(t.get("cast") or {}), "stock": stock,
                                 **{f"stock {n + 1}": stock[n % len(stock)] for n in range(4)}})
        out.append(t)
    return dict(lay, things=out)


def _level(ij, zs, g, wide: float = 1.2, fall: float = 0.08) -> np.ndarray:
    """Which of a merged piece's cells are paving: level, and at least `wide` across every way. The kit merges its laid
    ground with its steps and kerbs under one name, and a tread or a kerb is never so wide."""
    from scipy import ndimage
    z = np.full(g.kind.shape, np.nan)
    z[ij[:, 0], ij[:, 1]] = zs
    n = max(1, round(0.3 / g.cell))
    size = 2 * n + 1
    rise = ndimage.maximum_filter(np.nan_to_num(z, nan=-1e9), size) - ndimage.minimum_filter(np.nan_to_num(z, nan=1e9), size)
    ok = np.isfinite(z) & (rise <= fall * size * g.cell + 0.02)
    k = max(1, round(wide / 2 / g.cell) - n)
    yy, xx = np.ogrid[-k:k + 1, -k:k + 1]
    ok = ndimage.binary_opening(ok, xx * xx + yy * yy <= k * k)
    return ndimage.binary_dilation(ok, iterations=n)[ij[:, 0], ij[:, 1]]


WIDE = 16      # cells of ground read together to pass over the faces that stand clear of a walker


def _heights(z: np.ndarray, wide: int) -> tuple:
    """The lowest and the highest known ground of each square of `wide` cells."""
    pad = [(0, -n % wide) for n in z.shape]
    lo = np.pad(z, pad, constant_values=1e9)
    hi = np.pad(np.where(z < 1e8, z, -1e9), pad, constant_values=-1e9)
    shape = (lo.shape[0] // wide, wide, lo.shape[1] // wide, wide)
    return lo.reshape(shape).min((1, 3)), hi.reshape(shape).max((1, 3))


def _about_a_walker(t: np.ndarray, g, near: tuple) -> np.ndarray:
    """The faces that could have a point from the shin to the head over the ground under them: those whose own heights reach
    between the lowest and the highest ground of the squares they lie over. A long face over many squares is let through."""
    low, high = near
    if not len(t):
        return np.zeros(0, bool)
    a = np.floor((t[:, :, :2].min(1) - g.lo) / g.cell / WIDE - 1e-3).astype(int)
    b = np.floor((t[:, :, :2].max(1) - g.lo) / g.cell / WIDE + 1e-3).astype(int)
    here = (b >= 0).all(1) & (a < low.shape).all(1)
    a, b = np.clip(a, 0, np.array(low.shape) - 1), np.clip(b, 0, np.array(low.shape) - 1)
    zlo, zhi = t[:, :, 2].min(1) - 1e-3, t[:, :, 2].max(1) + 1e-3
    out = here & (b - a > 1).any(1)
    for i in (0, 1):
        for j in (0, 1):
            x, y = np.minimum(a[:, 0] + i, b[:, 0]), np.minimum(a[:, 1] + j, b[:, 1])
            out |= here & (zhi > low[x, y] + 0.3) & (zlo < high[x, y] + 1.85)
    return out


def _solid(sp, walk) -> np.ndarray:
    """The walked cells with something of the fabric or a standing piece from the shin to the head over them."""
    g, sv = sp.ground, sp.survey
    out = np.zeros(walk.shape, bool)
    z = np.where(np.isfinite(g.z), g.z, 1e9)
    near = _heights(z, WIDE)
    for t in [sv.render, *[p.render for p in sp.scene.pieces]]:
        t = np.asarray(t, "f")
        for _, pts in in_parts(t[_about_a_walker(t, g, near)], step=g.cell):
            q = pts.reshape(-1, 3)
            ij = np.floor((q[:, :2] - g.lo) / g.cell).astype(int)
            ok = ((ij >= 0) & (ij < walk.shape)).all(1)
            ij, q = ij[ok], q[ok]
            h = q[:, 2] - z[ij[:, 0], ij[:, 1]]
            m = (h > 0.3) & (h < 1.85)
            out[ij[m, 0], ij[m, 1]] = True
    return out


def _spots(points: np.ndarray, near: float) -> list:
    """Points thinned to one about every `near`, each the point nearest the middle of those it stands for."""
    left, out = points, []
    while len(left):
        d = np.linalg.norm(left[:, :2] - left[0, :2], axis=1) < near
        c = left[d].mean(0)
        out.append([float(v) for v in left[d][np.argmin(np.linalg.norm(left[d][:, :2] - c[:2], axis=1))]])
        left = left[~d]
    return out


def _features(sp, ndimage) -> dict:
    """The words a set may ask to be near, read from the ground and what stands about it."""
    import shapely as sh
    g, sc = sp.ground, sp.scene
    out: dict = {}
    dist = ndimage.distance_transform_edt(sp.walked) * g.cell
    roomy = dist >= PERSON
    # a way in: where a person's own width of walked ground runs over the space's edge
    ij = np.argwhere(roomy)
    c = g.lo + (ij + 0.5) * g.cell
    inside = np.zeros(g.kind.shape, bool)
    inside[ij[:, 0], ij[:, 1]] = sh.contains_xy(sc.area, c[:, 0], c[:, 1])
    rim = inside & ndimage.binary_dilation(roomy & ~inside)
    lab, n = ndimage.label(ndimage.binary_dilation(rim, iterations=round(1.25 / g.cell)))   # a drain in it parts no side
    lab = np.where(rim, lab, 0)
    ways = []
    for k in range(1, n + 1):
        m = lab == k
        if m.sum() * g.cell >= 0.5:
            ways += [(len(g.centres(m)) * g.cell, p) for p in _spots(g.centres(m), 5.0)]
    ways.sort(key=lambda w: -w[0])
    out["way in"] = [p for _, p in ways]
    sp.ways_in = [(round(w, 2), p) for w, p in ways]
    out["door"] = [d["at"] for d in sc.exits if sc.area.distance(sh.Point(d["at"][:2])) < 2.5]
    for room, p in getattr(sc, "homes", None) or ():         # each house's own door, by the room behind it
        if sc.area.distance(sh.Point(p[:2])) < 3.2 and abs(p[2]) < UP:
            out.setdefault(f"front {room}", []).append(p)
    stalls = [r["position"] for r in sp.reserves if r["kind"] == "object"]
    out["pitch"] = [list(map(float, p[:3])) for p in stalls]
    out["behind a stall"] = [[p[0] - BACK * math.sin(p[3]), p[1] + BACK * math.cos(p[3]), float(p[2])] for p in stalls]   # its seller's working ground
    # the water's edge: walked ground with water within a step of it and well under it
    rays = sp.fab_rays
    walk = np.isfinite(g.z)
    edge = walk & ~ndimage.binary_erosion(walk, iterations=2)
    ij = np.argwhere(edge)
    c = g.lo + (ij + 0.5) * g.cell
    far = ~sh.contains_xy(sc.area.buffer(1.0), c[:, 0], c[:, 1])
    edge[ij[far, 0], ij[far, 1]] = False
    p = g.centres(edge)
    if len(p) and np.isfinite(sc.water_z):
        near = np.zeros(len(p), bool)
        for a in range(8):
            d = np.array([math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)]) * 1.0
            q = np.column_stack((p[:, :2] + d[:2], p[:, 2] + 0.5))
            shut, _, _ = rays.cast(np.column_stack((p[:, :2], p[:, 2] + 0.5)), (*(d[:2] / 1.0), 0.0), 1.0)
            t, _, _ = rays.cast(q, (0.0, 0.0, -1.0), 40.0)
            open_ = ~np.isfinite(shut) & (np.where(np.isfinite(t), q[:, 2] - t, -40.0) < sc.water_z)
            near |= open_ & np.array([sc.deep(x, y) if o else False for (x, y, _), o in zip(q, open_)], bool)
        if near.any():
            out["water edge"] = _spots(p[near], 1.5)
    out["house wall"] = [[float(f.mid[0]), float(f.mid[1]), float(f.floor)] for f in sp.survey.faces
                         if f.tall and sc.area.distance(sh.Point(f.mid[:2])) < 1.0]
    # a seam: where open earth meets anything built
    earth = (g.name == g.names.index("open earth")) if "open earth" in g.names else np.zeros_like(walk)
    seam = earth & ndimage.binary_dilation(walk & ~earth, iterations=2)
    if seam.any():
        out["seam"] = _spots(g.centres(seam), 1.0)
    sp.covers = covers(sp, ndimage)
    for c in sp.covers:
        out.setdefault("cover", []).extend(c["spots"])
        out.setdefault("open side", []).extend(o["mid"] for o in c["open"])
        out.setdefault("post", []).extend(c["posts"])
    trees = [p.m[:3, 3] for p in sc.pieces if re.search(r"tree|palm|hist", f"{p.name} {p.model}", re.I)]
    if trees:
        out["tree"] = [[float(v) for v in t] for t in trees]
    return {k: v for k, v in out.items() if v}


# ---- what is under cover ----
FX = re.compile(r"critter|^fx|marker", re.I)
ROOF = 5.0            # a built face within this over the floor is a roof over it
LEAST = 1.5           # square metres: a smaller one is an eave or a sill
POST = 0.8            # a solid no wider than this on a cover's rim is a post


def covers(sp, ndimage) -> list:
    """The roofed parts of the space, each with its sides told apart: walled, open to the weather, and its posts.
    [{area, height, walled, open: [{mid, out, length}], posts, spots}]."""
    import shapely as sh
    g, sc = sp.ground, sp.scene
    ij = np.argwhere(np.isfinite(g.z))
    c = g.lo + (ij + 0.5) * g.cell
    ok = sh.contains_xy(sc.area.buffer(1.0), c[:, 0], c[:, 1])
    ij, c = ij[ok], c[ok]
    z = g.z[ij[:, 0], ij[:, 1]]
    t, _, _ = sp.fab_rays.cast(np.column_stack((c, z + 1.9)), (0.0, 0.0, 1.0), ROOF - 1.9)
    high = np.full(g.kind.shape, np.inf)
    high[ij[:, 0], ij[:, 1]] = t + 1.9
    g.roofed = np.isfinite(high)
    walk = sp.walked
    solid = np.isfinite(g.z) & ~walk          # a post or a wall's foot stands on the floor's own cells
    lab, n = ndimage.label(ndimage.binary_closing(g.roofed & walk, iterations=2) & np.isfinite(g.z), np.ones((3, 3)))
    bits, k = ndimage.label(solid, np.ones((3, 3)))
    size = {i + 1: (np.ptp(np.arange(s[0].start, s[0].stop)) + 1, np.ptp(np.arange(s[1].start, s[1].stop)) + 1)
            for i, s in enumerate(ndimage.find_objects(bits)) if s}
    out = []
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() * g.cell ** 2 < LEAST:
            continue
        ring = ndimage.binary_dilation(m, iterations=2) & ~m
        open_ = ring & walk & ~g.roofed
        near = ndimage.binary_dilation(m, iterations=4)
        posts = [j for j in np.unique(bits[near & solid]) if j and max(size[j]) * g.cell <= POST]
        sides, sn = ndimage.label(ndimage.binary_dilation(open_, iterations=round(0.4 / g.cell)), np.ones((3, 3)))
        sides = np.where(open_, sides, 0)
        runs = []
        for j in range(1, sn + 1):
            q = g.centres(sides == j)
            if not len(q):
                continue
            mid = q[np.argmin(np.linalg.norm(q[:, :2] - q[:, :2].mean(0), axis=1))]
            w = np.linalg.svd(q[:, :2] - q[:, :2].mean(0), full_matrices=False)[2][0]
            length = float(np.ptp(q[:, :2] @ w))
            if length < 0.6:
                continue
            inner = g.centres(m)[:, :2]
            back = inner[np.linalg.norm(inner - mid[:2], axis=1) < 0.6].mean(0)
            d = mid[:2] - back
            runs.append(dict(mid=[float(v) for v in mid], out=[float(v) for v in d / max(np.linalg.norm(d), 1e-9)],
                             length=round(length, 2)))
        rim = int(ring.sum())
        out.append(dict(area=round(float(m.sum()) * g.cell ** 2, 1), height=round(float(high[m & g.roofed].min()), 2),
                        walled=round(1.0 - float(open_.sum()) / max(rim, 1), 2), open=runs,
                        posts=[[float(v) for v in g.centres(bits == j).mean(0)] for j in posts],
                        spots=_spots(g.centres(m & walk), 1.5)))
    return sorted(out, key=lambda q: -q["area"])


def dry(sp, p, under=()) -> bool:
    """Whether what lies there is under cover: a roof of the space over its middle, or the cloth or roof of a thing
    placed (`under`), which is how a stall keeps its own goods dry."""
    lo, hi = p.box()
    o = [[(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] + 0.02]]
    if np.isfinite(sp.fab_rays.cast(o, (0.0, 0.0, 1.0), ROOF)[0][0]):
        return True
    return any(np.isfinite(q.rays().cast(o, (0.0, 0.0, 1.0), ROOF)[0][0]) for q in under if q is not p)


# ---- the walking proof ----
def _room(sp, bodies=()) -> np.ndarray:
    """How far each cell of the space's walked ground is from what stops a walker, with those bodies standing solid in it, in
    metres: true up to CLEAR, the widest way anyone asks for (past it, never less than CLEAR)."""
    from scipy import ndimage
    g = sp.ground
    got = sp.__dict__.get("_way_room")
    if got is None or got[0] is not sp.walked:       # past what was read there is no ground
        got = sp._way_room = (sp.walked, ndimage.distance_transform_edt(np.pad(sp.walked, 1))[1:-1, 1:-1] * g.cell, {})
    _, bare, about = got
    room, wide = bare.copy(), int(math.ceil(CLEAR / g.cell)) + 2
    for p in bodies:
        if p.body.flat or p.body.soft:
            continue
        key = id(p.body), float(p.at[0]), float(p.at[1]), float(p.yaw)
        if key not in about:         # how far the cells about it are from it, as far as any way asks
            c, n = math.cos(math.radians(p.yaw)), math.sin(math.radians(p.yaw))
            xy = outline_points(p.body) @ np.array([[c, n], [-n, c]]) + np.asarray(p.at[:2])
            ij = np.concatenate([np.floor((xy + d - g.lo) / g.cell).astype(int) for d in ((0, 0), (0.02, 0.02), (-0.02, -0.02))])
            ij = ij[((ij >= 0) & (ij < room.shape)).all(1)]
            if len(ij):
                a, b = np.maximum(ij.min(0) - wide, 0), np.minimum(ij.max(0) + wide + 1, room.shape)
                free = np.ones(b - a, bool)
                free[ij[:, 0] - a[0], ij[:, 1] - a[1]] = False
                about[key] = p.body, np.s_[a[0]:b[0], a[1]:b[1]], ndimage.distance_transform_edt(free) * g.cell      # the body held, so its id is no other's
            else:
                about[key] = p.body, np.s_[0:0, 0:0], np.zeros((0, 0))
        _, box, far = about[key]
        np.minimum(room[box], far, out=room[box])
    return room


def joined(sp, bodies=(), wide: float = CLEAR, room=None):
    """The space's walked ground in joined parts, with those bodies standing solid in it, for a way `wide` each
    side: the parts' labels (0 where nobody passes). `room`: `_room` of the same bodies, where it is found already."""
    from scipy import ndimage
    return ndimage.label((_room(sp, bodies) if room is None else room) >= wide)[0]


def _stations(sp) -> dict:
    """The spots a person goes between: every way in, every door and every spot where one of the place's people stands (a row
    of casks across the mouth of a corner shut in the child who plays there); of a space with one way in (a tent), the way in
    nearest its arrival alone, so what stands inside is judged by its users and never by who would walk through."""
    ways = {f"way in {n + 1}": p for n, p in enumerate(sp.scene.features.get("way in", []))}
    if ways and (getattr(sp.scene, "row", None) or {}).get("one_way_in"):
        at = (sp.scene.marks or {}).get("arrival") or next(iter(ways.values()))
        ways = dict([min(ways.items(), key=lambda w: math.dist(w[1][:2], at[:2]))])
    return {**ways,
            **{f"door {n + 1}": p for n, p in enumerate(sp.scene.features.get("door", []))},
            **{f"someone's spot {n + 1}": p for n, p in enumerate(getattr(sp.scene, "spots", ()))}}


def _pairs(sp, spots: dict, bodies, widths=(CLEAR, PERSON), room=None) -> dict:
    """{(spot, spot): the widest way that joins them}."""
    out: dict = {}
    room = _room(sp, bodies) if room is None else room
    for wide in widths:
        lab = joined(sp, bodies, wide, room)
        got = {k: _near(lab, sp.ground, p) for k, p in spots.items()}
        for a in spots:
            for b in spots:
                if a < b and got[a] & got[b]:
                    out.setdefault((a, b), wide)
    return out


def _own(sp) -> set:
    """The city's own furniture of the space, by its thing's name: the ways are those it leaves, and what we add is judged."""
    return set((getattr(sp.scene, "row", None) or {}).get("standing") or ())


def _shuts(sp):
    """Space.shuts_off for open ground: the way between two of the space's own spots, or to a thing's user, that
    these things would close. Asked of each place a thing is offered, so no layout is made that the proof undoes."""
    spots, own, was = _stations(sp), _own(sp), {}

    def shuts(placed: list, users=()) -> str | None:
        there = [p for p in placed if p.id in own]
        key = tuple(sorted(p.id for p in there))
        if key not in was:
            was[key] = _pairs(sp, spots, there)
        before = was[key]
        room = _room(sp, placed)
        after = _pairs(sp, spots, placed, room=room)
        lost = next((k for k, w in sorted(before.items()) if after.get(k, 0.0) < w), None)
        if lost:
            return f"{lost[1]} from {lost[0]}"
        if users and spots:
            lab = joined(sp, placed, PERSON, room)
            ways = set().union(*(_near(lab, sp.ground, p) for p in spots.values()))
            for u in users:
                if not _near(lab, sp.ground, u.centre, 0.5) & ways:
                    return f"where {u.of}'s user stands"
        return None
    return shuts


def walk_proof(sp, placed: dict, spots: dict | None = None) -> dict:
    """Whether everyone who could cross the space still can: every way in, door and named spot that was joined to
    another before still is, each by the widest way it had (1.2 m, else a person's own width). {status, issues,
    cut_by {thing: [issue]}, stations}."""
    spots = {**_stations(sp), **(spots or {})}
    solid = {k: p for k, p in placed.items() if not (p.body.flat or p.body.soft)}
    own = _own(sp)
    before, after = _pairs(sp, spots, [p for k, p in solid.items() if k in own]), _pairs(sp, spots, solid.values())
    lost = {k: w for k, w in before.items() if after.get(k, 0.0) < w}
    issues = [f"{a} to {b}" for a, b in sorted(lost)]
    cut: dict = {}
    if lost:
        for k in (k for k in solid if k not in own):
            free = _pairs(sp, spots, [p for q, p in solid.items() if q != k])
            back = [f"{a} to {b}" for (a, b), w in sorted(lost.items()) if free.get((a, b), 0.0) >= w]
            if back:
                cut[k] = back
        if not cut:         # several shut it between them: the last put there go first, till it is open
            left = dict(solid)
            for k in [k for k in reversed(solid) if k not in own]:
                left.pop(k)
                if all(_pairs(sp, spots, left.values()).get(q, 0.0) >= w for q, w in lost.items()):
                    cut[k] = issues
                    break
    return dict(status="every way stays open" if not issues else "review", issues=issues, own=issues, cut_by=cut,
                stations=len(spots), joined=len(before))


def _near(lab, g, p, reach: float = 1.6) -> set:
    """The joined parts within a stride or two of a spot (a door stands behind its own stoop)."""
    c = np.floor((np.asarray(p[:2]) - g.lo) / g.cell).astype(int)
    r = int(reach / g.cell)
    a = np.maximum(c - r, 0)
    return set(np.unique(lab[a[0]:max(c[0] + r + 1, 0), a[1]:max(c[1] + r + 1, 0)]).tolist()) - {0}


# ---- the drawing ----
def draw(sp, path, placed: dict | None = None):
    """The space in plan: green ground takes things, blue-grey is pavement, pink is kept, blue is the water's edge."""
    from PIL import Image, ImageDraw
    g = sp.ground
    px = max(1, min(4, 1600 // max(g.kind.shape)))
    col = np.zeros((*g.kind.shape, 3), np.uint8) + np.array([52, 52, 56], np.uint8)
    for k, c in ((BED, (176, 208, 160)), (PAVEMENT, (176, 190, 214)), (KEPT, (226, 196, 192)), (WATER, (90, 130, 200))):
        col[g.kind == k] = c
    col[g.cart] = (206, 164, 158)
    col[np.isfinite(g.z) & ~sp.walked] = (120, 104, 92)
    roof = getattr(g, "roofed", np.zeros(g.kind.shape, bool)) & sp.walked
    col[roof] = (col[roof] * 0.72).astype(np.uint8)
    img = Image.fromarray(np.repeat(np.repeat(col.transpose(1, 0, 2)[::-1], px, 0), px, 1))
    d = ImageDraw.Draw(img)

    def at(p):
        return ((p[0] - g.lo[0]) / g.cell * px, (g.kind.shape[1] - (p[1] - g.lo[1]) / g.cell) * px)
    for f in sp.survey.faces:
        if not f.low:
            d.line([at(f.a), at(f.b)], fill=(190, 40, 40), width=2)
    for r in sp.reserves:
        if r["kind"] != "object":
            continue
        x, y, _z, a = r["position"]
        w, h = r["extent"][0] / 2, r["extent"][1] / 2
        c, s = math.cos(a), math.sin(a)
        ring = [at((x + u * c - v * s, y + u * s + v * c)) for u, v in ((-w, -h), (w, -h), (w, h), (-w, h))]
        d.line([*ring, ring[0]], fill=(0, 120, 0), width=2)
        d.text(ring[0], r["role"], fill=(0, 60, 0))
    marks = {"way in": (200, 90, 0), "door": (120, 0, 140), "water edge": (0, 70, 200), "seam": (90, 120, 0),
             "post": (90, 60, 30), "open side": (0, 150, 150)}
    for word, c in marks.items():
        for n, p in enumerate(sp.scene.features.get(word, [])):
            x, y = at(p)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=c, width=2)
            if word in ("way in", "door"):
                d.text((x + 6, y - 6), f"{word} {n + 1}", fill=(20, 20, 20))
    for tid, p in (placed or {}).items():
        lo, hi = p.box()
        t = p.tris()[:, :, :2]
        for q in t[:: max(1, len(t) // 300)]:
            d.polygon([at(v) for v in q], outline=(70, 50, 30))
        d.text(at(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)), tid, fill=(0, 0, 0))
    img.save(path)
    return path


def said(sp) -> str:
    g = sp.ground
    m2 = g.cell ** 2
    area = ", ".join(f"{WORDS[k]} {int((g.kind == k).sum()) * m2:.0f} m2" for k in (BED, PAVEMENT))
    f = {k: len(v) for k, v in sp.scene.features.items()}
    return f"{sp.scene.room}: {area}; ways in {[w for w, _ in sp.ways_in]}; features {f}; pitches " \
           f"{[r['role'] for r in sp.reserves if r['kind'] == 'object']}; covers " \
           f"{[(c['area'], c['height'], c['walled'], [o['length'] for o in c['open']], len(c['posts'])) for c in sp.covers]}; {len(sp.scene.fabric)} triangles of fabric"
