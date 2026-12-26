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


def test_what_stands_is_counted_in_the_kits_own_metres_and_never_a_spaces_own_layout():
    import shapely as sh
    cat = {"c": {"edid": "BarrelA", "kind": "container"}}
    at = [7000.0 + 70, -700.0 + 70, 0.0]
    rows = [dict(base="c", pos=at), dict(base="c", pos=at, layout="spice market"), dict(base="c", pos=[70.0, 70.0, 0.0]), dict(base="c", pos=at, removed=True)]
    assert G.stood(rows, sh.box(0, 0, 2, 2), [7000.0, -700.0, 0.0], "Spice market", cat) == 1


def test_a_set_opens_by_the_pieces_of_its_roles_that_have_a_container():
    s = {"anchor": {"role": "barrel"}, "parts": [{"role": "jar"}, {"role": "pail"}, {"role": "barrel", "chance": 0.5}]}
    roles = {"barrel": "ware:OakBarrel", "jar": ["ware:StoreJar", "x:1"], "pail": "x:2"}
    assert round(G.opens(s, roles, {"ware:OakBarrel", "ware:StoreJar"}), 3) == round(2.0 * G.STANDS, 3)


def test_only_what_opens_is_counted_where_that_is_asked():
    import shapely as sh
    cat = {"c": {"edid": "BarrelA", "kind": "container"}, "s": {"edid": "BarrelB", "kind": "static"}}
    rows = [dict(base=k, pos=[70.0, 70.0, 0.0]) for k in "css"]
    assert G.stood(rows, sh.box(0, 0, 2, 2), [0.0, 0.0, 0.0], "yard", cat, True) == 1
