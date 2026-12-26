"""Which kit-built places share one walking mesh outside.

Kit places whose cells lie within the navmesh ring of each other (Gideon, Giovesse and South Watch) interleave their land
cell by cell, so a cell's walking mesh is made over what every one of them stands in it, and is carried by one place
(built_edit.shared): an edit of any of them makes that cell again over all of them (outdoor.again)."""
from __future__ import annotations

import json
import math
from pathlib import Path

CELL = 4096


def _jsonl(f: Path) -> list[dict]:
    return [json.loads(ln) for ln in f.read_text().splitlines() if ln.strip()] if f.exists() else []


def is_kit(pdir: Path) -> bool:
    try:
        return json.loads((pdir / "place.json").read_text()).get("kind") == "kit"
    except (OSError, ValueError):
        return False


def place_cells(pdir: Path) -> set:
    """The exterior cells a place's pieces and land rows lie in."""
    out = {(math.floor(r["pos"][0] / CELL), math.floor(r["pos"][1] / CELL))
           for r in _jsonl(pdir / "spaces" / "exterior" / "refs.jsonl") if r.get("pos")}
    return out | {tuple(r["cell"]) for r in _jsonl(pdir / "land.jsonl")}


def group(pid: str, places: Path, ring: int) -> list[str]:
    """The kit places joined to `pid` by cells within `ring` of each other (closed over neighbours of neighbours),
    `pid` among them; [] when `pid` is not a kit place or stands alone."""
    if not is_kit(places / pid):
        return []
    from tools.places import variant
    kits = {q: place_cells(places / q) for q in variant.game_places(places) if is_kit(places / q)}
    near = lambda a, b: any(max(abs(x - u), abs(y - v)) <= ring for x, y in kits[a] for u, v in kits[b])
    got, todo = {pid}, [pid]
    while todo:
        a = todo.pop()
        for b in kits:
            if b not in got and kits[a] and kits[b] and near(a, b):
                got.add(b)
                todo.append(b)
    return sorted(got) if len(got) > 1 else []
