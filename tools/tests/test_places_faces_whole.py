"""When the faces folder may go with the plugin (tools/places/faces.py whole_rc)."""
from tools.places.faces import whole_rc


def test_a_fast_update_carries_a_new_places_unbaked_people_and_never_a_missing_face():
    gideon = {"people": 194, "have": 194, "to_bake": 70, "missing": []}
    assert whole_rc(gideon) == 1
    assert whole_rc(gideon, fast=True) == 0
    assert whole_rc({**gideon, "missing": ["x"]}, fast=True) == 1
    assert whole_rc({**gideon, "people": 0, "have": 0}, fast=True) == 1      # a build that saw no people
    assert whole_rc({**gideon, "to_bake": 3}) == 0
