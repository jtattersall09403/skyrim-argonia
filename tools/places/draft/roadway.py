"""A place's ways in from a road, painted and clear: `draft check` step 14b, and the audit of every drafted place.

    python3 -m tools.places.draft.roadway [place_id ...]     # one JSON line per place: each way's approach

Each of a drafted place's ways in from a road (approaches.json, kind road) has a painted route from the nearest
world road spine (of the way's road, else any) to its threshold: every sample of that straight line lies on a world
road's surface (tools/newworld/world/roadclear.py) or on a painted path of the place (paths.jsonl, any style but
`trodden`), grassless as the game will have the ground: the world's paint as the world file writes it, the place's
painted paths over it, and the place's own ground paint (paint.jsonl) over both, as the places build lays them, keep
no grassy opacity at all (any opacity grows the grass at full density; a failing stretch names the texture that grows its grass); and no plant (a world plant the place does not clear, or a
plant the place adds) stands within the half width of the world road or the path under it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from tools.newworld.world import roadpaint as rp
from tools.newworld.world.roadclear import (DB, PLANTS, PLUGIN, UPM, _jsonl, _tree, grassy_at,
                                            on_world_road, world_refs)

REPO = Path(__file__).resolve().parents[3]
PLACES = REPO / "newworld/places"
PLACE_PLANT_KINDS = {"tree", "plant", "groundcover"}   # a place's refs.jsonl kinds that are plants
STEP = 64.0  # units between samples of an approach line


def seg_dist(P: np.ndarray, a, b) -> np.ndarray:
    a, b = np.asarray(a, float), np.asarray(b, float)
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(float(ab @ ab), 1e-9), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


def path_dist(P: np.ndarray, path: dict) -> np.ndarray:
    pts = [q[:2] for q in path["points"]]
    d = np.full(len(P), np.inf)
    for a, b in zip(pts, pts[1:]):
        d = np.minimum(d, seg_dist(P, a, b))
    if len(pts) == 1:
        d = np.linalg.norm(P - np.asarray(pts[0], float), axis=1)
    return d


def painted_paths(paths: list[dict]) -> list[dict]:
    return [p for p in paths if p.get("points") and str(p.get("style") or p.get("kind")) not in ("trodden",)]


def style_grassless(style: str, mats: dict) -> bool | None:
    """Whether a path style paints grassless on its surface: a road set's tracks, or a named world material; None when
    the style names a texture by key (not ours to read here)."""
    from tools.places.build import PATH_STYLE_LTEX
    if ":" in style:
        return None
    if style in PATH_STYLE_LTEX:
        m = mats.get(PATH_STYLE_LTEX[style])
        return None if m is None else not m["grass"]
    return all(not mats[t]["grass"] for s in rp.ROAD_SETS.values() for t in s[:2] if t in mats)


OUT = REPO / "out" / "places"


def grassy_keys(place_id: str, out: Path = OUT) -> dict[str, str] | None:
    """{land texture key: its plain name} for the keys that grow grass, read from the place's ground bundle (the
    world's textures with their grasses); None when the bundle is not on this machine."""
    f = out / "bundles" / f"ground.{place_id}" / "spaces" / "exterior" / "terrain.json"
    if not f.exists():
        return None
    lt = json.loads(f.read_text()).get("ltex") or {}
    return {k: str(v.get("edid") or v.get("diffuse") or k) for k, v in lt.items() if v.get("grasses")}


def place_paint_at(rows: list[dict], S: np.ndarray) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """The place's paint at each sample (its nearest ground vertex): (total [N], {texture key: weight [N]})."""
    from tools.places import paint as pt
    tot, W = np.zeros(len(S)), {}
    if not rows:
        return tot, W
    for cell, (P, Wc) in pt.plan(rows).items():
        cx, cy = cell
        lx, ly = S[:, 0] - cx * pt.CELL, S[:, 1] - cy * pt.CELL
        inside = (lx >= 0) & (lx < pt.CELL) & (ly >= 0) & (ly < pt.CELL)
        if not inside.any():
            continue
        c = np.clip(np.rint(lx[inside] / pt.STEP).astype(int), 0, pt.VERTS - 1)
        r = np.clip(np.rint(ly[inside] / pt.STEP).astype(int), 0, pt.VERTS - 1)
        tot[inside] = P[r, c]
        for k, w in Wc.items():
            W.setdefault(k, np.zeros(len(S)))[inside] = w[r, c]
    return tot, W


