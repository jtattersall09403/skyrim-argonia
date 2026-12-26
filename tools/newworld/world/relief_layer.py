"""The relief layer: new hills laid over the province's fixed ground as one added layer of height, never negative,
shaped round every place and road where they stand (the owner's approval of 2026-12-15; the plan
~/.argonia/state/relief-plan.md sections 3, 4, 4b, 5, 7; ruling A-relief-fits-places-where-they-are).

    python3 -m tools.newworld.world.relief_layer forms      # the explicit forms from the region rows: run once, committed
    python3 -m tools.newworld.world.relief_layer build      # the layer: out/newworld/relief/delta.npy + manifest.json
    python3 -m tools.newworld.world.relief_layer check      # the proofs (built places, water edge, roads, fits, steps)
    python3 -m tools.newworld.world.relief_layer current    # exit 0 when the layer on disk is today's key

Sources (newworld/sources/relief/): `landforms.json` (one row per region: its form and numbers), `forms.jsonl` (every
discrete form as its own row: towers, buttes, pits, the forms fitted to places; written by `forms`, then the
source of truth, edited by hand), `layers.json` (the switch: `enabled` false leaves the layer empty and the world
the base's to the byte; `regions` narrows it), `kept.json` (the hills as made, and what they were shaped round: `build` starts from them and
lays again only what changed, relief_local.py; `build --again-because-the-owner-asked` alone shapes the whole province).

How a sample's lift is made, in order (each step local, so the province is worked in blocks of 16 x 16 cells with a
halo of 4 cells, memory bounded by one block): the region's own field (terraces, hummocks, banks cut by ravines,
the scarp, mounds, old river banks), faded to nothing over FADE_M inside the region's border, so no ground outside a
relief region changes; the explicit forms; the pits cut back to today's ground; nothing within WATER_KEEP_M of water,
full by WATER_KEEP_M + WATER_RAMP_M, so no waterline moves. Then every place keeps its own ground: a built place
today's heights (its place layer's cells whole, its pads and its core), an unbuilt place one value; the land round
it is graded to it at no more than PLACE_SLOPE_DEG, as wide as the height to be met needs. Then every road's height
is solved first (its grade under its class limit less GRADE_MARGIN, water crossings pinned at today's height,
junctions at one shared height, a dry ravine crossed only where one bridge span of the held kit reaches, otherwise
pinched), and the land beside it graded to it at no more than ROAD_SLOPE_DEG.

Out (never git): `out/newworld/relief/delta.npy` (int16 VHGT steps, the LAND grid, row 0 north), `manifest.json`
(key, cells changed, crossings, per-region numbers), `roads.npz` (each road's solved samples, for the check).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[3]
OUT = Path(os.environ.get("NW_OUT", REPO / "out/newworld"))
SRC = REPO / "newworld/sources/relief"
DB = REPO / "newworld/story/data/db"
M = 128 / 70.0          # metres a sample
STEP = 8                # game units a VHGT step
UPM = 70.0
CELL = 32               # samples a cell
BLOCK = 16              # cells a block side
HALO = 4                # cells of halo
FADE_M = 150.0
WATER_KEEP_M = 20.0
WATER_RAMP_M = 30.0
PLACE_SLOPE_DEG = 30.0
ROAD_SLOPE_DEG = 35.0
GRADE_MARGIN = 0.04
BAND_MAX_M = 200.0      # a join is never wider: the halo (234 m) holds it
SPAN_M = 16.0           # one CypressStockadeBridgeB04 (17.6 m deck, 0.8 m seated each bank)
RAVINE_M = 6.0
FLAT = ("murkwood", "tulmek-washes", "banujha-basin", "kotherra-mangroves", "lake-ulaish", "ultherus-swamp",
        "aunike-ridge", "skeith-isle")
WET = {"swamp", "island", "lakeshore", "seabed", "coast"}
NOT_BUILT = {"proving-ground"}      # owner, 2026-12-14: the Proving Ground is no place


def sstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---- noise anchored to the picture's grid: the same sample gets the same value whatever block it is made in ----
def _hash(ix, iy, seed):
    h = (ix.astype(np.uint64) * np.uint64(73856093)) ^ (iy.astype(np.uint64) * np.uint64(19349663)) ^ np.uint64(seed * 83492791 + 1)
    h &= np.uint64(0xFFFFFFFF)
    h = ((h ^ (h >> np.uint64(13))) * np.uint64(1274126177)) & np.uint64(0xFFFFFFFF)
    h ^= h >> np.uint64(16)
    return (h & np.uint64(0xFFFFFF)).astype(np.float32) / np.float32(0x1000000)


def vnoise(R, C, cell_m, seed):
    """Value noise on a lattice cell_m wide, at global sample rows R and columns C (broadcastable)."""
    y, x = R * (M / cell_m), C * (M / cell_m)
    iy, ix = np.floor(y), np.floor(x)
    fy, fx = sstep(y - iy), sstep(x - ix)
    iy, ix = iy.astype(np.int64) + 1_000_000, ix.astype(np.int64) + 1_000_000
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(R, C, cell_m, seed, octaves=4):
    t, a, s = 0.0, 1.0, 0.0
    for o in range(octaves):
        t = t + a * vnoise(R, C, cell_m / 2 ** o, seed + o)
        s += a
        a *= 0.5
    return t / s


# ---- inputs ----
class World:
    def __init__(self, out: Path = OUT):
        self.out = out
        man = json.loads((out / "plugin/land/manifest.json").read_text())
        self.land_key = man["key"]
        g = man["grid"]
        self.H, self.W = g["height"], g["width"]
        self.ox, self.oy = g["origin_x"], g["origin_y"]
        self.cx0, self.cy_top = g["cx0"], g["cy_top"]
        self.lim = np.load(out / "plugin/land/limited.npy", mmap_mode="r")
        self.region = np.load(out / "landcover/region.npy", mmap_mode="r")
        self.flags = np.load(out / "landcover/flags.npy", mmap_mode="r")
        self.regions = json.loads((out / "landcover/legend.json").read_text())["regions"]

    def rc(self, x, y):
        return (self.oy - np.asarray(y, float)) / 128.0, (np.asarray(x, float) - self.ox) / 128.0

    def cell_of(self, r, c):
        return self.cx0 + int(c) // CELL, self.cy_top - int(r) // CELL

    def window(self, r0, r1, c0, c1):
        r0, c0 = max(r0, 0), max(c0, 0)
        r1, c1 = min(r1, self.H), min(c1, self.W)
        return r0, r1, c0, c1


def jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()] if p.exists() else []


def built_places() -> dict[str, set]:
    """{built place: the cells its place layer patches}. A built place is a folder with exterior refs."""
    out = {}
    for d in sorted((REPO / "newworld/places").iterdir()):
        if "@" in d.name or d.name in NOT_BUILT or not (d / "spaces/exterior/refs.jsonl").exists():
            continue
        out[d.name] = {tuple(json.loads(ln)["cell"]) for ln in (d / "land.jsonl").read_text().splitlines()
                       if ln.strip()} if (d / "land.jsonl").exists() else set()
    return out


def sources_digest() -> str:
    h = hashlib.sha256()
    for p in sorted(SRC.glob("*")):
        h.update(p.name.encode() + p.read_bytes())
    for t in ("road", "road_vertex", "road_node", "road_class"):
        h.update((DB / f"{t}.jsonl").read_bytes())
    cols = ("id", "world_x", "world_y", "footprint_radius_m", "siting", "on_water")    # what the layer reads of a place
    h.update(json.dumps([[p.get(c) for c in cols] for p in jsonl(DB / "place.jsonl")]).encode())
    h.update(json.dumps(sorted((k, sorted(v)) for k, v in built_places().items())).encode())
    h.update(Path(__file__).read_bytes())
    return h.hexdigest()[:16]


def layer_on() -> tuple[bool, set | None]:
    p = SRC / "layers.json"
    d = json.loads(p.read_text()) if p.exists() else {}
    on = bool(d.get("enabled")) or os.environ.get("NW_RELIEF") == "on"   # "on": a trial on a copy, never the real run
    return on, (set(d["regions"]) if d.get("regions") else None)


# ---- the region fields ----
def key_of(w: World) -> str:
    """The layer's key: with the hills kept (kept.json), the kept heights and the changes laid over them; without, every input."""
    from tools.newworld.world import relief_local
    on, only = layer_on()
    k = relief_local.kept(w) if on else None
    return f"{w.land_key}:{relief_local.key(w, k) if k else sources_digest()}:{int(on)}:{','.join(sorted(only or []))}"


