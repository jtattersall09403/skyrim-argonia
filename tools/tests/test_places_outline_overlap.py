"""Large things interpenetrating on their traced outlines (tools/places/outline_overlap.py): Helstrom's two boats,
which the origin-in-box overlap rule passed, overlap by about eleven square metres."""
from __future__ import annotations

import pytest

from tools.places import outline_overlap as OO, placemap

SHIP, BOAT = "helstrom.3XJKCGK4SXX2H7N6GHQ3C7PMMM", "helstrom.LOOK002PLACE"


def test_helstrom_boat_in_the_ship_is_found_on_its_outline():
    rows, bases = OO.committed("helstrom")
    pair = [r for r in rows if r["id"] in (SHIP, BOAT)]
    if len(pair) != 2 or not bases:
        pytest.skip("Helstrom's committed boats or its draft bundle are not here")
    model = lambda r: (bases.get(r.get("base")) or {}).get("model")   # noqa: E731
    if not all(placemap.footprint(model(r)) for r in pair):
        pytest.skip("the boats' meshes are not on this machine")
    found = OO.pairs(pair, model)
    assert len(found) == 1 and 8 * OO.SQM < found[0][2] < 14 * OO.SQM
    # moved clear by the ship's length, they share nothing
    far = [dict(r, pos=[r["pos"][0] + (3000 if r["id"] == BOAT else 0), *r["pos"][1:]]) for r in pair]
    assert OO.pairs(far, model) == []
