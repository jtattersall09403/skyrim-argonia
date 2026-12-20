"""Run inside the city kit's own interpreter (its .venv, cwd = a staged kit `src` folder's parent): one Imperial
route's roadway site, built by the kit's `roadway` recipe on our land, worn by our grading.

    python roadkit_kit.py <route dir> <out dir>

The route dir holds what `tools.newworld.roadkit sites` wrote: plan.json (the kit's new-site plan: a stub street far
off the route and one `roadway` node), ground.npz (heights in metres over the water on a grid in the node frame) and
wear.json (the grade field). Only numpy and the kit are imported here: our tree is not on the path.

Three hooks, each on the kit's own module, none edits a kit file:
- `roadway.ground_from` returns our land sampler (the kit's JSON ground is only a level or a centreline profile);
- `roadway.breaks` is off: with it on, grade changes at gentle bends make degenerate triangles in `Fabric.pack`
  (measured on the 4.9 km trial; docs/design/roads-by-builder.md);
- each Lane chunk's faces take the kit's own worn, silt and oldstone stone by a smooth seeded field graded by the
  distance to the nearest living Imperial place, and each Viaduct span a seeded `Loss` on its parapet caps.
"""
import json
import hashlib
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
import base_stock  # noqa: E402
import blocks  # noqa: E402
import roadway  # noqa: E402
import settlement  # noqa: E402
from weathering import Loss, variant  # noqa: E402

route, out = Path(sys.argv[1]), Path(sys.argv[2])
g = np.load(route / "ground.npz")
H, X0, Y0, ST = g["h"], float(g["x0"]), float(g["y0"]), float(g["step"])
W = json.loads((route / "wear.json").read_text())


def sampler(x, y):
    """Bilinear heights (metres over the water) in the node frame."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    c = np.clip((x - X0) / ST, 0, H.shape[1] - 1.001)
    r = np.clip((y - Y0) / ST, 0, H.shape[0] - 1.001)
    c0, r0 = np.floor(c).astype(int), np.floor(r).astype(int)
    u, v = c - c0, r - r0
    return (H[r0, c0] * (1 - u) * (1 - v) + H[r0, c0 + 1] * u * (1 - v)
            + H[r0 + 1, c0] * (1 - u) * v + H[r0 + 1, c0 + 1] * u * v)


def grade(x, y):
    """0 kept .. 1 long neglected: the distance to the nearest living Imperial place, eased between its two bounds."""
    d = min((math.hypot(x - a, y - b) for a, b in W["living"]), default=1e9)
    lo, hi = W["near_m"], W["far_m"]
    t = min(1.0, max(0.0, (d - lo) / (hi - lo)))
    return W["kept"] + (W["neglected"] - W["kept"]) * t * t * (3 - 2 * t)


_rng = random.Random(W["seed"])
_waves = [[(_rng.uniform(0.02, 0.09), _rng.uniform(0, 2 * math.pi), _rng.uniform(0, 2 * math.pi)) for _ in range(5)]
          for _ in range(3)]
_fine = [[(_rng.uniform(1.5, 4.0), _rng.uniform(0, 2 * math.pi), _rng.uniform(0, 2 * math.pi)) for _ in range(6)]
         for _ in range(3)]
FINE = 0.35   # the share of the 1.5-4 m mottle in the field: a patch's edge breaks up into stones, never one line


def field(k, x, y):
    """A seeded field in 0..1: plane waves of 70-310 m (the grade of wear) and a 1.5-4 m mottle, continuous across chunks."""
    s = sum(math.sin(f * (x * math.cos(a) + y * math.sin(a)) + p) for f, a, p in _waves[k]) / len(_waves[k])
    m = sum(math.sin(f * (x * math.cos(a) + y * math.sin(a)) + p) for f, a, p in _fine[k]) / len(_fine[k])
    return 0.5 + ((1 - FINE) * s + FINE * m) / 2


def stone(m, p):
    """The kit's own stone for one face of a road: setts worn, muddied with earth, or gone to mossy oldstone."""
    if m != "setts":
        return m
    x, y = float(np.mean(p[:, 0])), float(np.mean(p[:, 1]))
    w = grade(x, y)
    # each piece's threshold is dithered by its own seeded jitter, so where one stone gives way to the next the two
    # mix piece by piece over a band of metres, never along one line
    j = [DITHER * (2 * _hash(k, x, y) - 1) for k in range(3)]
    if field(0, x, y) + j[0] < 0.55 * w:
        return "earth"   # the kit's mud at a 2 m tile (its silt tiles at 600 m, for whole land: one flat colour on a road)
    if field(1, x, y) + j[1] < 0.45 * w:
        return "oldstone"
    if field(2, x, y) + j[2] < 0.8 * w:
        return "worn"
    return m


