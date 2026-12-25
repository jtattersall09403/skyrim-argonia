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
    bj.write_text(json.dumps({"stamp": {"key": "k2"}, "anchor": [0, 0, 0]}))   # made again, the same in all a map shows
    assert not placemap.ensure("tp", b, m)["rebuilt"]
    _w(b / "draft.tp" / "paths.jsonl", [])   # the place's files changed
    assert placemap.ensure("tp", b, m)["rebuilt"]
    assert not placemap.ensure("tp", b, m)["rebuilt"]
    (m / "seen" / "tp.json").unlink()   # nothing says what the map was drawn from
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


# ---------- the Atlas page draws only the places that changed (map_page.place_maps) ----------

def _rows(p):
    return [json.loads(x) for x in p.read_text().splitlines()]


@pytest.fixture()
def atlas(world, monkeypatch):
    """Two drafted places on made-up ground, `tp` by the road from Far Town and `tq` far off by a road from Near Town;
    `run()` makes the page's maps and gives the places drawn and each served file's bytes."""
    import shutil

    from tools.ingame import walkfilm
    from tools.newworld import map_page, stills
    from tools.places import draft_bundle
    from tools.places.studio import held
    b, db, places = world / "bundles", placemap.DB, placemap.PLACES
    words = {"tp": "a stall", "tq": "a cart"}   # of each place's gives
    shape.register("t/shed.nif", _box(0, 0, 400, 400).reshape(-1, 3), np.arange(36).reshape(-1, 3))
    shutil.copytree(b / "draft.tp", b / "draft.tq")
    for f in (b / "draft.tq").rglob("*.jsonl"):
        f.write_text(f.read_text().replace("tp.", "tq.").replace("10000, 10000", "90000, 10000").replace("lhouse", "shed"))
    _w(db / "place.jsonl", _rows(db / "place.jsonl") + [{"id": "tq", "name": "Second", "world_x": 90000, "world_y": 10000, "summary": "s"},
                                                        {"id": "near", "name": "Near Town", "world_x": 90400, "world_y": -20000}])
    _w(db / "road_node.jsonl", _rows(db / "road_node.jsonl") + [{"id": "c", "kind": "place", "place_id": "near"}, {"id": "d", "kind": "end"}])
    _w(db / "road.jsonl", _rows(db / "road.jsonl") + [{"id": "r2", "road_class_id": "minor", "from_node_id": "c", "to_node_id": "d"}])
    _w(db / "road_vertex.jsonl", _rows(db / "road_vertex.jsonl")
       + [{"road_id": "r2", "seq": i, "world_x": 90400, "world_y": y} for i, y in enumerate(range(-2000, 9800, 400))])
    (places / "tq").mkdir()
    for pid in ("tp", "tq"):
        (places / pid / "place.json").write_text(json.dumps({"place_id": pid}))
        (places / pid / "ledger.jsonl").write_text("")
        ground = b / f"ground.{pid}"
        (ground / "spaces" / "exterior").mkdir(parents=True)
        (ground / "bundle.json").write_text(json.dumps({"bundle_id": f"ground.{pid}"}))
        (ground / "spaces" / "exterior" / "terrain.json").write_text(json.dumps({"cells": [
            {"cell": [x, y], "water": {"height": 5}} for x in range(-2, 28) for y in range(-2, 8)]}))
    monkeypatch.setattr(placemap, "BUNDLES", b)
    monkeypatch.setattr(map_page, "OUT", world / "page")
    monkeypatch.setattr(map_page.f, "REPO", world / "repo")
    (world / "repo" / "newworld").mkdir(parents=True)
    (world / "repo" / "newworld" / "places").symlink_to(places)
    web = world / "repo" / "tools" / "places" / "studio" / "web"
    for f in ("js/placemap.js", "css/placemap.css"):
        (web / f).parent.mkdir(parents=True)
        (web / f).write_text("")
    monkeypatch.setattr(map_page, "committed_at", lambda *a: "2026-12-25T00:00:00Z")
    monkeypatch.setattr(stills, "build", lambda *a: {"places": []})
    monkeypatch.setattr(walkfilm, "copy_latest", lambda *a: {})
    monkeypatch.setattr(held, "unfinalised", lambda *a: None)
    monkeypatch.setattr(draft_bundle, "build", lambda pid: None)
    monkeypatch.setattr(placemap, "service_words", lambda pid, people: {None: words[pid]})
    drawn, build = [], placemap.build
    monkeypatch.setattr(placemap, "build", lambda pid, *a: (drawn.append(pid), build(pid, *a))[1])

    def run():
        drawn.clear()
        got = map_page.place_maps()
        assert sorted(got) == ["tp", "tq"]
        return list(drawn), {p: (world / "page" / "places" / f"{p}.json").read_bytes() for p in got}
    run.words = words
    return run


