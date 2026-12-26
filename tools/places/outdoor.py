"""The outdoor walking mesh where a place is made or changed: the cells asked for are made on what stands there now, this
place's things and every neighbour's as they are built (tools/places/built.py), and joined edge for edge to the mesh that is
built already round them, this place's own or a neighbour's. No other cell is made.

A cell is carried by one place's record. A place that is made or changed beside another so moves the cells it reaches
in that place's record too, and carries none of them twice."""
from __future__ import annotations

import base64
import functools
import json
import math
from pathlib import Path

import numpy as np

from tools.places import build as B, built as T

PAD = 192.0         # units round a changed solid in which the mesh may come out otherwise: a body's width, its climb and a voxel's border


def cells_named(rec: dict, *kinds: str) -> set[tuple[int, int]]:
    """The cells a record says parts of these kinds of (`mesh`, `ground`, `outside`)."""
    out = set()
    for k in rec["parts"]:
        kind, _, at = k.partition(":")
        x, _, y = at.partition(",")
        if kind in kinds and y and x.lstrip("-").isdigit() and y.lstrip("-").isdigit():
            out.add((int(x), int(y)))
    return out


def within(cells, others: set, reach: int) -> bool:
    return any(abs(x - a) <= reach and abs(y - b) <= reach for x, y in cells for a, b in others)


_plans: dict = {}


def plan_of(pid: str, places: Path) -> dict:
    """A place's built plan, read once a process while its record stands."""
    rec = T.record(pid, places)
    key = (str(places), pid)
    if key not in _plans or _plans[key][0] != T.whole_id(rec):
        _plans[key] = (T.whole_id(rec), T.whole(T.rows_of(rec)))
    return _plans[key][1]


def neighbours(pid: str, cells: set, places: Path, reach: int) -> dict[str, dict]:
    """{place: its built plan} of every other place with a cell of its within `reach` of these."""
    from tools.places import variant
    out = {}
    for q in variant.game_places(places):
        rec = None if q == pid else T.record(q, places)
        if rec and within(cells, cells_named(rec, "mesh", "ground", "outside"), reach):
            out[q] = plan_of(q, places)
    return out


def held(plans: dict[str, dict]) -> dict[tuple[int, int], tuple[str, dict]]:
    """{cell: (the place that carries it, its built row)}."""
    return {tuple(r["cell"]): (q, r) for q, p in plans.items() for r in p["navmesh"]["navm"] if r["space"] == "exterior"}


def based(plan: dict, refs: list[dict]) -> tuple[list[dict], dict[str, str]]:
    """The refs of a plan each on a base whose collision can be read, and the models of our own bases among them: a plan's refs
    stand on the place's copies (own_bases, joined squares, street blocks)."""
    own, models, out = {o["fk"]: o for o in plan.get("own") or []}, {}, []
    for r in refs:
        o = own.get(r["base"])
        if o and (m := o.get("model") or o.get("model_file")):
            f, local = B.split_key(o["fk"])
            models[f"{local:06X}:{f}"] = m
        elif o and ":" in str(o.get("copy")):
            r = {**r, "base": o["copy"]}
        out.append(r)
    return out, models


def solids(plan: dict, near=lambda c: True) -> np.ndarray:
    """The outdoor collision triangles of a built plan, of what stands in the cells `near` says."""
    refs, models = based(plan, [r for r in plan["refs"] if r["space"] == "exterior" and near(tuple(r["cell"])) and ".block." not in str(r.get("id"))])
    got = B.collision_objects(refs, models)[0]
    return np.asarray(got if got is not None else [], float).reshape(-1, 3, 3)


def heights(plan: dict) -> dict[tuple[int, int], int]:
    """{(gx, gy): the height in steps} of every land point the plan writes."""
    out = {}
    for r in plan.get("land") or []:
        if "heights" not in r:
            continue
        h = np.rint(B.cell_steps(r["heights"])).astype(int)
        x0, y0 = r["x"] * 32, r["y"] * 32
        out.update({(x0 + i, y0 + j): int(h[j, i]) for j in range(33) for i in range(33)})
    return out


def nv(record: str):
    """A mesh row's walking mesh, decoded."""
    from tools.navmesh import nvnm
    from tools.navmesh.esm import subrecords
    return nvnm.decode(next(p for s, p in subrecords(base64.b64decode(record)[24:]) if s == b"NVNM"))


def lines(pid: str, places: Path) -> list:
    """The ways a place's own files draw: its paths, and its people's drawn walks."""
    d = Path(places) / pid
    return [[(x, y, False) for x, y, *_ in r["points"]] for r in B.jsonl(d / "paths.jsonl") if r.get("points")] + B.drawn_ways(B.jsonl(d / "people.jsonl"))


def walks(pid: str, places: Path) -> list[dict]:
    return [r for r in B.jsonl(Path(places) / pid / "walk.jsonl") if (r.get("space") or "exterior") == "exterior"]


def place_file(pid: str, places: Path) -> dict:
    return json.loads((Path(places) / pid / "place.json").read_text())


def door_rows(plan: dict) -> list[dict]:
    """The place's outdoor load doors as finish_navmesh reads them: each door, and where one arrives by it."""
    out = []
    for d in B.exterior_doors(plan):
        out.append({"id": d["id"], "fk": d["fk"], "space": "exterior", "teleport": {"to": d["to"]}})
        out.append({"id": d["id"] + ":to", "fk": d["to"], "space": "partner", "kind": "marker", "teleport": {"pos": d["at"]}})
    return out