def field(w: World, R, C, reg, dw, rows: dict, only: set | None):
    """The regions' own fields (metres) on a block: R, C global index grids, reg region indices, dw metres to water."""
    F = np.zeros(reg.shape, np.float32)
    for name, row in rows.items():
        if name not in w.regions or name in FLAT or (only is not None and name not in only):
            continue
        m = reg == w.regions.index(name)
        if not m.any():
            continue
        fade = sstep(ndi.distance_transform_edt(m) * M / FADE_M)
        k, s = row["form"], row["seed"]
        if k == "terraces":            # stepped terraces, a steep riser at each step
            plat = sstep((fbm(R, C, row["cell_m"], s) - 0.45) / 0.12) * row["steps"]
            st = np.floor(plat)
            f = (st + sstep((plat - st - 0.75) / 0.25)) * row["step_m"]
        elif k == "hummocks":
            f = row["h_m"] * sstep((fbm(R, C, row["cell_m"], s) - 0.45) / 0.2)
        elif k == "banks":             # raised banks with flat crowns and steep edges, split by ravines at today's floor
            n = fbm(R, C, row["cell_m"], s)
            crown = row["h_lo_m"] + (row["h_hi_m"] - row["h_lo_m"]) * fbm(R, C, 300, s + 20, 2)
            rid = np.abs(fbm(R, C, row["ravine_cell_m"], s + 10, 3) - 0.5)
            f = sstep((n - 0.3) / 0.1) * crown * sstep((rid - row["ravine_half"]) / row["ravine_edge"])
        elif k == "scarp":             # a scarp set back from the shore, its top rolling
            f = sstep((dw - row["back_m"]) / row["rise_m"]) * (row["h_lo_m"] + (row["h_hi_m"] - row["h_lo_m"]) * fbm(R, C, 400, s, 2))
        elif k == "mounds":
            f = sstep((fbm(R, C, row["cell_m"], s) - 0.5) / 0.15) * (row["h_lo_m"] + (row["h_hi_m"] - row["h_lo_m"]) * fbm(R, C, 500, s + 10, 2))
        elif k == "levees":
            f = np.exp(-((dw - row["back_m"]) / 30.0) ** 2) * (row["h_lo_m"] + (row["h_hi_m"] - row["h_lo_m"]) * fbm(R, C, 300, s, 2))
        else:
            raise ValueError(f"{name}: unknown form {k}")
        F = np.maximum(F, (f * fade * m).astype(np.float32))
    return F


