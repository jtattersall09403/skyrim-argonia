"""An added station outdoors is worked from its worker's work stop or from a work stop of their day: a smith who
works the shop's forge inside after a morning at the yard forge still works the yard forge."""
from tools.places.draft import check


def _smith(routine):
    return [{"id": "t.smith", "work": {"space": "Smithy", "ref": "src:forge", "radius": 512}, "routine": routine}]


def test_a_yard_forge_is_worked_by_a_morning_at_it_and_unworked_without_one():
    added = [{"station": "forge", "id": "t.forge", "space": "exterior", "by": "t.smith"}]
    refs = {"t.forge": {"id": "t.forge", "pos": [1000.0, 0.0, 0.0]}}
    inside = [{"start": 11, "hours": 9, "kind": "work", "at": {"space": "Smithy", "ref": "src:forge", "radius": 512}}]
    yard = [{"start": 8, "hours": 3, "kind": "work", "at": {"space": "exterior", "ref": "t.forge", "radius": 384}}]
    assert check.station_faults(added, _smith(yard + inside), refs) == []
    assert check.station_faults(added, _smith(inside), refs) == ["station forge stands away from its worker's work stop"]
    assert check.station_faults(added, [], refs) == ["station forge has nobody to work it"]
