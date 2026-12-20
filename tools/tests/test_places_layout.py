"""`tools.places layout`: a room's things placed by relation, as the owner's city kit places its parts. The parts
that need no kit checkout are tested here: a thing is refused a typed position, a piece's shape is handed over about
its footprint's middle and underside, and a placed thing comes back as a ref of ours whose real triangles stand
exactly where it was placed."""
import math

import numpy as np
import pytest

from tools.places import layout


def test_a_thing_with_a_typed_position_is_refused():
    with pytest.raises(SystemExit, match="relation"):
        layout.to_thing({"id": "t", "base": "X.esp:000001", "at": [1.0, 2.0]})
    with pytest.raises(SystemExit, match="relation"):
        layout.to_thing({"id": "t", "base": "X.esp:000001", "pos": [1.0, 2.0, 0.0]})


def test_a_thing_with_no_relation_is_refused():
    with pytest.raises(SystemExit, match="no relation"):
        layout.to_thing({"id": "t", "base": "X.esp:000001"})


def test_a_relation_passes_through_and_our_words_stay_behind():
    got = layout.to_thing({"id": "c", "base": "X.esp:000001", "at": {"of": "table", "side": "s"}, "why": "his seat"})
    assert got == {"id": "c", "at": {"of": "table", "side": "s"}}


def _piece():
    # a piece whose own origin is off its middle and under its feet
    tris = np.array([[[0.0, 0.0, -7.0], [140.0, 0.0, -7.0], [140.0, 70.0, 56.0]]])
    return {"tris": tris, "lo": tris.reshape(-1, 3).min(0), "hi": tris.reshape(-1, 3).max(0), "kind": "clutter"}


def test_a_shape_is_handed_over_about_its_footprints_middle_and_underside():
    P = layout.shape_of(_piece()).reshape(-1, 3)
    assert np.allclose(P.min(0), [-1.0, -0.5, 0.0]) and np.allclose(P.max(0), [1.0, 0.5, 0.9])


def test_a_placed_thing_becomes_a_ref_whose_triangles_stand_where_it_was_placed():
    m = _piece()
    a = math.pi / 2
    s = {"position": [3.0, -1.0, 0.5, a]}
    ref = layout.ref_of({"base": "X.esp:000001"}, s, m)
    got = layout.world_tris(ref, m).reshape(-1, 3)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    want = layout.shape_of(m).reshape(-1, 3) @ R.T + [3.0, -1.0, 0.5]
    assert np.allclose(got, want, atol=1e-3)
