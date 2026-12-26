"""A place's street edges and doors dressed as Skyrim's are (docs/design/road-edges.md): `draft check` step 14c.

    python3 -m tools.places.draft.edges [place_id ...]               # each place's findings, one line per place
    python3 -m tools.places.draft.edges --baseline [place_id ...]    # write them as owed (edges_owed.jsonl)

A ratchet: the check fails only on a finding the place does not owe; its agent cures the owed ones and deletes
their rows.

- A bare hard edge: along each side of a street, lane or path on the ground (paths.jsonl, any style but a boardwalk
  or a walkway), the band from the surface edge to EDGE_M past it holds something (a plant, a tuft, a rock, a piece,
  a building's wall, a world plant the place keeps) at least every BARE_MAX_M. Skyrim's village and town streets carry
  3 to 40 pieces and 3 or more shrubs per 100 m of each side within 4 m; a 30 m side with nothing is a hard edge.
  Where the band lies on another path (a junction, a square's mouth) it is not an edge.
- Bare doors: of a place's outside doors, at least DRESSED have a placed piece (not a plant, not the building itself) within
  APRON_M. Skyrim leaves six in ten with nothing within 5 m, in its cities (96 of 163) and its villages (85 of 145) alike
  (placing/markets.py, `fronts` and `yards`), so no single door is ever at fault.
  A light kit draws the jars, crates and benches of a 30 m square as one model (its section `<Place>/dressing`): each
  thing in it counts where its own triangles stand (`joined_things`), never the model once at its origin.
Nothing counted stands on the walking surface: a thing on the street is the streets check's fault, never dressing.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

UPM = 70.0
EDGE_M = 4.0
BARE_MAX_M = 30.0
STEP_M = 2.0
NEAR_M = 2.5                 # a thing this near a side's sample point (2 m past the edge) dresses it
BUILDING_NEAR_M = 8.0        # a building's wall: its centre this near
APRON_M = 6.0
DRESSED = 0.4                # the share of Skyrim's outside doors with a thing by them
FEW = 5                      # doors: under this a share says nothing
LEVEL = 280.0                # a thing of a joined model a storey over or under the door's sill (4 m) dresses another floor
EDGE_STYLES = {"street", "path", "dirt", "track"}
SKIP_KINDS = {"walkway", "boardwalk"}
DRESS_KINDS = {"clutter", "tree", "plant", "groundcover", "rock", "static", "furniture", "container", "light",
               "activator"}
APRON_KINDS = {"clutter", "rock", "static", "furniture", "container", "light", "activator"}
WORLD_PLANTS = {"tree", "plant", "groundcover", "rock"}


def edge_paths(paths: list[dict]) -> list[dict]:
    return [p for p in paths if p.get("style") in EDGE_STYLES and p.get("kind") not in SKIP_KINDS
            and len(p.get("points") or []) >= 2]


def _segs(paths: list[dict]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    A, B, H = [], [], []
    for p in paths:
        pts = [q[:2] for q in p["points"]]
        for a, b in zip(pts, pts[1:]):
            A.append(a); B.append(b); H.append(float(p.get("width", 256)) / 2)
    return np.asarray(A, float).reshape(-1, 2), np.asarray(B, float).reshape(-1, 2), np.asarray(H, float)


def _past_edge(Q: np.ndarray, segs) -> np.ndarray:
    """[N] each point's distance past the nearest path surface edge (0 or less: on a path)."""
    A, B, H = segs
    if not len(A):
        return np.full(len(Q), np.inf)
    d = B - A
    L2 = np.maximum((d * d).sum(1), 1e-9)
    t = np.clip(((Q[:, None, :] - A[None]) * d[None]).sum(2) / L2[None], 0, 1)
    P = A[None] + t[..., None] * d[None]
    return (np.hypot(*(Q[:, None, :] - P).transpose(2, 0, 1)) - H[None]).min(1)


def _longest_run(bare: np.ndarray) -> tuple[int, int]:
    best, start, run = (0, 0), 0, 0
    for i, b in enumerate(bare):
        run = run + 1 if b else 0
        if run == 1:
            start = i
        if run > best[0]:
            best = (run, start)
    return best


