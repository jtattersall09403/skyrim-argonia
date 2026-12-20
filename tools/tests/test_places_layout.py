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


def test_a_makers_arrangement_becomes_its_anchor_and_members(monkeypatch):
    from tools.places import draft_bundle, furniture_kit, layout
    arr = {"id": "A1", "anchor": {"base": "T", "edid": "Table", "backed": {"-x": 0.1}},
           "at": [{"base": "C", "edid": "Chair", "seat": True, "side": "+y", "along": 0.1, "off": 0.4, "turn": 180.0,
                   "faces": "+y", "on": []},
                  {"base": "N", "edid": "NotHeld", "seat": False, "side": "-y", "along": 0, "off": 0.3, "turn": 0,
                   "faces": None, "on": []}],
           "on": [{"base": "P", "edid": "Plate", "u": 0.2, "v": 0.3, "up": 0.9, "turn": 10.0}]}
    monkeypatch.setattr(furniture_kit, "arrangement", lambda aid: arr)
    monkeypatch.setattr(furniture_kit, "fronts", lambda: {})
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: {"T": {}, "C": {}, "P": {}})
    out, left = layout.expand([{"id": "t", "like": "A1", "walls": {"e": 0}}])
    by = {t["id"]: t for t in out}
    assert by["t"]["base"] == "T" and by["t"]["front"] == "+x"      # turned to its wall as its maker turned it
    assert by["t.1"]["at"] == {"of": "t", "side": "+y", "along": 0.1, "off": 0.4}
    assert by["t.1"]["users"] == ["side"] and not by["t.1"]["optional"]   # a seat is essential to its group
    assert by["t.2"]["on"] == "t" and by["t.2"]["where_own"] == [0.2, 0.3] and by["t.2"]["optional"]
    assert left == ["t: NotHeld left out (not held)"]


def test_a_wall_point_is_judged_against_the_plan_at_its_own_height():
    """A barrel is narrower at its foot than at its belly: a skirting beside its foot is not inside it."""
    import numpy as np

    from tools.places import interiors

    class B:
        pass
    ang = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    ring = lambda r, z: np.c_[r * np.cos(ang), r * np.sin(ang), np.full(48, z)]   # noqa: E731
    b = B()
    b.P = np.concatenate([ring(20, z) for z in (0, 4, 8, 12, 16)] + [ring(30, z) for z in (32, 40, 48)])
    hull = np.array([[-30, -30], [30, -30], [30, 30], [-30, 30]], float)
    foot = interiors._plan_at_height(b, np.array([[24.0, 0.0, 10.0]]), 8.0, hull)
    belly = interiors._plan_at_height(b, np.array([[24.0, 0.0, 40.0]]), 8.0, hull)
    assert foot[0] < 0 < belly[0]
