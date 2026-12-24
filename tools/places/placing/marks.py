"""Whether a furnished room passes without being looked at: its proof, its fullness for its use and wealth, its light."""
from __future__ import annotations

import json
from pathlib import Path

LIT = 0.6            # the share of the floor that must be lit well enough to read a face by


def under(row: dict, table: dict | None = None) -> list:
    """The marks a room is under, in words; none is a pass."""
    from .household import holds
    table = table or json.loads((Path(__file__).parent / "marks.json").read_text())
    out = [] if row["verdict"] == "clear" else ["not clear"]
    want = next(r for r in table["rows"] if holds(r.get("when"), row["household"]))
    floors = row.get("fullness") or []
    area = sum(f.get("area", 1) for f in floors) or 1       # an empty storey over a full one is a bare house
    if sum(f["floor"] * f.get("area", 1) for f in floors) / area < want["floor"]:
        out.append("bare floor")
    if sum(f["walls"] * f.get("area", 1) for f in floors) / area < want["walls"]:
        out.append("bare walls")
    if row.get("lit") is not None and row["lit"] < LIT:
        out.append("dark")
    return out