def bare_edges(paths: list[dict], things: np.ndarray, buildings: np.ndarray) -> list[str]:
    """things, buildings: [N, 2] positions (units) of what dresses an edge."""
    from scipy.spatial import cKDTree
    T = cKDTree(things) if len(things) else None
    B = cKDTree(buildings) if len(buildings) else None
    out = []
    for p in edge_paths(paths):
        half = float(p.get("width", 256)) / 2
        pts = np.asarray([q[:2] for q in p["points"]], float)
        others = _segs([o for o in paths if o is not p and o.get("kind") not in SKIP_KINDS])
        for side, sgn in (("left", 1.0), ("right", -1.0)):
            Q = []
            for a, b in zip(pts, pts[1:]):
                d = b - a
                L = float(np.hypot(*d))
                if L < 1:
                    continue
                n = np.array([-d[1], d[0]]) / L * sgn
                t = np.arange(0, L, STEP_M * UPM)[:, None]
                Q.append(a + d * (t / L) + n * (half + STEP_M * UPM))
            if not Q:
                continue
            Q = np.concatenate(Q)
            dressed = np.zeros(len(Q), bool)
            if T is not None:
                dressed |= T.query(Q)[0] <= NEAR_M * UPM
            if B is not None:
                dressed |= B.query(Q)[0] <= BUILDING_NEAR_M * UPM
            bare = ~dressed & (_past_edge(Q, others) > 0)
            n, i = _longest_run(bare)
            if n * STEP_M > BARE_MAX_M:
                x, y = Q[i]
                out.append(f"path {p['id']} ({p.get('style')}): a bare hard edge on its {side}, {n * STEP_M:.0f} m "
                           f"from ({x:.0f}, {y:.0f}) with nothing within {EDGE_M:.0f} m of the edge (Skyrim: a plant, "
                           f"a rock or a piece at least every {BARE_MAX_M:.0f} m)")
    return out


def bare_doors(refs: list[dict], paths: list[dict]) -> list[str]:
    doors = [r for r in refs if r.get("kind") == "door" and (r.get("door") or {}).get("to_space") not in (None, "exterior")]
    # a brazier a kit built beside its door is part of the building's model: its flame, a row of its own, says it stands there
    pieces = [r for r in refs if (r.get("kind") in APRON_KINDS or r.get("kind") == "other" and (r.get("kit") or {}).get("fire")) and r.get("pos")]
    P = np.asarray([r["pos"][:2] for r in pieces], float).reshape(-1, 2)
    Z = np.asarray([r["pos"][2] if r.get("joined") else np.nan for r in pieces], float)
    out = []
    for d in doors:
        at = np.asarray(d["pos"][:2], float)
        k = (np.hypot(*(P - at).T) <= APRON_M * UPM) & ~(np.abs(Z - d["pos"][2]) >= LEVEL) if len(P) else np.zeros(0, bool)
        idx = np.flatnonzero(k)
        on = idx[_past_edge(P[idx], _segs(paths)) > 0] if len(idx) and paths else idx
        if not len(on):
            out.append(d["id"])
    if len(doors) < FEW or len(doors) - len(out) >= DRESSED * len(doors):
        return []
    return [f"doors: {len(out)} of {len(doors)} have nothing within {APRON_M:.0f} m (Skyrim: a thing by {DRESSED:.0%} of them): a row of the "
            f"place's outdoors.json with `fronts` dresses what its trades leave there; bare: {', '.join(out[:8])}"]


