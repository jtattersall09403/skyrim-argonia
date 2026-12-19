"""Who of a place needs a bed and who walks a patrol: a hostile band's sentry keeps its post with neither (place-npcs,
How complete people are), an innkeeper keeps no bed, everyone else sleeps in one; a place's watch patrols."""
from tools.places.draft import people


def test_a_hostile_with_no_bed_keeps_a_post_and_a_watchman_patrols():
    band = {"role": "guard", "aggression": "aggressive"}
    assert not people.needs_bed(band) and not people.needs_patrol(band)
    assert people.needs_bed({"role": "guard"}) and people.needs_patrol({"role": "guard"})
    assert not people.needs_bed({"role": "innkeeper"})
    assert people.needs_bed({"role": "resident", "aggression": "aggressive", "bed": {"space": "hut", "ref": "b"}})
