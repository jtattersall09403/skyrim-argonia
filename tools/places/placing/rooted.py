"""What grows stands in earth and hangs from something: the growth of a place's streets (growth.py) read as it stands in the files.

    python -m tools.places.placing rooted <place> [--cure ops.json]      every plant on boards, a deck or (a tree) over water (roots.py), taken up;
                                          every tree that rises out of paving with no bed round its foot, and every climber whose
                                          top meets no ledge, eave or wall's end; --cure writes the strokes: a kerbed bed (RING) round a street's tree,
                                          a climber moved up under the ledge over it, the rest taken up (a tree on a road's own
                                          stones, a climber with no ledge over it), and every small tree joined with its street (`still`)

The kit's fence_field asks the same of a post: what is under its foot, by the ground's own triangles, before it stands."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

from .geom import Rays
from .growth import FLAT, RING, held_up

SOIL = re.compile(r"bed|soil|earth|garden|terracefill|moss|ivy|creeper", re.I)     # a built piece that is itself earth, or grows
CLIMB = re.compile(r"^(hangs down the wall|with climb\d+)")
STREET, VERGE = "a tree of the street", "a tree beside the road"


def paved(built: Rays, at) -> float | None:
    """The height of the built floor a tree's foot comes up through, None on open earth (metres)."""
    o = np.array([[at[0], at[1], at[2] + 0.6]])
    t = float(built.cast(o, (0.0, 0.0, -1.0), 1.1)[0][0])
    return at[2] + 0.6 - t if np.isfinite(t) else None


