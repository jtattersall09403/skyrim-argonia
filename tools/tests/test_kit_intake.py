"""kit_intake: kit bases keep their keys across reruns, and a place's refs carry the kit's pose and our kit key."""
import json
import math

from tools.places import kit_intake as K


def _draft(tmp, bases, refs):
    d = tmp / "ProjectDraft"
    (d / "refs").mkdir(parents=True)
    (d / "bases.json").write_text(json.dumps(bases))
    (d / "refs" / "cy-001.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    return d


def _base(sig="STAT"):
    return {"edid": "x", "sig": sig, "model": "Argonia\\Gideon\\x.nif", "obnd": [-1, -2, -3, 1, 2, 3]}


def test_keys_are_stable_and_new_models_append(tmp_path):
    table = tmp_path / "kit.json"
    d = _draft(tmp_path, {"b": _base(), "a": _base()}, [])
    first = K.statics(d, "gideon", table)
    assert sorted(first) == ["ArgoniaOwn.esp:0E0000", "ArgoniaOwn.esp:0E0001"]
    (d / "bases.json").write_text(json.dumps({"a": _base(), "b": _base(), "0new": _base("DOOR")}))
    second = K.statics(d, "gideon", table)
    assert {k: v["kit"] for k, v in second.items()} == {"ArgoniaOwn.esp:0E0000": "a", "ArgoniaOwn.esp:0E0001": "b",
                                                        "ArgoniaOwn.esp:0E0002": "0new"}
    assert second["ArgoniaOwn.esp:0E0000"]["model"] == "Argonia/Gideon/x.nif"
    assert second["ArgoniaOwn.esp:0E0000"]["bounds"] == [[-1, -2, -3], [1, 2, 3]]


def test_place_rows_take_their_sections(tmp_path):
    table = tmp_path / "kit.json"
    ref = {"id": "k1", "base": "ArgoniaOwn.esp:a", "pos": [1.23456, 2, 3], "rx": 0, "ry": 0, "rz": 1.5, "scale": 1,
           "section": "Watch tower"}
    d = _draft(tmp_path, {"a": _base()}, [ref, {**ref, "id": "k2", "section": "Gideon gate"}])
    t = K.statics(d, "gideon", table)
    rows = K.place_rows(d, "imperial-ruin-m25-m85", ["Watch"], [], "gideon", t)
    assert len(rows) == 1
    r = rows[0]
    assert r["base"] == "ArgoniaOwn.esp:0E0000" and r["rot"] == [0, 0, 1.5] and r["pos"] == [1.235, 2, 3]
    assert r["id"].startswith("imperial-ruin-m25-m85.") and r["seat"] == {"mode": "free"}
    assert rows == K.place_rows(d, "imperial-ruin-m25-m85", ["Watch"], [], "gideon", t)   # ids stable


def test_ground_cells_go_to_one_place_and_edges_agree():
    import numpy as np
    from tools.places.kit_ground import rows_by_place
    xs = np.arange(0, 4096 * 2 + 1, 128, dtype=float)
    X, Y = np.meshgrid(xs, xs)
    applied = np.full(X.shape, 1.0)          # one metre everywhere: 70 units -> 72 on the 8-unit step
    got = rows_by_place(X, Y, applied, {"a": (100.0, 100.0), "b": (8000.0, 8000.0)})
    cells_a = {tuple(r["cell"]) for r in got["a"]}
    cells_b = {tuple(r["cell"]) for r in got["b"]}
    assert not cells_a & cells_b and (1, 1) in cells_b and (0, 0) in cells_a
    r00 = next(r for r in got["a"] if r["cell"] == [0, 0])
    assert len(r00["verts"]) == 33 * 33 and {v[2] for v in r00["verts"]} == {72.0}


def test_studio_serves_a_kit_source_bundle_made_on_demand(tmp_path, monkeypatch):
    """The studio page asks for src.kit.<place> first; the server makes it as every other reader does."""
    import asyncio
    from types import SimpleNamespace

    from tools.places.studio import server

    made = []
    monkeypatch.setattr(K, "ensure_bundle", lambda bid, root: made.append((bid, root)) or True)
    cfg = SimpleNamespace(out=tmp_path)
    req = SimpleNamespace(match_info={"bundle_id": "src.kit.giovesse", "path": "bundle.json"}, app={"cfg": cfg})
    resp = asyncio.run(server.bundle_file(req))
    assert made == [("src.kit.giovesse", tmp_path / "bundles")]
    assert resp.status == 404   # nothing made in this empty folder: the usual answer, never an error


def test_paint_rows_go_to_the_nearest_place_with_our_texture():
    from tools.places.kit_intake import paint_rows
    intent = {"rows": [{"id": "paint.0001", "edid": "G", "brush": "soft", "strength": 1.0, "size": 100,
                        "polygon": [[0, 0], [10, 0], [10, 10]], "why": "w"},
                       {"id": "paint.0002", "edid": "G", "brush": "soft", "strength": 1.0, "size": 100,
                        "points": [[1000, 0, 1], [1010, 0, 1]], "why": "x"}]}
    out = paint_rows(intent, {"G": "P.esm:000001"}, {"a": (0, 0), "b": (1000, 0)})
    assert [r["id"] for r in out["a"]] == ["paint.0001"] and out["b"][0]["id"] == "paint.0001"
    assert out["b"][0]["texture"] == "P.esm:000001" and "edid" not in out["b"][0]


def test_a_rooms_spots_are_read_with_the_underside_never_written(tmp_path):
    room = tmp_path / "Outshut2"
    room.mkdir()
    (room / "room.json").write_text(json.dumps({"shell": "Outshut2", "reserves": [
        {"role": "keyContainer", "position": [-0.364, 0.902, 0.903, 0], "extent": [0.604, 0.381, 0.612]}]}))
    got = K.spots(room)
    assert got == [{"role": "keyContainer", "underside": [-25.5, 63.1, 63.2], "yaw": 0.0, "extent": [42.3, 26.7, 42.8]}]
    assert sorted(p.name for p in room.iterdir()) == ["room.json"]

def test_a_stale_kit_bundle_behind_a_link_is_made_again_in_place(tmp_path, monkeypatch):
    root, other = tmp_path / "bundles", tmp_path / "other"
    g = root / "ground.p" / "spaces" / "exterior"
    g.mkdir(parents=True)
    (root / "ground.p" / "bundle.json").write_text(json.dumps({"stamp": "g1"}))
    (g / "space.json").write_text("{}")
    for f in ("terrain.json", "terrain.f32"):
        (g / f).write_text("")
    (other / "src.kit.p").mkdir(parents=True)
    (other / "src.kit.p" / "bundle.json").write_text(json.dumps({"stamp": "old"}))
    (root / "src.kit.p").symlink_to(other / "src.kit.p")
    monkeypatch.setattr(K, "load", lambda *a: {})
    assert K.ensure_bundle("src.kit.p", root)
    assert not (root / "src.kit.p").is_symlink() and (root / "src.kit.p" / "bases.jsonl").exists()


def test_a_kit_door_pair_leads_into_the_room_and_a_step_out_of_the_leaf():
    ext = {"id": "e", "pos": [1000.0, 2000.0, 960.0], "rot": [0, 0, math.pi / 2], "kit": {"slot": "entry"},
           "door": {"to_space": "Hut", "to_ref": "r"}}
    room = {"id": "r", "door": {"to_space": "exterior", "to_ref": "e", "arrival": [0.0, -46.9, 1.96], "arrival_yaw": 0}}
    K.ways(ext, room)
    assert ext["door"]["to_pos"] == [0.0, -46.9, 1.96] and ext["door"]["to_rot"] == [0, 0, 0.0]
    assert room["door"]["to_pos"] == [900.0, 2000.0, 960.0]      # the hut stands east of a leaf turned a quarter
    assert ext["door"]["arrival"] == room["door"]["to_pos"] and "arrival" not in room["door"]
    assert abs(room["door"]["to_rot"][2] - 3 * math.pi / 2) < 1e-4
def test_a_real_kit_place_gets_its_ground_made_when_no_tool_made_it(monkeypatch, tmp_path):
    """South Watch as landed (source_id kit.imperial-ruin-m25-m85, no ground bundle made by any stage): loading its
    source bundle extracts its ground first (the streets check crashed on a missing bundle, 2026-12-19)."""
    import json as _j
    from tools.places import extract, kit_intake as KI
    place = _j.loads((KI.ROOT / "newworld/places/imperial-ruin-m25-m85/place.json").read_text())
    assert place["source_id"] == "kit.imperial-ruin-m25-m85" and place["kind"] == "kit"
    jobs = []

    def fake_run(job, force=False):
        jobs.append(job)
        g = tmp_path / job["bundle_id"]
        (g / "spaces" / "exterior").mkdir(parents=True)
        for f in ("space.json", "terrain.json", "terrain.f32"):
            (g / "spaces" / "exterior" / f).write_text("{}")
        (g / "bundle.json").write_text(_j.dumps({"stamp": {"k": 1}, "cells": []}))
        return g
    monkeypatch.setattr(extract, "BUNDLES", tmp_path)
    monkeypatch.setattr(extract, "run", fake_run)
    assert KI.ensure_bundle(place["source_id"].replace("kit.", "src.kit.", 1), tmp_path)
    assert [j["bundle_id"] for j in jobs] == ["ground.imperial-ruin-m25-m85"]
    assert (tmp_path / "src.kit.imperial-ruin-m25-m85" / "bundle.json").exists()


def test_untouched_kit_row_is_the_kits_own():
    from tools.places import kit_intake as K
    r = {"base": "X:1", "pos": [1.0, 2.0, 3.0], "rot": [0, 0, 1.5], "scale": 1, "kit": {"id": "k"}}
    assert not K.untouched(r)                      # never stamped: judged as ours
    r["kit"]["pose"] = K.pose_key(r)
    assert K.untouched(r)
    r["pos"] = [1.0, 2.0, 30.0]
    assert not K.untouched(r)                      # moved by us: judged again


def test_untouched_kit_door_has_no_seat_fault():
    from tools.places import kit_intake as K
    from tools.places.draft import doors
    d = {"id": "d", "kind": "door", "base": "X:1", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1, "kit": {"id": "k"}}
    d["kit"]["pose"] = K.pose_key(d)
    assert doors.seat_fault(d, [d], {}) is None


def test_a_kits_hist_is_a_stand_in_for_the_held_tree(tmp_path):
    """Owner, 2026-12-23: "Hist trees should always be our owned Hist models btw"."""
    from tools.places import rulings as RL
    table = tmp_path / "kit.json"
    ref = {"id": "k1", "base": "ArgoniaOwn.esp:ThornHist", "pos": [1, 2, 3], "rx": 0, "ry": 0, "rz": 1.5, "scale": 2, "section": "T"}
    d = _draft(tmp_path, {"ThornHist": {**_base(), "obnd": [-300, -300, -20, 300, 300, 700]}, "HistPlaza": _base()},
               [ref, {**ref, "id": "k2", "base": "ArgoniaOwn.esp:HistPlaza", "scale": 1}])
    t = K.statics(d, "thorn", table)
    rows = {r["base"]: r for r in K.place_rows(d, "thorn", ["T"], [], "thorn", t)}
    tree = rows["King of the Murkmire.esp:0D72B7"]             # 1,400 units wanted: HistTree03, 1,381 tall
    assert tree["scale"] == 1.014 and tree["pos"] == [1, 2, 3] and tree["rot"][2] == 1.5 and "kit" not in tree
    assert len(rows) == 2 and any("kit" in r for r in rows.values())     # the plaza round it is the kit's own
    rule = [r for r in RL.read(RL.SHARED) if r["id"] == "hist-trees-held"]
    piece = lambda e: {"id": e, "base": e, "edid": e, "model": "m", "kind": "static", "space": "exterior"}   # noqa: E731
    got = RL.faults(rule, [piece(e) for e in ("ArgoniaKitThorn_ThornHist", "ArgoniaKitThorn_HistPlaza", "HistTree03")])
    assert len(got) == 1 and got[0].startswith("ArgoniaKitThorn_ThornHist: breaks ruling hist-trees-held")


def test_a_solid_comes_back_as_its_own_box_tilted_or_not():
    import numpy as np

    from tools.navmesh.nif import _box_tris
    a, b = math.radians(30), math.radians(20)
    turn = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ \
        np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    size, mid = np.array([4., 2., .5]), np.array([1., 2., 3.])
    tris = _box_tris(-size / 2, size / 2) @ turn.T + mid
    wall = _box_tris(np.array([10., 0, 0]), np.array([12., .3, 3]))
    got = K.solid_boxes(np.concatenate([tris, wall]) * K.UNITS)
    assert len(got) == 2
    for h in got:
        r = np.reshape(h[6:], (3, 3))
        assert abs(np.linalg.det(r) - 1) < 1e-3
        want = tris if h[2] > 2 else wall
        corners = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * h[3:6] @ r.T + h[:3]
        assert all(np.linalg.norm(corners - p, axis=1).min() < 2e-3 for p in want.reshape(-1, 3))


def test_a_doorways_posts_and_lintel_stay_three_solids():
    """They meet at their corners: joined, they were one block that shut the doorway."""
    import numpy as np

    from tools.navmesh.nif import _box_tris
    box = lambda a, b: _box_tris(np.array(a, float), np.array(b, float)) * K.UNITS   # noqa: E731
    shapes = [box((0, 0, 0), (.3, .3, 3)), box((1.5, 0, 0), (1.8, .3, 3)), box((.3, 0, 2.3), (1.5, .3, 3))]
    got = K.solid_boxes(np.concatenate(shapes), [len(s) for s in shapes])
    assert [[round(v, 2) for v in h[3:6]] for h in got] == [[.3, .3, 3], [.3, .3, 3], [1.2, .3, .7]] or len(got) == 3
    assert not any(h[0] - h[3] / 2 < .9 < h[0] + h[3] / 2 and h[2] - h[5] / 2 < 1 for h in got if abs(h[6]) > .9)


def test_a_light_kits_own_form_is_read_and_its_stand_in_makes_no_base(tmp_path):
    """One `refs.jsonl` with keys and turns, a Hist with no model, ground said in plain words."""
    (tmp_path / "bases.json").write_text(json.dumps({
        "ARGThoHist": {"sig": "STAT", "stand_in": True, "model": None, "obnd": [-900, -900, -50, 900, 900, 1031]},
        "ARGThoHouse": {"sig": "STAT", "model": "Argonia\\Thorn\\ARGThoHouse.nif", "obnd": [0, 0, 0, 1, 1, 1]}}))
    (tmp_path / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in (
        {"id": "a", "key": "ARGThoHist", "pos": [1, 2, 3], "turn": 0.5, "scale": 1.0, "section": "hist"},
        {"id": "b", "key": "ARGThoHouse", "pos": [4, 5, 6], "turn": 1.5, "scale": 1.0, "section": "Canal01.0"})))
    table = K.statics(tmp_path, "thorn", tmp_path / "statics.json")
    assert [v["kit"] for v in table.values()] == ["ARGThoHouse"]
    rows = {tuple(r["pos"]): r for r in K.place_rows(tmp_path, "thorn", [""], [], "thorn", table)}
    assert rows[1, 2, 3]["base"] in K.HELD_HIST and rows[1, 2, 3]["rot"] == [0, 0, 0.5]
    assert table[rows[4, 5, 6]["base"]]["kit"] == "ARGThoHouse" and rows[4, 5, 6]["rot"] == [0, 0, 1.5]
    paint = K.paint_rows({"rows": [{"ground": "cart road", "polygon": [[0, 0], [1, 0], [1, 1]]}]},
                         {"cart road": "ltex:earth_track"}, {"thorn": (0, 0)})
    assert paint["thorn"][0]["texture"] == "ltex:earth_track" and "ground" not in paint["thorn"][0]


