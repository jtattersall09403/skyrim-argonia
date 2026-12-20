"""One walking mesh over neighbouring kit places (docs/design/staleness.md, "Neighbouring places' walking mesh").

Kit-built places whose cells lie within the navmesh ring of each other (Gideon, Giovesse and South Watch) interleave
their land cell by cell, so each place's own navmesh window remakes cells the others remake too, and two places'
plans carried two sets of bytes for one world NAVM (the write refused them). Such places are one group: the group's
exterior mesh is made once over the union of their navmesh inputs (cells touched, collision, land, paths, cleared
world refs, walking zones, the exterior load doors), the generator's own per-cell keep reusing every cell whose
inputs did not move, and each cell's finished NAVM row is kept once in the group's store, carried by one place:

- the place whose land rows hold the cell (kit_ground gave each patched cell to the place whose pin is nearest);
- otherwise the place nearest it by kit_ground's same nearest-pin rule, a place's pin being the middle of its own
  exterior pieces (a non-kit place never joins a group: its plan keeps its own window, as before).

Each member's plan stores its navmesh inputs beside its plan (`navinputs.pkl`); a member planned in a lane reads the
others' inputs from the lane's shards, else from main's or the shared test's stored shards when those were made from
the same place files, and only where none stands plans that neighbour's inputs alone, saying so loudly. The plugin
write takes every member's exterior rows from the group's store, so a place's own write and the whole-plugin write
carry the same bytes for a cell.
"""
from __future__ import annotations

import hashlib
import json
import math
import pickle
from pathlib import Path

import numpy as np

from tools.places import kit_ground

CELL = 4096
INPUTS = "navinputs.pkl"
ROOT = Path(__file__).resolve().parents[2]
MAIN_OUT = Path("/home/ubuntu/skyrim-argonia/out/places")
READY_OUT = Path.home() / ".argonia" / "wt" / "ready" / "out" / "places"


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
    kits = {p.parent.name: place_cells(p.parent) for p in sorted(places.glob("*/place.json"))
            if "@" not in p.parent.name and is_kit(p.parent)}
    near = lambda a, b: any(max(abs(x - u), abs(y - v)) <= ring for x, y in kits[a] for u, v in kits[b])
    got, todo = {pid}, [pid]
    while todo:
        a = todo.pop()
        for b in kits:
            if b not in got and kits[a] and kits[b] and near(a, b):
                got.add(b)
                todo.append(b)
    return sorted(got) if len(got) > 1 else []


def pins(members: list[str], places: Path) -> dict[str, tuple[float, float]]:
    """Each member's pin: the middle of its own exterior pieces."""
    out = {}
    for p in members:
        xs = [r["pos"][:2] for r in _jsonl(places / p / "spaces" / "exterior" / "refs.jsonl") if r.get("pos")]
        out[p] = (sum(x for x, _ in xs) / len(xs), sum(y for _, y in xs) / len(xs)) if xs else (0.0, 0.0)
    return out


