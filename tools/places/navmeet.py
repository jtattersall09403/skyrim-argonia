"""Two places near each other whose walking meshes were made apart: each cell both ship is carried by one, joined to the
other's edge for edge (docs/design/staleness.md, "Neighbouring places' walking mesh").

A place ships the cells it stands in and the ring round them, each made against the world's own mesh beyond. Where the
ring of one meets the ring of another (Urvyn Farm and Jal-Veesa, one cell apart; Calvian Waystation and Jal-Veesa, four), both ship the cells between, each
joined to its own side alone, and the write refused the two. Kit places near each other share one mesh made over both
(navgroup); a place that carries its source's own mesh cannot be made again over a union, so its meeting is made here,
at the write, from the two finished meshes:

- a cell is carried by the place that stands nearer it (its pieces and land); with both as near, by the one whose mesh
  there has more of its own; the other leaves it out;
- the links between the cells round the meeting are then opened where the other side no longer answers, and joined
  again edge for edge (build.unlink_one_way, build.join_seams), as inside one place's own mesh.

Two places that both stand in one cell and both changed its mesh stay the write's refusal: that is one place's ground
under two. The plans in `shards/` are never touched: what the write reads is a copy under `out/navmeet/<place>/`."""
from __future__ import annotations

import base64
import gzip
import json
import struct
from pathlib import Path

import numpy as np

REACH = 6       # cells: a place ships cells up to three rings off its own (build.NAV_RING), so two that share one lie within twice that


def _nv(record: str):
    from tools.navmesh import nvnm
    from tools.navmesh.esm import subrecords
    return nvnm.decode(next(p for s, p in subrecords(base64.b64decode(record)[24:]) if s == b"NVNM"))


def _fid(record: str) -> int:
    return struct.unpack_from("<I", base64.b64decode(record), 12)[0]


def _shape(nv) -> tuple[bytes, bytes]:
    return nv.verts.tobytes(), nv.tris["v"].tobytes()


def world_cells(cells: set, nav: Path) -> dict[tuple, str]:
    """{cell: the world file's own NAVM record} of the asked cells that have one."""
    got = {}
    for f in sorted((nav / "navm").glob("cy*.jsonl.gz")):
        if int(f.name[2:6]) in {c[1] for c in cells}:
            with gzip.open(f, "rt") as lines:
                for ln in lines:
                    e = json.loads(ln)
                    if (e["x"], e["y"]) in cells:
                        got[(e["x"], e["y"])] = e["navm"]
    return got


def far(c: tuple, cells: set) -> int:
    return min((max(abs(c[0] - x), abs(c[1] - y)) for x, y in cells), default=99)


def carrier(c: tuple, rows: dict[str, dict], stands: dict[str, set], world) -> str | None:
    """The place that carries cell `c` of those that ship it; None when two stand in it and each changed its mesh."""
    w = _nv(world) if world else None
    nv = {p: _nv(r["record"]) for p, r in rows.items()}
    changed = {p for p in rows if w is None or _shape(nv[p]) != _shape(w)}
    if len({_shape(nv[p]) for p in changed}) > 1 and sum(c in stands[p] for p in changed) > 1:
        return None
    of_world = {v.tobytes() for v in w.verts} if w is not None else set()
    own = {p: sum(v.tobytes() not in of_world for v in nv[p].verts) for p in rows}
    return min(changed or rows, key=lambda p: (far(c, stands[p]), -own[p], p))


