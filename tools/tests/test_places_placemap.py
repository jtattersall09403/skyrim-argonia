"""The place map stage (tools/places/placemap.py): footprints traced from the mesh (never its box), what each
structure is, the services, the ways in, and the key that rebuilds the map only when its inputs move."""
import json

import numpy as np
import pytest

from tools.places import placemap, shape


def _box(x0, y0, x1, y1, z1=300.0):
    """Triangles of a closed box."""
    v = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (0.0, z1)], float)
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return v[np.array(f)]


def _w(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))


@pytest.fixture()
def world(tmp_path, monkeypatch):
    # an L-shaped house: two boxes, 800 x 200 and 200 x 800
    L = np.vstack([_box(0, 0, 800, 200), _box(0, 0, 200, 800)])
    shape.register("t/lhouse.nif", L.reshape(-1, 3), np.arange(len(L) * 3).reshape(-1, 3))
    bdir = tmp_path / "bundles" / "draft.tp"
    (bdir / "bundle.json").parent.mkdir(parents=True)
    (bdir / "bundle.json").write_text(json.dumps({"stamp": {"key": "k1"}, "anchor": [0, 0, 0]}))
    _w(bdir / "bases.jsonl", [{"key": "P:01", "model": "t/lhouse.nif", "kind": "building", "edid": "LHouse"},
                              {"key": "P:02", "model": "", "kind": "door", "edid": "Door"}])
    (bdir / "spaces" / "exterior").mkdir(parents=True)
    (bdir / "spaces" / "exterior" / "space.json").write_text("{}")
    _w(bdir / "spaces" / "exterior" / "refs.jsonl", [
        {"id": "tp.house", "base": "P:01", "kind": "building", "pos": [10000, 10000, 0], "rot": [0, 0, 0], "scale": 1},
        {"id": "tp.door", "base": "P:02", "kind": "door", "pos": [10100, 10100, 0], "rot": [0, 0, 0], "scale": 1,
         "seat": {"mode": "on", "on": "tp.house"}, "door": {"to_space": "Hall", "to_ref": "tp.in"}}])
    (bdir / "spaces" / "Hall").mkdir(parents=True)
    (bdir / "spaces" / "Hall" / "space.json").write_text(json.dumps({"name": "Teeba's House"}))
    _w(bdir / "spaces" / "Hall" / "refs.jsonl", [{"id": "tp.in", "base": "P:02", "kind": "door", "pos": [0, 0, 0], "door": {"to_space": "exterior"}}])
    _w(bdir / "people.jsonl", [{"id": "tp.p1", "name": "Teeba", "role": "merchant", "home": "Hall", "bed": {"space": "Hall"},
                                "work": {"space": "exterior", "pos": [10300, 10600]},
                                "routine": [{"start": 8, "hours": 10, "kind": "work"}],
                                "services": [{"kind": "trader-general", "detail": "a stall"}]}])
    _w(bdir / "paths.jsonl", [{"id": "tp.street", "kind": "street", "points": [[10400, 9000], [10400, 9900]]}])
    db = tmp_path / "db"
    _w(db / "place.jsonl", [{"id": "tp", "name": "Test Place", "world_x": 10000, "world_y": 10000},
                            {"id": "far", "name": "Far Town", "world_x": 10400, "world_y": -20000}])
    _w(db / "road_node.jsonl", [{"id": "a", "kind": "place", "place_id": "far"}, {"id": "b", "kind": "end"}])
    _w(db / "road.jsonl", [{"id": "r1", "road_class_id": "major", "from_node_id": "a", "to_node_id": "b"}])
    _w(db / "road_vertex.jsonl", [{"road_id": "r1", "seq": i, "world_x": 10400, "world_y": y} for i, y in enumerate(range(-2000, 9800, 400))])
    for n in ("travel_stop", "travel_route", "travel_operator"):
        _w(db / f"{n}.jsonl", [])
    places = tmp_path / "places"
    (places / "tp").mkdir(parents=True)
    (places / "tp" / "place.json").write_text(json.dumps({"place_id": "tp"}))
    monkeypatch.setattr(placemap, "DB", db)
    monkeypatch.setattr(placemap, "PLACES", places)
    monkeypatch.setattr(placemap, "MAPS", tmp_path / "maps")
    monkeypatch.setattr(placemap, "stock_hash", lambda pid: "-")
    return tmp_path


