"""A base named like a marker whose model holds shapes the game draws is drawn (capture.helper_kind); undrawn.why_undrawn
names a piece the studio draws as nothing though the game draws it."""
from tools.places.look import capture, undrawn


def _facts(table):
    def f(model):
        return table[model]
    return f


def test_a_marker_named_model_with_real_shapes_is_drawn(monkeypatch):
    monkeypatch.setattr(undrawn, "model_facts", _facts({
        "gv/ovennew.nif": {"tris": 1334, "real": ["oven", "crab"], "stand_in": False, "why": ""},
        "furniture/sitledgemarker.nif": {"tris": 12, "real": [], "stand_in": False, "why": ""}}))
    oven = {"kind": "furniture", "edid": "00GV_CraftingOvenMarker", "model": "gv/ovennew.nif"}
    lean = {"kind": "furniture", "edid": "WallLeanMarker", "model": "gv/ovennew.nif"}
    sit = {"kind": "furniture", "edid": "SitLedgeMarker", "model": "furniture/sitledgemarker.nif"}
    assert capture.helper_kind(oven) is None
    assert capture.helper_kind(lean) is None
    assert capture.helper_kind(sit) == "editor marker"
    assert capture.helper_kind({"kind": "marker", "edid": "XMarker", "model": "marker_x.nif"}) == "x-marker"
    assert undrawn.why_undrawn(oven) is None
    assert undrawn.why_undrawn(sit) is None   # nothing but editor markers: the game draws nothing either


def test_a_model_not_read_is_undrawn(monkeypatch):
    monkeypatch.setattr(undrawn, "model_facts", _facts({"x.nif": {"tris": 0, "real": [], "stand_in": True, "why": "not found"}}))
    assert "not read" in undrawn.why_undrawn({"kind": "static", "edid": "Pot", "model": "x.nif"})
