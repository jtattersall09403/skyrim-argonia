"""An ecology actor's record name (ecology/place.py edid_suffix, written by NewWorld.cs): one name an actor."""
from tools.newworld.ecology import place


def test_the_suffix_is_the_writers_old_rule_for_every_untagged_actor():
    assert place.edid_suffix("Skyrim.esm:EncBandit01~mid2@D3", "D3") == "D3_mid2"
    assert place.edid_suffix("Skyrim.esm:EncBandit01~mid2+valley-bandits@D3", "D3") == "D3_mid2+valley-bandits"
    assert place.edid_suffix("X.esp:Crab@D1/small", "D1") == "D1_small"
    assert place.edid_suffix("X.esp:Crab@D1", "D1") == "D1"


def test_two_groups_drawing_one_base_get_two_names_each_with_its_own_level():
    a = {"name": "H.esp:SkeletonNaga3+barsaebica-fenlord-undead@D2", "src": "H.esp:SkeletonNaga3", "band": "D2", "level": 6}
    b = {"name": "H.esp:SkeletonNaga3@D2", "src": "H.esp:SkeletonNaga3", "band": "D2", "level": 9}
    assert place.edid_suffix(a["name"], "D2") != place.edid_suffix(b["name"], "D2")
    assert place.same_record([a, b]) == []


def test_the_check_names_two_actors_that_would_share_a_record():
    a = {"name": "H.esp:S@D2", "src": "H.esp:S", "band": "D2", "edid_suffix": "D2"}
    b = {"name": "H.esp:S@D2/x", "src": "H.esp:S", "band": "D2", "edid_suffix": "D2"}
    assert place.same_record([a, b])