def form_profile(f: dict, R, C, w: World):
    """One explicit form's height (metres) at global rows R, columns C."""
    r, c = w.rc(f["x"], f["y"])
    dy, dx = (R - r) * M, (C - c) * M
    ang = np.arctan2(dy, dx)
    k = f["kind"]
    if k == "bank":
        a = np.radians(f.get("axis", 0))
        u, v = dx * np.cos(a) - dy * np.sin(a), dx * np.sin(a) + dy * np.cos(a)
        q = np.sqrt((u / f.get("len", 1)) ** 2 + v ** 2) / f["r"]
        return f["h"] * sstep(1 - q)
    wob = 1 + sum(a_ * np.sin(n * ang + p) for n, a_, p in f.get("lobes", []))
    q = np.hypot(dx, dy) / (f["r"] * wob)
    top = f.get("top", 0.5)
    if k in ("tower", "butte"):   # steep flanks, a domed (tower) or flat (butte) crown
        dome = 0.25 if k == "tower" else 0.05
        prof = np.where(q < top, 1 - dome * (q / top) ** 2, (1 - dome) * sstep((1 - q) / (1 - top)) ** 0.6)
        return f["h"] * np.clip(prof, 0, 1)
    if k == "knoll":
        return f["h"] * sstep(1 - q)
    raise ValueError(f"form {f.get('id')}: unknown kind {k}")


def forms_on(w: World, forms, R, C, r0, r1, c0, c1, F, only):
    for f in forms:
        if only is not None and f.get("region") not in only:
            continue
        r, c = w.rc(f["x"], f["y"])
        k = (f["r"] * f.get("len", 1) * 1.5) / M + 2
        if r + k < r0 or r - k > r1 or c + k < c0 or c - k > c1:
            continue
        if f["kind"] == "pit":
            q = np.hypot((R - r) * M, (C - c) * M) / f["r"]
            F[:] = F * sstep((q - 0.92) / 0.08) + 2.0 * np.exp(-((q - 1.15) / 0.18) ** 2) * (F > 1)
        else:
            F[:] = np.maximum(F, form_profile(f, R, C, w))


