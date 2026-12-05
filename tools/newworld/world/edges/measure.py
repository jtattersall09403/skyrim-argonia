"""Skyrim's streets, lanes and road edges measured (docs/design/road-edges.md). Run in a work dir after extract.py
wrote sk.pkl and ts.pkl there: python -m tools.newworld.world.edges.measure -> skyrim.json."""
import json
import pickle
import re
from collections import Counter, defaultdict

import numpy as np
from scipy.spatial import cKDTree

d = pickle.load(open("sk.pkl", "rb"))
ts = pickle.load(open("ts.pkl", "rb"))
bases, ltex, cells, refs, lands, worlds = d["bases"], dict(d["ltex"]), d["cells"], d["refs"], d["lands"], d["worlds"]
for k, v in ts["ltex"].items():   # TS winner for an overridden LTEX
    if k >> 24 == 0:
        ltex[k] = v
W = {v: k for k, v in worlds.items()}
TROD = {"LDirt01", "LDirt02", "LDirtPath01", "LDirtSnowPath01", "LFallForestDirt01", "LReachDirt01", "LSnowCobble01",
        "LFieldDirtGrass01", "LVolcanicTundraDirt02", "LScrub01"}
CAT = [  # (category, regex on edid|model), first match wins
    ("road_mesh", r"landscape\\roads\\"),
    ("signpost", r"roadsign|signpost"),
    ("lamp", r"lantern|brazier|lamp|torch|candle|lightpost|firepit|campfire"),
    ("fence", r"fence|stockade|railing|gate"),
    ("wall", r"stonewall|wall0"),
    ("bench_seat", r"bench|chair|stool|seat"),
    ("barrel", r"barrel"),
    ("crate", r"crate|box"),
    ("sack", r"sack|basket"),
    ("woodpile", r"woodpile|firewood|woodchop|logpile|chopping"),
    ("cart_wagon", r"cart|wagon|hay"),
    ("planter", r"planter|garden|cabbage|plot"),
    ("cairn", r"cairn"),
    ("rockpile", r"rockpile"),
    ("boulder", r"landscape\\rocks\\|\\rock[sml]?\d"),
    ("log_stump", r"log|stump|branchpile"),
    ("tree", r"landscape\\trees\\tree|treepine|treeaspen|treereach|aspen|pine"),
    ("shrub_fern", r"shrub|thicket|fern|bush|landscape\\plants"),
    ("flora", r"^plants\\|\\plants\\|flower|mountainflower|nirnroot|lavender|thistle"),
    ("tufts", r"grass|tuft|reed|cattail"),
    ("dock_board", r"dock|boardwalk|plank|walkway"),
    ("bridge", r"bridge"),
    ("puddle_mud", r"puddle|mud"),
    ("table_work", r"table|tanning|grindstone|anvil|forge|workbench|smelter|rack"),
    ("clutter_misc", r"clutter\\|bucket|pot|jug|tools|ladder|broom|shovel|pick"),
]
CRX = [(c, re.compile(r, re.I)) for c, r in CAT]


def cat(base):
    b = bases.get(base)
    if not b:
        return None
    s = f"{b[1]}|{b[2]}".lower()
    if b[0] == "TREE":
        if re.search(r"tree|pine|aspen|palm", s) and not re.search(r"shrub|thicket|fern|bush|flower", s):
            return "tree"
        return "shrub_fern" if re.search(r"shrub|thicket|fern|bush", s) else "flora"
    if b[0] == "FLOR":
        return "flora"
    if b[0] == "DOOR":
        return "door"
    for c, rx in CRX:
        if rx.search(s):
            return c
    return "other"


refcell = {r[0]: r[7] for r in refs}
by_world = defaultdict(list)
for r in refs:
    if r[8] is not None:
        by_world[r[8]].append(r)


