"""Where a built piece meets the ground, is the seam dressed along its length (skill place-grounds, Bare ground)?

    python -m tools.places seams <place> [--all] [--outline]   each structure's seam: its length, how much has nothing
                                                      dressed near it, the share; the faults over MAX_BARE (--all every piece);
                                                      and how high its walked edge stands over the land (median, worst)

A seam is the line where a structure's mesh meets the land (`ground_line`: the crossing of its real triangles with
the ground, kept where the land half a metre out lies open), cut every STEP units: a kit slab, stair or apron runs on
under the ground past its plan outline, and the seam is where it comes out of the land. `--outline` (and a structure
with no mesh in the scene) uses the outline of what it stands on (its footprint's `feet` rings from the mesh's
columns, else its rings: tools/places/placemap.footprint, never its box) instead. A point is left out where a door
stands within DOOR_CLEAR or a walk (the map's paths) within WALK_CLEAR: those are kept clear. A point is dressed when a
piece that is not a structure (a plant, a grass clump, a stone, a decal, rubble) stands within REACH of it. The place's
map (out/places/maps/<place>.json, `placemap`) is the input, made level first; the map is made at a refresh, so the
place's exterior rows written since (a hand's dressing, a removal) are laid over it (`with_place_rows`) and a dressing
stroke is measured at once.
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np

STEP = 70.0           # 1 m
REACH = 70.0          # 1 m: a dressing piece this near the seam covers it (set from the stills of Giovesse's proved stretch)
DOOR_CLEAR = 140.0    # 2 m kept clear before a door
WALK_CLEAR = 70.0     # 1 m kept clear of a walk's line
STRUCT_AREA = 4 * 4900.0   # a footprint of 4 m2 or more is a structure, smaller is dressing
MIN_SEAM = 7 * 70.0   # a seam under 7 m is not judged
MAX_BARE = 0.25       # the share of a seam left bare that fails (place-grounds; set again from a proved stretch)
NATURAL = ("landscape/", "plants/", "clutter/", "trees/")   # a model of the land itself (rock piles, boulders, plants, logs) is dressing at any size
LOOSE = ("chips", "spoil", "litter")   # a kit's own heaps and scatters of broken stone: dressing too, by the word in the model's file
DEEP = 40.0           # a seam under more water than this has no ground a player sees meet it (place-grounds, The seams)


def structures(M: dict) -> set[str]:
    """The ids whose seams are judged: a built piece of 4 m2 or more; a rock pile, boulder, log or plant (its model under
    meshes/landscape, plants, trees or clutter) is the dressing a seam is given, never a structure to dress, whatever its size."""
    models, bm = M.get("models") or {}, M.get("base_models") or {}
    out = set()
    for r in M.get("refs") or []:
        if r.get("kind") in ("marker", "light", "door"):
            continue
        name = (bm.get(r.get("base")) or "").replace("\\", "/").lower()
        if natural(name):
            continue
        if float((models.get(bm.get(r.get("base")) or "") or {}).get("area") or 0) >= STRUCT_AREA:
            out.add(r["id"])
    return out


def natural(name: str) -> bool:
    """A model (its path, lower case, forward slashes) that is dressing whatever its size: of the land, or loose stone."""
    return name.startswith(NATURAL) or any(f"/{n}" in name for n in NATURAL) or loose(name)


def _seg(p, a, b) -> float:
    ax, ay = b[0] - a[0], b[1] - a[1]
    L = ax * ax + ay * ay
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


def _to_world(ring, pos, rz, scale):
    c, s = math.cos(rz), math.sin(rz)
    return [(pos[0] + scale * (u * c + v * s), pos[1] + scale * (-u * s + v * c)) for u, v in ring]


def walk(W, doors, walks, step: float = STEP):
    """The seam of one world ring W, every `step`: (point, its length, the outward normal) of each point kept, a door
    within DOOR_CLEAR or a walk's line within WALK_CLEAR left out (the `edge` verb lays its runs on these points)."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(W, W[1:] + W[:1]))
    sgn = 1.0 if area > 0 else -1.0     # counter-clockwise: outward is the edge's right
    for a, b in zip(W, W[1:] + W[:1]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L == 0:
            continue
        n = max(1, int(L // step))
        out = (sgn * (b[1] - a[1]) / L, -sgn * (b[0] - a[0]) / L)
        for k in range(n):
            p = (a[0] + (b[0] - a[0]) * (k + .5) / n, a[1] + (b[1] - a[1]) * (k + .5) / n)
            if any(math.dist(p, d) <= DOOR_CLEAR for d in doors):
                continue
            if any(_seg(p, w[i], w[i + 1]) <= WALK_CLEAR for w in walks for i in range(len(w) - 1)):
                continue
            yield p, L / n, out


GROUND_TOL = 2.0      # a mesh point within this of the land is on it
SHOWS = 8.0           # a mesh face less than this over the land does not show as a step out of it (a buried top
                      # lying at the land's level is no seam)
OUT_PROBE = 35.0      # half a metre out from a seam point the land must lie open (nothing of the piece over it)


def _ground_z(ground, xy) -> np.ndarray:
    return np.array([np.nan if (g := ground(float(x), float(y))) is None else float(g) for x, y in xy])


def _top_over(T: np.ndarray, Q: np.ndarray) -> np.ndarray:
    """The highest point of the triangles T over each plan point of Q (nan where none lies over it)."""
    out = np.full(len(Q), np.nan)
    lo, hi = T[:, :, :2].min(1), T[:, :, :2].max(1)
    for k, q in enumerate(Q):
        i = np.nonzero((lo[:, 0] <= q[0]) & (q[0] <= hi[:, 0]) & (lo[:, 1] <= q[1]) & (q[1] <= hi[:, 1]))[0]
        if not len(i):
            continue
        a, b, c = T[i, 0], T[i, 1], T[i, 2]
        v0, v1 = b[:, :2] - a[:, :2], c[:, :2] - a[:, :2]
        v2 = q[None] - a[:, :2]
        den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
        ok = np.abs(den) > 1e-9
        den = np.where(ok, den, 1.0)
        u = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
        v = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
        inn = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        if inn.any():
            z = a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2])
            out[k] = float(z[inn].max())
    return out


def ground_line(T: np.ndarray, ground, step: float = STEP, others: np.ndarray | None = None,
                water=None) -> list:
    """Where a piece's mesh (world triangles T) meets the land (ground: x, y -> height or None), as Bethesda's and
    the kit's slabs, stairs and aprons carry on under the ground past it: the line each triangle crosses the land on,
    kept where the land lies open half a metre and a metre and a half out from it, cut in lengths of at most `step`, ordered round the
    piece. `others`: the world triangles of the built pieces round it; a stretch where one of them shows over the land
    within REACH out of the line butts on that piece, with no land to dress, and is left out; `water` (x, y -> level or None): so is one
    under more than DEEP of water. Rows (point, its length,
    the outward normal in plan), as `walk` gives for an outline."""
    T = np.asarray(T, float).reshape(-1, 3, 3)
    if not len(T):
        return []
    V, inv = np.unique(np.round(T.reshape(-1, 3), 2), axis=0, return_inverse=True)
    H = (V[:, 2] - _ground_z(ground, V[:, :2]))[inv.ravel()].reshape(-1, 3) - SHOWS   # over the land by more than SHOWS
    mixed = np.nonzero((np.nanmax(H, 1) > 0) & (np.nanmin(H, 1) < 0))[0]
    centre = T.reshape(-1, 3)[:, :2].mean(0)
    segs = []
    for i in mixed:
        cr = []
        for j, k in ((0, 1), (1, 2), (2, 0)):
            a, b = H[i, j], H[i, k]
            if (a > 0) != (b > 0) and not (np.isnan(a) or np.isnan(b)):
                t = a / (a - b)
                cr.append(T[i, j] + t * (T[i, k] - T[i, j]))
        if len(cr) != 2 or math.dist(cr[0][:2], cr[1][:2]) < 1.0:
            continue
        d = cr[1][:2] - cr[0][:2]
        n = np.array([d[1], -d[0]]) / max(float(np.hypot(*d)), 1e-9)   # across the line in plan; its side set below
        segs.append((cr[0][:2], cr[1][:2], n))
    rows = []
    for a, b, n in segs:
        L = math.dist(a, b)
        m = max(1, int(math.ceil(L / step)))
        for k in range(m):
            rows.append((a + (b - a) * (k + .5) / m, L / m, n))
    if not rows:
        return []
    P = np.array([r[0] for r in rows])
    N = np.array([r[2] for r in rows])
    outs = []
    for sgn in (1.0, -1.0):   # the land open on one side of the line, near and on past it: that side is out
        ok = np.ones(len(P), bool)
        for k in (1, 3):   # a patch of land showing through the piece is closed again a little way on
            Q = P + sgn * N * OUT_PROBE * k
            top, g = _top_over(T, Q), _ground_z(ground, Q)
            ok &= np.isnan(top) | (top <= g + SHOWS)
        outs.append(ok)
    keep = outs[0] ^ outs[1]
    if others is not None and len(others):   # a stretch butting on another built piece has no land to dress
        O = np.asarray(others, float).reshape(-1, 3, 3)
        No = np.where(outs[0][:, None], N, -N)
        for d in (OUT_PROBE, REACH):   # within the reach the dressing uses
            Q = P + No * d
            top, g = _top_over(O, Q), _ground_z(ground, Q)
            keep &= np.isnan(top) | (top <= g + SHOWS)
    out = [((float(P[k, 0]), float(P[k, 1])), rows[k][1], tuple(float(v) for v in (N[k] if outs[0][k] else -N[k])))
           for k in np.nonzero(keep)[0]]
    if water is not None:
        out = [r for r in out if not _under(water(*r[0]), ground(*r[0]))]
    out.sort(key=lambda r: math.atan2(r[0][1] - centre[1], r[0][0] - centre[0]))
    return out


PROUD = 16.0          # a walked edge standing more than this over the land is a step nobody built: the kit's own stair
                      # rises 12.4 a tread (Giovesse's treads at 1100.5 and 1112.9), and its court stood 24 proud
WALL_FACE = 120.0     # a top higher than this over the land is a wall or a plinth, not a walked edge
BLOCK = (210.0, 64.0)   # a piece under 3 m across that stands higher than this is a block somebody works on, never a floor
INSET = 6.0           # the piece's top read this far inside its seam, the land this far outside it
STAIRS = ("stair", "step", "tread", "ramp", "scarp", "scree", "bank", "rubble", "mound")   # risers and banks are meant


def _under(level, bed) -> bool:
    return level is not None and bed is not None and level - bed > DEEP


def loose(name: str | None) -> bool:
    """A kit's own heap or scatter of broken stone, by its model's file name."""
    return any(w in str(name or "").replace("\\", "/").lower().rsplit("/", 1)[-1] for w in LOOSE)


def strewn(pieces: list[dict]) -> np.ndarray:
    """The points in plan where a kit's loose stone lies (every corner of its real triangles): a scatter tens of metres
    wide dresses what its stones lie beside, never its middle."""
    from tools.places.look import rays
    got = [rays.world_tris(p).reshape(-1, 3)[:, :2] for p in pieces if p.get("model") and loose(p["model"])]
    return np.concatenate(got) if got else np.zeros((0, 2))


def edge_heights(T: np.ndarray, rows: list, ground) -> list[float]:
    """How high the piece's walked top stands over the land at each seam point (rows as `ground_line` gives them): its
    highest upward face just inside the seam less the land just outside. Only a low piece is walked on (a court, a
    deck, an apron: nothing of it higher than WALL_FACE over the land at its middle); a wall, a tower, a hut is left out."""
    from tools.places.seat import top_at
    V = np.asarray(T, float).reshape(-1, 3)
    if not len(V) or not rows:
        return []
    mid = ground(*(float(v) for v in V[:, :2].mean(0)))
    if mid is None or V[:, 2].max() - mid > WALL_FACE or stepped(T) or \
            (float(np.ptp(V[:, :2], 0).min()) < BLOCK[0] and V[:, 2].max() - mid > BLOCK[1]):
        return []
    out = []
    for p, _L, n in rows:
        x, y = p[0] - n[0] * INSET, p[1] - n[1] * INSET
        t, g = top_at(T, x, y), ground(p[0] + n[0] * 2 * INSET, p[1] + n[1] * 2 * INSET)
        if t is not None and g is not None and 0.0 <= t - g <= WALL_FACE:
            out.append(round(float(t - g), 1))
    return out


def stepped(T: np.ndarray) -> bool:
    """A flight of steps, whatever its name: its upward faces stand at three or more levels, each a twentieth of its
    upward area or more (a court or a deck has one; a stair's treads rise in many)."""
    T = np.asarray(T, float).reshape(-1, 3, 3)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    a = np.linalg.norm(n, axis=1)
    up = (a > 0) & (n[:, 2] >= 0.9 * a)
    if not up.any():
        return False
    lv = np.round(T[up][:, :, 2].mean(1) / 4.0)
    area = {}
    for k, w in zip(lv.tolist(), (a[up] / 2).tolist()):
        area[k] = area.get(k, 0.0) + w
    tot = sum(area.values())
    return sum(1 for w in area.values() if w >= tot / 20) >= 3


def proud(heights: dict, M: dict) -> list[dict]:
    """One row per structure whose walked edge stands over the land: {ref, model, median, worst, points}; a stair's own
    pieces are left out (their risers were meant)."""
    bm = M.get("base_models") or {}
    out = []
    for r in M.get("refs") or []:
        hs = heights.get(r["id"]) or []
        model = (bm.get(r.get("base")) or "").lower()
        if len(hs) < 3 or any(w in model for w in STAIRS):
            continue
        out.append({"ref": r["id"], "model": bm.get(r.get("base")), "median": float(np.median(hs)),
                    "worst": max(hs), "points": len(hs)})
    return out


def thin(rows: list, step: float) -> list:
    """The rows at least `step` apart in plan along each face (a run lays one piece a point): a row facing another way
    (the far face of a narrow wall, a stair's other cheek) is never thinned away by its neighbour across the piece."""
    got = []
    for r in rows:
        if all(math.dist(r[0], g[0]) >= step or r[2][0] * g[2][0] + r[2][1] * g[2][1] < 0.5 for g in got):
            got.append(r)
    return got


def clear_of(rows: list, doors, walks) -> list:
    """The rows with a door within DOOR_CLEAR or a walk's line within WALK_CLEAR left out."""
    return [r for r in rows if not any(math.dist(r[0], d) <= DOOR_CLEAR for d in doors)
            and not any(_seg(r[0], w[i], w[i + 1]) <= WALK_CLEAR for w in walks for i in range(len(w) - 1))]


def half_width(f: dict | None, r: dict) -> float:
    """A dressing piece's half-width in plan from its footprint's area (a rock pile two metres across covers the seam
    within REACH of its edge, not of its middle); a plant or a piece with no footprint, 0."""
    return math.sqrt(float((f or {}).get("area") or 0)) / 2 * float(r.get("scale") or 1)


def footprint_of(M: dict, base: str | None) -> dict | None:
    """A base's mesh footprint: the map's, else (a row written since the map was made, with a base the map never held)
    read from the catalogue's model by placemap.footprint, as the edge run reads it, so the two agree on what a
    piece covers."""
    models, bm = M.get("models") or {}, M.get("base_models") or {}
    model = bm.get(base or "")
    if model and model in models:
        return models[model]
    if not model and base:
        from tools.places.draft_bundle import catalogue
        model = (catalogue().get(base) or {}).get("model")
    if not model:
        return None
    from tools.places import placemap
    return placemap.footprint(model)


def measure(M: dict, lines: dict | None = None) -> list[dict]:
    """One row per structure: {ref, model, seam_m, bare_m, share}."""
    bm = M.get("base_models") or {}
    refs = [r for r in M.get("refs") or [] if r.get("kind") not in ("marker", "light")]
    fp = {r["id"]: footprint_of(M, r.get("base")) for r in refs}
    big = structures(M)
    dressing = [(r["pos"][:2], half_width(fp[r["id"]], r)) for r in refs if r["id"] not in big and r.get("kind") != "door"]
    doors = [r["pos"][:2] for r in refs if r.get("kind") == "door"]
    walks = [p.get("points") or [] for p in M.get("paths") or []]
    stones = M.get("strewn")
    if stones is not None and len(stones):
        from scipy.spatial import cKDTree
        near = cKDTree(stones)
        lies = lambda p: near.query(p[:2], distance_upper_bound=REACH)[0] <= REACH   # noqa: E731
    else:
        lies = lambda p: False   # noqa: E731
    out = []
    for r in refs:
        if r["id"] not in big or r.get("kind") == "door":
            continue
        f = fp[r["id"]]
        seam = bare = 0.0
        if lines is not None and r["id"] in lines:   # where its mesh meets the land; none: it stands on what is built
            pts = clear_of(lines[r["id"]] or [], doors, walks)
        else:   # its foot outline, read from the map
            pts = []
            for g in f.get("feet") or f.get("rings") or []:
                W = _to_world(g, r["pos"], float((r.get("rot") or [0, 0, 0])[2]), float(r.get("scale") or 1))
                pts += list(walk(W, doors, walks))
        for p, seg, _n in pts:
            seam += seg
            if not any(math.dist(p, d) <= REACH + w for d, w in dressing) and not lies(p):
                bare += seg
        if seam >= MIN_SEAM:
            out.append({"ref": r["id"], "model": bm.get(r.get("base")), "seam_m": round(seam / 70, 1),
                        "bare_m": round(bare / 70, 1), "share": round(bare / seam, 2)})
    return out


def faults(M: dict, lines: dict | None = None, heights: dict | None = None) -> list[str]:
    return [f"seams: {x['ref']} ({(x['model'] or '').rsplit('/', 1)[-1]}) stands {x['median']:.0f} over the land along "
            f"its edge (median of {x['points']} points, worst {x['worst']:.0f}), more than a step ({PROUD:g}): bring the "
            f"land up to it with a local patch, or sink it (place-site, A unit too high or too low)"
            for x in proud(heights or {}, M) if x["median"] > PROUD] + [f"seams: {x['ref']} ({(x['model'] or '').rsplit('/', 1)[-1]}) meets the ground along {x['seam_m']} m, "
            f"{x['bare_m']} m of it ({x['share']:.0%}) with nothing dressed within {REACH / 70:g} m: dress the seam's full length "
            f"(place-grounds, Bare ground)" for x in measure(M, lines) if x["share"] > MAX_BARE]


def with_place_rows(M: dict, rows: list[dict]) -> dict:
    """The map with the place's exterior rows as they stand: a row the map lacks is added at its position (a small
    piece with no footprint in the map counts as dressing), a removed row leaves it (marked removed, or deleted from
    the rows outright), a moved row moves."""
    have = {r["id"]: r for r in M.get("refs") or []}
    live = {r["id"]: r for r in rows if not r.get("removed")}
    gone = {r["id"] for r in rows if r.get("removed")}
    if rows:   # every map row is one of the place's exterior rows: one the rows no longer hold was deleted since
        gone |= set(have) - {r["id"] for r in rows}
    out = []
    for r in M.get("refs") or []:
        if r["id"] in gone:
            continue
        q = live.get(r["id"])
        out.append(dict(r, pos=q["pos"], rot=q.get("rot") or r.get("rot")) if q and q.get("pos") else r)
    out += [{"id": i, "base": q.get("base"), "kind": q.get("kind"), "pos": q["pos"], "rot": q.get("rot"),
             "scale": q.get("scale", 1)} for i, q in live.items() if i not in have and q.get("pos")]
    return dict(M, refs=out)


def land_lines(pid: str, M: dict) -> dict:
    """{structure ref id: its ground_line} from the look tool's scene of the place (its posed meshes and its land)."""
    return lines_and_heights(pid, M)[0]


def lines_and_heights(pid: str, M: dict) -> tuple[dict, dict]:
    """({structure ref id: its ground_line}, {id: its edge_heights}) from the look tool's scene of the place."""
    from tools.places.look import rays
    from tools.places.look.scene import Scene
    big = structures(M)
    sc = Scene(pid)
    built = [p for p in sc.pieces if p["id"] in big and p.get("model")]
    walls = [p for p in built if p.get("kind") in ("static", "building")]
    lines, heights = {}, {}
    M["strewn"] = strewn(sc.pieces)   # for measure
    for p in built:
        T = rays.world_tris(p)
        lines[p["id"]] = ground_line(T, sc.ground.height, others=neighbours(p, walls), water=sc.ground.water)
        heights[p["id"]] = edge_heights(T, lines[p["id"]], sc.ground.height)
    return lines, heights


def neighbours(p: dict, built: list[dict], pad: float = 2 * REACH) -> np.ndarray:
    """The world triangles of the other built pieces whose box comes within pad of p's (in plan)."""
    from tools.places.look import geom, rays
    lo, hi = geom.aabb(p)
    out = []
    for q in built:
        if q["id"] == p["id"]:
            continue
        a, b = geom.aabb(q)
        if a[0] <= hi[0] + pad and b[0] >= lo[0] - pad and a[1] <= hi[1] + pad and b[1] >= lo[1] - pad:
            T = rays.world_tris(q)
            if len(T):
                out.append(T)
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


def main(argv: list[str]) -> int:
    from tools.places.heavy_lock import heavy_lock
    with heavy_lock(f"places seams {argv[0] if argv else ''}", world="none"):   # the place's map and meshes
        return _run(argv)


def _run(argv: list[str]) -> int:
    from tools.places import placemap
    from tools.places.draft import io
    pid = argv[0]
    placemap.ensure(pid)
    M = json.loads((placemap.MAPS / f"{pid}.json").read_text())
    M = with_place_rows(M, io.read_jsonl(io.PLACES / pid / "spaces" / "exterior" / "refs.jsonl"))
    lines, heights = (None, {}) if "--outline" in argv else lines_and_heights(pid, M)
    if "--all" in argv:
        for x in measure(M, lines):
            print(f"{x['share']:>5.0%}  {x['bare_m']:>6} of {x['seam_m']:>6} m  {x['ref']}  {x['model']}")
        for x in proud(heights, M):
            print(f"edge {x['median']:>5.0f} median, {x['worst']:>5.0f} worst over the land  {x['ref']}  {x['model']}")
    bad = faults(M, lines, heights)
    print("\n".join(bad) or "seams: PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