# ---- places ----
def places(w: World, built: dict, Ffun, rows: list[dict] | None = None):
    """[(id, value m, own-ground mask window)]: each place's own ground and the one value it keeps."""
    P = jsonl(DB / "place.jsonl") if rows is None else rows
    out = []
    for p in P:
        r, c = w.rc(p["world_x"], p["world_y"])
        if not (0 <= r < w.H and 0 <= c < w.W):
            continue
        R_ = p.get("footprint_radius_m") or 40.0
        reach = int((1.3 * R_ + 520) / M) + 2
        r0, r1, c0, c1 = w.window(int(r) - reach, int(r) + reach, int(c) - reach, int(c) + reach)
        Y, X = np.ogrid[r0:r1, c0:c1]
        d2 = ((Y - r) ** 2 + (X - c) ** 2) * M * M
        fl = np.asarray(w.flags[r0:r1, c0:c1])
        own = (((fl & 2) > 0) & (d2 < (1.3 * R_) ** 2)) | (d2 < min(R_, 30.0) ** 2)
        if p["id"] in built:
            for cx, cy in built[p["id"]]:
                a, b = (w.cy_top - cy) * CELL - r0, (cx - w.cx0) * CELL - c0
                own[max(a, 0):max(a + CELL + 1, 0), max(b, 0):max(b + CELL + 1, 0)] = True
        land = np.asarray(w.lim[r0:r1, c0:c1]) > 0
        dw = ndi.distance_transform_edt(land) * M
        near = float(dw[own].min()) if own.any() else 0.0
        if p["id"] in built or p.get("siting") in WET or near < WATER_KEEP_M or p.get("on_water"):
            v = 0.0
        else:
            v = min(float(Ffun(int(r), int(c))), max(near - 20.0, 0.0) * 0.146)
        out.append((p["id"], v, (r0, c0, own), p["id"] in built))
    return out


# ---- the solve ----
def block_list(w: World):
    for br in range(0, w.H - 1, BLOCK * CELL):
        for bc in range(0, w.W - 1, BLOCK * CELL):
            yield br, min(br + BLOCK * CELL + 1, w.H), bc, min(bc + BLOCK * CELL + 1, w.W)


class Ctx:
    def __init__(self, w: World):
        self.w = w
        self.rows = json.loads((SRC / "landforms.json").read_text())["regions"]
        self.forms = jsonl(SRC / "forms.jsonl")
        self.on, self.only = layer_on()
        self.built = built_places()
        self.pl = []

    def F(self, r0, r1, c0, c1):
        """F (the forms, water edge applied), dw and land on a window."""
        w = self.w
        R, C = np.ogrid[r0:r1, c0:c1]
        R = R.astype(np.float64)
        C = C.astype(np.float64)
        base = np.asarray(w.lim[r0:r1, c0:c1])
        land = base > 0
        dw = (ndi.distance_transform_edt(land) * M).astype(np.float32)
        reg = np.asarray(w.region[r0:r1, c0:c1])
        F = field(w, R, C, reg, dw, self.rows, self.only)
        forms_on(w, self.forms, R, C, r0, r1, c0, c1, F, self.only)
        # nothing outside a relief region: every form fades out over FADE_M inside the regions' border
        act = [w.regions.index(n) for n in self.rows if n in w.regions and n not in FLAT
               and (self.only is None or n in self.only)]
        F *= sstep(ndi.distance_transform_edt(np.isin(reg, act)) * M / FADE_M)
        F *= land
        F *= sstep((dw - WATER_KEEP_M) / WATER_RAMP_M)
        return F.astype(np.float32), dw, land

    def F_at(self, r, c):
        h = HALO * CELL
        r0, r1, c0, c1 = self.w.window(r - h, r + h + 1, c - h, c + h + 1)
        return self.F(r0, r1, c0, c1)[0][r - r0, c - c0]

    def G(self, r0, r1, c0, c1):
        """The forms with every place's own ground set and the land round it graded to it."""
        F, dw, land = self.F(r0, r1, c0, c1)
        pid = np.full(F.shape, -1, np.int32)
        for i, (_, v, (pr, pc, own), _) in enumerate(self.pl):
            a0, b0 = max(pr, r0), max(pc, c0)
            a1, b1 = min(pr + own.shape[0], r1), min(pc + own.shape[1], c1)
            if a0 >= a1 or b0 >= b1:
                continue
            sub = own[a0 - pr:a1 - pr, b0 - pc:b1 - pc]
            view = pid[a0 - r0:a1 - r0, b0 - c0:b1 - c0]
            view[sub] = i
        inside = pid >= 0
        if not inside.any():
            return F, F, dw, land, inside, None
        pval = np.array([p[1] for p in self.pl], np.float32)
        dp, idx = ndi.distance_transform_edt(~inside, return_indices=True)
        dp = dp.astype(np.float32) * M
        pv = pval[pid[idx[0], idx[1]]]
        tan = np.tan(np.radians(PLACE_SLOPE_DEG)) / 1.5
        band = np.clip(np.abs(F - pv) / tan, 25.0, BAND_MAX_M)
        G = pv + (F - pv) * sstep(dp / band)
        G = np.where(inside, pv, G).astype(np.float32)
        return F, G, dw, land, inside, np.where(inside, pval[np.maximum(pid, 0)], 0)


