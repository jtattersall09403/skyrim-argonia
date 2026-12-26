"""A place's clear rows (draft/stages.clearance): the world's plants its own things stand in are cleared, and a row a hand wrote stays as it is
whatever the world now places round it."""
import pytest

from tools.places.draft import geom, stages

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


def test_a_hands_row_stands_whatever_the_world_now_places_and_nothing_is_cleared_for_it(monkeypatch):
    a = {"base": "W:rock", "pos": [0, 0, 0], "by": "agent", "why": "street", "ref": "W:1"}
    b = {"base": "W:tree", "pos": [40, 0, 0], "by": "agent", "why": "street", "ref": "W:2"}
    world = [{"base": "W:rock", "pos": [36, 0, 0], "id": "W:9", "kind": "rock"}]
    assert _cleared(monkeypatch, world, [a, b]) == [a, b] == _cleared(monkeypatch, [], [a, b])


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