def land_grid(world):
    """vertex arrays: xy [N,2], trodden weight, grassy weight, vclr luminance."""
    xy, tw, gw, lum = [], [], [], []
    for cid, (wid, gxy, _) in cells.items():
        if wid != world or gxy is None or cid not in lands:
            continue
        quads, vclr = lands[cid]
        cx, cy = gxy
        ii, jj = np.mgrid[0:33, 0:33]          # ii row (y), jj col (x)
        wts = defaultdict(lambda: np.zeros((33, 33)))
        for q in range(4):
            Q = quads.get(q)
            r0, c0 = (q // 2) * 16, (q % 2) * 16
            sl = (slice(r0, r0 + 17), slice(c0, c0 + 17))
            base = Q.get("base") if Q else None
            layer = {base: np.ones((17, 17))}
            for lt, op in (Q["layers"] if Q else []):
                a = np.zeros(289)
                for p, o in op.items():
                    if p < 289:
                        a[p] = o
                a = a.reshape(17, 17)
                for k in layer:
                    layer[k] = layer[k] * (1 - a)
                layer[lt] = layer.get(lt, 0) + a
            for k, v in layer.items():
                wts[k][sl] = v
        T = np.zeros((33, 33))
        G = np.zeros((33, 33))
        for k, v in wts.items():
            e = ltex.get(k, ("default", 0))
            if k is None or e[0] in TROD:
                T += v
            if e[1] > 0:
                G += v
        L = np.full((33, 33), 255.0)
        if vclr and len(vclr) >= 33 * 33 * 3:
            c = np.frombuffer(vclr[:3267], np.uint8).reshape(33, 33, 3).astype(float)
            L = c.mean(axis=2)
        X = cx * 4096 + jj * 128
        Y = cy * 4096 + ii * 128
        xy.append(np.stack([X.ravel(), Y.ravel()], 1)); tw.append(T.ravel()); gw.append(G.ravel()); lum.append(L.ravel())
    return np.concatenate(xy), np.concatenate(tw), np.concatenate(gw), np.concatenate(lum)


M = 70.0
OUT = {}


def pct(a, qs=(5, 25, 50, 75)):
    a = np.asarray(a)
    return [round(float(np.percentile(a, q)), 1) for q in qs] if len(a) else None


def street_study(name, world, box=None, mesh=False):
    xy, tw, gw, lum = land_grid(world)
    if box:
        x0, y0, x1, y1 = box
        k = (xy[:, 0] >= x0) & (xy[:, 0] <= x1) & (xy[:, 1] >= y0) & (xy[:, 1] <= y1)
        xy, tw, gw, lum = xy[k], tw[k], gw[k], lum[k]
    R = [r for r in by_world[world] if not box or (box[0] <= r[2] <= box[2] and box[1] <= r[3] <= box[3])]
    road = [r for r in R if cat(r[1]) == "road_mesh"]
    T = cKDTree(xy)
    if mesh:   # the road surface: each road piece's centre densified along its chain (pieces within 26 m joined)
        P = np.array([[r[2], r[3]] for r in road])
        segs = [P]
        for i, j in cKDTree(P).query_pairs(26 * M):
            t = np.linspace(0, 1, 12)[:, None]
            segs.append(P[i] + (P[j] - P[i]) * t)
        spine = np.concatenate(segs)
        sd = cKDTree(spine).query(xy)[0]
        st = sd <= 3.45 * M
        stree = cKDTree(xy[st])
        sptree = cKDTree(spine)
    else:
        st = tw >= 0.5
        stree = cKDTree(np.concatenate([xy[st]] + ([np.array([[r[2], r[3]] for r in road])] if road else [])))
    # edge = street vertices with a non-street neighbour within 1 vertex
    nb = T.query_ball_point(xy[st], 130)
    edge = np.array([any(not st[j] for j in n) for n in nb])
    edge_m = edge.sum() * 128 / M / 2 if len(edge) else 0.0
    if mesh:
        edge_m = st.sum() * (128 / M) ** 2 / 6.9    # both sides counted -> street length
    dist_v, _ = stree.query(xy)
    if mesh:
        dist_v = sd - 3.45 * M
    # texture falloff from the street edge (vertex distance to the nearest street vertex)
    fall = {}
    for b0, b1 in ((0, 0.1), (1, 2.5), (2.5, 4.5), (4.5, 6.5), (6.5, 9), (9, 12)):
        k = (dist_v / M > b0) & (dist_v / M <= b1) if b0 else st
        fall[f"{b0}-{b1}m"] = {"trodden": round(float(tw[k].mean()), 2) if k.any() else None,
                               "grassy": round(float(gw[k].mean()), 2) if k.any() else None,
                               "vclr_lum": round(float(lum[k].mean()), 0) if k.any() else None}
    # first grass vertex distance from street, measured outward per street-edge vertex
    gv = xy[gw >= 0.5]
    gfirst = cKDTree(gv).query(xy[st][edge])[0] / M if len(gv) and edge.any() else []
    per = Counter()
    dist_by = defaultdict(list)
    for r in R:
        c = cat(r[1])
        if c in (None, "road_mesh"):
            continue
        dd = (sptree.query([r[2], r[3]])[0] / M - 3.45) if mesh else stree.query([r[2], r[3]])[0] / M
        dist_by[c].append(dd)
        if -1 <= dd <= 4 if mesh else dd <= 4:
            per[c] += 1
    BANDS = ((-9, 0), (0, 2), (2, 4), (4, 8), (8, 15), (15, 30))
    area = {b: max(((dist_v / M > b[0]) & (dist_v / M <= b[1])).sum() * (128 / M) ** 2, 1) for b in BANDS}
    area[(-9, 0)] = max((dist_v / M <= 0).sum() * (128 / M) ** 2, 1)
    dens = {c: [round(100 * sum(1 for x in dist_by[c] if b[0] < x <= b[1]) / area[b], 2) for b in BANDS]
            for c in ("tree", "shrub_fern", "flora", "tufts", "boulder", "rockpile", "log_stump")}
    first = {c: pct(dist_by[c]) for c in ("tree", "shrub_fern", "flora", "boulder", "rockpile", "log_stump") if dist_by[c]}
    line = {c: round(100 * n / max(edge_m, 1), 2) for c, n in per.most_common() if c not in ("tree", "shrub_fern", "flora", "other")}
    # door aprons
    doors = [r for r in R if cat(r[1]) == "door" and r[9]]
    ap = Counter()
    dtex, dgr, ddist = [], [], []
    PT = np.array([[r[2], r[3]] for r in R])
    cats = [cat(r[1]) for r in R]
    for dr in doors:
        near = T.query_ball_point([dr[2], dr[3]], 3.5 * M)
        if near:
            dtex.append(float(tw[near].max())); dgr.append(float(gw[near].min()))
        ddist.append(stree.query([dr[2], dr[3]])[0] / M)
        for j in cKDTree(PT).query_ball_point([dr[2], dr[3]], 6 * M):
            if cats[j] not in (None, "door", "road_mesh", "other"):
                ap[cats[j]] += 1
    nd = max(len(doors), 1)
    OUT[name] = {
        "street_m": round(edge_m), "texture_falloff_from_street_edge": fall,
        "first_grassy_vertex_from_street_edge_m_p5_25_50_75": pct(gfirst),
        "dist_from_street_m_p5_25_50_75": first, "per_100m2_on_0-2_2-4_4-8_8-15_15-30": dens,
        "within_4m_of_street_per_100m": line,
        "doors": len(doors),
        "door_trodden_within_3_5m_p25_50_75": pct(dtex, (25, 50, 75)),
        "door_min_grassy_within_3_5m_p50_75": pct(dgr, (50, 75)),
        "door_to_street_m_p25_50_75": pct(ddist, (25, 50, 75)),
        "per_door_within_6m": {c: round(n / nd, 2) for c, n in ap.most_common(14)},
    }


def doors_box(prefix, margin=50 * M):
    ids = {cid for cid, c in cells.items() if c[0] is None and c[2].lower().startswith(prefix.lower())}
    pts = [(r[2], r[3]) for r in by_world[W["Tamriel"]] if r[9] and refcell.get(r[9]) in ids]
    a = np.array(pts)
    return (a[:, 0].min() - margin, a[:, 1].min() - margin, a[:, 0].max() + margin, a[:, 1].max() + margin), len(pts)


for v in ("Riverwood", "Rorikstead", "Morthal", "Dragon Bridge", "Ivarstead"):
    try:
        box, n = doors_box(v.replace(" ", ""))
        street_study(v, W["Tamriel"], box)
    except Exception as e:
        OUT[v] = f"err {e}"
street_study("Whiterun town", W["WhiterunWorld"])
street_study("Riften town", W["RiftenWorld"])
CB = 4096
for name, (x0, y0, x1, y1) in {"Whiterun hold wild": (1, -9, 14, 3), "Falkreath wild": (-6, -28, 12, -14),
                               "Hjaalmarch wild": (-14, 13, 0, 26)}.items():
    street_study(name, W["Tamriel"], mesh=True, box=(x0 * CB, y0 * CB, (x1 + 1) * CB, (y1 + 1) * CB))
json.dump(OUT, open("skyrim.json", "w"), indent=1)
print(json.dumps(OUT, indent=1)[:12000])
