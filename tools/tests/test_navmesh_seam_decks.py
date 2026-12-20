"""Seams under decks: a deck crossing a cell line links deck to deck, never to the ground or water under it, and an
edge under a deck that the neighbour does not share is a boundary, not a fault (route 268's span, cells (-41,20) and
(-41,21), #131 items 37-39)."""
from tools.navmesh import province, stitch

from tools.tests.test_navmesh_codec import stacked


def _audit(lower_z):
    # cell (0,0)'s north seam: a 16-unit stub at lower_z, then the deck; cell (0,1)'s south seam: the deck alone
    a = {("N", ((-166656.0, 86016.0), (-166640.0, 86016.0))): (False, lower_z, lower_z),
         ("N", ((-166640.0, 86016.0), (-166384.0, 86016.0))): (True, 175.0, 175.0)}
    b = {("S", ((-166700.0, 86016.0), (-166640.0, 86016.0))): (False, 175.0, 175.0),
         ("S", ((-166640.0, 86016.0), (-166384.0, 86016.0))): (True, 175.0, 175.0)}
    return province.seam_audit({(0, 0): a, (0, 1): b})


def test_a_stub_under_a_deck_is_a_boundary():
    s = _audit(-16.0)
    assert s["linked_pairs"] == 1 and s["unmatched_segments"] == 0 and s["boundary_segments"] == 2


def test_a_stub_on_the_decks_own_surface_is_still_a_fault():
    assert _audit(170.0)["unmatched_segments"] == 2


def test_the_world_stitch_links_a_deck_by_height_and_never_to_the_ground_under_it():
    assert stitch.STACKED
    a, b = stacked(0), stacked(1, flip=True)
    pa, pb = stitch.seam_points(a, "E"), stitch.seam_points(b, "W")
    stitch.split_seams(a, {"E": pb})
    stitch.split_seams(b, {"W": pa})
    assert stitch.link_seam(a, b, "E") == 3
    zs = sorted({round(v[2]) for v in a.verts})
    assert all(abs(z - 10) < 1 or abs(z - 310) < 1 for z in zs)