def bil(a, r, c):
    r0 = np.clip(r.astype(int), 0, a.shape[0] - 2)
    c0 = np.clip(c.astype(int), 0, a.shape[1] - 2)
    fr, fc = r - r0, c - c0
    return (a[r0, c0] * (1 - fr) * (1 - fc) + a[r0 + 1, c0] * fr * (1 - fc) + a[r0, c0 + 1] * (1 - fr) * fc
            + a[r0 + 1, c0 + 1] * fr * fc)


def road_samples(w: World):
    roads = {r["id"]: r for r in jsonl(DB / "road.jsonl")}
    rv: dict[str, list] = {}
    for q in jsonl(DB / "road_vertex.jsonl"):
        rv.setdefault(q["road_id"], []).append((q["seq"], q["world_x"], q["world_y"]))
    out = {}
    for k, v in rv.items():
        v.sort()
        xs, ys = np.array([a[1] for a in v]), np.array([a[2] for a in v])
        L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)) / UPM)])
        if L[-1] < 2:
            continue
        s = np.arange(0, L[-1], 2.0)
        rr, cc = w.rc(np.interp(s, L, xs), np.interp(s, L, ys))
        ok = (rr >= 0) & (rr < w.H - 1) & (cc >= 0) & (cc < w.W - 1)
        if ok.sum() >= 3:
            out[k] = (rr[ok], cc[ok], s[ok])
    return roads, out


def solve1(want, pin, allow):
    d = want.copy()
    for i in range(1, len(d)):
        d[i] = min(d[i], d[i - 1] + allow[i])
    for i in range(len(d) - 2, -1, -1):
        d[i] = min(d[i], d[i + 1] + allow[i])
    up = np.where(pin, want, -1e9)
    for i in range(1, len(d)):
        up[i] = max(up[i], up[i - 1] - allow[i])
    for i in range(len(d) - 2, -1, -1):
        up[i] = max(up[i], up[i + 1] - allow[i])
    return np.maximum(d, up)


def under_roads(w: World, ctx: Ctx, block, rs, Gs, Bs, Ds, Ps) -> None:
    """The graded forms, today's ground, the water distance and the place value under each road sample of a block."""
    r0, r1, c0, c1 = block
    h = HALO * CELL
    a0, a1, b0, b1 = w.window(r0 - h, r1 + h, c0 - h, c1 + h)
    _, G, dw, _, inside, pvals = ctx.G(a0, a1, b0, b1)
    base = np.asarray(w.lim[a0:a1, b0:b1], np.float32) * STEP / UPM
    for k, (rr, cc, _) in rs.items():
        sel = (rr >= r0) & (rr < r1 - 1) & (cc >= c0) & (cc < c1 - 1)
        if not sel.any():
            continue
        lr, lc = rr[sel] - a0, cc[sel] - b0
        Gs[k][sel] = bil(G, lr, lc)
        Bs[k][sel] = bil(base, lr, lc)
        Ds[k][sel] = bil(dw, lr, lc)
        ins = inside[lr.astype(int), lc.astype(int)]
        pv = Ps[k][sel]
        pv[ins] = pvals[lr.astype(int), lc.astype(int)][ins]
        Ps[k][sel] = pv