def paint_beside(place_id: str, places: Path, S: np.ndarray, reach: float = 600.0) -> list[dict]:
    """The other places' paint rows that come near the samples: a way into a fort runs over its neighbour's paint too."""
    lo, hi = S.min(0) - reach, S.max(0) + reach
    out = []
    for f in sorted(places.glob("*/paint.jsonl")):
        if f.parent.name == place_id or "@" in f.parent.name or f.parent.name.startswith("world."):
            continue
        for r in _jsonl(f):
            P = np.array([p[:2] for p in r.get("polygon") or r.get("points") or []], float)
            if len(P) and (P.min(0) <= hi).all() and (P.max(0) >= lo).all():
                out.append(r)
    return out


def line(pts) -> np.ndarray:
    """Samples every STEP units along a polyline."""
    out = [np.asarray(pts[0], float)]
    for a, b in zip(pts, pts[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        n = max(1, int(np.linalg.norm(b - a) / STEP))
        out += list(a + (b - a) * np.linspace(0, 1, n + 1)[1:, None])
    return np.array(out)


def water_at(S: np.ndarray, lc: Path | None = None) -> np.ndarray:
    """[N] open water under each sample (the landcover's water flag); all False when the landcover is not here."""
    from tools.newworld.world import texture as tx
    lc = lc or tx.LC
    if not (lc / "flags.npy").exists():
        return np.zeros(len(S), bool)
    lg = json.loads((lc / "legend.json").read_text())
    ox, oy = lg["origin_world"]
    fl = np.load(lc / "flags.npy", mmap_mode="r")
    r = np.clip(np.rint((oy - S[:, 1]) / 128).astype(int), 0, fl.shape[0] - 1)
    c = np.clip(np.rint((S[:, 0] - ox) / 128).astype(int), 0, fl.shape[1] - 1)
    return (np.asarray(fl[r, c]) & 1) == 1


UNDER_DECK = 96.0          # a plant whose foot is this far under a bridge piece's origin grows under it
BRIDGE_REACH = 700.0     # units from a bridge piece's middle: half the longest rope span held (1,083) and a step


def under_deck(pos, decks: np.ndarray) -> bool:
    """Whether `pos` lies under one of the bridge pieces `decks` (their origins)."""
    return bool(len(decks)) and bool(((np.linalg.norm(decks[:, :2] - np.asarray(pos[:2], float), axis=1) <= BRIDGE_REACH)
                                      & (pos[2] < decks[:, 2] - UNDER_DECK)).any())


def _run_of(w: dict, tree, db: Path = DB) -> tuple:
    """(where it leaves the road, its threshold, the points along it) of one way in of approaches.json."""
    T, H, R, P = tree
    th = np.asarray(w["threshold"][:2], float)
    cand = np.flatnonzero(R == str(w.get("road"))) if w.get("road") else np.array([], int)
    if cand.size:
        j = cand[np.argmin(np.linalg.norm(P[cand] - th, axis=1))]
    else:
        j = int(T.query(th)[1])
    a = P[j]
    S = line([a, th])
    route = [np.asarray(q[:2], float) for q in w.get("route") or []]
    if route:
        # the way's own route: from its last point on a world road (else its first) through the rest to the threshold
        on = on_world_road(np.array(route), slack=2 * STEP, db=db) != ""
        k = int(np.flatnonzero(on)[-1]) if on.any() else 0
        a = route[k]
        S = line(route[k:] + [th])
    return a, th, S


def _half_of(S: np.ndarray, road: np.ndarray, paths: list, tree) -> np.ndarray:
    """Half the width of a way at each of its points: the road's own, a painted path's, else a minor road's."""
    T, H, _R, _P = tree
    half = np.where(road, H[T.query(S)[1]], 0.0)
    for p in paths:
        w = float(p.get("width", 256)) / 2
        half = np.maximum(half, np.where(path_dist(S, p) <= w, w, 0))
    return np.where(half > 0, half, rp.HALF_M["minor"] * UPM)


def corridors(place_id: str, places: Path = PLACES, db: Path = DB) -> list[tuple[np.ndarray, np.ndarray]]:
    """[(points, half width at each)] of the ways in from a road, in the world's units: what is set down or planted at a
    place leaves them clear, by the same lines `approach` is judged by. Empty where the world's roads are not here."""
    f = places / place_id / "approaches.json"
    if not f.exists() or not (db / "road_vertex.jsonl").exists():
        return []
    tree, paths = _tree(db), painted_paths(_jsonl(places / place_id / "paths.jsonl"))
    out = []
    for w in json.loads(f.read_text()).get("ways", []):
        if w.get("kind") == "road" and w.get("threshold"):
            S = _run_of(w, tree, db)[2]
            out.append((S, _half_of(S, on_world_road(S, db=db) != "", paths, tree)))
    return out


def approach(place_id: str, places: Path = PLACES, plugin: Path = PLUGIN, db: Path = DB, lc: Path | None = None,
             out_dir: Path = OUT) -> dict:
    """The place's ways in from a road: per way, its line from the nearest world road spine to the threshold, the
    share of it painted (a world road's surface or a painted path), grassless, and the plants standing on it."""
    pdir = places / place_id
    ap = pdir / "approaches.json"
    if not ap.exists():
        return {"place": place_id, "ways": [], "note": "no approaches.json"}
    ways = [w for w in json.loads(ap.read_text()).get("ways", []) if w.get("kind") == "road" and w.get("threshold")]
    paths = painted_paths(_jsonl(pdir / "paths.jsonl"))
    mats = {m["id"]: m for m in json.loads((plugin / "tex/materials.json").read_text())} if (plugin / "tex/materials.json").exists() else {}
    tree = _tree(db)
    cleared = {tuple(round(v) for v in c["pos"][:2]) for c in _jsonl(pdir / "clear.jsonl") if c.get("pos")}
    paint_rows = _jsonl(pdir / "paint.jsonl")
    gkeys = grassy_keys(place_id, out_dir) if paint_rows else {}
    own = [r for r in _jsonl(pdir / "spaces/exterior/refs.jsonl") if r.get("kind") in PLACE_PLANT_KINDS and r.get("pos")]
    out = []
    for w in ways:
        a, th, S = _run_of(w, tree, db)
        L = float(np.linalg.norm(np.diff(S, axis=0), axis=1).sum())
        wet = water_at(S, lc)
        if wet.any() and any(r.get("by") == "kit" for r in _jsonl(pdir / "land.jsonl")):   # a kit's fill dries the world's water
            from tools.places.draft.doors import place_inputs
            g = place_inputs(place_id, places)[2]
            wet &= np.array([g is None or g.wet(float(x), float(y)) for x, y in S])
        bridged = np.zeros(len(S), bool)
        bridge = [(r["pos"], r["id"]) for r in _jsonl(pdir / "spaces/exterior/refs.jsonl") if r["id"] in (w.get("bridge") or [])]
        for p, _ in bridge:
            bridged |= np.linalg.norm(S - p[:2], axis=1) <= BRIDGE_REACH      # carried over the water by the way's own bridge
        wet &= ~bridged
        if wet.any():
            out.append({"way": w.get("id"), "road": w.get("road"), "threshold": [round(th[0]), round(th[1])],
                        "no_road_approach": True, "water_at": [round(v) for v in S[wet][0]],
                        "length_m": round(L / UPM, 1)})
            continue
        road = on_world_road(S, db=db) != ""
        by_path = np.zeros(len(S), bool)
        grassless_path = np.ones(len(S), bool)
        for p in paths:
            on = path_dist(S, p) <= float(p.get("width", 256)) / 2
            gl = style_grassless(str(p.get("style") or p.get("kind")), mats)
            by_path |= on
            if gl is False:
                grassless_path &= ~on
        painted = road | by_path
        # grass on the world's own paint where the line runs on a road (a place's paint replaces it on its paths)
        gw = np.full(len(S), np.nan)
        if (plugin / "tex/manifest.json").exists() and (road & ~by_path).any():
            gw[road & ~by_path] = grassy_at(plugin, S[road & ~by_path])
        # the ground as the game has it: the world's paint, the place's paths over it, the place's paint over both
        g = np.where(by_path, np.where(grassless_path, 0.0, 1.0), np.nan_to_num(gw))
        why = np.where(by_path & ~grassless_path, "a path of a grassy style", "the world's own paint").astype(object)
        beside = paint_beside(place_id, places, S)
        if paint_rows or beside:
            cover, W = place_paint_at(paint_rows + beside, S)   # never P: that is the world roads' points, read by every way
            g = g * (1 - cover)
            heavy = np.zeros(len(S))
            for k, wt in W.items():
                if gkeys is None or k in gkeys:
                    g = g + wt
                    why[(wt > heavy) & (wt > 0)] = f"the place's paint ({(gkeys or {}).get(k, k)}, {k})"
                    heavy = np.maximum(heavy, wt)
            painted = painted | ((cover >= .5) & ~(g > 0))               # a road of the place's own paint (a kit's ground paint)
        painted, g = painted | bridged, np.where(bridged, 0.0, g)
        grassless = painted & ~(g > 0)
        grassy_why = [str(x) for x in why[painted & ~grassless][:1]]
        box = (*(S.min(0) - 600), *(S.max(0) + 600))
        plants = []
        for r in world_refs(plugin, box) if (plugin / "refs/flora").exists() else []:
            if r.get("cls") in PLANTS and (round(r["x"]), round(r["y"])) not in cleared:
                plants.append((r["x"], r["y"], r["cls"], "world"))
        decks = np.array([p for p, _ in bridge], float).reshape(-1, 3)      # what grows on the bank under a bridge is not on the way
        plants += [(r["pos"][0], r["pos"][1], r.get("kind"), "place") for r in own
                   if not under_deck(r["pos"], decks)]
        on_line = []
        if plants:
            Q = np.array([[x, y] for x, y, *_ in plants])
            half = _half_of(S, road, paths, tree)
            from scipy.spatial import cKDTree
            d, k = cKDTree(S).query(Q)
            on_line = [plants[i] for i in range(len(plants)) if d[i] <= half[k[i]]]
        out.append({"way": w.get("id"), "road": w.get("road"), "from": [round(a[0]), round(a[1])], "threshold": [round(th[0]), round(th[1])],
                    "length_m": round(L / UPM, 1), "painted": round(float(painted.mean()), 3), "grassless": round(float(grassless.mean()), 3),
                    "unpainted_at": [[round(x), round(y)] for x, y in S[~painted][:3]],
                    "grassy_at": [[round(x), round(y)] for x, y in S[painted & ~grassless][:3]], "grassy_from": grassy_why,
                    "plants": len(on_line), "plants_at": [[round(x), round(y), c, s] for x, y, c, s in on_line[:3]],
                    "own_plants_at": [[round(x), round(y)] for x, y, _, s in on_line if s == "place"]})
    return {"place": place_id, "ways": out}


def place_faults(place_id: str, places: Path = PLACES, plugin: Path = PLUGIN, db: Path = DB) -> list[str]:
    """The place's approach faults (draft check): a way in from a road with an unpainted or grassy stretch or a plant
    on it. Nothing when the world's outputs are not on this machine."""
    if not (plugin / "tex/manifest.json").exists() or not (db / "road_vertex.jsonl").exists():
        return []
    A = approach(place_id, places, plugin, db)
    bad = []
    for w in A["ways"]:
        if w.get("no_road_approach"):
            bad.append(f"way {w['way']}: no road approach: its route crosses open water at {w['water_at']} (a way over water is kind water)")
            continue
        if w["painted"] < 1:
            bad.append(f"way {w['way']}: {round((1 - w['painted']) * w['length_m'])} m of its {w['length_m']} m from road "
                       f"{w['road']} to the threshold is unpainted (first at {w['unpainted_at'][0]}): paint it as a path "
                       "(paths.jsonl, a road style)")
        elif w["grassless"] < 1:
            bad.append(f"way {w['way']}: {round((1 - w['grassless']) * w['length_m'])} m of its approach is painted with grass "
                       f"(first at {w['grassy_at'][0]}, grown by {(w['grassy_from'] or ['the ground'])[0]})")
        if w["plants"]:
            bad.append(f"way {w['way']}: {w['plants']} plants stand on its approach (first {w['plants_at'][0]})")
    return bad


def main(argv=None) -> int:
    from tools.places import variant   # the one lister of the game's places
    ids = (argv if argv is not None else sys.argv[1:]) or variant.game_places(PLACES)
    for pid in ids:
        print(json.dumps(approach(pid)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
