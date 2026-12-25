"""A baked room's solids follow its made models (tools/places/kit_baked.py)."""
import json
from types import SimpleNamespace

from tools.places import kit_baked as B

EYE = [1.0, 0, 0, 0, 1.0, 0, 0, 0, 1.0]


def room(tmp_path, hulls):
    f = tmp_path / "rooms/Home/atlas/city.json"
    f.parent.mkdir(parents=True)
    f.write_text(json.dumps({"pieces": {"Home": {"0": [["oak", 0, 3]], "hulls": hulls}, "Leaf": {"hulls": [[0, 0, 1, 1, .1, 2, *EYE]]}}, "layout": [], "surfaces": {}}))
    (tmp_path / "made").mkdir()
    (tmp_path / "made/ARGGidHome.nif").write_bytes(b"")
    return f


def test_a_shelf_made_solid_reaches_the_room_goods_are_placed_in(tmp_path, monkeypatch):
    wall, shelf = [0, 0, 1.5, 4, .2, 3, *EYE], [0, .2, 1, 1, .3, .04, *EYE]
    f = room(tmp_path, [wall])
    monkeypatch.setattr("tools.navmesh.nif.collision", lambda b, whole: SimpleNamespace(tris=0, parts=0))
    monkeypatch.setattr("tools.places.kit_intake.solid_boxes", lambda t, p: [wall, shelf])
    assert B.solids(tmp_path / "made", tmp_path / "rooms") == (["Home"], [])
    got = json.loads(f.read_text())["pieces"]
    assert got["Home"] == {"0": [["oak", 0, 3]], "hulls": [wall, shelf]} and len(got["Leaf"]["hulls"]) == 1
    assert B.solids(tmp_path / "made", tmp_path / "rooms") == ([], [])


def test_a_model_in_another_frame_is_left_and_told(tmp_path, monkeypatch):
    wall = [0, 0, 1.5, 4, .2, 3, *EYE]
    room(tmp_path, [wall])
    monkeypatch.setattr("tools.navmesh.nif.collision", lambda b, whole: SimpleNamespace(tris=0, parts=0))
    monkeypatch.setattr("tools.places.kit_intake.solid_boxes", lambda t, p: [[9, *wall[1:]]])
    assert B.solids(tmp_path / "made", tmp_path / "rooms") == ([], ["Home"])