def owners(cells, members: list[str], places: Path) -> dict[tuple, str]:
    """{cell: the member that carries its mesh}: the one whose land rows hold it (one only), else kit_ground's
    nearest pin."""
    held: dict[tuple, set] = {}
    for p in members:
        for r in _jsonl(places / p / "land.jsonl"):
            held.setdefault(tuple(r["cell"]), set()).add(p)
    pn = pins(members, places)
    out = {}
    for c in cells:
        c = tuple(c)
        h = held.get(c, set())
        out[c] = next(iter(h)) if len(h) == 1 else kit_ground.nearest(
            {p: pn[p] for p in (h or members)}, (c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL)
    return out


def files_digest(stamp: dict) -> str:
    return hashlib.sha256(json.dumps(stamp, sort_keys=True).encode()).hexdigest()


def save_inputs(dest: Path, inputs: dict, files: dict) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    tmp = dest / (INPUTS + ".tmp")
    tmp.write_bytes(pickle.dumps({"files": files_digest(files), "inputs": inputs}, protocol=5))
    tmp.replace(dest / INPUTS)


def find_inputs(pid: str, files: dict, outs: list[Path]) -> tuple[dict | None, Path | None]:
    """A neighbour's stored navmesh inputs made from these very place files, from the first output folder that has
    them (the lane's shards, its inputs-only keep, main's, the shared test's)."""
    want = files_digest(files)
    for o in outs:
        for f in (o / "shards" / pid / INPUTS, o / "navinputs" / pid / INPUTS):
            try:
                doc = pickle.loads(f.read_bytes())
            except (OSError, pickle.UnpicklingError, EOFError, ValueError):
                continue
            if doc.get("files") == want:
                return doc["inputs"], f
    return None, None


def union(parts: dict[str, dict], own: dict[tuple, str]) -> dict:
    """The group's navmesh inputs from each member's: cells, collision, paths, cleared and walking zones joined, each
    patched land cell taken from the member that carries it."""
    touched, objects, polylines, cleared, walk, doors, patched = set(), [], [], [], [], [], {}
    seen_line = set()
    for p in sorted(parts):
        d = parts[p]
        touched |= set(map(tuple, d["touched"]))
        if d["objects"] is not None and len(d["objects"]):   # each member's own placed collision (triangles)
            objects.append(np.asarray(d["objects"]).reshape(-1, 3, 3))
        for pl in d["polylines"]:   # the world's roads come with every member: each line once
            k = repr(pl)
            if k not in seen_line:
                seen_line.add(k)
                polylines.append(pl)
        cleared += [c for c in d["cleared"] if c not in cleared]
        walk += d["walk"]
        doors += d["doors"]
    for p in sorted(parts):
        for c, v in parts[p]["patched"].items():   # {(gx, gy): steps}, a global land vertex
            if c not in patched or own_of_point(c, own) == p:
                patched[c] = v
    return {"touched": touched, "objects": np.concatenate(objects) if objects else None, "polylines": polylines, "cleared": cleared, "walk": walk,
            "doors": doors, "patched": patched}


def own_of_point(g, own: dict[tuple, str]) -> str | None:
    """The member that carries the cell a land grid point (gx, gy at 32 points a cell) lies in."""
    return own.get((math.floor(g[0] / 32), math.floor(g[1] / 32)))


def store_dir(out: Path, members: list[str]) -> Path:
    return out / "navmesh" / ("group." + "+".join(members))


def save_rows(out: Path, members: list[str], rows: list[dict], own: dict[tuple, str], key: str) -> Path:
    d = store_dir(out, members)
    d.mkdir(parents=True, exist_ok=True)
    doc = {"members": members, "key": key,
           "rows": {f"{r['cell'][0]},{r['cell'][1]}": {**r, "carried_by": own[tuple(r["cell"])]} for r in rows}}
    tmp = d / "rows.json.tmp"
    tmp.write_text(json.dumps(doc, sort_keys=True))
    tmp.replace(d / "rows.json")
    return d / "rows.json"


def rows_of(store: Path, pid: str) -> list[dict]:
    """The exterior rows the group's store gives `pid` to carry."""
    doc = json.loads(store.read_text())
    return [{k: v for k, v in r.items() if k != "carried_by"} for _, r in sorted(doc["rows"].items())
            if r["carried_by"] == pid]


def refresh_plan(plan: dict, out: Path | None = None) -> bool:
    """A member's plan takes its exterior rows from the group's store as it stands now (another member planned since
    may have remade a cell it carries): True when they changed. `out`: the tree writing; its own store of the group
    is read, whatever tree the plan was made in (a member's plan taken from main, or copied into a scratch tree,
    names that tree's store, and its rows then disagreed with the other members' at every shared seam)."""
    g = (plan.get("navmesh") or {}).get("group")
    if not g:
        return False
    store = Path(g["store"])
    if out is not None:
        here = Path(out) / "navmesh" / store.parent.name / store.name
        if here.exists() and here.resolve() != store.resolve():
            store = here
            g["store"] = str(here)
    if not store.exists():
        raise SystemExit(f"navmesh group store {store} is gone: build {plan['place_id']} again")
    now = rows_of(store, plan["place_id"])
    inner = [r for r in plan["navmesh"]["navm"] if r.get("space") != "exterior"]
    was = [r for r in plan["navmesh"]["navm"] if r.get("space") == "exterior"]
    if was == now:
        return False
    plan["navmesh"]["navm"] = inner + now
    return True
