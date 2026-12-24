"""The beds a kit built into its rooms' own models (a bunk of the watch, standing with the walls) made ones people sleep in.

    python -m tools.places.kit_beds <place>

place.json `kit.built_beds` has a row for each such model, as the shape table says a bed (ware.use): `form`
(`thorn:ARGThoInBunk2`), `lie` (z, head, pillow, metres in the model) and `enter`. The model gets the lie marker, its base
becomes a FURN, and every row of the place that stands on it is furniture; every room's rows are left in the canonical order
and text, whoever wrote them. Run after the rooms are taken in; run again it changes nothing.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def rows_as_beds(rows: list[dict], bases: set[str]) -> int:
    """Each row on one of these bases said as furniture; how many were not yet."""
    n = 0
    for r in rows:
        if r["base"] in bases and r.get("kind") != "furniture":
            r["kind"], n = "furniture", n + 1
    return n


def take(pdir: Path, take_in=None) -> dict[str, int]:
    from tools.places.hands import write_rows
    if take_in is None:
        from tools.places.ware.made import take_in
    beds = (json.loads((pdir / "place.json").read_text()).get("kit") or {}).get("built_beds") or []
    if not beds:
        return {}
    keys, lost = take_in({b["form"]: {"kind": "bed", **b} for b in beds})
    if lost:
        raise SystemExit(f"kit_beds: {lost}")
    out = {}
    for f in sorted((pdir / "spaces").glob("*/refs.jsonl")):
        rows = [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
        n = rows_as_beds(rows, set(keys.values()))
        write_rows(f, rows)
        if n:
            out[f.parent.name] = n
    return out


if __name__ == "__main__":
    from tools.places.kit_intake import ROOT
    print(take(ROOT / "newworld" / "places" / sys.argv[1]))
