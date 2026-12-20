"""Where a built piece meets the ground, is the seam dressed along its length (skill place-grounds, Bare ground)?

    python -m tools.places seams <place> [--all]      each structure's seam: its length, how much has nothing dressed
                                                      near it, the share; the faults over MAX_BARE (--all every piece)

A seam is the outline of what a structure stands on (its footprint's `feet` rings from the mesh's columns, else its
rings: tools/places/placemap.footprint, never its box), walked every STEP units. A point is left out where a door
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

STEP = 70.0           # 1 m
REACH = 70.0          # 1 m: a dressing piece this near the seam covers it (set from the stills of Giovesse's proved stretch)
DOOR_CLEAR = 140.0    # 2 m kept clear before a door
WALK_CLEAR = 70.0     # 1 m kept clear of a walk's line
STRUCT_AREA = 4 * 4900.0   # a footprint of 4 m2 or more is a structure, smaller is dressing
MIN_SEAM = 7 * 70.0   # a seam under 7 m is not judged
MAX_BARE = 0.25       # the share of a seam left bare that fails (place-grounds; set again from a proved stretch)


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


def measure(M: dict) -> list[dict]:
    """One row per structure: {ref, model, seam_m, bare_m, share}."""
    models, bm = M.get("models") or {}, M.get("base_models") or {}
    refs = [r for r in M.get("refs") or [] if r.get("kind") not in ("marker", "light")]
    fp = {r["id"]: models.get(bm.get(r.get("base")) or "") for r in refs}
    big = {i for i, f in fp.items() if f and float(f.get("area") or 0) >= STRUCT_AREA}
    dressing = [r["pos"][:2] for r in refs if r["id"] not in big and r.get("kind") != "door"]
    doors = [r["pos"][:2] for r in refs if r.get("kind") == "door"]
    walks = [p.get("points") or [] for p in M.get("paths") or []]
    out = []
    for r in refs:
        if r["id"] not in big or r.get("kind") == "door":
            continue
        f = fp[r["id"]]
        rings = f.get("feet") or f.get("rings") or []
        seam = bare = 0.0
        for g in rings:
            W = _to_world(g, r["pos"], float((r.get("rot") or [0, 0, 0])[2]), float(r.get("scale") or 1))
            for p, seg, _n in walk(W, doors, walks):
                seam += seg
                if not any(math.dist(p, d) <= REACH for d in dressing):
                    bare += seg
        if seam >= MIN_SEAM:
            out.append({"ref": r["id"], "model": bm.get(r.get("base")), "seam_m": round(seam / 70, 1),
                        "bare_m": round(bare / 70, 1), "share": round(bare / seam, 2)})
    return out


def faults(M: dict) -> list[str]:
    return [f"seams: {x['ref']} ({(x['model'] or '').rsplit('/', 1)[-1]}) meets the ground along {x['seam_m']} m, "
            f"{x['bare_m']} m of it ({x['share']:.0%}) with nothing dressed within {REACH / 70:g} m: dress the seam's full length "
            f"(place-grounds, Bare ground)" for x in measure(M) if x["share"] > MAX_BARE]


def with_place_rows(M: dict, rows: list[dict]) -> dict:
    """The map with the place's exterior rows as they stand: a row the map lacks is added at its position (a small
    piece with no footprint in the map counts as dressing), a removed row leaves it, a moved row moves."""
    have = {r["id"]: r for r in M.get("refs") or []}
    live = {r["id"]: r for r in rows if not r.get("removed")}
    gone = {r["id"] for r in rows if r.get("removed")}
    out = []
    for r in M.get("refs") or []:
        if r["id"] in gone:
            continue
        q = live.get(r["id"])
        out.append(dict(r, pos=q["pos"], rot=q.get("rot") or r.get("rot")) if q and q.get("pos") else r)
    out += [{"id": i, "base": q.get("base"), "kind": q.get("kind"), "pos": q["pos"], "rot": q.get("rot"),
             "scale": q.get("scale", 1)} for i, q in live.items() if i not in have and q.get("pos")]
    return dict(M, refs=out)


def main(argv: list[str]) -> int:
    from tools.places import placemap
    from tools.places.draft import io
    pid = argv[0]
    placemap.ensure(pid)
    M = json.loads((placemap.MAPS / f"{pid}.json").read_text())
    M = with_place_rows(M, io.read_jsonl(io.PLACES / pid / "spaces" / "exterior" / "refs.jsonl"))
    if "--all" in argv:
        for x in measure(M):
            print(f"{x['share']:>5.0%}  {x['bare_m']:>6} of {x['seam_m']:>6} m  {x['ref']}  {x['model']}")
    bad = faults(M)
    print("\n".join(bad) or "seams: PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
