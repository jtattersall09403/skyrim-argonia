"""A guard on a round-the-clock post has no bed (place-npcs, "Beds decide the people"); anyone else needs one."""
from tools.places.check import standing_post


def test_only_a_guard_whose_whole_day_is_the_post_goes_without_a_bed():
    minutes = {"post": 1440.0, "shift": 360.0}
    assert standing_post({"role": "guard", "packages": ["post"]}, minutes)
    assert not standing_post({"role": "guard", "packages": ["shift"]}, minutes)
    assert not standing_post({"role": "service", "packages": ["post"]}, minutes)
