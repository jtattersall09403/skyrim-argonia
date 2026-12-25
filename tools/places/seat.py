"""Seating: the one place that turns a ref's `seat` rule and a ground bundle into its height.

Used by the draft (to measure the source and seat our refs), the studio's /seat endpoint and the build's check.
`python -m tools.places seat <place_id>` re-seats a whole place on the current ground bundle and its land patches;
it rewrites only `pos[2]` of exterior refs and the ground stamp in place.json, and is idempotent.

Seat rule (`ref.seat`): `{mode, dz, on?, foot?}`
  ground  z = lowest ground under the footprint + dz (dz measured the same way in the source)
  above   z = ground at the origin + dz (things that stand off the ground at the source's height)
  water   z = water surface at the origin + dz
  stilts  z = max(ground, water) under the footprint + dz; posts reach the bed
  clear   z = highest ground under the footprint + dz (a raised thing whose underside cleared the ground everywhere)
  on      z = the supporting ref's seated z + dz (`on` is that ref's id in the same space)
  free    z is kept (interiors, markers the source placed in the air)
`foot` is the footprint `[x0, y0, x1, y1]` in the ref's own frame (yaw only), from the model's true geometry
(`model_bounds`), omitted for a point.
"""
from __future__ import annotations

import json
import math
import os
import sys
from array import array
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BUNDLES = ROOT / "out" / "places" / "bundles"
PLACES = Path(os.environ.get("PLACES_DIR") or ROOT / "newworld" / "places")   # the look audit points it at its golden scene
CELL = 4096.0
STEP = CELL / 32
NO_WATER = -1.0e6


