"""Goods for a stall the city built whole and we took in as one piece: its counters, steps and shelves read off its real
triangles and stocked from its seller's own list, as a shop's built shelves are (shelving.py).

    python -m tools.places.placing stall <place> <ref id> --person <seller> [--also <base>,...] [--not <base>,...] [--clears <ref id>,...]
                                         [--at x,y] [--faces x,y] [--write "<why>"]

`--also`: wares his list has no shape for (a potter's own pots). `--not`: a ware of his too big to be laid out in a row. `--clears`: what stood there before it. `--at`: where he stands, by the
stall's own axes in metres, and with it every stop of his day that was at his old stall; `--faces`: which way he looks, by the same axes. Without `--write` it says what it would put where.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

UNITS = 70.0
TOP = 1.8             # m: over it are the roof's timbers and its pegs
NEAR = 6.0            # m about the stall: what may stand over or against a ware
HERE = Path(__file__).parent


def wares_of(place: str, person: str) -> list:
    """The bases on a trader's own list that may lie on show in a street."""
    from .gives import drawn, for_show, light_to_draw
    f = HERE.parents[2] / "newworld/sources/stock/places" / f"{place}.json"
    return light_to_draw(for_show([i["item"] for t in json.loads(f.read_text())["traders"] if t["person"] == person for i in t["items"]]), drawn)


def stocked(stall, near, sold: list, vessels: list, tag: str, body, solid=None) -> list:
    """[(base, [x, y, z, turn])] in metres of the wares on the stall's boards. `stall`, `near`: triangles in one frame, the
    floor of who sells and buys at z 0. `solid`: what the game holds of the stall, in the same frame: a ware lies on nothing else."""
    from . import shelving
    from .geom import Rays
    rays = Rays(np.concatenate((stall, near)))

    def cast(o, d, most=30.0):
        t = rays.cast(np.asarray(o, float).reshape(-1, 3), np.asarray(d, float), most)[0]
        return np.where(np.isfinite(t), t, most)
    under = Rays(solid) if solid is not None else None

    def firm(o, d, most):
        t = under.cast(np.asarray(o, float).reshape(-1, 3), np.asarray(d, float), most)[0]
        return np.where(np.isfinite(t), t, most)
    firm = firm if under is not None else None
    lo, hi = stall.min((0, 1)) - 1.2, stall.max((0, 1)) + 1.2
    x, y = np.meshgrid(np.arange(lo[0], hi[0], 0.2), np.arange(lo[1], hi[1], 0.2))
    at = np.column_stack((x.ravel(), y.ravel()))
    stood = at[np.abs(cast(np.column_stack((at, np.ones(len(at)))), (0.0, 0.0, -1.0), 3.0) - 1.0) < 0.2]
    tops = shelving.boards(stall, cast, [(0.0, stood)], steps=TOP, solid=firm)
    much = json.loads((HERE / "goods.json").read_text())["amounts"]["full"]
    shapes = {b: q for b in (*sold, *vessels) if (q := body(b)) is not None}
    of = {k: [b for b in v if b in shapes] for k, v in dict(boards=sold, counter=sold, vessels=vessels).items()}
    got, out = shelving.filled(tops, cast, "for sale", shapes, of, much, [], tag, tris=stall), []
    for base, (x, y, z, a), _along, into in got:
        if into is not None:                # said from the bowl it lies in
            ox, oy, oz, turn = out[into][1]
            c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
            x, y, z, a = ox + x * c - y * s, oy + x * s + y * c, oz + z, turn + a
        out.append((base, [float(x), float(y), float(z), float(a)]))
    return out


