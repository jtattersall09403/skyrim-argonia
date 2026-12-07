"""`draft bare <place>`: grassless ground under what we place on the ground, so no grass grows up through it.

The game grows grass (GRAS) from the land texture: a quadrant's base texture grows its grass over the whole quadrant
and an alpha layer grows its own where it leads at a vertex. Clearing world plants (`clear.jsonl`) never touches it.
So under every deck, platform, floor, stair or step run, fire set, brazier, hearth, bedroll and sap pool the stage paints the
grassless texture the place's streets use (`paint.jsonl`), as the streets keep their own ground bare: the place build
lays the painted weight over the world's and stands every quadrant the paint reaches on a grassless base
(build.plan_paths, groundtex.choose_base), and the studio grows no grass where grassless paint leads
(paint_rule.js `paintLeadAt`).

A road's way in (approaches.json, kind road) is painted too, in the world road's own track texture: from its
threshold to the nearest street at the road's width (the line the clearance keeps clear), so the road the world
paints up to the place reads on to the streets with no grass grown over it.

A piece's footprint is its mesh's real triangles in its pose, projected to the ground, never its box: only the
triangles that stand lower over the ground than the tallest grass the place's land grows (TALL, measured from each
land texture's grass models and their height range) can have grass through them. A deck, floor or stair none of
whose flat faces is that low (a deck on stilts a storey up) shades nothing a player sees growing through it and is
left; its posts stand in the grass as Bethesda's do. The footprint grows by MARGIN, then takes every vertex of the
land's 128-unit lattice whose own square it reaches (the engine reads the textures at the vertices, so a smaller
patch can miss every one): the row's polygon is the outline of those squares, hard edged.

Narrow and idempotent: a piece with a row of this stage (`stage: bare`, `under: <ref id>`) keeps that row byte for
byte; a row whose piece is gone goes (on a place hands have worked on, only when named); a piece under paint a hand
already laid (the owner's or an agent's strokes, cover over half its lattice) gets none. A second run changes nothing.
"""
from __future__ import annotations

import json
import math
import re

import numpy as np

STAGE = "bare"
MARGIN = 70.0          # 1 m round the footprint
STEP = 128.0           # the land's vertex lattice (paint.STEP)
FINE = 16.0            # the footprint's raster
TALL_FALLBACK = 190.0  # the tallest land grass measured on our ground (FrozenMarshGrass01, 146.5 x 1.3)
FLAT = 0.7             # a face this near level (|normal z|) is a deck's floor or underside
DECK = re.compile(r"platform|scaffold|floor|plank|deck|dock|pier|jetty|walkway|boardwalk|bridge|stair|steps?\d|steps?\b"
                  r"|ramp|landing", re.I)
FIRE = re.compile(r"^fxfire|campfire|firepit|fire ?pit|burner|brazier|hearth|cookingstand|cookingspit|ashscatter|ashpile", re.I)
BED = re.compile(r"bedroll|sleepingmat", re.I)
NOT_DECK = re.compile(r"rope|pole|post|beam|rail|support|pillar|column|lantern|banner|sign", re.I)   # what stands on or
# hangs from a deck, never one
SKIP_KINDS = {"tree", "rock", "plant", "light", "marker", "sound", "door", "actor", "groundcover"}


def what(row: dict, base: dict) -> str | None:
    """deck, fire, bed or sap: what kind of thing a row is to this stage (None: not one it bares under)."""
    from tools.places.own_bases import SAP_POOL
    if row.get("base") == SAP_POOL:
        return "sap"
    if row.get("kind") in SKIP_KINDS:
        return None
    words = f"{base.get('edid') or ''} {(base.get('model') or '').replace('/', ' ').replace(chr(92), ' ')}"
    if FIRE.search(base.get("edid") or "") or FIRE.search(words):
        return "fire"
    if BED.search(words):
        return "bed"
    if DECK.search(words) and not NOT_DECK.search(words):
        return "deck"
    return None