def test_footprint_is_the_mesh_outline_not_its_box(world):
    fp = placemap.footprint("t/lhouse.nif")
    box = 800 * 800
    real = 800 * 200 + 200 * 600
    assert abs(fp["area"] - real) / real < 0.12 and fp["area"] < box * 0.6
    assert len(fp["rings"]) == 1 and len(fp["rings"][0]) >= 6   # an L has six corners


def test_map_holds_what_each_structure_is_and_the_ways_in(world):
    got = placemap.ensure("tp", world / "bundles", world / "maps")
    d = json.loads((world / "maps" / "tp.json").read_text())
    st = d["structures"]["tp.house"]
    assert st["label"]["title"] == "Teeba's House" and st["rooms"][0]["doors"] == ["tp.door"]
    assert st["people"] == ["tp.p1"] and "trader-general" in st["label"]["icons"] or st["services"] == []
    sv = d["services"][0]
    assert sv["who"] == "Teeba" and sv["hours"] == [[8, 10]] and sv["word"] == "General goods"
    w = [x for x in d["ways_in"] if x["kind"] == "road"]
    assert len(w) == 1 and w[0]["from"] == ["Far Town"] and w[0]["designed"] and w[0]["street"] == "tp.street"
    assert w[0]["look"][1] > 0.9   # looking north, into the place
    assert got["rebuilt"]


def test_key_rebuilds_only_when_an_input_moves(world):
    b, m = world / "bundles", world / "maps"
    assert placemap.ensure("tp", b, m)["rebuilt"]
    assert not placemap.ensure("tp", b, m)["rebuilt"]
    bj = b / "draft.tp" / "bundle.json"
    bj.write_text(json.dumps({"stamp": {"key": "k2"}, "anchor": [0, 0, 0]}))   # the place's files changed
    assert placemap.ensure("tp", b, m)["rebuilt"]
    assert not placemap.ensure("tp", b, m)["rebuilt"]
    _w(placemap.DB / "travel_stop.jsonl", [{"place_id": "x", "travel_mode_id": "boat"}])   # the database changed
    assert placemap.ensure("tp", b, m)["rebuilt"]


def test_no_road_no_way_in(world):
    _w(placemap.DB / "road_vertex.jsonl", [])
    placemap.ensure("tp", world / "bundles", world / "maps", force=True)
    d = json.loads((world / "maps" / "tp.json").read_text())
    assert d["ways_in"] == [] and d["roads"] == []


def test_a_designed_threshold_on_the_road_is_its_way_in():
    roads = [{"id": "r1", "pts": [[0.0, 0.0], [10000.0, 0.0]]}]
    ways = [{"kind": "road", "road": "r1", "at": [2000.0, 0.0]},      # the road first passes a camp outside the gate
            {"kind": "boat", "at": [5.0, 5.0]}]
    placemap.at_thresholds(ways, roads, [[7000.0, 300.0], [3000.0, 5000.0]])   # the gate on the road; another off it
    assert ways[0]["at"] == [7000.0, 300.0] and ways[1]["at"] == [5.0, 5.0]
    w = [{"kind": "road", "road": "r1", "at": [2000.0, 0.0]}]
    placemap.at_thresholds(w, roads, [])
    assert w[0]["at"] == [2000.0, 0.0]
    side = roads + [{"id": "r2", "pts": [[0.0, 0.0], [-3000.0, -4000.0]]}]   # a side road joining the gate road
    w = [{"kind": "road", "road": "r2", "at": [-100.0, -100.0]}]
    placemap.at_thresholds(w, side, [[7000.0, 300.0]])
    assert w[0]["at"] == [7000.0, 300.0]



def test_two_doors_on_one_building_give_its_model_no_front_for_other_copies():
    """The Boatmen's Lodge ship has the maker's auto-load door and the kit's door beside it (F134): one building, so
    the ship's model has no agreed front and a second ship of that model elsewhere gets no porch to reach."""
    from tools.places import placemap as PM
    ship = {"id": "s1", "base": "ship", "kind": "building", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1}
    other = {"id": "s2", "base": "ship", "kind": "building", "pos": [5000.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1}
    doors = [{"id": "d1", "structure": "s1", "arrival": [0.0, 300.0]}, {"id": "d2", "structure": "s1", "arrival": [10.0, 300.0]}]
    got = PM.porches([(ship, None, None), (other, None, None)], doors, {"ship": "ship.nif"})
    assert [p["ref"] for p in got] == ["s1"]


def test_a_jail_row_is_read_by_its_room():
    from tools.places import placemap
    assert placemap.jail_space({"kind": "crime", "jail": {"space": "Custody", "bed": "t.bed"}}) == "Custody"
    assert placemap.jail_space({"kind": "crime", "jail": None}) is None