def raised(solid: Rays, P: np.ndarray, top: np.ndarray, out: np.ndarray, across: np.ndarray) -> float | None:
    """How far up a climber is to be moved for its top to come in under the first ledge or eave over it, the wall blank all the way; None where
    there is none."""
    t = float(solid.cast((top + out * 0.05 - [0, 0, 0.12])[None], (0.0, 0.0, 1.0), 3.2)[0][0]) - 0.12
    if not np.isfinite(t) or t < 0.05:
        return None
    up = np.array([0.0, 0.0, t - 0.02])
    p = P[:: max(1, len(P) // 200)]
    o = p + out * (0.4 + float((top - p.mean(0)) @ out)) + up
    d = solid.cast(o - np.outer((o - top) @ out - 0.4, out), -out, 1.0)[0]
    return float(up[2]) if (np.abs(d - 0.4) < FLAT + 0.02).mean() >= 0.97 and held_up(solid, top + up, out, across) else None


def read(place: str) -> list:
    """[(row, what is wrong, the height of the paving or of the ledge a climber goes up to, or None)] for the exterior's trees and climbers."""
    from tools.places import interiors
    from tools.places.look.outline import model_tris

    from . import scene
    sc = scene.look_of(place, "exterior", [])
    refs = sc.refs if isinstance(sc.refs, dict) else {r["id"]: r for r in sc.refs}
    grown = {i: r for i, r in refs.items() if r.get("why") in (STREET, VERGE) or CLIMB.match(str(r.get("why")))}
    if not grown:
        return []
    mid = np.array([r["pos"] for r in grown.values()], float).mean(0)
    pose, floor, body = {}, [], []

    def code(c):
        return c[..., 0] * 100003 + c[..., 1]
    c = np.floor(np.array([r["pos"][:2] for r in grown.values()], float) / 512).astype(np.int64)
    cells = np.unique(np.concatenate([code(c + [a, b]) for a in (-1, 0, 1) for b in (-1, 0, 1)]))
    for q in [*sc.pieces, *sc.world]:
        if q.get("m") is None or not q.get("model"):
            continue
        M = np.asarray(q["m"], float)
        r = refs.get(q["id"]) or {}
        if q["id"] in grown:
            pose[q["id"]] = (M, q["model"])
            continue
        if not (q.get("kit") or r.get("kit")) or (r.get("kit") or {}).get("plant") or interiors.soft(q):
            continue
        T = model_tris(q["model"])
        if T is None or not len(T):
            continue
        W = ((np.asarray(T, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])).reshape(-1, 3, 3)
        near = np.zeros(len(W), bool)
        for at in (W.min(1), W.max(1), W.mean(1)):
            near |= np.isin(code(np.floor(at[:, :2] / 512).astype(np.int64)), cells)
        W = ((W[near] - mid) / 70).astype("f")
        if len(W):
            body.append(W)
            if not SOIL.search(str(q["model"]).split("/")[-1]):
                floor.append(W)
    solid, built = (Rays(np.concatenate(v)) if v else None for v in (body, floor))
    out = []
    rings = np.array([r["pos"][:2] for r in refs.values() if r.get("base") == RING], float).reshape(-1, 2)
    for i, r in grown.items():
        if i not in pose or built is None:
            continue
        M, model = pose[i]
        P = np.asarray(model_tris(model), float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        P = (P - mid) / 70
        if CLIMB.match(str(r.get("why"))):
            n = np.array([M[0, 1], M[1, 1], 0.0])
            n = -n / max(np.linalg.norm(n), 1e-9)                # its back is to +y
            hi = P[P[:, 2] > P[:, 2].max() - 0.05].mean(0)
            back = float((P @ -n).max())                         # its back's own plane: the wall's face
            top = hi - n * (back - float(hi @ -n))
            t = np.array([-n[1], n[0], 0.0])
            t = t * float(np.ptp(P @ t)) / 2
            top[2] = P[:, 2].max()
            if not held_up(solid, top, n, t):
                up = raised(solid, P, top, n, t)
                out.append((r, "its top meets no ledge, eave or wall's end", None if up is None else r["pos"][2] + up * 70))
            continue
        at = np.array([*((np.asarray(r["pos"][:2]) - mid[:2]) / 70), P[:, 2].min() + 0.05])
        z = paved(built, at)
        if z is None or len(rings) and np.linalg.norm(rings - r["pos"][:2], axis=1).min() < 35:
            continue
        out.append((r, "it rises out of paving with no bed round its foot", z * 70 + mid[2]))
    return out


def bare(r: dict) -> dict:
    return {k: v for k, v in r.items() if k[0] != "_"}


def again(r: dict, **new) -> list:
    """The strokes that put a row back with something of it changed."""
    return [dict(op="ref.remove", space="exterior", id=r["id"], call="fault", before=bare(r)), dict(op="ref.add", space="exterior", call="fault", _free=True, ref={**bare(r), **new})]


def cure(got: list, spaces: dict, trees=()) -> list:
    """The strokes for what `read` found. `trees`: the place's growth trees, each of which is to be joined with its street (`still`)."""
    from tools.places import layout
    ops = []
    for r, _why, z in got:
        name = str(r.get("layout"))
        if z is not None and CLIMB.match(str(r["why"])):
            ops += again(r, pos=[*r["pos"][:2], round(z, 2)])
            continue
        if z is None or r["why"] == VERGE or (spaces.get(name) or {}).get("country"):
            ops.append(dict(op="ref.remove", space="exterior", id=r["id"], call="fault", before=bare(r)))
            continue
        ops.append(dict(op="ref.add", space="exterior", call="fault", _free=True, ref=dict(
            id=layout.ref_id(name, "ring-" + r["id"]), base=RING, kind="static", pos=[r["pos"][0], r["pos"][1], round(z, 2)], rot=[0.0, 0.0, r["rot"][2]], scale=1.0,
            layer="place", flags=[], layout=name, seat=dict(mode="free", dz=0.0), why="the bed the tree stands in", tier="AGENT_INVENTED")))
    gone = {o["id"] for o in ops if o["op"] == "ref.remove"}
    return ops + [o for r in trees if r["id"] not in gone and not r.get("still") for o in again(r, still=True)]


def main(argv: list[str]) -> int:
    f = Path(__file__).resolve().parents[3] / "newworld/places" / argv[0] / "outdoors.json"
    spaces = {str(r.get("space")): r for r in json.loads(f.read_text()).get("spaces") or []} if f.exists() else {}
    from . import roots
    got = read(argv[0])
    lost = [(r, "it grows on boards or over water", None) for r in roots.found(argv[0])] if spaces else []
    got = [g for g in got if g[0]["id"] not in {r["id"] for r, *_ in lost}] + lost
    for r, why, _z in got:
        print(f"{r.get('layout')} {r['id']} {r['base']} at {[round(v) for v in r['pos']]}: {why}", flush=True)
    print(f"{argv[0]}: {len(got)} things that grow with no earth under them or nothing they hang from")
    if "--cure" in argv:
        rows = map(json.loads, (f.parent / "spaces/exterior/refs.jsonl").read_text().splitlines())
        ops = cure(got, spaces, [r for r in rows if r.get("why") in (STREET, VERGE)])
        Path(argv[argv.index("--cure") + 1]).write_text(json.dumps(ops))
        put = {o["ref"]["id"]: o["ref"] for o in ops if o["op"] == "ref.add"}
        up = sum(o["op"] == "ref.remove" and o["id"] in put and put[o["id"]]["pos"] != o["before"]["pos"] for o in ops)
        print(f"{sum(p['base'] == RING for p in put.values())} beds laid, {up} climbers moved up, "
              f"{sum(o['op'] == 'ref.remove' and o['id'] not in put for o in ops)} taken up, {sum(p.get('why') in (STREET, VERGE) for p in put.values())} trees joined with their street")
        return 0
    return 1 if got else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