def test_the_page_draws_nothing_when_nothing_changed_and_serves_the_same_bytes(atlas, monkeypatch):
    drawn, first = atlas()
    assert drawn == ["tp", "tq"]
    kept = atlas()
    assert kept == ([], first)
    ensure = placemap.ensure
    monkeypatch.setattr(placemap, "ensure", lambda pid: ensure(pid, force=True))
    assert atlas() == (["tp", "tq"], first)   # drawn again whole, each file is byte for byte the kept one


def test_the_page_draws_the_one_place_that_changed(atlas, world):
    first = atlas()[1]
    f = world / "bundles" / "draft.tq" / "spaces" / "exterior" / "refs.jsonl"
    f.write_text(f.read_text().replace("90000, 10000", "90000, 10100"))
    drawn, now = atlas()
    assert drawn == ["tq"] and now["tp"] == first["tp"] and now["tq"] != first["tq"]
    assert atlas() == ([], now)


def test_the_page_draws_every_place_when_the_drawing_code_changed(atlas, monkeypatch):
    atlas()
    code = dict(placemap._CODE)
    f = "tools/places/placemap.py"
    monkeypatch.setattr(placemap, "_CODE", {**code, f: code[f] + b"\n# a remark\n"})
    assert atlas()[0] == []
    for f in code:
        monkeypatch.setattr(placemap, "_CODE", {**code, f: code[f] + b"\nNEW = 1\n"})
        assert atlas()[0] == ["tp", "tq"]


def test_a_map_drawn_from_files_since_put_back_is_drawn_again(atlas):
    """What `force=True` was for: out/ holds a map drawn from edits that were never committed."""
    first = atlas()[1]
    f = placemap.PLACES / "tp" / "place.json"
    was = f.read_text()
    f.write_text(json.dumps({"place_id": "tp", "draft": {"squares": [{"name": "Market", "at": [1, 2], "r": 3}]}}))
    placemap.ensure("tp")   # the studio draws the working tree
    f.write_text(was)
    assert atlas() == (["tp"], first)


def _change(table, where, **new):
    p = placemap.DB / f"{table}.jsonl"
    _w(p, [{**r, **new} if all(r.get(k) == v for k, v in where.items()) else r for r in _rows(p)])


def test_of_the_worlds_tables_only_the_rows_a_map_shows_draw_it(atlas):
    atlas()
    _change("place", {"id": "tq"}, summary="written again")          # no map shows a summary
    assert atlas()[0] == []
    _change("place", {"id": "tq"}, name="Renamed")                   # its own name
    assert atlas()[0] == ["tq"]
    _change("place", {"id": "far"}, name="Farther Town")             # the town the road by tp comes from
    assert atlas()[0] == ["tp"]
    _change("road_vertex", {"road_id": "r2", "seq": 20}, world_x=90450)
    assert atlas()[0] == ["tq"]
    _w(placemap.DB / "road.jsonl", _rows(placemap.DB / "road.jsonl") + [{"id": "r9", "from_node_id": "x", "to_node_id": "y"}])
    _w(placemap.DB / "road_vertex.jsonl", _rows(placemap.DB / "road_vertex.jsonl")
       + [{"road_id": "r9", "seq": i, "world_x": 500000 + i, "world_y": 0} for i in range(3)])   # a road near neither
    assert atlas()[0] == []


def test_a_new_road_into_reach_draws_the_place(atlas):
    atlas()
    _w(placemap.DB / "road_vertex.jsonl", _rows(placemap.DB / "road_vertex.jsonl")
       + [{"road_id": "r9", "seq": i, "world_x": 12000 + i * 100, "world_y": 9000} for i in range(3)])
    assert atlas()[0] == ["tp"]