def tallest_grass(grd) -> float:
    """The tallest grass the place's land textures grow above water: each grass model's height times (1 + its
    height range); grass that grows only under water is left out."""
    from tools.places.look.outline import model_tris
    best = 0.0
    for t in sorted(grd.path.glob("spaces/*/terrain.json")):
        for lt in (json.loads(t.read_text(encoding="utf-8")).get("ltex") or {}).values():
            for g in lt.get("grasses") or []:
                if str(g.get("units_from_water_type") or "").startswith("Below"):
                    continue
                T = model_tris(g.get("model"))
                if T is None or not len(T):
                    continue
                best = max(best, float(T.reshape(-1, 3)[:, 2].max()) * (1 + float(g.get("height_range") or 0)))
    return round(best, 1) if best else TALL_FALLBACK


def grassless(grd) -> dict[str, str]:
    """{land texture key: editor id} of the place's land textures that grow no grass."""
    out = {}
    for t in sorted(grd.path.glob("spaces/*/terrain.json")):
        for k, lt in (json.loads(t.read_text(encoding="utf-8")).get("ltex") or {}).items():
            if not lt.get("grasses"):
                out[k] = lt.get("edid") or ""
    return out


def street_texture(st) -> str:
    """The grassless land texture the place's streets are painted with: a street's own picked key, its one-texture
    style, or the first track of the ground's road set (build.plan_paths' own rule)."""
    from tools.places import build
    bare = grassless(st.grd)
    by_edid = {e.lower(): k for k, e in bare.items()}
    want: list[str] = []
    for p in sorted(st.files["paths"], key=lambda p: p["id"]):
        s = str(p.get("style") or "")
        if ":" in s and s in bare:
            return s
        if s in build.PATH_STYLE_LTEX:
            want.append(build.PATH_STYLE_LTEX[s])
    pts = [r["pos"] for r in st.ext if r.get("pos")] or [[0.0, 0.0]]
    heart = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    want += list(build.path_road_set(float(heart[0]), float(heart[1]))[:2])
    for mid in want:
        k = by_edid.get((build.WORLD_LTEX_PREFIX + mid).lower())
        if k:
            return k
    raise ValueError(f"no grassless street texture among {want} in the place's land textures")


def _ground(G, X, Y) -> np.ndarray:
    out = np.empty(len(X))
    memo: dict = {}
    for i, (x, y) in enumerate(zip(X, Y)):
        k = (round(x / FINE), round(y / FINE))
        if k not in memo:
            h = G.height(k[0] * FINE, k[1] * FINE)
            memo[k] = -1e9 if h is None else h
        out[i] = memo[k]
    return out


def footprint(W: np.ndarray, kind: str, G, tall: float) -> tuple[np.ndarray | None, float]:
    """The triangles (world) of a piece that grass could stand up through, and the lowest clearance of its flat faces
    over the ground (inf when it has none)."""
    C = W.mean(axis=1)
    gz = _ground(G, C[:, 0], C[:, 1])
    clear = W[:, :, 2].min(axis=1) - gz
    low = clear < tall
    n = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0])
    L = np.linalg.norm(n, axis=1)
    flat = (L > 1e-9) & (np.abs(n[:, 2]) > FLAT * np.maximum(L, 1e-9))
    flat_clear = float(clear[flat].min()) if flat.any() else math.inf
    if kind == "deck" and not (flat & low).any():
        return None, flat_clear
    if not low.any():
        return None, flat_clear
    return W[low], flat_clear


