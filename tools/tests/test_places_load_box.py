"""A load door that is a trigger cube (AutoLoadDoor01) has no wall to open along: `draft check` judges the way out of
a leaf door only (tools/places/draft/geom.py `load_box`)."""
from tools.places.draft import geom


def test_a_cube_is_a_load_box_and_a_leaf_is_not(monkeypatch):
    sizes = {"cube": [[-700, -700, -700], [700, 700, 700]], "leaf": [[-58, -8, 0], [60, 3, 182]],
             "cave": [[-174, -101, -4], [162, 86, 310]]}
    monkeypatch.setattr(geom, "model_bounds", lambda base: sizes.get(base.get("k")))
    assert geom.load_box({"k": "cube"})
    assert not geom.load_box({"k": "leaf"})
    assert not geom.load_box({"k": "cave"})       # a cave mouth's door is wide and shallow: it has a front
    assert not geom.load_box({"k": "none"})       # no model, no judgement