def test_a_mesh_the_ground_and_the_words_draw_the_places_that_show_them(atlas, world, monkeypatch):
    ids = {"t/lhouse.nif": "a", "t/shed.nif": "b"}
    monkeypatch.setattr(shape, "_made_from", lambda m: ids.get(m))
    atlas()
    ids["t/shed.nif"] = "c"                                          # another mesh under the same name
    assert atlas()[0] == ["tq"]
    g = world / "bundles" / "ground.tp" / "spaces" / "exterior" / "terrain.json"
    g.write_text(g.read_text().replace('"height": 5', '"height": 90'))
    assert atlas()[0] == ["tp"]
    atlas.words["tq"] = "a barrow"                                   # the record's give, said another way
    assert atlas()[0] == ["tq"]
    monkeypatch.setattr(placemap, "quest_words", lambda pid: {"q/x": {"name": pid}} if pid == "tp" else {})
    assert atlas()[0] == ["tp"]
    monkeypatch.setattr(placemap, "thresholds", lambda pid: [[90400, 9000]] if pid == "tq" else [])
    assert atlas()[0] == ["tq"]
    assert atlas()[0] == []


def test_a_mesh_changed_under_its_name_is_traced_afresh(world):
    """A studio left running holds the shapes it has read: a structure whose file changed is read again."""
    before = placemap.footprint("t/lhouse.nif")["area"]
    held = shape._MODEL["t/lhouse.nif"]
    shape._REG["t/lhouse.nif"] = _box(0, 0, 200, 200)   # the file alone: `register` would drop the shape in memory itself
    assert shape._MODEL["t/lhouse.nif"] is held
    assert placemap.footprint("t/lhouse.nif")["area"] < before / 3


def test_a_stops_destinations_are_its_routes_then_the_places_its_service_names(world):
    _w(placemap.DB / "travel_stop.jsonl", [{"place_id": "tp", "travel_mode_id": "boat", "travel_operator_id": "raft-master"}])
    _w(placemap.DB / "travel_route.jsonl", [
        {"from_place_id": "far", "to_place_id": "tp", "travel_mode_id": "boat", "fare": 15, "hours": 1, "distance_m": 2450},
        {"from_place_id": "tp", "to_place_id": "far", "travel_mode_id": "coach", "fare": 9}])
    who, dests = placemap.stop_of("tp", "boat", ["far", "nowhere"])
    assert who == "raft-master"
    assert dests == [{"to": "far", "name": "Far Town", "fare": 15, "hours": 1, "km": 2.5, "at": [10400.0, -20000.0]},
                     {"to": "nowhere", "name": "nowhere", "fare": None, "hours": None, "km": None, "at": None}]


@pytest.mark.parametrize("path, was, now", [
    ("draft.tq/bundle.json", '"anchor": [0', '"anchor": [9'), ("draft.tq/bases.jsonl", "LHouse", "HistTree"),
    ("draft.tq/people.jsonl", "Teeba", "Weer"), ("draft.tq/spaces/Hall/space.json", "Teeba", "Weer"),
    ("draft.tq/spaces/Hall/refs.jsonl", '"to_space": "exterior"', '"to_space": "Loft"'),
    ("ground.tq/bases.jsonl", None, '{"key": "P:09"}\n'), ("ground.tq/spaces/exterior/terrain.f32", None, "0000"),
    ("../places/tq/quests.jsonl", None, '{"id": "q/jar", "ref": "thing.sap-jar", "pos": [90000, 10000, 0]}\n'),
    ("../places/tq/place.json", "}", ', "factions": []}')])
def test_each_file_a_map_is_drawn_from_draws_its_own_place(atlas, world, path, was, now):
    atlas()
    f = world / "bundles" / path
    if was is None:
        f.write_text(now)
    else:
        assert was in f.read_text()
        f.write_text(f.read_text().replace(was, now))
    assert atlas()[0] == ["tq"]
    assert atlas()[0] == []


def test_a_stops_route_draws_the_place_it_serves(atlas, world):
    f = world / "bundles" / "draft.tq" / "people.jsonl"
    f.write_text(f.read_text().replace("trader-general", "boat-stop"))
    atlas()
    _w(placemap.DB / "travel_route.jsonl", [{"from_place_id": "tq", "to_place_id": "far", "travel_mode_id": "boat", "fare": 5}])
    assert atlas()[0] == ["tq"]
    _change("travel_route", {}, why="said another way")   # no map shows a route's reason
    assert atlas()[0] == []
    _w(placemap.DB / "travel_stop.jsonl", [{"place_id": "tq", "travel_mode_id": "boat", "travel_operator_id": "raft-master"}])
    assert atlas()[0] == ["tq"]