def meet(plans: dict[str, dict], stands: dict[str, set], nav: Path, world_raw: int) -> dict[str, list[dict]]:
    """{place: its exterior NAVM rows as they are written} for each place whose rows change. `plans`: {place: its plan's
    exterior rows}; `stands`: {place: the cells its pieces and land lie in}."""
    from tools.places import build as B
    at = {p: {tuple(r["cell"]): r for r in rows} for p, rows in plans.items()}
    both = {c: [p for p in sorted(at) if c in at[p]] for c in set().union(*at.values())} if at else {}
    clash = {c: ps for c, ps in both.items() if len(ps) > 1 and len({at[p][c]["record"] for p in ps}) > 1}
    if not clash:
        return {}
    world = world_cells(set(clash), nav)
    out = {p: dict(v) for p, v in at.items()}
    for c, ps in sorted(clash.items()):
        who = carrier(c, {p: at[p][c] for p in ps}, stands, world.get(c))
        for p in ps if who else ():
            if p != who:
                del out[p][c]
    # the cells round the meeting, each from the place that carries it, joined to each other again
    near = {c: p for p, v in out.items() for c in v if far(c, set(clash)) <= 1 and sum(c in o for o in out.values()) == 1}
    navs = [{"fid": _fid(out[p][c]["record"]), "space": "exterior", "cell": list(c), "nv": _nv(out[p][c]["record"]), "by": p}
            for c, p in sorted(near.items())]
    was = {id(n): (n["nv"].tris.tobytes(), n["nv"].links.tobytes()) for n in navs}
    B.unlink_one_way(navs)
    B.join_seams(navs, 48.0)
    for n in navs:
        if (n["nv"].tris.tobytes(), n["nv"].links.tobytes()) != was[id(n)]:
            c = tuple(n["cell"])
            out[n["by"]][c] = {**out[n["by"]][c], **row_of(n, world_raw)}
    return {p: [v[c] for c in sorted(v)] for p, v in out.items() if v != at[p]}


def row_of(n: dict, world_raw: int) -> dict:
    """The written form of a joined mesh: its record and its NVMI, with the doors it already has."""
    from tools.navmesh import nvnm
    from tools.places import build as B
    nv = n["nv"]
    nvnm.build_grid(nv)
    pref = float(np.mean((nv.tris["flags"] & nvnm.PREFERRED) > 0)) if len(nv.tris) else 0.0
    mi = nvnm.nvmi(n["fid"], nv.verts.mean(axis=0) if len(nv.verts) else np.zeros(3), sorted({int(x) for x in nv.links["navm"]}),
                   [int(d) for d in nv.doors["door"]], world_raw, tuple(n["cell"]), preferred=pref)
    return {"record": B.navm_record(n["fid"], nvnm.encode(nv)), "nvmi": base64.b64encode(mi).decode(), "tris": int(len(nv.tris))}


def shards(out: Path, paths: list[str], root: Path) -> list[str]:
    """The plans the write reads: each of `paths`, or its copy with the meeting made where a neighbour of its own ships a
    cell of its. Places whose cells lie farther apart than their rings reach (REACH) are never read."""
    from tools.places import build as B
    from tools.places import navgroup
    by = {Path(s).parent.name: Path(s) for s in paths}
    stands = {p: navgroup.place_cells(root / p) for p in by}
    pairs = [(a, b) for a in by for b in by if a < b and stands[a] and stands[b]
             and b not in navgroup.group(a, root, B.NAV_RING) and min(far(c, stands[b]) for c in stands[a]) <= REACH]
    named = sorted({p for ab in pairs for p in ab})
    if not named:
        return paths
    plans = {p: json.loads(by[p].read_text()) for p in named}
    outer = {p: [r for r in plans[p]["navmesh"]["navm"] if r.get("space") == "exterior" and r.get("cell")] for p in named}
    got = meet(outer, stands, B.WORLD_NAV, B.nav_fid(plans[named[0]]["world"]["worldspace"]))
    for p, rows in got.items():
        plan = plans[p]
        plan["navmesh"] = {**plan["navmesh"], "navm": [r for r in plan["navmesh"]["navm"] if not (r.get("space") == "exterior" and r.get("cell"))] + rows}
        f = out / "navmeet" / p / "plan.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        B.atomic_json(f, plan)
        by[p] = f
        B.log(f"write: {p}'s walking mesh joined to its neighbour's: {len(outer[p])} outdoor cells made, {len(rows)} carried by it")
    return [str(by[Path(s).parent.name]) for s in paths]
