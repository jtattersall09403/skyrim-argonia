"""Land rows across places, as the world's one ground sees them (skill place-kit-intake, The ground).

Each place writes its land rows into its own LAND records, so a vertex on the line between two places' cells, or one
patched by two places, is written by each; two different values there are a crack in the game and a cliff in the
studio, and two places writing one cell's LAND record replace each other. `clashes` refuses both. The kit's ground
already falls to ours inside its own rows, so `feather_faults` refuses a separate easing row."""
from __future__ import annotations

import json
from pathlib import Path

FEATHER = "kit-edge"
# the `why` of rows taken over whole from the kit place that held the cell before: still a kit's ground, under its bound
MOVED = "another kit place's own ground in a cell this place holds, moved over as it was"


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
    """(this place's faults, the intake's findings): one line per cell two places write and per vertex written with
    two values. Two cells' copies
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
    held = {tuple(r["cell"]): r.get("by") for r in rows}
    for other, theirs in sorted(others.items()):
        for r in theirs:     # one place writes a cell's LAND record: a second place's record would replace it whole
            c = tuple(r["cell"])
            if c in held:
                line = (f"land cell {list(c)} is written by {place_id} and by {other}: one place holds each cell (the "
                        f"kit's cells by kit_ground's nearest pin); the other writes nothing in it")
                (found if held[c] == "kit" and r.get("by") == "kit" else bad).append(line)
                held[c] = None   # said once
        kit_theirs = summed([r for r in theirs if r.get("by") == "kit"])
        for g, cells in sorted(summed(theirs).items()):
            if g in ours and set(ours[g].values()) != set(cells.values()):
                line = (f"land vertex {g[0]},{g[1]} is {sorted(set(ours[g].values()))} in {place_id} and "
                        f"{sorted(set(cells.values()))} in {other}: agree one value (the kit's LAND.npz where "
                        f"both hold the kit's ground, skill place-kit-intake) and write it in both")
                (found if g in kit_ours and g in kit_theirs else bad).append(line)
    return bad, found


def feather_faults(rows: list[dict], others: dict[str, list[dict]] | None = None) -> list[str]:
    """A row of its own that eases the kit's ground into ours is refused: the fall from the kit's height to our ground
    is part of the kit's own rows (tools.places.kit_ground.land_change), written inside the kit's patch region only."""
    return [f"land row at cell {r['cell']}: a feather row ({r['feather_of']!r}); the kit's ground falls to ours inside "
            f"its own rows (python -m tools.places.kit_ground, skill place-kit-intake, The ground)"
            for r in rows if r.get("feather_of") is not None]