DITHER = 0.03   # the jitter of a piece's threshold, in the field's 0..1: a narrow band where two stones mix (wider salts slivers)


def _hash(k, x, y):
    """A seeded number in 0..1 for the piece at (x, y): the same piece gets the same stone on every build."""
    h = hashlib.sha256(f"{W.get('seed', 0)}|{k}|{round(x, 2)}|{round(y, 2)}".encode()).digest()
    return int.from_bytes(h[:4], "big") / 2 ** 32


PIECE = W.get("piece", 1.2)   # metres: the largest edge of a piece of road surface that takes one stone


def pieces(tris):
    out = []
    while tris:
        a = tris.pop()
        e = [np.linalg.norm(a[(i + 1) % 3] - a[i]) for i in range(3)]
        i = int(np.argmax(e))
        if e[i] <= PIECE:
            out.append(a)
            continue
        p0, p1, p2 = a[i], a[(i + 1) % 3], a[(i + 2) % 3]
        mid = (p0 + p1) / 2
        tris += [np.array([p0, mid, p2]), np.array([mid, p1, p2])]
    return out


def worn(build):
    def make(f):
        face = f.face

        def our(m, q, *a, **k):
            if m != "setts" or a or set(k) - {"uv"}:
                return face(m, q, *a, **k)
            o = np.asarray(getattr(f, "surface_origin", (0, 0, 0)), float)
            q = np.asarray(q, float)
            # the stone is chosen per small piece of the face, so the worn, silty and mossy patches follow the
            # smooth field across chunk edges instead of turning a whole long strip at once
            for tri in pieces([q[[0, i, i + 1]] for i in range(1, len(q) - 1)]):
                face(stone(m, tri + o), tri, uv=(tri + o)[:, :2])
        f.face = our
        try:
            build(f)
        finally:
            f.face = face
    return make


roadway.ground_from = lambda ground, line: sampler
roadway.breaks = lambda line, width: []
_lay = roadway.lay


def lay(lib, *a, **k):
    before = set(lib)
    r = _lay(lib, *a, **k)
    for key in set(lib) - before:
        if key.startswith("Lane"):
            lib[key] = worn(lib[key])
    for key in [k for k in roadway.variants if k.startswith("Lane")]:
        roadway.variants[key] = worn(roadway.variants[key])
    return r


roadway.lay = lay
_lib = base_stock.lib.copy()
blocks.register(_lib)
_spans, _n = roadway.spans, [0]


def spans(put, name, crossings, ground=None, **k):
    def put2(key, *a):
        if key == "Viaduct":
            _n[0] += 1
            new = f"ViaductW{W['tag']}{_n[0]}"
            x, y = float(a[0]), float(a[1])
            r = random.Random(new)
            n = round(1 + 3 * grade(x, y))
            stamps = [Loss("patina", (r.choice((-2.87, 2.87)), r.uniform(-2, 2), .70), (0, 0, -1), (.4, .4, .3), .05, .06,
                           r.randrange(99)) for _ in range(n)]
            roadway.variants[new] = variant(new, _lib["Viaduct"], stamps, budget=30000)
            key = new
        return put(key, *a)
    return _spans(put2, name, crossings, ground, **k)


roadway.spans = spans
_settle = roadway.settle
FOLLOW = 4.0   # metres between the stations of a road that follows the land


