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


def test_a_trees_branch_through_a_tents_wall_is_found_on_the_real_meshes(monkeypatch):
    """Karsh-Naal F024: a tree's bough through a scale tent's wall passed the overlap rule, which reads a tree by its
    trunk's collision. The tree's mesh points inside the tent's traced outline, between its floor and top, are found."""
    import numpy as np
    from tools.places.look import outline
    tent = {"id": "p.TENT", "kind": "building", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0, "model": "clutter/scaletent02.nif"}
    tree = {"id": "p.TREE", "kind": "tree", "pos": [300.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0, "model": "willow"}
    ring = [(-200, -200), (200, -200), (200, 200), (-200, 200)]
    monkeypatch.setattr(placemap, "footprint", lambda m: {"rings": [ring], "area": 160000.0, "z": [0.0, 250.0]} if m == "clutter/scaletent02.nif" else None)
    bough = np.array([[[x, 0.0, 150.0], [x, 10.0, 150.0], [x, 0.0, 160.0]] for x in np.linspace(-280.0, 0.0, 10)])
    monkeypatch.setattr(outline, "model_tris", lambda m, wood=False: bough if m == "willow" else None)
    model = lambda r: r["model"]   # noqa: E731
    found = OO.branches([tent, tree], model)
    assert len(found) == 1 and found[0][0]["id"] == "p.TREE" and found[0][1]["id"] == "p.TENT"
    hung = dict(tree, id="LAY1PLACE", layout="water-stair", why="bunches of herbs hung to dry")      # the placer's own, proved by its triangles
    assert OO.branches([tent, hung], model) == [] and len(OO.branches([tent, dict(hung, why="a tree of the street")], model)) == 1
    room = [dict(r, space="Outshut1") for r in (tent, tree)]   # herbs hung in a room are inside its shell: no finding
    assert OO.branches(room, model) == []
    high = np.array(bough) + [0.0, 0.0, 400.0]       # the bough over the tent's roof: no finding
    monkeypatch.setattr(outline, "model_tris", lambda m, wood=False: high if m == "willow" else None)
    assert OO.branches([tent, tree], model) == []
