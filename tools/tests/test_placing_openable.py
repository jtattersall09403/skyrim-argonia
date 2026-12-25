"""Casks a player can open, at Skyrim's rate, by the doors, with nothing moved."""
from tools.places.placing import openable as O

TWIN = {"cask": "cask that opens"}


def test_the_casks_by_the_door_open_and_the_rate_is_skyrims():
    stood = [(f"c{n}", "cask", (4.0 * n, 0.0)) for n in range(8)] + [("crate", "crate", (0.0, 1.0))]
    got, short = O.choose(stood, [(0.0, 0.0)], 0, 200.0, "street", TWIN)
    assert got == ["c0", "c1", "c2"] and short == 0             # 1.39 to 100 m2


def test_what_opens_already_is_counted_and_what_is_wanting_is_said():
    assert O.choose([("a", "cask", (0, 0))], [], 2, 115.0, "space", TWIN) == ([], 0)
    assert O.choose([("a", "cask", (0, 0))], [], 0, 230.0, "space", TWIN) == (["a"], 3)


def test_one_of_a_group_opens_before_its_neighbour():
    stood = [("a", "cask", (0.0, 0.0)), ("b", "cask", (0.7, 0.0)), ("far", "cask", (9.0, 0.0))]
    assert O.choose(stood, [(0.0, 0.0)], 0, 144.0, "street", TWIN)[0] == ["a", "far"]


def test_every_twin_is_the_same_model():
    from tools.places.draft_bundle import catalogue
    held = catalogue()
    for a, b in O.twins().items():
        if a in held and b in held:
            assert held[a]["model"].lower() == held[b]["model"].lower() and held[b]["kind"] == "container"