class Ground:
    """Heights and water of one exterior space: a ground or source bundle, plus land patches."""

    def __init__(self, cells: dict[tuple[int, int], list[float]], water: dict[tuple[int, int], float],
                 default_water: float | None = None, sha: str | None = None):
        self.cells = cells          # (cx, cy) -> 33*33 heights, row-major south to north
        self.water_by_cell = water
        self.default_water = default_water
        self.sha = sha
        self.patched: set[tuple[int, int]] = set()

    @classmethod
    def load(cls, bundle_dir: Path | str, space: str = "exterior") -> "Ground":
        bdir = Path(bundle_dir)
        sdir = bdir / "spaces" / space
        meta = json.loads((sdir / "terrain.json").read_text())
        raw = array("f")
        raw.frombytes((sdir / "terrain.f32").read_bytes())
        if sys.byteorder != "little":
            raw.byteswap()
        cells, water = {}, {}
        n = 33 * 33
        for i, c in enumerate(meta["cells"]):
            key = (int(c["cell"][0]), int(c["cell"][1]))
            idx = c.get("heights_index", c.get("index", i))
            if idx is None:
                continue        # a cell without land
            cells[key] = list(raw[int(idx) * n:int(idx) * n + n])
            w = c.get("water")
            w = w.get("height") if isinstance(w, dict) else w
            if w is not None and abs(float(w)) < 1e30:   # 3.4e38: the worldspace's default level
                water[key] = float(w)
        sj = sdir / "space.json"
        dw = None
        if sj.exists():
            dw = (json.loads(sj.read_text()).get("water") or {}).get("default_height")
        sha = None
        bj = bdir / "bundle.json"
        if bj.exists():
            bmeta = json.loads(bj.read_text())
            stamp = bmeta.get("stamp") or {}
            ins = stamp.get("inputs") or {}
            # the ground's key: the world records the bundle stands on, so a place file names a new ground only
            # when those change (tools/places/worldparts.py)
            sha = (bmeta.get("world") or {}).get("key") or (bmeta.get("esm") or {}).get("sha256") or next(
                (v for k, v in sorted(ins.items()) if k.lower().endswith(".esm")), None)
        return cls(cells, water, dw, sha)

    # --- land patches (land.jsonl rows: {cell:[cx,cy], verts:[[row,col,dz]...]}) ---
    def apply_patches(self, rows: list[dict]) -> None:
        """The build's rule (tools/places/build.py plan_land): each row's dz is relative to the ground as loaded; a
        cell's rows add (edits.py and edits.js write a patch against their sum); a vertex is one global vertex, so a
        dz on a cell's edge moves every cell's copy of it, and two cells' copies of the same vertex must agree (the
        first is kept and the clash listed in `clashes`, as the build refuses it)."""
        per: dict[tuple[int, int], dict[tuple[int, int], float]] = {}
        self.clashes = getattr(self, "clashes", [])
        for r in rows:
            cx, cy = int(r["cell"][0]), int(r["cell"][1])
            if (cx, cy) not in self.cells:
                continue
            d = per.setdefault((cx, cy), {})
            for row, col, dz in r["verts"]:
                g = (cx * 32 + int(col), cy * 32 + int(row))
                d[g] = d.get(g, 0.0) + float(dz)
        target: dict[tuple[int, int], float] = {}
        for d in per.values():
            for g, dz in d.items():
                if g in target and abs(target[g] - dz) > 1e-6:
                    self.clashes.append((g, target[g], dz))
                    continue
                target[g] = dz
        for (gx, gy), dz in target.items():
            for cx in {gx // 32, (gx - 1) // 32}:
                for cy in {gy // 32, (gy - 1) // 32}:
                    col, row = gx - cx * 32, gy - cy * 32
                    h = self.cells.get((cx, cy))
                    if h is not None and 0 <= col <= 32 and 0 <= row <= 32:
                        h[row * 33 + col] += dz
                        self.patched.add((cx, cy))

    # --- queries ---
    def vertex(self, gx: int, gy: int) -> float | None:
        """Height at global vertex index (gx, gy) = world / 128; shared edges read from either cell."""
        cx, col = divmod(gx, 32)
        cy, row = divmod(gy, 32)
        h = self.cells.get((cx, cy))
        if h is not None and len(h) == 33 * 33:   # a cell with no land (a city world's cell under its buildings) reads as none
            return h[row * 33 + col]
        for dcx, dcy in ((-1, 0), (0, -1), (-1, -1)):
            h = self.cells.get((cx + dcx, cy + dcy))
            c2, r2 = col - 32 * dcx, row - 32 * dcy
            if h is not None and len(h) == 33 * 33 and c2 <= 32 and r2 <= 32:
                return h[r2 * 33 + c2]
        return None

    def has(self, x: float, y: float) -> bool:
        return (math.floor(x / CELL), math.floor(y / CELL)) in self.cells

    def height(self, x: float, y: float) -> float | None:
        fx, fy = x / STEP, y / STEP
        gx, gy = math.floor(fx), math.floor(fy)
        tx, ty = fx - gx, fy - gy
        v = [self.vertex(gx, gy), self.vertex(gx + 1, gy), self.vertex(gx, gy + 1), self.vertex(gx + 1, gy + 1)]
        if any(a is None for a in v):
            known = [a for a in v if a is not None]
            return sum(known) / len(known) if known else None
        # the land's own triangles: split along the cell quad's diagonal like the game's mesh
        if tx + ty <= 1:
            return v[0] + (v[1] - v[0]) * tx + (v[2] - v[0]) * ty
        return v[3] + (v[2] - v[3]) * (1 - tx) + (v[1] - v[3]) * (1 - ty)

    def water(self, x: float, y: float) -> float | None:
        w = self.water_by_cell.get((math.floor(x / CELL), math.floor(y / CELL)), self.default_water)
        return None if w is None or w <= NO_WATER else w

    def wet(self, x: float, y: float, margin: float = 0.0) -> bool:
        w, h = self.water(x, y), self.height(x, y)
        return w is not None and h is not None and h < w - margin

    def swum_to(self, pos, deep: float = 128.0) -> bool:
        """Whether a thing at `pos` stands deep enough under water that a player swims to it, and no path leads there."""
        w = self.water(pos[0], pos[1])
        return w is not None and pos[2] < w - deep

    def normal(self, x: float, y: float, d: float = STEP) -> tuple[float, float, float]:
        hx0, hx1 = self.height(x - d, y), self.height(x + d, y)
        hy0, hy1 = self.height(x, y - d), self.height(x, y + d)
        if None in (hx0, hx1, hy0, hy1):
            return (0.0, 0.0, 1.0)
        nx, ny, nz = -(hx1 - hx0) / (2 * d), -(hy1 - hy0) / (2 * d), 1.0
        m = math.sqrt(nx * nx + ny * ny + nz * nz)
        return (nx / m, ny / m, nz / m)

    def slope(self, x: float, y: float) -> float:
        """Slope in degrees at a point."""
        return math.degrees(math.acos(max(-1.0, min(1.0, self.normal(x, y)[2]))))

    def at(self, x: float, y: float) -> dict:
        """The /seat endpoint's answer."""
        h = self.height(x, y)
        return {"x": x, "y": y, "ground": h, "water": self.water(x, y), "slope": round(self.slope(x, y), 2),
                "normal": [round(a, 4) for a in self.normal(x, y)], "sha": self.sha}


# --- footprints ---
FOOTPRINTS = ROOT / "out" / "places" / "footprints.json"
_fp: dict | None = None


def _measured(m: str, base: dict) -> str:
    """The key a model's measurements are kept under. One of our kits' models is made again under its own name, with the
    bounds of its new shape in its row, so those bounds are part of its key; any other model never changes."""
    from tools.navmesh.meshes import own_kit
    return f"{m}|{json.dumps(base.get('bounds'))}" if own_kit(m) else m


def _kept(p: Path) -> dict:
    """A per-model cache read, without what an earlier kit model of the same name measured (a key with no bounds)."""
    from tools.navmesh.meshes import own_kit
    try:
        return {k: v for k, v in json.loads(p.read_text()).items() if "|" in k or not own_kit(k)}
    except (OSError, ValueError):
        return {}


def model_bounds(base: dict) -> list | None:
    """A base's true extent [[x0, y0, z0], [x1, y1, z1]] in its own frame: the mesh's own geometry (lane A's
    converter), cached per model under out/places/footprints.json; the record's bounds when there is no mesh.
    Bounds need not be centred on the origin: every footprint is taken from this, offsets and all."""
    global _fp
    m = str(base.get("model") or "").lower()
    if not m:
        return base.get("bounds")
    if _fp is None:
        _fp = _kept(FOOTPRINTS)
    k = _measured(m, base)
    if k not in _fp:
        b = None
        try:
            from tools.places import assets
            info = assets.mesh_info(m, bounds=base.get("bounds"))
            if info.get("tris"):
                b = info.get("bounds")
        except Exception:
            b = None
        _fp[k] = b
        _put_cache(FOOTPRINTS, _fp)
    return _fp[k] or base.get("bounds")


def _put_cache(p: Path, table: dict) -> None:
    """Write a per-model cache in one rename (the draft, the build and the studio read it while another writes: a
    half-written file read as empty would be written back empty)."""
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(f".{p.name}.{os.getpid()}.tmp")
        tmp.write_text(json.dumps(table, sort_keys=True))
        os.replace(tmp, p)
    except OSError:
        pass


WALK_TOPS = ROOT / "out" / "places" / "walk_tops.json"
_wt: dict | None = None


def top_at(tris, px: float = 0.0, py: float = 0.0) -> float | None:
    """The highest upward-facing triangle of tris (n, 3, 3) over (px, py): where one stands there; None if none."""
    import numpy as np
    T = np.asarray(tris, float).reshape(-1, 3, 3)
    if not len(T):
        return None
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    nrm = np.cross(e1, e2)
    ln = np.linalg.norm(nrm, axis=1)
    den = e1[:, 0] * e2[:, 1] - e2[:, 0] * e1[:, 1]
    v = np.array([px, py], float) - a[:, :2]
    dd = np.where(den == 0, 1.0, den)
    u = (v[:, 0] * e2[:, 1] - e2[:, 0] * v[:, 1]) / dd
    w = (e1[:, 0] * v[:, 1] - v[:, 0] * e1[:, 1]) / dd
    ok = (ln > 0) & (np.abs(nrm[:, 2]) >= 0.7 * np.maximum(ln, 1e-9)) & (den != 0) & (u >= 0) & (w >= 0) & (u + w <= 1)
    return float((a[:, 2] + u * e1[:, 2] + w * e2[:, 2])[ok].max()) if ok.any() else None


def _collision_tris(model: str):
    """The model's solid collision triangles (what the navmesh generator and the game walk on), or None."""
    from tools.navmesh import nif
    from tools.navmesh.meshes import cached_collision, own_kit, store_collision
    from tools.places import assets
    raw = assets.resolver().read(assets.norm(model, "meshes"))
    if raw is None:
        return None
    whole = own_kit(model)
    got = cached_collision(raw, whole)       # one store with the walking mesh's reader: a mesh's hull is worked out once
    if got is None:
        c = nif.collision(raw, whole=whole)
        keep = [i for i, layer in enumerate(c.layers) if layer in nif.SOLID_LAYERS]
        got = nif.Collision(c.tris[keep] if len(c.tris) else c.tris, c.layers[keep], c.skipped)
        store_collision(raw, got, whole)
    return got.tris if got.tris is not None and len(got.tris) else None


SOLID_GRID = 24          # a model's vertical profile: this many cells a side over its collision's plan
_profiles: dict = {}


def profile_of_tris(tris) -> dict | None:
    """A model's vertical profile from its collision triangles (n, 3, 3): over a SOLID_GRID square of plan cells, the
    lowest and highest collision point in each cell that any triangle covers (NaN where none does)."""
    if tris is None or not len(tris):
        return None
    lo, hi = tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0)
    n = SOLID_GRID
    span = np.maximum(hi[:2] - lo[:2], 1e-6)
    zmin, zmax = np.full((n, n), np.inf), np.full((n, n), -np.inf)
    for t in tris:
        uv = (t[:, :2] - lo[:2]) / span * n
        i0 = np.clip(np.floor(uv.min(axis=0)).astype(int), 0, n - 1)
        i1 = np.clip(np.floor(uv.max(axis=0)).astype(int), 0, n - 1)
        for i in range(i0[0], i1[0] + 1):
            for j in range(i0[1], i1[1] + 1):
                zmin[i, j], zmax[i, j] = min(zmin[i, j], t[:, 2].min()), max(zmax[i, j], t[:, 2].max())
    zmin[np.isinf(zmin)] = np.nan
    zmax[np.isinf(zmax)] = np.nan
    return {"lo": lo[:2], "span": span, "zmin": zmin, "zmax": zmax}


def solid_profile(model: str) -> dict | None:
    """The vertical profile of a model's collision (cached), or None when it has no readable collision."""
    m = str(model or "").lower()
    if m not in _profiles:
        try:
            _profiles[m] = profile_of_tris(_collision_tris(m))
        except Exception:
            _profiles[m] = None
    return _profiles[m]


def in_profile(prof: dict, local) -> bool:
    """Whether a point in the model's own frame is inside its solid: over a plan cell the collision covers, between
    that cell's lowest and highest collision point."""
    n = SOLID_GRID
    u = (np.asarray(local[:2], float) - prof["lo"]) / prof["span"] * n
    if u.min() < 0 or u.max() >= n:
        return False
    i, j = int(u[0]), int(u[1])
    z0, z1 = prof["zmin"][i, j], prof["zmax"][i, j]
    return bool(not np.isnan(z0) and z0 - 1.0 <= local[2] <= z1 + 1.0)


def walk_top(base: dict) -> float:
    """Where one walks on a walkway piece, as a height over its origin: the top of its collision at its centre (what
    the navmesh and the game walk on), cached per model; the record's top when it has no readable collision."""
    global _wt
    m = str(base.get("model") or "").lower()
    bb = base.get("bounds") or [[0, 0, 0], [0, 0, 0]]
    if not m:
        return float(bb[1][2])
    if _wt is None:
        _wt = _kept(WALK_TOPS)
    k = _measured(m, base)
    if k not in _wt:
        t = None
        try:
            tris = _collision_tris(m)
            t = top_at(tris) if tris is not None else None
        except Exception:
            t = None
        _wt[k] = t
        _put_cache(WALK_TOPS, _wt)
    return float(_wt[k]) if _wt[k] is not None else float(bb[1][2])


def foot_box(foot) -> tuple[float, float, float, float]:
    """A seat rule's footprint as (x0, y0, x1, y1) in the ref's frame; the older [hx, hy] form is centred."""
    if len(foot) == 2:
        return (-foot[0], -foot[1], foot[0], foot[1])
    return tuple(foot)


def foot_radius(foot) -> float:
    x0, y0, x1, y1 = foot_box(foot)
    return max(math.hypot(x, y) for x in (x0, x1) for y in (y0, y1))


def foot_area(foot) -> float:
    x0, y0, x1, y1 = foot_box(foot)
    return (x1 - x0) * (y1 - y0)


def to_local(x: float, y: float, rz: float, px: float, py: float) -> tuple[float, float]:
    """A world point in a ref's frame (the inverse of its clockwise yaw)."""
    c, s = math.cos(rz), math.sin(rz)
    dx, dy = px - x, py - y
    return (dx * c - dy * s, dx * s + dy * c)


def foot_points(x: float, y: float, rz: float, foot: list[float] | None, n: int = 3) -> list[tuple[float, float]]:
    """Sample points over a footprint (n x n grid incl. corners) at its true place in the ref's frame, yaw only;
    the origin when foot is None."""
    if not foot:
        return [(x, y)]
    x0, y0, x1, y1 = foot_box(foot)
    c, s = math.cos(rz), math.sin(rz)
    pts = []
    for i in range(n):
        for j in range(n):
            u = x0 + (x1 - x0) * i / (n - 1)
            v = y0 + (y1 - y0) * j / (n - 1)
            # Skyrim's yaw turns clockwise seen from above
            pts.append((x + u * c + v * s, y - u * s + v * c))
    return pts


def foot_ground(g: Ground, x: float, y: float, rz: float, foot, stilts: bool = False) -> float | None:
    hs = []
    for px, py in foot_points(x, y, rz, foot, 5):
        h = g.height(px, py)
        if h is None:
            continue
        if stilts:
            w = g.water(px, py)
            h = max(h, w) if w is not None else h
        hs.append(h)
    return min(hs) if hs else None


def foot_high(g: Ground, x: float, y: float, rz: float, foot) -> float | None:
    hs = [h for h in (g.height(px, py) for px, py in foot_points(x, y, rz, foot, 5)) if h is not None]
    return max(hs) if hs else None


def foot_relief(g: Ground, x: float, y: float, rz: float, foot) -> float:
    hs = [h for h in (g.height(px, py) for px, py in foot_points(x, y, rz, foot, 5)) if h is not None]
    return (max(hs) - min(hs)) if hs else 0.0


def reference_z(g: Ground, mode: str, x: float, y: float, rz: float, foot, on_z: float | None = None) -> float | None:
    """The height a seat rule measures from (dz is added to this)."""
    if mode == "ground":
        return foot_ground(g, x, y, rz, foot)
    if mode == "above":
        return g.height(x, y)
    if mode == "clear":
        return foot_high(g, x, y, rz, foot)
    if mode == "water":
        w = g.water(x, y)
        return w if w is not None else g.height(x, y)
    if mode == "stilts":
        return foot_ground(g, x, y, rz, foot, stilts=True)
    if mode == "on":
        return on_z
    return None


def seat_z(ref: dict, g: Ground, placed: dict[str, dict] | None = None) -> float:
    """The seated z of one ref; `placed` maps ids to already-seated refs of the same space (for mode `on`)."""
    s = ref.get("seat") or {"mode": "free"}
    mode = s.get("mode", "free")
    x, y, z = ref["pos"]
    if mode == "free":
        return z
    on_z = None
    if mode == "on":
        sup = (placed or {}).get(s.get("on"))
        if sup is None:
            return z
        on_z = sup["pos"][2]
    base = reference_z(g, mode, x, y, ref.get("rot", [0, 0, 0])[2], s.get("foot"), on_z)
    if base is None:
        return z
    return round(base + float(s.get("dz", 0.0)), 3)


def pin(ref: dict, z: float, g: Ground, placed: dict[str, dict] | None = None) -> dict | None:
    """ref's seat with its dz set so that seat_z gives `z`: a piece placed by plan or by hand keeps its seat rule true,
    so every later seating finds it where it was put. A free seat, or one whose support is unknown, is kept."""
    s = ref.get("seat")
    if not s or s.get("mode", "free") == "free":
        return s
    if s.get("mode") == "on" and (placed or {}).get(s.get("on")) is None:
        return s
    base = seat_z(dict(ref, seat=dict(s, dz=0.0)), g, placed)
    return dict(s, dz=round(z - base, 3))


def seat_all(refs: list[dict], g: Ground) -> int:
    """Seat refs in dependency order (supporters first); returns how many z values changed."""
    by_id = {r["id"]: r for r in refs}
    done: dict[str, dict] = {}
    changed = 0

    def visit(r, stack=()):
        nonlocal changed
        if r["id"] in done:
            return
        on = (r.get("seat") or {}).get("on")
        if on and on in by_id and on not in stack:
            visit(by_id[on], stack + (r["id"],))
        z = seat_z(r, g, done)
        if abs(z - r["pos"][2]) > 1e-3:
            changed += 1
            r["pos"][2] = z
        done[r["id"]] = r

    for r in refs:
        visit(r)
    return changed


# --- place files ---
def read_jsonl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]