def test_what_a_road_does_out_of_reach_draws_nothing(atlas):
    """A far point of a road that passes, and the name of the town at an end no way in is made from."""
    p = placemap.DB / "road_vertex.jsonl"
    _w(p, _rows(p) + [{"road_id": "r1", "seq": 100 + i, "world_x": 10400, "world_y": y} for i, y in enumerate(range(10000, 90000, 400))])
    _change("road_node", {"id": "b"}, kind="place", place_id="near")   # r1 now ends far north, at Near Town
    got = atlas()[1]
    assert [w["from"] for w in json.loads(got["tp"])["ways_in"]] and b"Near Town" in got["tp"]
    _change("road_vertex", {"road_id": "r1", "seq": 299}, world_x=77777)
    assert atlas() == ([], got)
    _w(p, [r for r in _rows(p) if r["road_id"] != "r1" or r["seq"] < 29])   # it stops inside: no way in from the north
    now = atlas()[1]
    assert b"Near Town" not in now["tp"]
    _change("place", {"id": "near"}, name="Nearer Town")
    assert atlas()[0] == ["tq"]


def test_a_ground_or_a_mesh_that_could_not_be_read_is_not_kept(atlas, world, monkeypatch):
    first = atlas()[1]
    g = world / "bundles" / "ground.tp" / "bundle.json"
    was = g.read_text()
    g.write_text("{")
    assert atlas()[0] == ["tp"]
    g.write_text(was)
    assert atlas() == (["tp"], first)
    real = placemap.footprint
    monkeypatch.setattr(placemap, "footprint", lambda m: None if "shed" in m else real(m))
    monkeypatch.setattr(shape, "unread", lambda: {"t/shed.nif": "OSError: the archive was busy"})
    placemap.ensure("tq", force=True)
    monkeypatch.setattr(placemap, "footprint", real)
    monkeypatch.setattr(shape, "unread", dict)
    assert atlas() == (["tq"], first)


def test_the_words_are_read_again_when_their_records_move(world, tmp_path, monkeypatch):
    from tools.places import quest_spots
    from tools.places.draft import people
    said = {"v": "one"}
    (tmp_path / "quests" / "q").mkdir(parents=True)
    y = tmp_path / "quests" / "q" / "q.yaml"
    y.write_text("a")
    monkeypatch.setattr(quest_spots, "QUESTS", tmp_path / "quests")
    monkeypatch.setattr(quest_spots, "payload", lambda *a, **k: {"items": [{"id": "q/jar", "name": said["v"]}]})
    _w(placemap.PLACES / "tp" / "quests.jsonl", [{"id": "q/jar", "ref": "thing.sap-jar", "pos": [0, 0, 0]}])
    assert placemap.quest_words("tp")["q/jar"]["name"] == "one"
    said["v"] = "two"
    y.write_text("ab")
    assert placemap.quest_words("tp")["q/jar"]["name"] == "two"
    root = tmp_path / "root"
    gives = root / "newworld" / "story" / "data" / "db" / "place_give.jsonl"
    _w(gives, [{"seq": 1}])
    monkeypatch.setattr(placemap, "ROOT", root)
    monkeypatch.setattr(people, "give_words", lambda pid: {1: said["v"]})
    folk = [{"services": [{"seq": 1}]}]
    assert placemap.service_words("tp", folk) == {1: "two"}
    said["v"] = "three"
    _w(gives, [{"seq": 1}, {"seq": 2}])
    assert placemap.service_words("tp", folk) == {1: "three"}


def test_a_moved_quest_spot_and_a_shape_made_again_draw_their_place(atlas, monkeypatch):
    f = placemap.PLACES / "tq" / "quests.jsonl"
    _w(f, [{"id": "q/jar", "ref": "thing.sap-jar", "pos": [90000, 10000, 0]}])
    keys = {"t/lhouse.nif": "a", "t/shed.nif": "b"}
    monkeypatch.setattr(shape, "_index_key", keys.get)
    atlas()
    _w(f, [{"id": "q/jar", "ref": "thing.sap-jar", "pos": [90500, 10000, 0]}])
    assert atlas()[0] == ["tq"]
    keys["t/lhouse.nif"] = "c"
    assert atlas()[0] == ["tp"]
    assert atlas()[0] == []
