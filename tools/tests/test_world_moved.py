"""After a world run: a hand clear row's spot is cleared again of what the world now places there, and what stood on
or hung from a moved world thing follows it, is set down, or is named (draft/stages.refill, draft/worldmoved).
The Helstrom case of 2026-12-19: twelve sightline rows let go, five new trees in the gate's sightline; a rope and two
lanterns 11 m up a moved tree; a fern 1.9 m in the air."""
import pytest

from tools.places.draft import geom, stages, worldmoved

TREE = {"model": "trees/cypress.nif", "box": [[-200, -200, 0], [200, 200, 1600]]}
ROCK = {"model": "rocks/flat.nif", "box": [[-100, -100, 0], [100, 100, 130]]}
FERN = {"model": "plants/fern.nif", "box": [[-20, -20, 0], [20, 20, 40]]}
ROPE = {"model": "clutter/rope.nif", "box": [[-30, -30, -60], [30, 30, 0]]}


@pytest.fixture(autouse=True)
def boxes(monkeypatch):
    def bounds(ref, bases):
        b = (bases.get(ref.get("base")) or {}).get("box")
        s = float(ref.get("scale") or 1.0)
        return ([v * s for v in b[0]], [v * s for v in b[1]]) if b else None
    monkeypatch.setattr(geom, "bounds", bounds)


BASES = {"W:tree": TREE, "W:rock": ROCK, "S:fern": FERN, "S:rope": ROPE}


def test_a_hand_rows_spot_is_cleared_again():
    row = {"base": "W:tree", "pos": [0, 0, 0], "by": "agent", "why": "a view: the shrine from the bench", "ref": "W:old"}
    world = [{"base": "W:tree", "pos": [150, 40, 0], "id": "W:new", "kind": "tree"},
             {"base": "W:tree", "pos": [3000, 0, 0], "id": "W:far", "kind": "tree"},
             {"base": "W:tree", "pos": [100, 0, 0], "id": "W:held", "kind": "tree"}]
    got = stages.refill(row, world, BASES, {"W:held"})
    assert [r["ref"] for r in got] == ["W:new"]
    assert got[0]["by"] == "agent" and got[0]["why"].startswith("a view: the shrine from the bench")
    assert stages.sightline({"why": "sightline: the gate to the Hist"}) and not stages.sightline(row)


def test_a_rope_follows_its_tree_placed_again_near_by():
    before = [{"base": "W:tree", "pos": [0, 0, 0], "rot": [0, 0, 0]}]
    after = [{"base": "W:tree", "pos": [120, 0, 10], "rot": [0, 0, 0]}]
    rope = {"id": "p.rope", "base": "S:rope", "pos": [50, 0, 1100], "seat": {"mode": "free"}}
    said = worldmoved.follow([rope], before, after, BASES, lambda x, y: 0.0)
    assert rope["pos"] == [170, 0, 1110] and "followed" in said[0]


def test_a_rope_whose_tree_is_gone_is_named():
    before = [{"base": "W:tree", "pos": [0, 0, 0]}]
    rope = {"id": "p.rope", "base": "S:rope", "pos": [50, 0, 1100], "seat": {"mode": "free"}}
    said = worldmoved.follow([rope], before, [], BASES, lambda x, y: 0.0)
    assert rope["pos"] == [50, 0, 1100] and "OWED" in said[0] and "p.rope" in said[0]


def test_a_fern_on_a_gone_rock_is_set_down():
    before = [{"base": "W:rock", "pos": [0, 0, 0]}]
    fern = {"id": "p.fern", "base": "S:fern", "pos": [10, 0, 130], "seat": {"mode": "free"}}
    said = worldmoved.follow([fern], before, [], BASES, lambda x, y: 5.0)
    assert fern["pos"][2] == 5.0 and "set down" in said[0]


def test_a_thing_at_a_trees_foot_or_seated_by_a_rule_stays():
    before = [{"base": "W:tree", "pos": [0, 0, 0]}]
    beside = {"id": "p.fern", "base": "S:fern", "pos": [50, 0, 0], "seat": {"mode": "free"}}
    ruled = {"id": "p.rope2", "base": "S:rope", "pos": [50, 0, 1100], "seat": {"mode": "ground"}}
    assert worldmoved.follow([beside, ruled], before, [], BASES, lambda x, y: 0.0) == []


def test_a_kit_place_is_cleared_by_its_pieces_footprints_and_doorways():
    """South Watch's refresh stopped at "place.json holds no clearance measure": a kit place has no source to measure."""
    from tools.places.draft import clear
    m = stages.measure_of({"kind": "kit"})
    assert m and set(m) == {"tree", "low"}
    assert stages.measure_of({"kind": "town"}) is None
    world = [{"base": "W:tree", "pos": [10, 0, 0], "id": "in", "kind": "tree"},
             {"base": "W:tree", "pos": [900, 0, 0], "id": "out", "kind": "tree"}]
    piece = {"base": "W:rock", "pos": [0, 0, 0], "kind": "static"}
    rows = clear.apply(world, m, [], BASES, [], [], [piece])
    assert [r["ref"] for r in rows] == ["in"]