def main(argv: list[str]) -> int:
    from tools.places import layout
    from tools.places.draft import io
    from tools.places.look import outline, verbs
    from tools.places.look.scene import Scene
    from tools.places.seat import _collision_tris

    from .furnish import _body
    place, ref = argv[:2]
    opt = {k: argv[argv.index(k) + 1] for k in ("--person", "--also", "--not", "--clears", "--at", "--faces", "--write") if k in argv}
    clears = [i for i in opt.get("--clears", "").split(",") if i]
    sc = Scene(place, None, space="exterior")
    here = sc.refs[ref]
    clears += [i for i, r in sc.refs.items() if r.get("layout") == f"stall {ref}"]          # what an earlier run laid here
    o = np.asarray(here["pos"], float)

    def tris(p, of=outline.model_tris):
        t = np.asarray(of(p["model"]), float).reshape(-1, 3)
        m = np.asarray(p["m"], float)
        return ((t @ m[:3, :3].T + m[:3, 3] - o) / UNITS).reshape(-1, 3, 3)
    own = next(p for p in sc.pieces if p["id"] == ref)
    if _collision_tris(own["model"]) is None:
        raise SystemExit(f"stall: nothing of {own['model']} is solid: a ware on it would fall. Its kit gives it a body first")
    own, solid = tris(own), tris(own, _collision_tris)
    near = []
    for p in [*sc.pieces, *sc.world]:
        if p["id"] == ref or p["id"] in clears or np.linalg.norm(np.asarray(p["m"], float)[:2, 3] - o[:2]) > 60 * UNITS or outline.model_tris(p.get("model")) is None:
            continue
        t = tris(p)
        near.append(t[(np.abs(t.mean(1)[:, :2]) < NEAR).all(1) & (np.abs(t.mean(1)[:, 2]) < NEAR)])
    vessels = json.loads((HERE / "goods.json").read_text())["roles"]["show bowl"]
    sold = [*wares_of(place, opt["--person"]), *filter(None, opt.get("--also", "").split(","))]
    sold = [b for b in sold if b not in opt.get("--not", "").split(",")]
    got = stocked(own, np.concatenate(near), sold, vessels, ref, _body, solid)
    if not got:
        raise SystemExit(f"stall: no board of {ref} takes anything {opt['--person']} sells")
    from tools.places.ware import key_of
    keys = [key_of(b[5:]) if b.startswith("ware:") else b for b, _p in got]
    facts, ops = io.catalogue_bases(set(keys)), [dict(op="ref.remove", space="exterior", id=i, call="fault", before=dict(sc.refs[i])) for i in clears]
    for n, (key, (_b, (x, y, z, a))) in enumerate(zip(keys, got)):
        rid = layout.ref_id(f"exterior#stall {ref}", str(n + 1))
        ops.append(dict(op="ref.add", space="exterior", call="fault", ref=dict(
            id=rid, base=key, kind=(facts.get(key) or {}).get("kind") or "clutter", pos=(np.array([x, y, z]) * UNITS + o).round(2).tolist(), rot=[0.0, 0.0, round(float(-np.radians(a)) % (2 * np.pi), 5)],
            scale=1.0, layer="place", flags=[], layout=f"stall {ref}", seat=dict(mode="free", dz=0.0), why="for sale at the stall", tier="AGENT_INVENTED")))
        print(f"{key} {(facts.get(key) or {}).get('edid')}: {x:.2f}, {y:.2f}, {z:.2f} m")
    if "--write" in opt:
        print(verbs.write_agent_save(place, [ops], opt["--write"]))
        if "--at" in opt:
            from .outdoors import stand
            a = -float(here["rot"][2])
            c, s = np.cos(a), np.sin(a)

            def turned(v):
                return np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c])
            spot = turned([float(v) for v in opt["--at"].split(",")])
            to = turned([float(v) for v in opt.get("--faces", "0,-1").split(",")])
            print("stood at the stall:", ", ".join(stand(place, [dict(who=opt["--person"], pos=[*(spot * UNITS + o[:2]).round(1).tolist(), float(o[2])], heading=round(float(np.degrees(np.arctan2(to[0], to[1]))) % 360, 1))])) or "nobody moved")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