def raster(T: np.ndarray, x0: float, y0: float, nx: int, ny: int) -> np.ndarray:
    """Triangles' ground projection on a FINE grid (occ[i, j] at x0 + i FINE, y0 + j FINE): their insides and their
    edges, so an upright face (a stair's riser, a post) marks its line."""
    occ = np.zeros((nx, ny), bool)
    for t in T[:, :, :2]:
        lo, hi = t.min(0), t.max(0)
        i0, i1 = max(0, int((lo[0] - x0) // FINE)), min(nx - 1, int((hi[0] - x0) // FINE) + 1)
        j0, j1 = max(0, int((lo[1] - y0) // FINE)), min(ny - 1, int((hi[1] - y0) // FINE) + 1)
        if i1 < i0 or j1 < j0:
            continue
        I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
        X, Y = x0 + I * FINE, y0 + J * FINE
        (ax, ay), (bx, by), (cx, cy) = t
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) > 1e-9:
            u = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / d
            v = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / d
            occ[I, J] |= (u >= 0) & (v >= 0) & (u + v <= 1)
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            k = max(1, int(math.dist(a, b) // (FINE / 2)))
            for s in np.linspace(0, 1, k + 1):
                p = a + (b - a) * s
                i, j = int(round((p[0] - x0) / FINE)), int(round((p[1] - y0) / FINE))
                if 0 <= i < nx and 0 <= j < ny:
                    occ[i, j] = True
    return occ


def lattice(T: np.ndarray) -> tuple[np.ndarray, float, float]:
    """The land vertices bared for a footprint: (occ[i, j] at vx0 + i STEP, vy0 + j STEP, vx0, vy0), each vertex whose
    own STEP square the footprint grown by MARGIN reaches."""
    from scipy import ndimage as ndi
    P = T[:, :, :2].reshape(-1, 2)
    pad = MARGIN + STEP
    x0, y0 = math.floor((P[:, 0].min() - pad) / STEP) * STEP, math.floor((P[:, 1].min() - pad) / STEP) * STEP
    x1, y1 = math.ceil((P[:, 0].max() + pad) / STEP) * STEP, math.ceil((P[:, 1].max() + pad) / STEP) * STEP
    nx, ny = int((x1 - x0) / FINE) + 1, int((y1 - y0) / FINE) + 1
    occ = raster(T, x0, y0, nx, ny)
    r = int(math.ceil(MARGIN / FINE))
    I, J = np.mgrid[-r:r + 1, -r:r + 1]
    occ = ndi.binary_dilation(occ, structure=(I * I + J * J) * FINE * FINE <= MARGIN * MARGIN)
    vx, vy = int((x1 - x0) / STEP) + 1, int((y1 - y0) / STEP) + 1
    per = int(STEP / FINE)
    half = per // 2
    V = np.zeros((vx, vy), bool)
    ii, jj = np.nonzero(occ)
    # a fine point belongs to the vertex whose square (+-STEP/2) holds it
    vi, vj = (ii + half) // per, (jj + half) // per
    ok = (vi < vx) & (vj < vy)
    V[vi[ok], vj[ok]] = True
    return V, x0, y0


def rings(V: np.ndarray, vx0: float, vy0: float) -> list[list[list[float]]]:
    """The outer outlines of the bared vertices' squares (holes filled: bare ground inside a ring is wanted too)."""
    from tools.places.placemap import trace
    out = []
    for ring in trace(V, vx0 - STEP / 2, vy0 - STEP / 2, STEP, 1.0):
        P = np.asarray(ring, float)
        area = 0.5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))
        if area > 0:
            out.append([[round(float(x), 1), round(float(y), 1)] for x, y in ring])
    return out


def plan(st, log=print) -> dict:
    """{ref id: {kind, edid, rings, why}} for every piece that wants bare ground now, and the measures."""
    from tools.places import xform
    from tools.places.look.outline import model_tris
    tall = tallest_grass(st.grd)
    out, left = {}, []
    for r in sorted(st.ext, key=lambda r: r["id"]):
        if r.get("removed") or not r.get("pos") or not r.get("base"):
            continue
        b = st.bases.get(r["base"]) or {}
        kind = what(r, b)
        if kind is None:
            continue
        x, y = r["pos"][0], r["pos"][1]
        w = st.G.water(x, y)
        h = st.G.height(x, y)
        if w is not None and h is not None and w > h:
            left.append(f"{r['id']} stands over water")
            continue
        T = model_tris(b.get("model"))
        if T is None or not len(T):
            left.append(f"{r['id']} ({b.get('edid')}): no triangles")
            continue
        m = np.asarray(xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], r.get("scale", 1.0)), float)
        W = (T.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]).reshape(-1, 3, 3)
        F, fc = footprint(W, kind, st.G, tall)
        if F is None:
            left.append(f"{r['id']} ({b.get('edid')}): its lowest floor stands {fc:.0f} over the ground, above the "
                        f"tallest grass ({tall:.0f})")
            continue
        V, vx0, vy0 = lattice(F)
        out[r["id"]] = {"kind": kind, "edid": b.get("edid"), "V": V, "x0": vx0, "y0": vy0,
                        "rings": rings(V, vx0, vy0)}
    return {"tall": tall, "pieces": out, "left": left}