def road_wants(w: World, k, rr, cc, G, B, D, P, roads, cls):
    """(wanted height, pinned, rise allowed a sample, on a bridge, crossings) of one road from what lies under it."""
    crossings = []
    want = ndi.uniform_filter1d(G, 15)
    pin = D < WATER_KEEP_M
    want[pin] = 0
    inp = ~np.isnan(P)
    want[inp] = P[inp]
    pin = pin | inp
    n_ = len(want)
    lmax = np.array([want[max(0, i - 40):i + 1].max() for i in range(n_)])
    rmax = np.array([want[i:i + 41].max() for i in range(n_)])
    depth = np.minimum(lmax, rmax) - want
    lab, nl = ndi.label(depth >= 2.0)
    onb = np.zeros(n_, bool)
    for j in range(1, nl + 1):
        ix = np.flatnonzero(lab == j)
        if depth[ix].max() < RAVINE_M or pin[ix].any():
            continue
        a, b = max(ix[0] - 1, 0), min(ix[-1] + 1, n_ - 1)
        width = (b - a) * 2.0
        want[a:b + 1] = np.linspace(want[a], want[b], b - a + 1)
        if width <= SPAN_M:
            kind = "one span"
            onb[a + 1:b] = True
        else:
            kind = "pinched to one span"
            mid, hw_ = (a + b) // 2, int(SPAN_M / 4)
            onb[mid - hw_:mid + hw_] = True
        m_ = (a + b) // 2
        crossings.append(dict(road=k, cls=roads[k]["road_class_id"], width_m=round(width, 1),
                              depth_m=round(float(depth[ix].max()), 1), kind=kind,
                              x=round(float(cc[m_] * 128 + w.ox), 1), y=round(float(w.oy - rr[m_] * 128), 1),
                              kit="CypressStockadeBridgeB04"))
    lim = cls[roads[k]["road_class_id"]]["grade_max"] - GRADE_MARGIN
    gb = ndi.maximum_filter1d(np.abs(np.gradient(B, 2.0)), 9)   # today's steepest grade within 8 m either side
    allow = np.clip(lim - gb, 0.0, None) * 2.0   # where today's grade is at the limit the lift adds none
    return want, pin, allow, onb, crossings


def graded(w: World, ctx: Ctx, block, rs, sol, bridged, roads, cls):
    """A block's heights in steps: the forms, the places' ground and the land graded to the solved roads; None when flat."""
    r0, r1, c0, c1 = block
    h = HALO * CELL
    a0, a1, b0, b1 = w.window(r0 - h, r1 + h, c0 - h, c1 + h)
    tanr = np.tan(np.radians(ROAD_SLOPE_DEG)) / 1.5
    F, G, dw, land, inside, pvals = ctx.G(a0, a1, b0, b1)
    if not G.any():
        return None
    rmask = np.zeros(G.shape, bool)
    rval = np.zeros(G.shape, np.float32)
    rhw = np.zeros(G.shape, np.float32)
    for k, (rr, cc, _) in rs.items():
        keep = ~bridged[k] & (rr >= a0) & (rr < a1) & (cc >= b0) & (cc < b1)
        if not keep.any():
            continue
        ri, ci = (rr[keep] - a0).astype(int), (cc[keep] - b0).astype(int)
        rmask[ri, ci] = True
        rval[ri, ci] = sol[k][keep]
        rhw[ri, ci] = cls[roads[k]["road_class_id"]]["width_m"] / 2
    D = G
    if rmask.any():
        dr, idx = ndi.distance_transform_edt(~rmask, return_indices=True)
        dr = dr.astype(np.float32) * M
        rv_, hw_ = rval[idx[0], idx[1]], rhw[idx[0], idx[1]]
        band = np.clip(np.abs(G - rv_) / tanr, 6.0, BAND_MAX_M)
        D = rv_ + (G - rv_) * sstep((dr - hw_) / band)
        D = np.where(dr <= hw_, rv_, D)
        D = np.where(dr > hw_ + band, G, D)
        D = np.where(inside, G, D)
    fixed = (dw < WATER_KEEP_M) | ~land
    D = np.where(fixed, 0, np.maximum(D, 0))
    D = ndi.gaussian_filter(D.astype(np.float32), 1.2)
    if rmask.any():
        D = np.where(dr <= hw_, rv_, D)     # the road's own bed stays as solved through the smoothing
    if pvals is not None:
        D = np.where(inside, pvals, D)
    D = np.where(fixed, 0, np.maximum(D, 0))
    steps = np.rint(D * UPM / STEP).astype(np.int16)
    return steps[r0 - a0:r1 - a0, c0 - b0:c1 - b0]


