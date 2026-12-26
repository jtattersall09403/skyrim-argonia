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


def test_a_spot_is_cleared_by_its_own_plant_never_by_the_reach_of_a_great_rock():
    """2026-12-26: one rock in Calvian's wall became 162 clear rows out to 100 m, and its mesh met the world's nowhere."""
    big = dict(BASES, **{"W:cliff": {"model": "rocks/cliff.nif", "box": [[-4000, -4000, 0], [4000, 4000, 900]]}})
    row = {"base": "W:cliff", "pos": [0, 0, 0], "by": "agent", "why": "in the wall", "ref": "W:old"}
    world = [{"base": "W:cliff", "pos": [900, 0, 0], "id": "W:off", "kind": "rock"},
             {"base": "W:rock", "pos": [60, 0, 0], "id": "W:in", "kind": "rock"}]
    assert [r["ref"] for r in stages.refill(row, world, big, set())] == ["W:in"]


def _cleared(monkeypatch, world, rows):
    from types import SimpleNamespace as NS

    from tools.places.draft import bodies, clear, doorplants
    for mod, names in ((clear, ("apply", "along", "squares", "across", "hung")), (doorplants, ("clear_rows",))):
        for n in names:
            monkeypatch.setattr(mod, n, lambda *a, **k: [])
    monkeypatch.setattr(clear, "lowered", lambda *a: ())
    monkeypatch.setattr(bodies, "load", lambda b: None)
    monkeypatch.setattr(stages, "road_ways", lambda st: [])
    st = NS(place_id="p", place={"kind": "kit"}, ext=[], bases=BASES, pdir=None, files={"paths": [], "clear": rows},
            grd=NS(path=None, exterior=NS(refs=world)))
    stages.clearance(st, log=lambda *_: None)
    return st.files["clear"]


def test_no_world_thing_is_cleared_by_two_rows_and_a_second_run_clears_no_more(monkeypatch):
    """2026-12-26: two hand rows 36 units apart at Fort Thornmoth cleared one plant, and the build of five places stopped."""
    a = {"base": "W:rock", "pos": [0, 0, 0], "by": "agent", "why": "street", "ref": "W:1"}
    b = {"base": "W:tree", "pos": [40, 0, 0], "by": "agent", "why": "street", "ref": "W:2"}
    world = [{"base": "W:rock", "pos": [36, 0, 0], "id": "W:9", "kind": "rock"}, {"base": "W:rock", "pos": [140, 0, 0], "id": "W:8", "kind": "rock"}]
    got = _cleared(monkeypatch, world, [a, b])
    assert got[:2] == [a, b] and [r["ref"] for r in got[2:]] == ["W:8"]      # W:9 is a's; b's own spot is cleared of W:8
    assert _cleared(monkeypatch, world, got) == got
    moved = [{"base": "W:rock", "pos": [330, 0, 0], "id": "W:7", "kind": "rock"}]
    assert _cleared(monkeypatch, moved, got) == [a, b]      # what was cleared for a spot clears nothing further on


def _named(row, world, after=()):
    was = dict(row, pos=list(row["pos"]))
    said = worldmoved.named([row], world, list(after), BASES, lambda x, y: 0.0)
    assert row == was                    # a world run moves no row of a place
    return said


def test_what_hung_in_or_stood_on_a_moved_world_thing_is_named_and_never_moved():
    tree, near = {"base": "W:tree", "pos": [0, 0, 0], "rot": [0, 0, 0]}, {"base": "W:tree", "pos": [120, 0, 10], "rot": [0, 0, 1]}
    rope = {"id": "p.rope", "base": "S:rope", "pos": [50, 0, 1100], "seat": {"mode": "free"}}
    for after in ([], [near]):
        said = _named(rope, [tree], after)
        assert len(said) == 1 and "OWED" in said[0] and "p.rope" in said[0]
    fern = {"id": "p.fern", "base": "S:fern", "pos": [10, 0, 130], "seat": {"mode": "free"}}
    assert "OWED" in _named(fern, [{"base": "W:rock", "pos": [0, 0, 0]}])[0]
    assert _named(rope, [tree], [tree]) == []


def test_a_thing_on_the_ground_or_on_our_own_pieces_is_not_named():
    """2026-12-26: a yard, a fire and a building inside the bounds of a moved tree were carried up to 26 m with it."""
    tree = {"base": "W:tree", "pos": [0, 0, 0]}
    base = {"id": "p.fern", "base": "S:fern", "pos": [50, 0, 33], "seat": {"mode": "free"}}
    assert _named(base, [tree]) == []
    for own in ({"layout": "the yard"}, {"kit": {"plant": "climb1"}}, {"seat": {"mode": "ground"}}):
        assert _named(dict(base, pos=[50, 0, 700], **own), [tree]) == []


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
