"""A street is given as many things as Skyrim's: its own row first, then the place's common goods."""
from tools.places.placing import goods as G

SETS = {"casks": {"parts": [1, 2]}, "wood": {"parts": [1]}, "crates": {"parts": []}}


def test_what_stands_and_what_is_asked_for_count_first():
    assert G.short(7.64, 200, 5, 4.0) == 7.64 * 2 - 9
    assert G.draw(-3.0, {"casks": 1}, SETS, "s") == []


def test_the_goods_follow_their_shares_and_no_set_comes_twice_running():
    got = G.draw(30.0, {"casks": 3, "wood": 2, "crates": 1}, SETS, "s")
    assert sum(G.size(SETS[k]) for k in got) >= 29 and got.count("casks") > got.count("crates")
    assert all(a != b for a, b in zip(got, got[1:]))
    assert got == G.draw(30.0, {"casks": 3, "wood": 2, "crates": 1}, SETS, "s")
