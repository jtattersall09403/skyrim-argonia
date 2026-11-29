"""A piece swapped in for a source piece stands for it: a lantern's light stays bound to its replacement, and our own
bases (the graded beds) are known to the draft's base lookups though the catalogue file predates them."""
from tools.places.draft import io, lights


def test_a_swapped_fixture_keeps_its_light():
    rows = [{"id": "p.LOOK1SWAP", "base": "k:torchbug", "swapped_src": "s:lantern", "pos": [0, 0, 0]},
            {"id": "p.light", "src": "s:light", "pos": [0, 0, 50]}]
    assert lights.fixtures_of(rows)["s:lantern"]["id"] == "p.LOOK1SWAP"
    assert lights.orphans(rows, {"s:light": "s:lantern"}) == []
    assert lights.orphans(rows[1:], {"s:light": "s:lantern"}) == [rows[1]]


def test_own_beds_are_known_to_the_catalogue_lookup():
    from tools.places.own_bases import own_rows
    key = next(r["key"] for r in own_rows() if r.get("type") == "FURN")
    got = io.catalogue_bases({key})
    assert key in got and got[key].get("kind")


def test_a_raised_fixture_lifts_its_light():
    by_src = {"s:light": {"pos": [0, 0, 40]}, "s:lantern": {"pos": [0, 0, 60]}}
    rows = [{"id": "p.LOOK1SWAP", "base": "k:jar", "swapped_src": "s:lantern", "pos": [0, 0, 87]},
            {"id": "p.light", "src": "s:light", "pos": [0, 0, 40]}]
    bound = {"s:light": "s:lantern"}
    assert lights.off_fixture(rows, by_src, bound, lambda c: 0.0)
    assert lights.follow(rows, by_src, bound, lambda c: 0.0) == 1
    assert rows[1]["pos"][2] == 67 and lights.off_fixture(rows, by_src, bound, lambda c: 0.0) == []
