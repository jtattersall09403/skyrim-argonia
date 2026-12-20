"""The finder puts a thing in a room at a free pose, as the owner's city kit does, never at a pose typed and tested:
from the real meshes of Gideon's kit rooms (skipped where the game data is absent), the two placings the owner saw
(2026-12-20, #131: a chest stood through by a bench in Home23, a chest lying into the hearth kerb in Home38)."""
import copy

from tools.places import finder, interiors, rooms_rest
from tools.tests.test_places_one_judge import _op, _real_out, _scene  # noqa: F401 - the fixture is used by name

CHEST = "King of the Murkmire.esp:08EAD7"   # ALPARusticChest01Clothes: a chest, whatever its name says
BENCH = _op("Home23", "gideon.LOOK188BQPLACE", "Skyrim.esm:021374", "furniture", [215.03, 70.41, 0.33], 3.1416)
CASES = [("Home23", [BENCH], _op("Home23", "gideon.LOOK129BQPLACE", CHEST, "container", [291.0, 48.0, 41.8], 1.5708)),
         ("Home38", [], _op("Home38", "gideon.LOOK143BQPLACE", CHEST, "container", [-300.0, -60.0, 19.99], 1.5708))]


def test_a_chest_named_for_clothes_is_hard():
    assert not interiors.soft({"kind": "container", "edid": "ALPARusticChest01Clothes"})
    assert interiors.soft({"kind": "clutter", "edid": "ClothesPile01"})


def test_the_owners_two_chests_are_rejected_where_they_stood_and_put_free_by_the_finder():
    # both rooms in one test: the meshes are converted into the test's own out/, read once for the one chest base
    for space, ctx, op in CASES:
        sc = _scene(space, ctx or None)
        assert rooms_rest.added(sc, [op]), f"{space}: the pose he saw is a fault"
        got = finder.find(sc, copy.deepcopy(op["ref"]), near=op["ref"]["pos"][:2])
        assert got["pose"] is not None, (space, got)
        put = copy.deepcopy(op)
        put["ref"].update(got["pose"])
        assert not rooms_rest.added(sc, [put]), space
        assert got["pose"]["pos"][:2] != op["ref"]["pos"][:2]
