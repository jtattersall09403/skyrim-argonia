"""The weight-pair check: a worn piece has both its _0 and _1 mesh (an NPC's weight runs 0 to 100)."""
from __future__ import annotations

import pytest

from tools.places import bodypair


class _Held:
    def __init__(self, held):
        self.held = {h.lower() for h in held}

    def where(self, p):
        return "mod:x" if p in self.held else None


def test_a_model_path_names_both_weight_meshes():
    assert bodypair.pair_of("Armor/Iron/M/CuirassMale_1.nif") == ["meshes\\armor\\iron\\m\\cuirassmale_0.nif",
                                                                  "meshes\\armor\\iron\\m\\cuirassmale_1.nif"]
    assert bodypair.pair_of("armor\\x\\y.nif") == ["meshes\\armor\\x\\y.nif"]


def test_a_piece_with_one_mesh_lacks_the_other():
    r = _Held(["meshes\\armor\\a\\a_1.nif"])
    assert bodypair.missing(r, "armor\\a\\a_1.nif") == ["meshes\\armor\\a\\a_0.nif"]
    assert bodypair.missing(_Held(["meshes\\armor\\a\\a_0.nif", "meshes\\armor\\a\\a_1.nif"]), "armor\\a\\a_0.nif") == []


def test_jewellery_is_exempt():
    assert bodypair.missing(_Held([]), "Armor\\AmuletsandRings\\SilverRing_1.nif") == []


@pytest.mark.parametrize("pid", bodypair.PLACES)
def test_every_piece_the_people_of_the_six_places_wear_has_both_meshes(pid):
    from tools.places.assets.resolve import Resolver
    try:
        if Resolver(derived=None).where("meshes\\actors\\character\\character assets\\skeleton.nif") is None:
            pytest.skip("the player's files are not on this machine")
        found = bodypair.lacking([pid])
    except FileNotFoundError:
        pytest.skip("the player's files are not on this machine")
    assert not found, bodypair.faults(pid)