def build(out: Path = OUT, log=print, again: bool = False) -> dict:
    w = World(out)
    dest = out / "relief"
    dest.mkdir(parents=True, exist_ok=True)
    from tools.newworld.world import relief_local
    if layer_on()[0] and not again and (k := relief_local.kept(w)):
        return relief_local.build(w, k, dest, log)
    ctx = Ctx(w)
    key = key_of(w)
    tmp = dest / "delta.tmp.npy"
    delta = np.lib.format.open_memmap(tmp, mode="w+", dtype=np.int16, shape=(w.H, w.W))
    crossings, regions_n = [], {}
    if ctx.on:
        ctx.pl = places(w, ctx.built, ctx.F_at)
        log(f"relief: {len(ctx.pl)} places, {sum(v > 0 for _, v, _, _ in ctx.pl)} unbuilt lifted")
        roads, rs = road_samples(w)
        cls = {r["id"]: r for r in jsonl(DB / "road_class.jsonl")}
        Gs = {k: np.zeros(len(v[0]), np.float32) for k, v in rs.items()}
        Bs = {k: np.zeros(len(v[0]), np.float32) for k, v in rs.items()}
        Ds = {k: np.zeros(len(v[0]), np.float32) for k, v in rs.items()}
        Ps = {k: np.full(len(v[0]), np.nan, np.float32) for k, v in rs.items()}
        h = HALO * CELL
        blocks = list(block_list(w))
        # pass A: the graded forms under each road sample
        for n, (r0, r1, c0, c1) in enumerate(blocks):
            a0, a1, b0, b1 = w.window(r0 - h, r1 + h, c0 - h, c1 + h)
            if not (np.asarray(w.lim[a0:a1, b0:b1]) > 0).any():
                continue
            under_roads(w, ctx, (r0, r1, c0, c1), rs, Gs, Bs, Ds, Ps)
        # the roads: want, pins, ravines, the solve with junctions
        prep, bridged = {}, {}
        for k, (rr, cc, s) in rs.items():
            want, pin, allow, onb, xs = road_wants(w, k, rr, cc, Gs[k], Bs[k], Ds[k], Ps[k], roads, cls)
            crossings += xs
            prep[k] = (want, pin, allow)
            bridged[k] = onb
        nodes = {r["id"]: r for r in jsonl(DB / "road_node.jsonl")}
        nodefix = {}
        for k, (want, pin, _) in prep.items():
            for end, nid in ((0, roads[k]["from_node_id"]), (-1, roads[k]["to_node_id"])):
                if nid in nodes and not np.isnan(Ps[k][end]):
                    nodefix[nid] = float(Ps[k][end])
        nodev, sol = dict(nodefix), {}
        for _ in range(4):
            newv = {}
            for k, (want, pin, allow) in prep.items():
                w2, p2 = want.copy(), pin.copy()
                for end, nid in ((0, roads[k]["from_node_id"]), (-1, roads[k]["to_node_id"])):
                    if nid in nodefix:
                        w2[end], p2[end] = nodefix[nid], True
                    elif nid in nodev:
                        w2[end] = min(w2[end], nodev[nid])
                d = solve1(w2, p2, allow)
                sol[k] = d
                for end, nid in ((0, roads[k]["from_node_id"]), (-1, roads[k]["to_node_id"])):
                    newv[nid] = min(newv.get(nid, 1e9), float(d[end]))
            nodev = {**newv, **nodefix}
        np.savez_compressed(dest / "roads.npz", **{f"{k}": np.c_[rs[k][0], rs[k][1], rs[k][2], sol[k], bridged[k]]
                                                    for k in sol})
        # pass B: the land graded to the roads, per block
        for n, (r0, r1, c0, c1) in enumerate(blocks):
            a0, a1, b0, b1 = w.window(r0 - h, r1 + h, c0 - h, c1 + h)
            if not (np.asarray(w.lim[a0:a1, b0:b1]) > 0).any():
                continue
            steps = graded(w, ctx, (r0, r1, c0, c1), rs, sol, bridged, roads, cls)
            if steps is None:
                continue
            delta[r0:r1, c0:c1] = steps
            if n % 20 == 0:
                log(f"relief: block {n + 1}/{len(blocks)}")
        reg = w.region
        for i, name in enumerate(w.regions):
            m = np.asarray(reg) == i
            d = np.asarray(delta)[m]
            if d.size:
                regions_n[name] = {"samples": int(d.size), "lifted": int((d > 0).sum()),
                                   "max_m": round(float(d.max()) * STEP / UPM, 1)}
    if not ctx.on:
        np.savez_compressed(dest / "roads.npz")       # no roads solved: the layer is off
    delta.flush()
    del delta
    os.replace(tmp, dest / "delta.npy")
    d = np.load(dest / "delta.npy", mmap_mode="r")
    cells = _cells_changed(w, d) if ctx.on else []
    man = {"key": key, "content": content(dest / "delta.npy"), "land_key": w.land_key, "enabled": ctx.on, "regions": sorted(ctx.only) if ctx.only else None,
           "cells": [list(c) for c in cells], "crossings": crossings, "by_region": regions_n,
           "places": [{"id": i, "value_m": round(v, 2), "built": b} for i, v, _, b in ctx.pl]}
    (dest / "manifest.json").write_text(json.dumps(man, indent=1))
    log(f"relief: {'on' if ctx.on else 'off'}, {len(cells)} cells changed, {len(crossings)} ravine crossings")
    return man


