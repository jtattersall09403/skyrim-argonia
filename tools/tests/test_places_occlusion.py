"""Occlusion planes in the open world stand wholly inside closed solid mass, as Skyrim's do (tools/places/occlusion.py)."""
import math

import numpy as np

from tools.places import check as C
from tools.places import occlusion as O
from tools.places import shape

M = O.UPM
BOX = shape.box_tris([-10 * M, -2 * M, -1 * M], [10 * M, 2 * M, 12 * M]).astype(float)   # a closed block 20 by 4 by 13 m


def plane(x=0.0, half=8.0, **kw):
    return {"id": "p", "pos": [x * M, 0.0, 5.5 * M], "rot": [0.0, 0.0, 0.0], "primitive": O.shape(half * M, 5 * M), **kw}


def test_a_plane_in_the_middle_of_a_closed_block_passes():
    assert O.faults([plane()], BOX) == []


def test_a_plane_whose_end_is_half_a_metre_past_the_face_fails():
    bad = O.faults([plane(x=2.5)], BOX)
    assert len(bad) == 1 and "reaches the open air" in bad[0]


def test_a_plane_leans_or_stands_in_the_open_or_is_one_of_too_many():
    assert "leans" in O.faults([plane(rot=[0.1, 0.0, 0.0])], BOX)[0]
    assert "open air" in O.faults([plane()], np.zeros((0, 3, 3)))[0]
    assert O.faults([plane()] * 45, BOX) == []
    assert any("46 occlusion planes" in b for b in O.faults([plane()] * 46, BOX))


def test_the_ground_encloses_what_it_buries_and_nothing_else():
    assert O.faults([plane()], np.zeros((0, 3, 3)), lambda x, y: 20 * M) == []
    assert "open air" in O.faults([plane()], np.zeros((0, 3, 3)), lambda x, y: 0.0)[0]


def test_the_plane_is_written_as_skyrims_own():
    """Skyrim.esm's flat planes in the open world: XPRM type 3 (Plane), thin half extent 1, white, 0.15."""
    s = O.shape(10, 20)
    assert (s["type"], s["bounds"][1], s["color"], s["unknown"]) == ("Plane", 1.0, [255, 255, 255], 0.15)


def test_the_open_world_still_takes_no_portal_marker():
    assert C.CULLERS.search("PortalMarker") and C.CULLERS.search("RoomMarker") and C.CULLERS.search("MultiBoundMarker")
    assert not C.CULLERS.search("PlaneMarker") and math.isclose(O.MOST, 45)