ENDFILL = 12.0                 # metres at each route end carried on the kit's made ground where wet
MORE_BAYS = 4        # stock bays a span may grow a side to reach its bank
REACH = 1.5          # m: a landing's land this far under its bank's top is still the ravine
SPACING = 1.5        # m: the closest two saved stations stand (the export's lane strips need area)


def settle(line, width, ground, **k):
    """The kit's levels, then the road brought down onto the land: every station off a crossing's landings and the
    fixed ends takes the land's level (centre and both edges, the kit's own mean) plus its lift, graded to the kit's
    limit by the middle of the highest and lowest profiles that limit allows (cut and fill balanced, never a bank
    standing over a slope steeper than the limit)."""
    # a wet reach at a route's end has no dry landing past it for a span: the kit's own made ground carries the
    # road over it (its `fill`), at least `dry` over the water
    total = float(roadway.chain(np.asarray(line, float)[:, :2])[-1])
    k.setdefault("fill", [(0.0, ENDFILL), (total - ENDFILL, total)])
    st, cr = _settle(line, width, ground, **k)
    st = np.asarray(st, float)
    limit, lift = k.get("limit", .08), k.get("lift", .15)
    c = roadway.chain(st)
    # a crossing reaches its banks: where the land at a landing still lies more than REACH below the deck (a
    # ravine's wall past its water), the span grows by whole stock bays, up to MORE_BAYS a side, so the road is
    # never carried down into the ravine on a made bank
    def centre(v):
        qv, _ = roadway.along(st[:, :2], np.atleast_1d(np.asarray(v, float)))
        return ground(*qv.T)
    for kk in cr:
        pitch = roadway.STOCK[kk["kind"]]["pitch"]
        top = float(max(centre([kk["from"] - 3.0, kk["to"] + 3.0]).max(), centre([kk["from"] - 8.0, kk["to"] + 8.0]).max()))
        for side, sign in (("from", -1), ("to", 1)):
            for _ in range(MORE_BAYS):
                # a bay, or what is left to the route's last landing (the stock stretches a tenth either way)
                nxt = float(np.clip(kk[side] + sign * pitch, roadway.LANDING + .6, c[-1] - roadway.LANDING - .6))
                if float(centre([kk[side]])[0]) >= top - REACH or abs(nxt - kk[side]) < .3:
                    break
                kk[side] = nxt
        ends, _ = roadway.along(st[:, :2], np.array([kk["from"], kk["to"]]))
        kk["a"][:2], kk["b"][:2] = ends[0].tolist(), ends[1].tolist()
        kk["count"] = max(1, round(math.dist(ends[0], ends[1]) / pitch))
        kk["stretch"] = math.dist(ends[0], ends[1]) / (kk["count"] * pitch)
    lands = np.array([v for kk in cr for v in (kk["from"], kk["to"])], float)   # each crossing's landings: stations
    def clear_of(v, of):        # the values of v at least half a metre from every value of `of` (the kit's spacing)
        return v[np.min(np.abs(v[:, None] - of[None, :]), axis=1) >= .5] if len(of) and len(v) else v
    plan = clear_of(c, lands)                        # a plan station on a landing gives way to the landing
    plan = plan[np.r_[True, np.diff(plan) >= .5]] if len(plan) else plan
    marks_at = np.unique(np.r_[plan, lands])
    s = np.unique(np.r_[marks_at, clear_of(np.arange(0, c[-1], FOLLOW), marks_at)])
    q, n = roadway.along(st, s)
    z0 = np.interp(s, c, st[:, 2])
    held = np.zeros(len(s), bool)
    for kk in cr:
        on = (s >= kk["from"] - roadway.LANDING - 1e-6) & (s <= kk["to"] + roadway.LANDING + 1e-6)
        held |= on
        # the deck at its banks' own level (the kit's `bank`: the firm land just past each seat plus the lift, at
        # least the stock's clearance over the water), never lifted by the kit's upper grade towards a far hill: the
        # balanced grade below meets it, so its piers stand only as high as the water and the banks ask
        qb, nb = roadway.along(st[:, :2], np.array([kk["from"] - 3.0, kk["from"] - 8.0, kk["to"] + 3.0, kk["to"] + 8.0]))
        banks = [ground(*(qb + nb * o).T) for o in (0, -width / 2, width / 2)]
        deck = max(float(np.max(np.mean(banks, axis=0))) + lift,
                   k.get("water", 0.) + roadway.STOCK[kk["kind"]]["clear"])
        deck = min(deck, float(z0[on].max()))
        z0[on] = deck
        kk["a"][2] = kk["b"][2] = round(deck, 4)
    for key, at in (("start", 0.0), ("end", c[-1])):
        if k.get(key) is not None:
            held |= np.abs(s - at) <= roadway.LANDING + 1e-6
    half = width / 2
    land = np.mean([ground(*(q[:, :2] + n[:, :2] * o).T) for o in (0, -half, half)], axis=0) + lift
    t = np.where(held, z0, np.maximum(land, k.get("water", 0.) + k.get("dry", 1.2)))
    d = np.abs(s[:, None] - s[None, :]) * limit
    z = (np.max(t[None, :] - d, axis=1) + np.min(t[None, :] + d, axis=1)) / 2
    if held.any():
        z = np.clip(z, np.max((z0[held])[None, :] - d[:, held], axis=1), np.min((z0[held])[None, :] + d[:, held], axis=1))
    z[held] = z0[held]
    keep = np.ones(len(s), bool)
    marks = {round(float(v), 4) for v in marks_at}
    for i in range(1, len(s) - 1):
        if round(float(s[i]), 4) not in marks and keep[i - 1] and \
                abs(z[i] - np.interp(s[i], [s[i - 1], s[i + 1]], [z[i - 1], z[i + 1]])) < .012:
            keep[i] = False
    stations = np.column_stack((q[keep, :2], z[keep])).round(4).tolist()
    # the level line: what roadkit commits (newworld/sources/roads/levels) and lays again as surveyed stations. The
    # kit lays a span as the straight chord between its landings, its length the stock length (to - from): so no
    # station is kept inside a span, and the far landing stands that stock length from the near one along the chord
    ks = list(s[keep])
    lv = [list(v) for v in stations]
    for x in cr:
        i, j = int(np.argmin(np.abs(np.asarray(ks) - x["from"]))), int(np.argmin(np.abs(np.asarray(ks) - x["to"])))
        a, b = np.asarray(lv[i][:2]), np.asarray(lv[j][:2])
        d = (b - a) / max(float(np.hypot(*(b - a))), 1e-9)
        # the chord held inside the stock's stretch with a hair to spare, so rounding never puts it past the bound
        pitch = roadway.STOCK[x["kind"]]["pitch"]
        n = max(1, round((x["to"] - x["from"]) / pitch))
        length = float(np.clip(x["to"] - x["from"], n * pitch * .9 + .002, n * pitch * 1.1 - .002))
        lv[j][:2] = (a + d * length).round(4).tolist()
        del lv[i + 1:j], ks[i + 1:j]
    # a station closer than SPACING to the one before is folded away (the ends and the landings stay): the kit's lane
    # strip over a sliver of a segment at a bend has no UV area and the export refuses it
    fixed = {0, len(ks) - 1} | {int(np.argmin(np.abs(np.asarray(ks) - v))) for x in cr for v in (x["from"], x["to"])}
    keep2, last = [], None
    for i, v in enumerate(lv):
        if i in fixed or last is None or math.dist(v[:2], lv[last][:2]) >= SPACING:
            if i in fixed and keep2 and keep2[-1] not in fixed and math.dist(v[:2], lv[keep2[-1]][:2]) < SPACING:
                keep2.pop()
            keep2.append(i)
            last = i
    lv, ks = [lv[i] for i in keep2], [ks[i] for i in keep2]
    kc = roadway.chain(np.asarray(lv))
    def at(v):
        return round(float(kc[int(np.argmin(np.abs(np.asarray(ks) - v)))]), 4)
    (route / "level.json").write_text(json.dumps({"stations": lv, "spans": [
        {"from": at(x["from"]), "to": at(x["to"]), "kind": x["kind"]} for x in cr]}))
    return stations, cr


roadway.settle = settle
settlement.compile_site(route / "plan.json", out)
