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