def road_texture(st, x: float, y: float) -> str:
    """The world road's own track texture at a point: the first track of the ground province's road set there."""
    from tools.places import build
    bare = grassless(st.grd)
    by_edid = {e.lower(): k for k, e in bare.items()}
    for mid in build.path_road_set(float(x), float(y))[:2]:
        k = by_edid.get((build.WORLD_LTEX_PREFIX + mid).lower())
        if k:
            return k
    raise ValueError(f"no grassless road texture of the road set at {x:.0f},{y:.0f}")


def road_ways_in(st) -> dict:
    """Each road way of approaches.json inside the place: from its threshold to the nearest street (the line the
    clearance keeps clear, stages.road_ways, without its route outside), at the road's width, as bare-ground pieces
    painted in the world road's own texture. {"way.<id>": {kind: road, edid, texture, V, x0, y0, rings}}."""
    from tools.places.draft.stages import ROAD_WIDTH, road_ways
    out = {}
    for w in road_ways(st):
        a, b = np.asarray(w["points"][-2], float), np.asarray(w["points"][-1], float)
        d = b - a
        L = float(np.linalg.norm(d))
        if L < 1.0:
            continue
        n = np.array([-d[1], d[0]]) / L * (ROAD_WIDTH / 2)
        q = [a + n, b + n, b - n, a - n]
        T = np.array([[[*q[0], 0], [*q[1], 0], [*q[2], 0]], [[*q[0], 0], [*q[2], 0], [*q[3], 0]]], float)
        V, x0, y0 = lattice(T)
        wid = w["id"].rsplit(".way.", 1)[-1]
        out[f"way.{wid}"] = {"kind": "road", "edid": wid, "texture": road_texture(st, *a), "V": V, "x0": x0, "y0": y0,
                             "rings": rings(V, x0, y0)}
    return out


def _hand_cover(hand: list[dict], V: np.ndarray, vx0: float, vy0: float) -> float:
    """The share of a piece's bared vertices that paint a hand laid already covers over half."""
    from tools.places import paint as pt
    ii, jj = np.nonzero(V)
    if not len(ii) or not hand:
        return 0.0
    X, Y = vx0 + ii * STEP, vy0 + jj * STEP
    P = np.zeros(len(ii))
    for row in pt.ordered(hand):
        a = pt.cover(row, X, Y)
        P = P * (1 - a) + (0 if row.get("erase") else a)
    return float((P > 0.5).mean())


def apply(st, log=print) -> None:
    from tools.places import paint as pt
    rows = st.files.setdefault("paint", [])
    mine: dict[str, list[dict]] = {}
    for r in rows:
        if r.get("stage") == STAGE:
            mine.setdefault(r.get("under"), []).append(r)
    hand = [r for r in rows if r.get("stage") != STAGE]
    got = plan(st, log)
    want = dict(got["pieces"])
    roads = road_ways_in(st)
    want.update(roads)
    tex = street_texture(st) if got["pieces"] else None
    keep = [r for r in rows if r.get("stage") != STAGE]
    kept = added = skipped = 0
    for rid, rs in mine.items():
        if rid in want:
            keep += rs
            kept += 1
    have = {r.get("under") for r in keep if r.get("stage") == STAGE}
    for rid, p in want.items():
        if rid in have:
            continue
        if _hand_cover(hand, p["V"], p["x0"], p["y0"]) >= 0.5:
            skipped += 1
            continue
        for k, ring in enumerate(p["rings"]):
            why = (f"the road in ({p['edid']}) in its own texture at its width: the grass the land grows would "
                   f"stand on it" if p["kind"] == "road" else
                   f"bare ground under {p['edid']} ({p['kind']}): the grass the land grows would stand up through it")
            row = {"id": pt.next_id(keep), "brush": "hard", "size": 64.0, "softness": 0.0, "strength": 1.0,
                   "texture": p.get("texture") or tex, "polygon": ring, "by": "agent", "stage": STAGE, "under": rid,
                   "why": why}
            if len(p["rings"]) > 1:
                row["part"] = k
            pt.check_row(row)
            keep.append(row)
        added += 1
    gone = len(mine) - kept
    st.files["paint"] = keep
    log(f"draft bare {st.place_id}: tallest grass {got['tall']:.0f}; {len(want)} pieces want bare ground: {kept} keep "
        f"their rows, {added} new, {skipped} under a hand's paint already; {gone} rows let go; "
        f"{len(got['left'])} left as they stand")
    for s in got["left"][:12]:
        log(f"  left: {s}")
