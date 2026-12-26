"""`draft bare <place>`: grassless ground under what we place on the ground, so no grass grows up through it.

The game grows grass (GRAS) from the land texture: a quadrant's base texture grows its grass over the whole quadrant
and an alpha layer grows its own where it leads at a vertex. Clearing world plants (`clear.jsonl`) never touches it.
So under every deck, platform, floor, stair or step run, fire set, brazier, hearth, bedroll and sap pool, and under the goods a list sets down in the
grass (a cask with reeds through its lid, Highwater, 2026-12-26), the stage paints the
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
from functools import lru_cache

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
KINDS = {"deck", "fire", "bed", "sap", "goods", "paving"}
CLOSE = {"goods", "paving"}      # bared under itself alone, no margin round it, and only where the land there grows grass
PAVING = re.compile(r"(Lane|Causeway|RoadWing|Street|Paving)(?=[A-Z_0-9]|$)")      # a kit's own road, laid on the land: a length of it
GOODS = {"static", "container", "clutter", "furniture"}      # what a list (`layout`) sets down; its plants stand in the grass as they should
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
    if row.get("layout") and row.get("kind") in GOODS:
        return "goods"
    if row.get("kit") and PAVING.search(str(base.get("model") or "").replace("\\", "/").split("/")[-1].removesuffix(".nif")):
        return "paving"
    if DECK.search(words) and not NOT_DECK.search(words) or row.get("kit") and base.get("model") and walked_inside(base["model"]):
        return "deck"
    return None


HEAD, ROOFED = 105.0, 4.0        # units a person stands under (1.5 m); square metres of floor with a roof over it


@lru_cache(maxsize=None)
def walked_inside(model: str) -> bool:
    """Whether a kit's piece has a floor of its own with room to stand under its own roof (a hollow house, a cave's
    mouth, a beast one walks through): its name says nothing, so its triangles are asked."""
    from tools.places.look.outline import model_tris
    T = model_tris(model)
    if T is None or not len(T):
        return False
    T = np.asarray(T, float).reshape(-1, 3, 3)
    while (big := np.abs(T - T[:, [1, 2, 0]]).max((1, 2)) > 70).any():        # a broad face is read all over, not at its middle
        a, b, c = T[big].transpose(1, 0, 2)
        ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
        T = np.concatenate([T[~big], *(np.stack(q, 1) for q in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)))])
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    size = np.linalg.norm(n, axis=1)
    up = n[:, 2] / np.maximum(size, 1e-9)
    mid, floor, cell = T.mean(1), {}, lambda p: (int(p[0] // 35), int(p[1] // 35))
    roof: dict = {}
    for p, u, a in zip(mid, up, size / 2):
        if u > FLAT:
            floor.setdefault(cell(p), []).append((p[2], a))
        if u < 0:
            roof[cell(p)] = max(roof.get(cell(p), -1e9), p[2])
    return sum(a for c, fs in floor.items() for z, a in fs if roof.get(c, -1e9) - z > HEAD) / 4900 >= ROOFED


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


TWIN = "~nograss"


class GroundTwins:
    """The place's land as the engine adds its layers, read from the place's ground (spaces/*/terrain.json): at a
    land vertex, the grassless twin of the heaviest ground texture there (its own texture when it grows no grass),
    so ground bared under a piece is the same picture as the ground round it (Skyrim clears with the no-grass twin
    of the surrounding texture: docs/research/skyrim/place-ground.md rule 1)."""
    QUAD = {"BottomLeft": (0, 0), "BottomRight": (1, 0), "TopLeft": (0, 1), "TopRight": (1, 1)}

    def __init__(self, grd):
        import base64
        self.at: dict = {}
        self.quad: dict = {}    # quadrant on the world's quadrant lattice -> {texture: its weight summed there}
        self.ltex: dict = {}
        for t in sorted(grd.path.glob("spaces/*/terrain.json")):
            d = json.loads(t.read_text(encoding="utf-8"))
            self.ltex.update(d.get("ltex") or {})
            cells = d["cells"] if isinstance(d.get("cells"), list) else list((d.get("cells") or {}).values())
            for c in cells:
                quads: dict = {}
                for lay in c.get("layers") or []:
                    quads.setdefault(lay["quad"], []).append(lay)
                for q, ls in quads.items():
                    qx, qy = self.QUAD[q]
                    over = [lay for lay in ls if lay["layer"] >= 0 and lay.get("alpha")]
                    A = {lay["tex"]: np.frombuffer(base64.b64decode(lay["alpha"]), np.uint8) / 255.0 for lay in over}
                    base = [lay["tex"] for lay in ls if lay["layer"] < 0]
                    W = dict(A)
                    if base:
                        W[base[0]] = W.get(base[0], 0) + np.clip(1 - sum(A.values()) if A else np.ones(289), 0, 1)
                    if not W:
                        continue
                    keys = list(W)
                    self.quad[(c["cell"][0] * 2 + qx, c["cell"][1] * 2 + qy)] = {
                        k: float(np.broadcast_to(W[k], (289,)).sum()) for k in keys}
                    M = np.stack([np.broadcast_to(W[k], (289,)) for k in keys])
                    top = M.argmax(0)
                    for k in range(289):
                        r, cc = divmod(k, 17)
                        self.at[(c["cell"][0] * 32 + qx * 16 + cc, c["cell"][1] * 32 + qy * 16 + r)] = keys[top[k]]
        self.by_edid = {str(v.get("edid") or "").lower(): k for k, v in self.ltex.items()}

    def twin(self, key: str) -> str | None:
        lt = self.ltex.get(key) or {}
        if not lt.get("grasses"):
            return key if lt else None
        edid = str(lt.get("edid") or "")
        return self.by_edid.get((edid.split("~")[0] + TWIN).lower())

    def for_piece(self, V: np.ndarray, vx0: float, vy0: float) -> str | None:
        """The grassless twin most of a piece's bared vertices stand on (None: the place's ground is not read)."""
        votes: dict = {}
        for i, j in zip(*np.nonzero(V)):
            k = self.at.get((int(round((vx0 + i * STEP) / STEP)), int(round((vy0 + j * STEP) / STEP))))
            t = self.twin(k) if k else None
            if t:
                votes[t] = votes.get(t, 0) + 1
        return max(sorted(votes), key=lambda t: votes[t]) if votes else None


LOST = re.compile(r"paint: cell \((-?\d+), (-?\d+)\) quadrant (\d) cannot keep painted (.+?) \(six")


def build_judge(st):
    """The place build's own land rule as a judge: rows -> {(cell, quadrant): the textures it keeps there} for every
    quadrant where the build cannot keep a painted texture (build.plan_paths: six land textures a quadrant, the
    corners', the streets' and the painted ones first), the places whose ground meets this one's laid in with it as the
    build lays them (`beside`: Gideon, Castle Giovesse and South Watch share quadrants). None when the world's land
    cannot be read here."""
    import tempfile
    from pathlib import Path
    from tools.places import build, neighbour_land, paint as pt
    from tools.places.draft import walkclear as wcl
    places = Path(st.pdir).parent
    beside = neighbour_land.ground_rows(st.place_id, places)
    cells = {build.cell_of(*r["pos"][:2]) for r in st.ext if r.get("pos")} | pt.cells_of(st.files["paint"])
    for p in st.files["paths"]:
        cells |= {build.cell_of(q[0], q[1]) for q in p.get("points") or []}
    ask = {(c[0] + dx, c[1] + dy) for c in cells for dx in range(-2, 3) for dy in range(-2, 3)}
    ask |= {(c[0] + dx, c[1] + dy) for m in beside for c in m["cells"] for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    import shutil
    tmp = Path(tempfile.mkdtemp(prefix="bare."))
    try:
        facts = build.world_facts(ask, tmp)
    except (OSError, SystemExit, ValueError) as e:
        print(f"draft bare: the world's land is not read here ({e}); quadrants left to the build to judge")
        return None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    grassless_keys = {t["fk"] for t in facts["ltex"] if "grass" in t and not t["grass"]}
    walk_rows = wcl.walks(st.place_id, places)
    for m in beside:
        m["zero"] = wcl.zero_vertices(wcl.walks(m["place"], places), m["paint"], lambda k: k in grassless_keys)

    def judge(rows: list[dict]) -> dict:
        del build.PROBLEMS[:]
        paths = [dict(p, points=p.get("points") or []) for p in st.files["paths"]]
        zero = wcl.zero_vertices(walk_rows, rows, lambda k: k in grassless_keys)
        out = build.plan_paths(paths, facts, None, rows, zero, beside, st.place_id)
        lost = {}
        for msg in build.PROBLEMS:
            m = LOST.search(msg)
            if m:
                c, q = (int(m[1]), int(m[2])), int(m[3])
                Q = next((x for x in out.get(c) or [] if x["quadrant"] == q), None)
                keep = ([Q["base"]] + [x["texture"] for x in Q["layers"]]) if Q else []
                lost[(c, q)] = (keep, [k.strip() for k in m[4].split(",")])
        del build.PROBLEMS[:]
        return lost
    judge.around = [r for m in beside for r in m["paint"]]
    return judge


def _touches(row: dict) -> set:
    """{(cell, quadrant)} a row paints at all, a shared edge or corner vertex among them (a row leading at a corner
    takes that corner's slot in every quadrant round it: build.plan_paths keeps the corners' textures first; quadrant
    numbers BL 0, BR 1, TL 2, TR 3)."""
    from tools.places import paint as pt
    out = set()
    for c, (_, W) in pt.plan([row]).items():
        for r, cc in zip(*np.nonzero(sum(W.values()) > 1e-4)):
            gx, gy = c[0] * 32 + int(cc), c[1] * 32 + int(r)
            for qx in {gx // 16, (gx - 1) // 16}:
                for qy in {gy // 16, (gy - 1) // 16}:
                    if qx * 16 <= gx <= qx * 16 + 16 and qy * 16 <= gy <= qy * 16 + 16:
                        out.add(((qx // 2, qy // 2), (qy % 2) * 2 + qx % 2))
    return out


def _touches_cached(row: dict, cache: dict) -> set:
    if id(row) not in cache:
        cache[id(row)] = _touches(row)
    return cache[id(row)]


def fit(rows: list[dict], judge, grassless_keys: set, street: str, log=print, of: set | None = None) -> int:
    """Keep every quadrant within what the build can carry: while the build's own rule (judge) cannot keep a painted
    texture in a quadrant, the texture fewest of this stage's rows alone lay there is given up, all those rows together:
    they take a grassless texture the quadrant must carry anyway (one it lost, one another row paints there, the
    world's own), else another of this stage's own there, else the street texture. So the stage's twins never push a
    hand's paint out of a quadrant, the neighbours' among it (judge.around).
    -> how many rows changed."""
    mine = [r for r in rows if r.get("stage") == STAGE and r.get("by") == "agent" and (not of or r.get("under") in of)]
    was = {id(r): r["texture"] for r in mine}
    had: dict[int, set] = {id(r): {r["texture"]} for r in mine}
    touch = {id(r): _touches(r) for r in mine}
    fixed = [r for r in [*rows, *getattr(judge, "around", ())] if id(r) not in was and r.get("texture")]
    for _ in range(2 * len(mine) + 1):
        lost = judge(rows)
        moved = False
        for k in sorted(lost):
            keep, gone = lost[k]
            here = [r for r in mine if k in touch[id(r)]]
            laid = {o["texture"] for o in fixed if k in _touches_cached(o, touch)}
            ours: dict[str, list] = {}
            for r in here:
                if r["texture"] not in laid:
                    ours.setdefault(r["texture"], []).append(r)
            carried = [t for t in [*gone, *keep] if t in grassless_keys and t not in ours]
            for t in sorted(ours, key=lambda t: (len(ours[t]), t)):
                pick = next((x for x in [*carried, *(o for o in sorted(ours) if o != t), street]
                             if x != t and not any(x in had[id(r)] for r in ours[t])), None)
                if pick:
                    for r in ours[t]:
                        r["texture"] = pick
                        had[id(r)].add(pick)
                    moved = True
                    break
        if not moved:
            break
    # no texture frees the slot (a corner's own is always kept): the patches under goods there are let go, those of one
    # texture at a time, for grass at the foot of a thing is a smaller fault than a place that does not build
    lost, let = judge(rows), 0
    for k in sorted(lost):
        goods: dict[str, list] = {}
        for r in mine:
            if k in touch[id(r)] and "(goods)" in str(r.get("why")):
                goods.setdefault(was[id(r)], []).append(r)
        for t in sorted(goods, key=lambda t: (len(goods[t]), t)):
            for r in goods[t]:
                if any(x is r for x in rows):
                    rows[:] = [x for x in rows if x is not r]
                    let += 1
            if k not in judge(rows):
                break
    if let:
        for r in mine:                    # what was moved for that quadrant in vain takes its own texture again
            now = r["texture"]
            if now != was[id(r)] and any(k in touch[id(r)] for k in lost):
                r["texture"] = was[id(r)]
                if judge(rows):
                    r["texture"] = now
        log(f"  bare: {let} patches under goods let go: their quadrants already carry six land textures")
    for k in sorted(judge(rows)):
        log(f"  bare: cell {k[0]} quadrant {k[1]} still cannot keep a painted texture")
    return let + sum(r["texture"] != was[id(r)] for r in mine if any(x is r for x in rows))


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


def lattice(T: np.ndarray, margin: float = MARGIN) -> tuple[np.ndarray, float, float]:
    """The land vertices bared for a footprint: (occ[i, j] at vx0 + i STEP, vy0 + j STEP, vx0, vy0), each vertex whose
    own STEP square the footprint grown by `margin` reaches."""
    from scipy import ndimage as ndi
    P = T[:, :, :2].reshape(-1, 2)
    pad = margin + STEP
    x0, y0 = math.floor((P[:, 0].min() - pad) / STEP) * STEP, math.floor((P[:, 1].min() - pad) / STEP) * STEP
    x1, y1 = math.ceil((P[:, 0].max() + pad) / STEP) * STEP, math.ceil((P[:, 1].max() + pad) / STEP) * STEP
    nx, ny = int((x1 - x0) / FINE) + 1, int((y1 - y0) / FINE) + 1
    occ = raster(T, x0, y0, nx, ny)
    r = int(math.ceil(margin / FINE))
    I, J = np.mgrid[-r:r + 1, -r:r + 1]
    occ = ndi.binary_dilation(occ, structure=(I * I + J * J) * FINE * FINE <= margin * margin)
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


def plan(st, log=print, of: set | None = None) -> dict:
    """{ref id: {kind, edid, rings, why}} for every piece that wants bare ground now (`of`: of those alone), and the measures."""
    from tools.places import xform
    from tools.places.look.outline import model_tris
    tall = tallest_grass(st.grd)
    out, left, trodden, twins = {}, [], set(), GroundTwins(st.grd)
    for r in sorted(st.ext, key=lambda r: r["id"]):
        if r.get("removed") or not r.get("pos") or not r.get("base") or of and r["id"] not in of:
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
        V, vx0, vy0 = lattice(F, 0.0 if kind in CLOSE else MARGIN)
        if kind in CLOSE:        # one trodden patch for a heap of goods
            at = {(round(vx0 / STEP) + int(i), round(vy0 / STEP) + int(j)) for i, j in zip(*np.nonzero(V))}
            if at <= trodden or not any((twins.ltex.get(twins.at.get(k)) or {}).get("grasses") for k in at):
                continue
            trodden |= at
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
    said = set(getattr(st, "only", None) or ())
    kinds, of = said & KINDS, said - KINDS       # `--only goods,paving`: these alone, and every other row as it is; `--only goods,<id>,...`: of those things alone
    got = plan(st, log, of)
    if of:
        kinds = kinds or set(KINDS)
        hand = rows[:]
    if kinds:
        got["pieces"] = {k: p for k, p in got["pieces"].items() if p["kind"] in kinds or k in mine}
    want = dict(got["pieces"])
    if not kinds:
        want.update(road_ways_in(st))
    tex = street_texture(st) if got["pieces"] else None
    twins = GroundTwins(st.grd) if got["pieces"] else None
    for p in got["pieces"].values():
        p["texture"] = twins.for_piece(p["V"], p["x0"], p["y0"]) or tex
    asked = {r["id"] for r in st.ext if what(r, st.bases.get(r.get("base")) or {}) in kinds and (not of or r["id"] in of)} if kinds else set()
    keep = [r for r in rows if r.get("stage") != STAGE]
    kept = added = skipped = retex = 0
    for rid, rs in mine.items():
        if rid in want:
            t = want[rid].get("texture") or tex
            for r in rs:
                if r.get("by") == "agent" and r.get("texture") != t:
                    r["texture"] = t      # the ground's own grassless twin, the one narrow change to a kept row
                    retex += 1
            keep += rs
            kept += 1
        elif kinds and rid not in asked:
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
    judge = build_judge(st) if twins is not None and any(r.get("stage") == STAGE for r in keep) and (added or not of) else None
    if judge is not None:
        fitted = fit(keep, judge, set(grassless(st.grd)), tex, log, of)
        if fitted:
            log(f"draft bare {st.place_id}: {fitted} rows took a grassless texture their quadrants already carry "
                f"(six land textures a quadrant)")
    log(f"draft bare {st.place_id}: tallest grass {got['tall']:.0f}; {len(want)} pieces want bare ground: {kept} keep "
        f"their rows ({retex} given the ground's grassless twin), {added} new, {skipped} under a hand's paint already; "
        f"{gone} rows let go; "
        f"{len(got['left'])} left as they stand")
    for s in got["left"][:12]:
        log(f"  left: {s}")
