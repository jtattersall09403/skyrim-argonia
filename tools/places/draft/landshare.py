"""Land rows across places, as the world's one ground sees them (skill place-kit-intake, The ground).

Each place writes its land rows into its own LAND records, so a vertex on the line between two places' cells, or one
patched by two places, is written by each; two different values there are a crack in the game and a cliff in the
studio. `clashes` refuses them. A place's own rows that ease the kit's terrain delta into the world's ground past its
edge are marked `feather_of: "kit-edge"` and judged by `feather_faults` instead of the plain patch bound: only inside
the feather band, the same way as and never more than the nearest edge vertex's own change falling linearly to
nothing BAND+1 vertices from it, and a vertex the kit itself patches copied exactly."""
from __future__ import annotations

import json
import math
from pathlib import Path

FEATHER = "kit-edge"
BAND = 12          # vertices: how far past the kit delta's edge a feather may reach
STEP = 8.0         # the land's height step: a feather's change is rounded to it


def summed(rows: list[dict]) -> dict[tuple[int, int], dict[tuple[int, int], float]]:
    """{global vertex (gx, gy): {cell: summed dz}}: one place's rows, each cell's copy of a vertex summed as the build
    sums them (tools.places.build.summed_land)."""
    out: dict = {}
    for r in rows:
        cx, cy = r["cell"]
        for row, col, dz in r["verts"]:
            g = (cx * 32 + col, cy * 32 + row)
            cell = out.setdefault(g, {})
            cell[(cx, cy)] = cell.get((cx, cy), 0.0) + float(dz)
    return out


def _read(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def neighbours(place_id: str, places: Path, rows: list[dict]) -> dict[str, list[dict]]:
    """{place: its land rows} for every other place whose rows touch a cell next to one of ours."""
    near = {(cx + dx, cy + dy) for cx, cy in (tuple(r["cell"]) for r in rows) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    out = {}
    for f in sorted(places.glob("*/land.jsonl")):
        if f.parent.name == place_id:
            continue
        theirs = [r for r in _read(f) if tuple(r["cell"]) in near]
        if theirs:
            out[f.parent.name] = theirs
    return out


def clashes(place_id: str, rows: list[dict], others: dict[str, list[dict]]) -> tuple[list[str], list[str]]:
    """(this place's faults, the intake's findings): one line per vertex written with two values. Two cells' copies
    within this place that differ, and a row of this place's own hand (not `by: "kit"`) that differs from a neighbour,
    are this place's to cure. Two places' kit rows that disagree are the kit intake's finding on main, cured in each
    place's rows by its own agent, so they never block one place's work."""
    bad, found = [], []
    ours = summed(rows)
    kit_ours = summed([r for r in rows if r.get("by") == "kit"])
    for g, cells in sorted(ours.items()):
        if len(set(cells.values())) > 1:
            bad.append(f"land vertex {g[0]},{g[1]} is written with two values in {place_id}'s own cells: "
                       f"{sorted(cells.items())}: write the one value in every cell that holds it")
    for other, theirs in sorted(others.items()):
        kit_theirs = summed([r for r in theirs if r.get("by") == "kit"])
        for g, cells in sorted(summed(theirs).items()):
            if g in ours and set(ours[g].values()) != set(cells.values()):
                line = (f"land vertex {g[0]},{g[1]} is {sorted(set(ours[g].values()))} in {place_id} and "
                        f"{sorted(set(cells.values()))} in {other}: agree one value (the kit's LAND.npz where "
                        f"both hold the kit's ground, skill place-kit-intake) and write it in both")
                (found if g in kit_ours and g in kit_theirs else bad).append(line)
    return bad, found


def kit_edge(rows: list[dict], others: dict[str, list[dict]] | None = None) -> tuple[dict, dict]:
    """(every kit vertex's change, the kit delta's edge vertices' changes), over this place's and its neighbours' kit
    rows: an edge vertex is a patched one with an unpatched neighbour."""
    kit: dict[tuple[int, int], float] = {}
    for rs in [rows, *(others or {}).values()]:
        for g, cells in summed([r for r in rs if r.get("by") == "kit"]).items():
            kit.setdefault(g, next(iter(cells.values())))
    patched = {g for g, v in kit.items() if v}
    edge = {g: kit[g] for g in patched
            if any((g[0] + dx, g[1] + dy) not in patched for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    return kit, edge


def feather_faults(rows: list[dict], others: dict[str, list[dict]] | None = None) -> list[str]:
    """One line per vertex of a `feather_of: kit-edge` row that is not a feather of the kit delta's edge."""
    kit, edge = kit_edge(rows, others)
    bad = []
    for r in rows:
        if r.get("feather_of") is None:
            continue
        if r["feather_of"] != FEATHER:
            bad.append(f"land row at cell {r['cell']}: feather_of {r['feather_of']!r} (known: {FEATHER!r})")
            continue
        cx, cy = r["cell"]
        for row, col, dz in r["verts"]:
            g = (cx * 32 + col, cy * 32 + row)
            where = f"land feather at cell {r['cell']} ({row},{col})"
            if g in kit:
                if dz != kit[g]:
                    bad.append(f"{where} copies the kit's vertex as {dz:.0f}, the kit's is {kit[g]:.0f}")
                continue
            near = [(e, d) for e, d in ((e, math.hypot(e[0] - g[0], e[1] - g[1])) for e in edge) if d <= BAND]
            if not near:
                bad.append(f"{where} stands more than {BAND} vertices from the kit delta's edge")
                continue
            dmin = min(d for _, d in near)      # the nearest edge vertex (any of those tied for nearest)
            if not any(dz * edge[e] > 0 and abs(dz) <= abs(edge[e]) * (1 - d / (BAND + 1)) + STEP / 2
                       for e, d in near if d <= dmin + 1e-6):
                e, d = min(near, key=lambda t: t[1])
                bad.append(f"{where} changes the ground by {dz:.0f}: past the feather of its nearest edge vertex "
                           f"{e[0]},{e[1]}, {d:.1f} away (the kit's {edge[e]:.0f})")
    return bad