def test_a_hand_over_at_the_masters_detail_is_said_at_once():
    """Gideon was taken in without the kit's game setting, and nothing said so."""
    from tools.places.kit_intake import dear
    assert dear([{"k": "a/Wall.nif", "tris": 900}]) == []
    got = dear([{"k": "a/Wall.nif", "tris": 900}, {"k": "a/Hip11x3.nif", "tris": 610083}])
    assert got[0].startswith("1 of 2 models") and "KIT_PROFILE=game" in got[0] and "Hip11x3 610,083" in got[1]


def test_a_change_takes_a_joined_model_apart_and_leaves_what_we_moved(tmp_path, monkeypatch):
    """A roof changed inside a joined model is seen only when the joined model goes; one we took out stays out."""
    import json

    from tools.places import kit_intake as K
    place = tmp_path / "newworld" / "places" / "town" / "spaces" / "exterior"
    place.mkdir(parents=True)
    (place / "refs.jsonl").write_text(json.dumps({"id": "a", "base": "j", "pos": [170.0, 200.0, 0.0], "rot": [0, 0, 0], "scale": 1}) + "\n")
    table = {"j": {"kit": "ARGGidFixed12", "namespace": "gideon"}, "p": {"kit": "ARGGidPan1", "namespace": "gideon"}}
    monkeypatch.setattr(K, "ROOT", tmp_path)
    monkeypatch.setattr(K, "data", lambda *a: None)
    monkeypatch.setattr(K, "room_statics", lambda *a, **k: table)
    piece = {"mesh": "ARGGidPan1", "type": "STAT", "yaw": 0, "scale": 1, "section": "Town"}
    (tmp_path / "changed.json").write_text(json.dumps({
        "made": ["ARGGidPan1"], "gone": [["Fixed", 1, 0, 0, 0, 1, 1, 1, "Town"], ["Fixed", 9, 9, 0, 0, 1, 1, 1, "Town"]],
        "new": [{**piece, "position": [100, 0, 0], "of": [1, 0, 0]}, {**piece, "position": [630, 630, 0], "of": [9, 9, 0]}]}))
    promises = tmp_path / "newworld" / "places" / "town" / "promises.jsonl"
    promises.write_text('{"id": "p1", "refs": ["a"]}\n')
    got = K.changed(tmp_path, {"town": ()}, "gideon", (100.0, 200.0))
    rows = [json.loads(line) for line in (place / "refs.jsonl").read_text().splitlines()]
    assert got["gone"] == 1 and len(got["ours"]) == 1 and [r["base"] for r in rows] == ["p"]
    assert json.loads(promises.read_text())["refs"] == [rows[0]["id"]]
    # the next change is counted from the same first city: the joined model is long apart, one member stays with what we
    # did to it since, one is new
    rows[0]["emittance"] = "night"
    (place / "refs.jsonl").write_text(json.dumps(rows[0]) + "\n")
    (tmp_path / "changed.json").write_text(json.dumps({
        "whole": True, "made": ["ARGGidPan1"], "gone": [["Fixed", 1, 0, 0, 0, 1, 1, 1, "Town"]],
        "new": [{**piece, "position": [100, 0, 0], "of": [1, 0, 0]}, {**piece, "position": [40, 0, 0], "of": [1, 0, 0]},
                {**piece, "position": [40, 0, 0], "yaw": 1.5, "of": [1, 0, 0]}]}))
    got = K.changed(tmp_path, {"town": ()}, "gideon", (100.0, 200.0))
    rows = [json.loads(line) for line in (place / "refs.jsonl").read_text().splitlines()]
    assert not got["ours"] and sorted((r["pos"][0], r.get("emittance")) for r in rows) == [(140.0, None), (140.0, None), (200.0, "night")]
    assert len({r["id"] for r in rows}) == 3            # two turned about one spot are two pieces