def parts(T: np.ndarray, gap: float = 20.0) -> np.ndarray:
    """[N, 3] where each separate thing of a model stands: its triangles joined by shared corners, then what stands within
    `gap` units of another on the plan is one thing (a jar and its lid); the middle on the plan, the lowest point in height."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    V, at = np.unique(np.round(np.asarray(T, float).reshape(-1, 3), 1), axis=0, return_inverse=True)
    F = at.reshape(-1, 3)
    e = np.concatenate([F[:, :2], F[:, 1:]])
    near = cKDTree(V[:, :2]).query_pairs(gap, output_type="ndarray") if gap else np.zeros((0, 2), int)
    near = near[np.abs(V[near[:, 0], 2] - V[near[:, 1], 2]) < 2 * gap]
    e = np.concatenate([e, near])
    _, which = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V), len(V))), directed=False)
    return np.array([[*(V[which == k][:, :2].min(0) + V[which == k][:, :2].max(0)) / 2, V[which == k][:, 2].min()]
                     for k in range(which.max() + 1)]) if len(V) else np.zeros((0, 3))


def joined_things(refs: list[dict]) -> list[dict]:
    """The things a light kit joined into its dressing models, each a piece of its own at its own spot."""
    rows = [r for r in refs if str((r.get("kit") or {}).get("section", "")).endswith("/dressing") and r.get("pos")]
    if not rows:
        return []
    from tools.places import xform
    from tools.places.draft import io
    from tools.places.look.outline import model_tris
    bases, out = io.catalogue_bases({r["base"] for r in rows}), []
    for r in rows:
        T = model_tris((bases.get(r["base"]) or {}).get("model"))
        if T is None:
            continue
        M = np.asarray(xform.matrix(r["pos"], r.get("rot") or [0, 0, 0], float(r.get("scale") or 1.0)), float)
        out += [{"id": f"{r['id']}#{i}", "kind": "clutter", "joined": True, "pos": [float(v) for v in p]}
                for i, p in enumerate(parts(T.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]))]
    return out


def faults(refs: list[dict], paths: list[dict], world: list[dict] = (), cleared: set = frozenset()) -> list[str]:
    ground = [p for p in paths if p.get("kind") not in SKIP_KINDS]

    gs = _segs(ground)
    things = [r["pos"][:2] for r in refs if r.get("kind") in DRESS_KINDS and r.get("pos")]
    things += [r["pos"][:2] for r in world if r.get("kind") in WORLD_PLANTS and r.get("pos") and r.get("id") not in cleared]
    things = np.asarray(things, float).reshape(-1, 2)
    if len(things) and len(gs[0]):    # nothing on a walk counts (and only what stands near one is tested)
        lo, hi = np.r_[gs[0], gs[1]].min(0) - 4000, np.r_[gs[0], gs[1]].max(0) + 4000
        things = things[((things >= lo) & (things <= hi)).all(1)]
        things = things[np.concatenate([_past_edge(c, gs) > 0 for c in np.array_split(things, max(1, len(things) // 500))])] \
            if len(things) else things
    builds = [r["pos"][:2] for r in refs if r.get("kind") == "building" and r.get("pos")]
    return bare_edges(paths, things, np.asarray(builds, float).reshape(-1, 2)) + \
        bare_doors([r for r in refs if not str((r.get("kit") or {}).get("section", "")).endswith("/dressing")]
                         + joined_things(refs), ground)


OWED = "edges_owed.jsonl"   # a place's findings owed when the row came in (--baseline); its agent deletes rows as it cures them


def key_of(fault: str) -> str:
    """A finding's stable key: the path and its side, or the doors (its length and spot move as the place changes)."""
    w = fault.split()
    if fault.startswith("path ") and " on its " in fault:
        return f"edge {w[1]} {fault.split(' on its ')[1].split(',')[0]}"
    return "doors" if fault.startswith("doors: ") else fault


def owed(pdir: Path) -> set[str]:
    f = pdir / OWED
    return {json.loads(ln)["key"] for ln in f.read_text().splitlines() if ln.strip()} if f.exists() else set()


def ratchet(found: list[str], pdir: Path) -> list[str]:
    """Only a finding the place does not owe fails; the owed count is said once (not a fault)."""
    o = owed(pdir)
    new = [f for f in found if key_of(f) not in o]
    if o:
        print(f"  edges (14c): {sum(key_of(f) in o for f in found)} owed finding(s) left in {OWED}")
    from tools.places import owedlist   # a row no finding names fails: its cure deletes it
    return new + owedlist.stale(pdir.name, OWED, sorted(o - {key_of(f) for f in found}))


def baseline(place_id: str, places: Path | None = None) -> int:
    from tools.places.draft import io
    pdir = (places or io.PLACES) / place_id
    keys = sorted({key_of(f) for f in place_faults(place_id, places)})
    (pdir / OWED).write_text("".join(json.dumps({"key": k}) + "\n" for k in keys))
    return len(keys)


def place_faults(place_id: str, places: Path | None = None, bundles: Path | None = None) -> list[str]:
    from tools.places.draft import io
    places = places or io.PLACES
    pdir = places / place_id
    refs = io.read_jsonl(pdir / "spaces" / "exterior" / "refs.jsonl")
    paths = io.read_jsonl(pdir / "paths.jsonl")
    try:
        grd = io.load(f"ground.{place_id}", bundles or io.BUNDLES)
        world = [r for r in (grd.exterior.refs if grd.exterior else []) if r.get("layer", "world") == "world"]
    except Exception:  # noqa: BLE001 - a place with no ground bundle yet is judged on its own refs
        world = []
    cleared = {c.get("ref") for c in io.read_jsonl(pdir / "clear.jsonl")}
    return faults(refs, paths, world, cleared)


def main(argv=None) -> int:
    from tools.places.draft import io
    args = list(argv if argv is not None else sys.argv[1:])
    base = "--baseline" in args
    args = [a for a in args if a != "--baseline"]
    from tools.places import variant   # the one lister of the game's places
    ids = args or [p for p in variant.game_places(io.PLACES) if (io.PLACES / p / "paths.jsonl").exists()]
    for pid in ids:
        if base:
            print(json.dumps({"place": pid, "owed": baseline(pid)}))
            continue
        f = place_faults(pid)
        print(json.dumps({"place": pid, "bare_edges": sum("bare hard edge" in x for x in f),
                          "bare_doors": sum(x.startswith("doors: ") for x in f), "faults": f}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