def content(p: Path) -> str:
    """The layer's heights' own digest: what every reader is keyed on, so a run that gives the same heights from
    changed inputs (a place row the layer does not reach) makes nothing after it stale."""
    h = hashlib.blake2b(digest_size=16)
    with open(p, "rb") as f:
        while b := f.read(1 << 24):
            h.update(b)
    return h.hexdigest()


def _cells_changed(w: World, d) -> list[tuple[int, int]]:
    """Every cell with a changed vertex, a shared edge counting for both cells."""
    out = set()
    for br in range(0, w.H - 1, CELL):
        rows = np.asarray(d[br:br + CELL + 1])
        if not rows.any():
            continue
        for bc in range(0, w.W - 1, CELL):
            if rows[:, bc:bc + CELL + 1].any():
                out.add((w.cx0 + bc // CELL, w.cy_top - br // CELL))
    return sorted(out)


def current(out: Path = OUT) -> bool:
    p = out / "relief/manifest.json"
    if not p.exists() or not (out / "relief/delta.npy").exists():
        return False
    return json.loads(p.read_text())["key"] == key_of(World(out))


def rekey(out: Path = OUT, current_key: bool = False) -> None:
    """The layer's records given their heights' digest (the read's record only when it was derived from these heights),
    and, when rebuild.py rekey has proved the heights current, today's key."""
    p, d = out / "relief/manifest.json", out / "relief/read/done.json"
    m = json.loads(p.read_text())
    old = m["key"]
    m["content"] = content(out / "relief/delta.npy")
    if current_key:
        m["key"] = key_of(World(out))
    p.write_text(json.dumps(m, indent=1))
    dd = json.loads(d.read_text()) if d.exists() else None
    if dd and dd.get("key") == old:
        d.write_text(json.dumps(dict(dd, key=m["key"], content=m["content"]), indent=1))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("forms", "build", "check", "current", "keep"))
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--again-because-the-owner-asked", dest="again", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        build(a.out, again=a.again)
        return 0
    if a.cmd == "keep":
        import subprocess
        from tools.newworld.world import relief_local
        head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short=10", "HEAD"], capture_output=True, text=True).stdout.strip()
        print("relief: kept", relief_local.keep(a.out, head)["content"])
        return 0
    if a.cmd == "current":
        return 0 if current(a.out) else 1
    if a.cmd == "forms":
        from tools.newworld.world import relief_forms
        return relief_forms.main(a.out)
    from tools.newworld.world import relief_local
    if layer_on()[0] and (k := relief_local.kept(w := World(a.out))):
        return relief_local.check(w, k, a.out / "relief")
    from tools.newworld.world import relief_check
    return relief_check.main(a.out)


if __name__ == "__main__":
    sys.exit(main())
