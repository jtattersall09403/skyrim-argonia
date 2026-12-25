"""What a kit city's own country is not faulted for: its canopy trees' boughs, its seam rocks, its gate piers, its cheeks."""
from tools.newworld.place.openpad import BANKS
from tools.places import check
from tools.places.draft import check as D, clear
from tools.places.look import geom

BASES = {"tree": {"model": "t.nif", "bounds": [[-300, -300, 0], [300, 300, 900]]}}


def _row(i, layout=None, why=None):
    return {"id": i, "base": "tree", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0,
            "layout": layout, "why": why, "space": "exterior", "bounds": BASES["tree"]["bounds"]}


def test_a_plant_under_a_wild_canopy_is_not_in_a_placed_thing():
    plant = {"pos": [100, 100, 10]}
    assert clear.inside_placed(plant, [_row("b")], BASES)
    assert not clear.inside_placed(plant, [_row("b", BANKS)], BASES)


def test_a_wild_tree_and_a_seam_rock_are_no_overlap():
    wall = {**_row("wall"), "bounds": [-300, -300, 0, 300, 300, 900]}
    rock = {**_row("rock"), "bounds": [-40, -40, 0, 40, 40, 50], "pos": [10, 0, 20]}
    assert check.overlap_lines([rock, wall], [])
    assert not check.overlap_lines([{**rock, "why": "seam dressing: rock at the foot of arggidruinscarp (X)"}, wall], [])
    assert not check.overlap_lines([rock, {**wall, "layout": BANKS}], [])


def test_a_gate_pier_is_a_post_and_a_landing_pier_a_span():
    assert not geom.is_span({"edid": "ArgoniaKitGideon_ARGGidUrnPier", "lo": [-29, -29, -1], "hi": [29, 29, 144]})
    assert geom.is_span({"edid": "DockPier01", "lo": [-100, -400, -20], "hi": [100, 400, 20]})
    assert geom.is_span({"edid": "PlankBridge", "lo": [-20, -20, 0], "hi": [20, 20, 90]})


def test_a_kit_place_may_change_its_ground_as_far_as_the_kits_own_patch():
    row = {"by": "agent", "why": "a hand's", "verts": []}
    assert D.land_bound(row, {"kit": {"name": "x"}}) >= D.KIT_CAP
    assert D.land_bound(row, {}) < D.KIT_CAP


def test_what_grows_under_a_viaduct_is_not_on_its_way():
    import numpy as np

    from tools.places.draft.roadway import under_deck
    decks = np.array([[0, 0, 340.0]])
    assert under_deck([100, 50, 60], decks) and not under_deck([100, 50, 330], decks)
    assert not under_deck([2000, 0, 0], decks) and not under_deck([0, 0, 0], np.zeros((0, 3)))
