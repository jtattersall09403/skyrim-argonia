"""The land rows of the other places that reach the cells a place draws, read only, so the studio and the look draw the
ground the game will have (the build applies every place's land.jsonl together: build.plan_land).

A row reaches a drawn cell when its cell is that cell or one beside it (a vertex on a cell's edge is every touching
cell's vertex). The rows come back tagged with their place; they are never written from the opened place's session.
`key` hashes only those rows, so a neighbour's land change stales a draft bundle only when it touches its cells.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

WORLD_LOOK = "world."   # a spot of the world drawn by `look --world`: a view, never a place whose land the game holds
_cache: dict[str, tuple[int, list[dict]]] = {}


def _rows(p: Path) -> list[dict]:
    try:
        m = p.stat().st_mtime_ns
    except OSError:
        return []
    hit = _cache.get(str(p))
    if hit and hit[0] == m:
        return hit[1]
    rows = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    _cache[str(p)] = (m, rows)
    return rows


def rows_for(place_id: str, cells, places: Path) -> list[dict]:
    """Every other place's land rows whose cell is one of `cells` or beside one, each as {cell, verts, place}."""
    near = {(int(c[0]) + i, int(c[1]) + j) for c in cells for i in (-1, 0, 1) for j in (-1, 0, 1)}
    out = []
    for f in sorted(places.glob("*/land.jsonl")):
        other = f.parent.name
        # each spot's bed rows are the whole change there: two looks at one road, laid over each other, drew it under a hill
        if other == place_id or other.startswith(WORLD_LOOK):
            continue
        for r in _rows(f):
            if (int(r["cell"][0]), int(r["cell"][1])) in near:
                out.append({"cell": [int(r["cell"][0]), int(r["cell"][1])], "verts": r["verts"], "place": other})
    return out


def key(rows: list[dict]) -> str:
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()


def cells_of(meta: dict | None) -> list:
    """The cells a ground bundle draws, from its bundle.json `cells` (a list of [cx, cy] or {cell: [cx, cy]})."""
    out = []
    for c in (meta or {}).get("cells") or []:
        c = c.get("cell") if isinstance(c, dict) else c
        if isinstance(c, (list, tuple)) and len(c) == 2:
            out.append((int(c[0]), int(c[1])))
    return out


# ---- the ground's look, over neighbouring places --------------------------------------------------------------------
# A LAND override is a whole cell and the plugin holds one a cell, so the paths and paint of every place that writes a
# cell are laid in it by each of them (build.plan_paths), as their heights are (build.plan_land).

PATH_REACH = 1024.0   # units past a path's points that its paint and its walked corridor can reach


def ground_cells(pdir: Path) -> set[tuple[int, int]]:
    """The cells a place's ground can be written in: its land rows' and the ring their normals reach, its paint's, its
    paths', a kit city's paving's."""
    from tools.places import paint as pt
    out = {(int(r["cell"][0]) + i, int(r["cell"][1]) + j) for r in _rows(pdir / "land.jsonl") for i in (-1, 0, 1) for j in (-1, 0, 1)}
    out |= pt.cells_of(good_paint(pdir))
    for r in _rows(pdir / "paths.jsonl"):
        out |= pt.cells_of([{"points": [q[:2] for q in r["points"]], "size": PATH_REACH}]) if r.get("points") else set()
    from tools.places.draft import walkclear
    out |= {(x // 32, y // 32) for r in walkclear.paving(pdir) for x, y in r["verts"]}
    return out


def ground_group(place_id: str, places: Path) -> list[str]:
    """The other places whose ground meets this one's (a cell in both or side by side), closed over neighbours of
    neighbours, so every member lays the same rows; [] for a place alone."""
    from tools.places import variant
    if variant.is_variant(place_id) or place_id.startswith(WORLD_LOOK):
        return []
    cells = {p: ground_cells(places / p) for p in {*variant.game_places(places), place_id} if not p.startswith(WORLD_LOOK)}
    got, todo = {place_id}, [place_id]
    while todo:
        a = todo.pop()
        near = {(x + i, y + j) for x, y in cells[a] for i in (-1, 0, 1) for j in (-1, 0, 1)}
        for b in cells:
            if b not in got and near & cells[b]:
                got.add(b)
                todo.append(b)
    return sorted(got - {place_id})


def good_paint(pdir: Path) -> list[dict]:
    """A place's paint rows that can be read (a bad one is its own build's to refuse)."""
    from tools.places import paint as pt
    out = []
    for r in _rows(pdir / "paint.jsonl"):
        try:
            pt.check_row(r)
            out.append(r)
        except pt.PaintError:
            continue
    return out


def ground_rows(place_id: str, places: Path) -> list[dict]:
    """[{place, paths, paint, cells}] of each place whose ground meets this one's, for build.plan_paths."""
    return [{"place": p, "paths": [r for r in _rows(places / p / "paths.jsonl") if r.get("points")],
             "paint": good_paint(places / p), "cells": ground_cells(places / p)} for p in ground_group(place_id, places)]


def ground_key(place_id: str, places: Path) -> str:
    """The key of the neighbours' ground files (and their outside doors, whose steps are kept bare); "" with none."""
    group = ground_group(place_id, places)
    if not group:
        return ""
    from tools.places.draft import walkclear
    h = hashlib.sha256()
    for p in group:
        h.update(p.encode())
        for f in ("paths.jsonl", "paint.jsonl"):
            h.update((places / p / f).read_bytes() if (places / p / f).exists() else b"-")
        h.update(json.dumps(walkclear.walks(p, places), sort_keys=True).encode())
    return h.hexdigest()


def disagreeing(plans: dict[str, dict]) -> list[str]:
    """{place: plan} -> each LAND cell two plans write differently: the plugin would hold the last one's alone."""
    seen: dict[tuple[int, int], tuple[str, str]] = {}
    out = []
    for p in sorted(plans):
        for r in plans[p].get("land") or []:
            c = (r["x"], r["y"])
            what = json.dumps([r.get("heights"), [{k: q[k] for k in ("quadrant", "base", "layers")} for q in r.get("quads") or []]], sort_keys=True)
            if c in seen and seen[c][1] != what:
                out.append(f"cell {c[0]},{c[1]}: {seen[c][0]} and {p} write different ground")
            seen.setdefault(c, (p, what))
    return out
