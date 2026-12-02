"""The worn-mesh place check (tools/places/wornmesh.py): a place whose person wears or carries a mesh the worn audit
fails is a fault, and the six stocked places have none. The tests that read the player's plugins and meshes are
skipped on a machine that has none."""
from __future__ import annotations

import pytest

from tools.places import wornmesh as W
from tools.places.stock import plan

PLACES = ("helstrom", "jal-veesa", "outpost-m11-m63", "outpost-m13-m65", "outpost-m6-m66", "tribal-camp-m2-m68")
GLOVES = "King of the Murkmire.esp:000D6B"          # the Saxhleel gloves: env-mapped, human hands tinted with skin
BM_BOOTS = "Black Marsh North.esp:037DF3"           # env-mapped only: a note, never a fault
BM_GLOVES = "Black Marsh North.esp:037DF7"
BRACERS = "King of the Murkmire.esp:27F428"
CLUB = "PrvtI_ArgonianWeapons.esp:00082E"           # the Saxhleel war club Hulzeeth carries
STONE_SWORD = "Black Marsh weapons 2K.esp:000D62"
HIDE_BOOTS = "Skyrim.esm:013910"
LEATHER_HELMET = "Skyrim.esm:013922"
KEYS = [GLOVES, BM_BOOTS, BM_GLOVES, BRACERS, CLUB, STONE_SWORD, HIDE_BOOTS, LEATHER_HELMET]


@pytest.fixture(scope="module")
def stack():
    try:
        from tools.places.assets.resolve import Resolver
        res = Resolver(derived=None)
        if not res.loose:
            pytest.skip("the player's files are not on this machine")
        return W.Gear(W._plugins(KEYS)), res
    except FileNotFoundError:
        pytest.skip("the player's plugins are not on this machine")


def _failing(stack, worn=(), carried=()):
    gear, res = stack
    person = {"race": "ArgonianRace", "female": False, "name": "Test", "base": None,
              "items": [(k, True) for k in worn] + [(k, False) for k in carried]}
    return {piece.split()[0] for _id, _n, piece, _f in W.audit_place("p", gear, {"p": {"p.1": person}}, res)}


def test_human_hands_tinted_with_skin_fail_a_place_and_env_mapping_alone_does_not(stack):
    for k, edid in ((GLOVES, "SaxhleelGloves"), (BM_GLOVES, "BMArggloves")):
        assert edid in _failing(stack, worn=[k]), edid
    assert _failing(stack, worn=[BM_BOOTS]) == set()   # Skyrim's own steel armour is env-mapped and fails no one


def test_what_the_guard_kit_wears_and_carries_passes(stack):
    # the Tribal Bracers, hide boots, the vanilla leather helmet (read from Skyrim's own archive), a stone sword and
    # the Saxhleel war club: the club's mesh is read as every vanilla weapon's is (a BSTriShape's triangle count is
    # a ushort in an SSE NIF), and its env-mapped metal is the layout of every weapon of Skyrim
    assert _failing(stack, worn=[BRACERS, HIDE_BOOTS, LEATHER_HELMET, STONE_SWORD, CLUB]) == set()


def test_a_weapon_is_judged_carried_or_worn(stack):
    assert _failing(stack, worn=[BRACERS], carried=[CLUB]) == set()
    assert "SaxhleelGloves" in _failing(stack, worn=[BRACERS], carried=[GLOVES])


@pytest.mark.parametrize("place", PLACES)
def test_no_person_of_a_stocked_place_wears_or_carries_a_failing_mesh(place):
    if W._cache_key(place) is None:
        pytest.skip("the player's files are not on this machine")
    assert W.faults(place) == []


def test_a_base_outfit_never_keeps_a_piece_the_scale_withdraws():
    withdrawn = plan.split.scale()["worn_withdrawn"]
    assert BM_GLOVES in withdrawn and BM_BOOTS not in withdrawn

    class Rec:
        def item(self, k):
            return {"slots": {BM_BOOTS: 0x80, BM_GLOVES: 0x8, "x:1": 0x4}[k]}

    assert plan.base_dressing(Rec(), [BM_BOOTS, BM_GLOVES, "x:1"], [], lambda k: False) == [BM_BOOTS, "x:1"]