def write_jsonl(p: Path, rows: list[dict]) -> None:
    from tools.places import hands      # inside a stage run the hands' rows are kept (tools/places/hands.py)
    hands.write_rows(p, rows)


def ground_for(place_id: str, bundles: Path = BUNDLES, places: Path = PLACES) -> Ground:
    from tools.places import variant
    g = Ground.load(bundles / variant.ground(place_id))
    g.apply_patches(read_jsonl(places / place_id / "land.jsonl"))
    return g


def reseat_place(place_id: str, bundles: Path = BUNDLES, places: Path = PLACES) -> int:
    g = ground_for(place_id, bundles, places)
    pdir = places / place_id
    p = pdir / "spaces" / "exterior" / "refs.jsonl"
    refs = read_jsonl(p)
    n = seat_all(refs, g)
    write_jsonl(p, sorted(refs, key=lambda r: r["id"]))
    pj = pdir / "place.json"
    if pj.exists():
        place = json.loads(pj.read_text())
        if place.get("ground", {}).get("sha") != g.sha:
            place.setdefault("ground", {})["sha"] = g.sha
            pj.write_text(json.dumps(place, indent=1, ensure_ascii=False) + "\n")
    return n


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python -m tools.places seat <place_id>", file=sys.stderr)
        return 2
    n = reseat_place(argv[0])
    print(f"seat {argv[0]}: {n} refs moved")
    return 0