def cells_round(boxes, pad: float = PAD) -> set[tuple[int, int]]:
    """The cells within `pad` of these boxes ((x0, y0, x1, y1), ...)."""
    c = B.CELL
    return {(x, y) for x0, y0, x1, y1 in boxes for x in range(math.floor((x0 - pad) / c), math.floor((x1 + pad) / c) + 1)
            for y in range(math.floor((y0 - pad) / c), math.floor((y1 + pad) / c) + 1)}


def boxes_of(plan: dict, refs: list[dict]) -> list[tuple]:
    """The true extent in plan of each of some refs' collision."""
    out = []
    refs, models = based(plan, refs)
    for r in refs:
        got = B.collision_objects([{**r, "disabled": False}], models)[0]
        t = np.asarray(got if got is not None else [], float).reshape(-1, 3)
        if len(t):
            out.append((*t[:, :2].min(axis=0), *t[:, :2].max(axis=0)))
    return out


def windows(cells: set) -> list[set]:
    """The cells in groups made together: two within each other's ring are one."""
    left, out = set(cells), []
    while left:
        got, todo = set(), [left.pop()]
        while todo:
            a = todo.pop()
            got.add(a)
            for b in [b for b in left if max(abs(a[0] - b[0]), abs(a[1] - b[1])) <= 2]:
                left.discard(b)
                todo.append(b)
        out.append(got)
    return sorted(out, key=min)


def whole_zones(cells: set, plans: dict[str, dict], places: Path) -> set:
    """The cells with every walking zone that meets them whole: a zone is laid in one piece."""
    out, zones = set(cells), [B.walk_cells([r]) for q in plans for r in walks(q, places)]
    while grown := [z for z in zones if z & out and not z <= out]:
        out |= set().union(*grown)
    return out


def again(pid: str, cells: set, plans: dict[str, dict], places: Path, work: Path) -> tuple[dict[str, dict], list[str]]:
    """({place: {cell: its new row, None where nothing is walked any more}}, notes): these cells made on what the plans say, and
    those beside them whose seam moved. `plans`: every place that has anything near, `pid`'s own among them."""
    from tools.navmesh import world as navworld
    from tools.places import navgroup
    out: dict[str, dict] = {}
    notes: list[str] = []
    for W in windows(whole_zones(cells, plans, places)):
        near = lambda c, r=B.NAV_RING + 2, W=W: any(max(abs(c[0] - a), abs(c[1] - b)) <= r for a, b in W)  # noqa: E731
        stands = held(plans)
        for q, rows in out.items():
            for c, r in rows.items():
                stands.pop(c, None)
                if r is not None:
                    stands[c] = (q, r)
        here = {q for q, p in plans.items() if any(near((c["x"], c["y"])) for c in p["cells"])} | {pid}
        solid = [s for q in sorted(here) if len(s := solids(plans[q], near))]
        ground: dict = {}
        for q in sorted(here - {pid}) + [pid]:
            ground.update(heights(plans[q]))
        box = [min(c[0] for c in W) - B.NAV_RING, min(c[1] for c in W) - B.NAV_RING, max(c[0] for c in W) + B.NAV_RING, max(c[1] for c in W) + B.NAV_RING]
        cleared = [r["pos"] for q in sorted(here) for r in plans[q]["clear"] if not r.get("actor")
                   and box[0] <= r["cell"][0] <= box[2] and box[1] <= r["cell"][1] <= box[3]]
        files = {q: place_file(q, places) for q in sorted(here)}
        carry = None
        for q, f in files.items():
            if B.source_navmesh({"place": f}) and B.footprint_cells(f) & W:
                from tools.places.draft import srcnav
                carry = functools.partial(B.carried_navmesh, given=srcnav.carry_inputs(q, places), ways=B.drawn_ways(B.jsonl(Path(places) / q / "people.jsonl")))
        kits = [q for q in sorted(here) if navgroup.is_kit(Path(places) / q)]
        doors = {q: door_rows(plans[q]) for q in sorted(here)}
        arrivals = sorted([float(x) for x in r["teleport"]["pos"][:3]] for q in kits for r in doors[q] if r["space"] == "partner")
        zones = [r for q in sorted(here) for r in walks(q, places) if B.walk_cells([r]) & W]
        navs, info = B.exterior_navmesh(set(W), np.concatenate(solid) if solid else None, ground,
                                        navworld.road_polylines() + [ln for q in sorted(here) for ln in lines(q, places)], work, cleared, carry, zones,
                                        arrivals if kits and carry is None else None, {c: r for c, (_, r) in stands.items()}, only=True)
        notes += [f"walking zone: {w}" for w in (info.get("seam", {}).get("walk") or {}).get("refused", [])]
        rows, said = B.finish_navmesh(navs, {"refs": [r for q in sorted(here) for r in doors[q]
                                                      if r["space"] == "partner" or near(B.cell_of(*_arrival(doors[q], r)[:2]))]},
                                      B.nav_fid(plans[pid]["world"]["worldspace"]))
        notes += said
        for r in rows:
            c = tuple(r["cell"])
            out.setdefault(stands[c][0] if c in stands else pid, {})[c] = r
        for c in W & stands.keys() - {tuple(r["cell"]) for r in rows} - {tuple(n["cell"]) for n in navs}:
            out.setdefault(stands[c][0], {})[c] = None
    return out, notes


def _arrival(rows: list[dict], door: dict) -> list[float]:
    return next(r["teleport"]["pos"] for r in rows if r["fk"] == door["teleport"]["to"] and r["space"] == "partner")
