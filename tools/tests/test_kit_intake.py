"""kit_intake: kit bases keep their keys across reruns, and a place's refs carry the kit's pose and our kit key."""
import json
import math

import pytest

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


def test_a_small_place_in_a_citys_namespace_takes_keys_of_its_own_block(tmp_path):
    """Ysan's lane and Tsonac's gave the same keys on the same day: the pieces of each come from a block of its own."""
    b = {"model": "Argonia\\Tsonac\\x.nif", "obnd": [0, 0, 0, 1, 1, 1], "sig": "STAT"}
    (tmp_path / "bases.json").write_text(json.dumps({"ARGTsoWall": b, "ARGYsaHead": b, "ARGYsaKiln": b}))
    keys = {v["kit"]: int(k.split(":")[1], 16) for k, v in K.statics(tmp_path, "tsonac", tmp_path / "t.json").items()}
    assert keys == {"ARGTsoWall": 0x0F1000, "ARGYsaHead": 0x0F3000, "ARGYsaKiln": 0x0F3001}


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


def test_a_ground_tidied_away_is_made_again_for_any_place(tmp_path, monkeypatch):
    """A full disk's tidying deleted a carried place's ground, and every placing there failed: only a kit's was made on demand."""
    from tools.places.draft import io
    made = []

    def make(place, root):
        made.append(place)
        (root / f"ground.{place}").mkdir()
        (root / f"ground.{place}" / "bundle.json").write_text("{}")
        return root / f"ground.{place}"
    monkeypatch.setattr(K, "make_ground", make)
    io._kit("ground.nenria", tmp_path)
    io._kit("ground.nenria", tmp_path)
    io._kit("ground.no-such-place", tmp_path)
    assert made == ["nenria"]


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


def test_a_long_thin_floor_is_level():
    """The diagonal of a floor's thin side is nearly square to its height: taken for an edge, it climbed a floor by its own thickness, and tables found no footing."""
    import numpy as np

    from tools.navmesh.nif import _box_tris
    half = np.array([4.8, 3.2, .094])
    (h,) = K.solid_boxes(_box_tris(-half, half) * K.UNITS)
    assert np.allclose(np.sort(np.abs(h[6:]))[-3:], 1) and np.allclose(sorted(h[3:6]), [.188, 6.4, 9.6]) and np.abs(np.sort(np.abs(h[6:]))[:6]).max() < 1e-6


def test_a_slab_with_more_corners_than_a_box_stands_square_not_on_its_diagonal():
    """Quay House's stair slab stood turned nineteen degrees over the floor beside it, and refused a bench and a table."""
    import numpy as np
    from scipy.spatial import ConvexHull
    p = np.array([[x, y, z] for x in (0, 1.4) for y, z in ((0, 0), (0, 3), (3.6, 0), (3.6, 1.5), (1.8, 3))], float) * K.UNITS
    (h,) = K.solid_boxes(p[ConvexHull(p).simplices])
    r = np.reshape(h[6:], (3, 3))
    assert np.allclose(np.sort(np.abs(r).ravel())[-3:], 1) and np.allclose(sorted(h[3:6]), [1.4, 3, 3.6])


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
    # a later change that names one of the two alone says it again, and the other is not turned to its place
    before = {r["id"]: r["rot"] for r in rows}
    (tmp_path / "changed.json").write_text(json.dumps({
        "made": [], "gone": [], "new": [{**piece, "position": [40, 0, 0], "yaw": 1.5, "of": [1, 0, 0]}]}))
    K.changed(tmp_path, {"town": ()}, "gideon", (100.0, 200.0))
    assert {r["id"]: r["rot"] for r in map(json.loads, (place / "refs.jsonl").read_text().splitlines())} == before
    # and one that stands turned and alone keeps its id
    alone = {**piece, "position": [90, 0, 0], "yaw": 1.5}
    (tmp_path / "changed.json").write_text(json.dumps({"made": [], "gone": [], "new": [alone]}))
    K.changed(tmp_path, {"town": ()}, "gideon", (100.0, 200.0))
    once = (place / "refs.jsonl").read_text()
    K.changed(tmp_path, {"town": ()}, "gideon", (100.0, 200.0))
    assert (place / "refs.jsonl").read_text() == once


def test_a_change_stands_where_its_own_place_was_set(tmp_path, monkeypatch):
    """South Watch stands 20 m east and 22 m south of its spot in Gideon's plan; its covered cargo came in without that (2026-12-24)."""
    import json

    from tools.places import kit_intake as K
    for p in ("town", "watch"):
        (tmp_path / "newworld" / "places" / p / "spaces" / "exterior").mkdir(parents=True)
        (tmp_path / "newworld" / "places" / p / "spaces" / "exterior" / "refs.jsonl").write_text("")
    f = tmp_path / "newworld" / "places" / "watch" / "spaces" / "exterior" / "refs.jsonl"
    f.write_text(json.dumps({"id": "old", "base": "c", "pos": [1500.0, -1340.0, 0.0], "rot": [0, 0, 0], "scale": 1}) + "\n")
    monkeypatch.setattr(K, "ROOT", tmp_path)
    monkeypatch.setattr(K, "data", lambda *a: None)
    monkeypatch.setattr(K, "room_statics", lambda *a, **k: {"c": {"kit": "ARGGidCargo", "namespace": "gideon"}})
    (tmp_path / "changed.json").write_text(json.dumps({"made": ["ARGGidCargo"], "gone": [["Cargo", 0, 0, 0, 0, 1, 1, 1, "Watch"]], "new": [
        {"mesh": "ARGGidCargo", "type": "STAT", "yaw": 0, "scale": 1, "section": s, "position": [700, 0, 0]} for s in ("Watch", "Town")]}))
    got = K.changed(tmp_path, {"town": (), "watch": ("Watch",)}, "gideon", (100.0, 200.0), shift={"watch": (20.0, -22.0, 0.0)})
    assert [json.loads(x)["pos"] for x in f.read_text().splitlines()] == [[2200.0, -1340.0, 0.0]] and got["gone"] == 1
    assert json.loads((f.parents[3] / "town" / "spaces" / "exterior" / "refs.jsonl").read_text())["pos"] == [800.0, 200.0, 0.0]


def test_a_leaf_modelled_from_its_hinge_fills_its_opening_seen_from_within():
    """Tsonac's leaves run from x 0; laid at the middle of the opening each stood half in the wall (2026-12-24)."""
    import math

    from tools.places.kit_intake import hung, ways
    leaf, great = [[0, -6, 0], [84, 6, 163]], [[0, -8, 0], [55, 8, 227]]

    def span(pose, wide):
        (x, y, _), t = pose
        return sorted([(round(x), round(y)), (round(x + wide * math.cos(t)), round(y - wide * math.sin(t)))])
    south = {"position": [10, 0, 0, 0], "arrival": [10, 1, 0, 0]}                      # a door in the south wall, one looks north
    east = {"position": [20, 5, 0, 0], "arrival": [19, 5, 0, math.pi / 2]}             # counter-clockwise: one looks west
    assert span(hung(south, leaf)[0], 84) == [(658, 0), (742, 0)]
    assert span(hung(east, leaf)[0], 84) == [(1400, 308), (1400, 392)]
    assert hung(east, leaf)[0][1] == round(1.5 * math.pi, 5)                          # clockwise: west
    a, b = hung(east, great, two=True)
    assert span(a, 55) + span(b, 55) == [(1400, 295), (1400, 350), (1400, 350), (1400, 405)] and a[1] != b[1]
    assert hung(south, [[-52, -11, 0], [52, 7, 160]])[0][0] == [700, 0, 0]             # one about its middle stands in the middle
    outside = {"pos": [0, 0, 0], "rot": [0, 0, 0], "door": {}}
    ways(outside, {"door": {}}, 42)
    assert outside["door"]["arrival"] == [42, -100, 0]                                # out by the middle of the opening


def test_a_light_kits_ground_and_paving_are_its_own():
    import numpy as np

    from tools.places.kit_ground import weighed
    from tools.places.kit_land import is_paving
    land = {"x": np.array([1280, 1408]), "y": np.array([256, 128]), "weight": np.array([[0, .5], [1, 0]])}
    assert weighed(land) == {(11, 2), (10, 1)}
    assert is_paving({"namespace": "tsonac", "kit": "ARGTsoGround44"}) and not is_paving({"namespace": "tsonac", "kit": "ARGTsoYardBanker"})
    assert is_paving({"namespace": "gideon", "kit": "ARGGidYardNorth"})


def test_a_kit_taken_in_again_leaves_our_own_rows_and_a_doors_pair():
    from tools.places.kit_intake import pose_key, taken_again

    def kit(i, x, **k):
        r = {"id": i, "base": "b", "pos": [x, 0, 0], "rot": [0, 0, 0], "scale": 1, **k}
        return {**r, "kit": {"id": f"k/{i}", "pose": pose_key(r)}}
    moved = {**kit("m", 0), "pos": [50, 0, 0]}
    there = [kit("d", 0, door={"to_space": "Home"}), moved, kit("gone", 1), {"id": "ours", "base": "sign", "pos": [1, 1, 1]}]
    rows, hands, gone = taken_again(there, [kit("d", 9), kit("m", 7), kit("new", 3)])
    by = {r["id"]: r for r in rows}
    assert set(by) == {"d", "m", "new", "ours"} and gone == 1 and [r["id"] for r in hands] == ["m"]
    assert by["d"]["pos"][0] == 9 and by["d"]["door"] == {"to_space": "Home"} and by["m"]["pos"][0] == 50


def _wall(x0, x1, y, z0, z1, step=8.0):
    import numpy as np
    return np.array([[x, y, z] for x in np.arange(x0, x1 + 1, step) for z in np.arange(z0, z1 + 1, step)])


def test_a_way_out_stands_clear_of_the_counter_before_its_door():
    def out(pts):
        return K.stand([0, 0, 0], 0.0, pts, lambda x, y: 0.0, lambda eye: True)
    (x, y, _), h = out(_wall(2000, 2001, 0, 0, 100))
    assert (x, y, h) == (0, 100, 0)                                  # nothing there: a step straight out
    pts = _wall(-60, 60, 150, 40, 100)                               # a counter 50 in front of that step
    (x, y, _), h = out(pts)
    ahead, across = (pts[:, 0] - x) * math.sin(h) + (pts[:, 1] - y) * math.cos(h), abs((pts[:, 0] - x) * math.cos(h) - (pts[:, 1] - y) * math.sin(h))
    assert not ((ahead > 0) & (ahead < 120) & (across < 25)).any()
    assert math.cos(h - math.atan2(x, y)) >= math.cos(math.radians(55)) - 1e-6
    assert K.stand([0, 0, 0], 0.0, pts, lambda x, y: None, lambda eye: True) is None        # no floor, no spot


def test_a_sign_of_ours_is_no_part_of_a_street_block():
    from tools.places import kit_blocks
    row = {"kind": "static", "kit": {"id": "t/1"}}
    assert kit_blocks.member(row) and not kit_blocks.member({**row, "kit": {"id": "t/1", "sign": "00GV_ArgonianTotem01"}})


def test_the_banks_and_the_paving_of_a_kit_place_keep_the_kits_own_bound():
    from tools.places import kit_banks, kit_land, kit_spikes
    from tools.places.draft import check, landshare
    kit = {"kit": {"commit": "x"}}
    for why in (kit_banks.WHY, kit_banks.HILL, kit_land.WHY, kit_land.LEVEL, kit_spikes.WHY, landshare.MOVED):
        assert check.land_bound({"why": why}, kit) == check.KIT_CAP
        assert check.land_bound({"why": why}, {}) != check.KIT_CAP


def test_a_hanging_disc_is_read_from_both_ways_up_the_street(tmp_path, monkeypatch):
    import numpy as np

    from tools.places import shape
    from tools.places.build import rotation
    cat = tmp_path / "out/places/catalogue"
    cat.mkdir(parents=True)
    (cat / "bases.jsonl").write_text(json.dumps({"edid": "ArgoniaSignDiscSmith", "key": "A.esp:1", "model": "disc.nif"}) + "\n")
    (tmp_path / "reservations.json").write_text(json.dumps(
        [{"id": "s1", "role": "sign", "note": "ArgoniaSignDiscSmith", "pos": [100, 200, 300], "yaw": 0.0}]))
    monkeypatch.setattr(K, "ROOT", tmp_path)
    monkeypatch.setattr(shape, "model", lambda m: type("M", (), {"P": np.array([[-30, -30, -2], [30, 30, 2]], float)})())
    rows = K.signs(tmp_path, "tsonac")
    assert len(rows) == 2 and len({r["id"] for r in rows}) == 2
    face = [rotation(*r["rot"]) @ np.array([0, 0, 1.0]) for r in rows]
    face = [f if abs(f[1]) > .99 else rotation(*r["rot"]).T @ np.array([0, 0, 1.0]) for f, r in zip(face, rows)]
    assert math.isclose(float(face[0] @ face[1]), -1, abs_tol=1e-3)
    assert (np.array(rows[0]["pos"]) - rows[1]["pos"])[:2] @ face[0][:2] > 0      # each stands on its own side


def test_a_kits_plane_stands_only_where_its_wall_holds_it(tmp_path):
    import numpy as np
    (tmp_path / "occlusion.json").write_text(json.dumps({"planes": [
        {"inside": "Hall", "at": [0, 0, 500], "wide": 400, "high": 400, "along": "y"},
        {"inside": "Yard", "at": [9000, 0, 500], "wide": 400, "high": 400, "along": "x"}]}))
    lo, hi = np.array([-300., -300, 0]), np.array([300., 300, 1000])       # one closed box round the first alone
    c = np.array([[(lo, hi)[i >> k & 1][k] for k in range(3)] for i in range(8)])
    quads = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
    tris = np.array([t for a, b, d, e in quads for t in ((c[a], c[b], c[d]), (c[a], c[d], c[e]))])
    rows, bad = K.planes(tmp_path, "tsonac", None, tris)
    assert len(rows) == 1 and rows[0]["why"].endswith("Hall") and len(bad) == 1
    assert rows[0]["primitive"]["bounds"] == [200.0, 1.0, 200.0]


def test_a_body_in_the_open_of_a_kits_joined_piece_stands_free(monkeypatch):
    import numpy as np

    from tools.places import seat
    from tools.places.draft import doors
    wall = np.array([[[0, 0, 0], [400, 0, 0], [400, 0, 300]], [[0, 0, 0], [400, 0, 300], [0, 0, 300]]], float)
    monkeypatch.setattr(seat, "_collision_tris", lambda m: wall)
    ref = {"model": "a.nif", "pos": [1000, 1000, 50], "rot": [0, 0, 0], "scale": 1.0}
    assert doors.body_free(ref, [1200, 1100, 50]) and not doors.body_free(ref, [1200, 1005, 50])


def test_a_guards_patrol_points_guard_a_threshold():
    from tools.places import approach
    assert approach.patrol_stops([{"patrol": {"points": [[1, 2, 3]]}, "routine": []}], []) == [[1, 2, 3]]


def test_the_countrys_own_plants_are_no_overlap_and_ask_no_light(monkeypatch):
    from tools.newworld.place.openpad import BANKS
    from tools.places import check
    from tools.places.draft import lights
    a, b, c = ({"id": i, "space": "exterior", "pos": [0, 0, 0], **x} for i, x in (("a", {"layout": BANKS}), ("b", {"layout": BANKS}), ("c", {})))
    monkeypatch.setattr(check, "overlap_pairs", lambda things, states=None: [(a, b), (a, c)])
    assert [x for x in check.overlap_lines([a, b, c], []) if "stands inside" in x] == ["a stands inside c"]
    glow = {"id": "g", "base": "King of the Murkmire.esp:046142", "kind": "plant", "layer": "place", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0}
    assert lights.station_lights("p", [glow], {}) and not lights.station_lights("p", [{**glow, "layout": BANKS}], {})


def test_a_kits_skirt_behind_its_terrace_wall_is_held(monkeypatch):
    from tools.places import footing

    class Wall:
        def at(self, x, y, f):
            return (0.0 if f == "under" else 400.0) if x >= 100 else None
    assert footing._seamed(52, 0, 333, [("w", Wall())]) == "w" and footing._seamed(-60, 0, 333, [("w", Wall())]) is None


def test_a_kits_foot_under_paving_on_every_side_is_hidden_and_one_at_an_open_edge_is_not(monkeypatch):
    from tools.places import footing
    floors = {"terrace": lambda x, y: 368.0 if y < 10 else None, "house": lambda x, y: 368.0 if y > -10 else None}

    def below(x, y, z, posed):
        got = [f(x, y) for _i, f in posed if f(x, y) is not None and f(x, y) <= z]
        return (max(got), "it") if got else (None, None)
    monkeypatch.setattr(footing, "_below", below)
    house, terrace = ("house", floors["house"]), ("terrace", floors["terrace"])
    assert footing._paved(0, 0, 333, house, [terrace])
    assert not footing._paved(0, 0, 333, house, [])            # over the open beyond its own edge
    assert not footing._paved(0, 100, 333, house, [terrace])   # under its own floor alone
    assert not footing._paved(0, 0, 200, house, [terrace])     # far under the paving


def test_a_stalls_hours_run_from_its_first_stop_to_its_last():
    from tools.places import people
    day = [{"start": 7, "hours": 5, "kind": "work"}, {"start": 12, "hours": 1, "kind": "eat"}, {"start": 13, "hours": 6, "kind": "work"}]
    assert people.vendor_hours(day) == (7, 19)


def test_a_flame_under_an_ovens_dome_is_its_coals():
    from tools.places import kit_fires as F
    f = {"id": "c", "kind": "cook", "at": [0, 0, 0], "width": .9, "why": "dark"}
    assert F.rows([{**f, "fixture": "ARGTsoInOven130"}], "p", "R")[0]["base"] == F.KINDS["coals"]["flame"]
    assert F.rows([f], "p", "R")[0]["base"] == F.KINDS["cook"]["flame"]


def test_a_city_built_to_a_programme_is_not_held_to_skyrims_count(monkeypatch, tmp_path):
    from tools.places import populations as P
    m = P.Measure("p", next(iter(P.RULES)) if not isinstance(P.RULES, dict) else next(r for r in P.RULES.values() if r.per_interior), 200, 0, 90, 80.0)
    monkeypatch.setattr(P, "PROGRAMMES", tmp_path)
    assert P.place_faults(m)
    (tmp_path / "p.json").write_text("{}")
    assert not P.place_faults(m)


def test_a_split_days_two_markers_on_one_spot_are_one_stall():
    from tools.places import check
    def dump(second):
        return {"factions": [{"fk": "f", "edid": "v", "vendor": True, "plvd": {"ref": "b"}, "vendor_hours": [7, 19], "buys_stolen": True}],
                "packages": [{"fk": "p", "hour": 7, "minutes": 300, "location": "a"}], "cells": [],
                "refs": [{"fk": "a", "space": "exterior", "pos": [1, 2, 3]}, {"fk": "b", "space": "exterior", "pos": second}]}
    folk = [{"faction_keys": ["f"], "packages": ["p"]}]
    assert not check.vendor_day_problems(dump([1, 2, 3]), folk)
    assert any("its trader's package is at" in b for b in check.vendor_day_problems(dump([900, 2, 3]), folk))


def test_a_thing_in_the_open_of_a_kits_hall_stands_in_no_wall(monkeypatch):
    from tools.places import check
    from tools.places.draft import doors
    a = {"id": "a", "space": "exterior", "pos": [0, 0, 0], "kind": "furniture"}
    b = {"id": "b", "space": "exterior", "pos": [0, 0, 0], "kind": "building", "kit": {"id": "k"}}
    monkeypatch.setattr(check, "overlap_pairs", lambda things, states=None: [(a, b)])
    for free in (True, False):
        monkeypatch.setattr(doors, "body_free", lambda ref, at, free=free: free)
        assert any("a stands inside b" in x for x in check.overlap_lines([a, b], [])) is not free


def test_an_export_is_deleted_only_once_ours_hold_every_file(tmp_path, monkeypatch):
    """Two exports of one city stood at 2.8 GB on a full disk, days after they were taken in."""
    import pytest

    from tools.places import kit_intake as K
    monkeypatch.setattr(K, "DERIVED", tmp_path / "derived")
    ours, export = tmp_path / "derived/argonia-gideon/meshes", tmp_path / "export"
    (export / "Data/meshes").mkdir(parents=True)
    ours.mkdir(parents=True)
    (export / "placements.json").write_text("[]")
    for n in "ab":
        (export / f"Data/meshes/{n}.nif").write_bytes(b"1234")
    (ours / "a.nif").write_bytes(b"1")
    with pytest.raises(SystemExit):
        K.clear(export, "gideon")
    assert (export / "Data/meshes/a.nif").exists()
    (ours / "b.nif").write_bytes(b"1")
    assert K.clear(export, "gideon") == 8 and not (export / "Data").exists() and (export / "placements.json").exists()


def test_a_kit_rooms_wall_behind_a_bed_is_no_overlap(monkeypatch):
    from tools.places import check
    wall = {"id": "w", "space": "R", "pos": [0, 0, 0], "kind": "static", "kit": {"room": "R"}}
    bed = {"id": "b", "space": "R", "pos": [0, 0, 0], "kind": "furniture"}
    monkeypatch.setattr(check, "overlap_pairs", lambda things, states=None: [(wall, bed)])
    assert not [x for x in check.overlap_lines([wall, bed], []) if "stands inside" in x]
    monkeypatch.setattr(check, "overlap_pairs", lambda things, states=None: [({**bed, "id": "c"}, bed)])
    assert [x for x in check.overlap_lines([wall, bed], []) if "c stands inside b" in x]


def test_a_torchbugs_landing_holds_no_ground(monkeypatch):
    from tools.places import check
    hit = type("I", (), {"at": lambda self, sp, p: ("n", 3)})()
    monkeypatch.setattr(check, "nav_index", lambda ctx: hit)
    ref = {"id": "x/landing/1", "space": "exterior", "pos": [0, 0, 0], "kind": "marker", "base": check.B.LANDING_MARKER}
    got = lambda base: check.held_triangles({"plan": {"refs": [{**ref, "base": base}]}}, {"n": 1})   # noqa: E731
    assert not got(check.B.LANDING_MARKER) and got("Skyrim.esm:000034") == {"n": {3: "marker x/landing/1 at [0, 0]"}}


def test_a_kit_row_taken_again_keeps_its_keepers_key_and_its_glass_glow_by_night():
    from tools.places.kit_intake import taken_again
    there = [{"id": "g", "base": "B", "kit": {}, "key": {"name": "Store Key"}, "emittance": "E"}, {"id": "h", "base": "B", "kit": {}, "emittance": "E"}]
    rows, _, _ = taken_again(there, [{"id": "g", "base": "B", "kit": {}}, {"id": "h", "base": "C", "kit": {}}])
    assert rows[0]["key"]["name"] == "Store Key" and rows[0]["emittance"] == "E" and "emittance" not in rows[1]


def test_a_rooms_furnishing_stays_when_its_shell_is_taken_again():
    from tools.places import kit_intake as K
    there = [{"id": "w1", "kit": {"room": "R"}, "pos": [0, 0, 0]}, {"id": "w2", "kit": {"room": "R"}}, {"id": "LAY1", "layout": "R"},
             {"id": "LAY2", "layout": "R", "kit": {"plant": "foot1", "in": "joint"}}]
    rows, _, gone = K.taken_again(there, [{"id": "w1", "kit": {"room": "R"}, "pos": [0, 0, 5]}, {"id": "w3", "kit": {"room": "R"}}])
    assert {r["id"] for r in rows} == {"w1", "w3", "LAY1", "LAY2"} and gone == 1 and next(r for r in rows if r["id"] == "w1")["pos"] == [0, 0, 5]
    import inspect
    assert "taken_again(there" in inspect.getsource(K.rooms_paired)


def test_a_model_changed_where_it_stands_has_its_bounds_read_again(tmp_path, monkeypatch):
    import json

    from tools.navmesh import nif_bounds
    from tools.places import kit_intake as K
    monkeypatch.setattr(K, "DERIVED", tmp_path)
    monkeypatch.setattr(nif_bounds, "bounds", lambda b: {"lo": [-1.5, 0, 0], "hi": [1.5, 2, 3]})
    (tmp_path / "argonia-gideon/meshes/Argonia/Gideon").mkdir(parents=True)
    (tmp_path / "argonia-gideon/meshes/Argonia/Gideon/A.nif").write_bytes(b"x")
    f = tmp_path / "t.json"
    row = {"kit": "A", "namespace": "gideon", "model": "Argonia/Gideon/A.nif", "bounds": [[0, 0, 0], [1, 1, 1]]}
    f.write_text(json.dumps({"k": row, "o": {**row, "kit": "B"}}))
    assert K.measured("gideon", {"A"}, f) == 1
    got = json.loads(f.read_text())
    assert got["k"]["bounds"] == [[-2, 0, 0], [2, 2, 3]] and got["o"]["bounds"] == row["bounds"]


def test_a_piece_not_taken_yet_leaves_our_model_of_it_as_it_is(tmp_path, monkeypatch):
    """A hand-over's waiting pieces were once left out by copying ours into its folder, solids for models: 65 walls and
    towers had nothing to see."""
    from tools.places import kit_intake as K
    monkeypatch.setattr(K, "DERIVED", tmp_path / "derived")
    monkeypatch.setattr(K, "remade", lambda d: None)
    monkeypatch.setattr(K, "measured", lambda *a: 0)
    new, ours = tmp_path / "x/Data/meshes/Argonia/Gideon", tmp_path / "derived/argonia-gideon/meshes/Argonia/Gideon"
    for d, b in ((new, b"new"), (ours, b"ours")):
        (d / "solids").mkdir(parents=True)
        for f in ("ARGGidArch.nif", "ARGGidArch_0a1b2c3d4_lod_0.nif", "solids/ARGGidArch.nif", "ARGGidArchway.nif"):
            (d / f).write_bytes(b)
    K.data(tmp_path / "x", "gideon", ("Arch",))
    assert {f.name for f in ours.rglob("*.nif") if f.read_bytes() == b"new"} == {"ARGGidArchway.nif"}


def test_a_hand_over_with_a_part_no_stranger_has_read_is_refused(tmp_path, capsys, monkeypatch):
    """Fort Thornmoth was handed over on its counts, its bare walls in no picture anybody had read."""
    draft = tmp_path / "cities" / "x" / "draft"
    draft.mkdir(parents=True)
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "register.py").write_text("")
    assert "merge the kit" in K.unseen_by_a_stranger(draft)[0]
    (tmp_path / "tools" / "handover.py").write_text("print('in no picture: fort'); raise SystemExit(1)")
    assert K.unseen_by_a_stranger(draft) == ["in no picture: fort"]
    monkeypatch.setattr(K, "DERIVED", tmp_path / "derived")
    assert K._main(["data", str(draft), "--namespace", "x"]) == 1 and "fort" in capsys.readouterr().out


def test_a_staged_outside_is_judged_by_the_readings_of_the_draft_it_was_staged_from(tmp_path):
    root = tmp_path / "kit"
    for city, one in (("x", "a"), ("y", "b")):
        (root / "cities" / city / "draft").mkdir(parents=True)
        (root / "cities" / city / "draft" / "refs.jsonl").write_text(json.dumps({"id": one, "key": "Wall", "pos": [0, 0, 0], "turn": 0}) + "\n")
    (root / "tools").mkdir()
    (root / "tools" / "register.py").write_text("")
    (root / "tools" / "handover.py").write_text("import sys; print(sys.argv[2]); raise SystemExit(1)")
    (root / "work" / "X" / "Data").mkdir(parents=True)
    staged = tmp_path / "elsewhere"
    staged.mkdir()
    (staged / "Data").symlink_to(root / "work" / "X" / "Data")
    (staged / "refs.jsonl").write_text((root / "cities" / "x" / "draft" / "refs.jsonl").read_text())
    assert K.unseen_by_a_stranger(staged) == [str(root / "cities" / "x" / "draft")]


def test_an_opening_with_no_leaf_stands_from_the_door_list_and_its_room_in_the_outsides_words_is_read(tmp_path):
    """Teel-Fen's room of hands: a dark gap between two roots is no piece of the building, and its room's record is
    written as the outside's placements are."""
    (tmp_path / "refs.jsonl").write_text(json.dumps({"id": "a", "key": "Mouth", "section": "T", "pos": [70, 0, 0], "turn": 0, "scale": 1}) + "\n")
    gap = {"id": "t/gap", "slot": "Room", "key": "Gap", "pos": [70, 21, 0], "turn": 0.5, "leaf": False, "partner": "t/in"}
    (tmp_path / "interactions.json").write_text(json.dumps([gap, {**gap, "id": "t/door", "key": "Door", "leaf": True}]))
    assert [(r["id"], r["section"], r["rz"]) for r in K.kit_refs(tmp_path)] == [("a", "T", 0), ("t/gap", "T", 0.5)]
    (tmp_path / "room.json").write_text(json.dumps({"refs": [{"id": "w", "key": "Wall", "pos": [1, 0, 0], "turn": 0, "scale": 1}],
                                                    "doors": [{"id": "t/in", "slot": "Room", "key": "Gap", "position": [0, 0, 0], "turn": 3.1416}]}))
    rec, placed = K.room_files(tmp_path)
    assert rec["doors"][0]["slot"] == "t/in"
    assert [(p["mesh"], p["type"], p["position"][0], p["yaw"]) for p in placed] == [("Wall", "STAT", 70, 0), ("Gap", "DOOR", 0, 3.1416)]
    (tmp_path / "Data/meshes/Argonia/TeelFen").mkdir(parents=True)
    assert K.models_folder(tmp_path, "teelfen").name == "TeelFen"


def test_a_room_whose_record_holds_its_shell_and_furniture_in_metres_gives_the_shell_alone(tmp_path):
    """Fort Thornmoth's rooms: the furniture is placed by the furnishing, and a cell's inner opening is left as an opening."""
    row = {"type": "STAT", "slot": None, "position": [1, 0, 2], "yaw": 0.5, "scale": 1}
    (tmp_path / "room.json").write_text(json.dumps({"turns": "radians, metres", "doors": [{"slot": "in"}], "refs": [
        {**row, "mesh": "Wall"}, {**row, "mesh": "Bed", "thing": "bed-1"}, {**row, "mesh": "Leaf", "type": "DOOR", "slot": "in"},
        {**row, "mesh": "CellGate", "type": "DOOR", "slot": "gate-0"}]}))
    placed = K.room_files(tmp_path)[1]
    assert [(p["mesh"], p["position"]) for p in placed] == [("Wall", [70, 0, 140]), ("Leaf", [70, 0, 140])]


def test_a_small_place_with_no_occlusion_planes_hands_over_a_bare_list(tmp_path):
    (tmp_path / "occlusion.json").write_text("[]")
    assert K.planes(tmp_path, "p", None) == ([], [])


def test_an_export_without_the_sheets_its_models_name_is_not_taken_in(tmp_path):
    from tools.places import kit_intake as ki
    data, dest = tmp_path / "Data", tmp_path / "ours"
    (data / "meshes/Argonia/X").mkdir(parents=True)
    (data / "meshes/Argonia/X/a.nif").write_bytes(b"\x00textures\\Argonia\\Roots\\Bark.dds\x00textures\\cubemaps\\e.dds\x00textures\\Argonia\\Roots\\Bark_n.dds")
    assert ki.unpainted(data, dest) == ["textures/argonia/roots/bark.dds", "textures/argonia/roots/bark_n.dds"]
    (data / "textures/Argonia/Roots").mkdir(parents=True)
    (data / "textures/Argonia/Roots/Bark.dds").write_bytes(b"")
    (dest / "textures/Argonia/Roots").mkdir(parents=True)
    (dest / "textures/Argonia/Roots/bark_n.dds").write_bytes(b"")
    assert ki.unpainted(data, dest) == []


def test_a_small_places_room_hangs_its_doors_as_its_own_rows_say(tmp_path, monkeypatch):
    """Ysan's drowned hall: the room's rows stand in its record, its doors are matched to ours by model and place, each
    leaf hangs where its own row says, the lid has a model of its own inside, and the step out is the kit's (the last
    arch opens to its leaf's +y, where a step worked out from the leaf would stand inside the stone). A leaf between two
    parts of the one room (Coldbrine's walled gallery) leads nowhere else and has no pair."""
    ext, room, exp = tmp_path / "newworld/places/p/spaces/exterior", tmp_path / "e/rooms/Hall", tmp_path / "e"
    ext.mkdir(parents=True), room.mkdir(parents=True)
    (ext / "refs.jsonl").write_text(json.dumps({"id": "p.A", "base": "o:1", "kind": "door", "pos": [100.0, 0.0, 5.0], "rot": [0, 0, 0],
                                                "kit": {"id": "p/hash"}}) + "\n")
    (exp / "interactions.json").write_text(json.dumps([{"id": "p/lid", "slot": "Hall", "key": "LidOut", "partner": "p/in", "pos": [100.0, 0.0, 5.0],
                                                        "middle": [100.0, 0.0, 5.0], "arrival": [100.0, 84.0, 5.0]},
                                                       {"id": "p/in", "slot": "p/in", "key": "LidIn", "room": "rooms/Hall", "partner": "p/lid", "pos": [0, 0, 0]}]))
    (room / "room.json").write_text(json.dumps({"shell": "Hall", "title": "Hall", "doors": [
        {"slot": "p/in", "base": "LidIn", "position": [0, 0, 1, 3.1416], "arrival": [0, -1, 1, 3.1416]},
        {"slot": "p/between", "leaves": 1, "partner": "", "position": [5, 0, 0, 0], "arrival": [5, 1, 0, 0]}],
        "refs": [{"mesh": "LidIn", "type": "DOOR", "slot": "p/in", "position": [-42.0, 9.0, 70.0], "yaw": 0.0, "scale": 1},
                 {"mesh": "LidIn", "type": "DOOR", "slot": "p/between", "position": [350.0, 0.0, 0.0], "yaw": 1.0, "scale": 1}]}))
    b = [[-2, -10, 0], [84, 7, 121]]
    table = {"o:1": {"kit": "LidOut", "namespace": "n", "bounds": b}, "o:2": {"kit": "LidIn", "namespace": "n", "bounds": b}}
    monkeypatch.setattr(K, "ROOT", tmp_path)
    monkeypatch.setattr(K, "data", lambda *a, **k: None)
    monkeypatch.setattr(K, "load", lambda *a, **k: table)
    monkeypatch.setattr(K, "room_statics", lambda *a, **k: table)
    monkeypatch.setattr(K, "room_atlas", lambda *a, **k: [])
    K.rooms_paired(exp, exp, "p", ["Hall"], {"*": {"copy_of": "x/y"}}, "n")
    door, between = sorted(map(json.loads, (tmp_path / "newworld/places/p/spaces/Hall/refs.jsonl").read_text().splitlines()), key=lambda r: r["pos"])
    assert (between["kind"], between["pos"], between["rot"]) == ("door", [350.0, 0.0, 0.0], [0, 0, 1.0]) and "door" not in between
    assert (door["base"], door["pos"], door["rot"]) == ("o:2", [-42.0, 9.0, 70.0], [0, 0, 0.0])
    assert door["door"]["to_ref"] == "p.A" and door["door"]["to_pos"] == [100.0, 84.0, 5.0] and door["door"]["to_rot"] == [0, 0, 0.0]


def test_a_room_wears_the_leaf_its_maker_made_for_the_inside(tmp_path, monkeypatch):
    """Thorn: a street leaf's back is left out, since nobody sees it from the street, and the stone market's is 3.4 m wide
    outside and 2.2 m in the room."""
    ext, room, exp = tmp_path / "newworld/places/p/spaces/exterior", tmp_path / "e/rooms/Hall", tmp_path / "e"
    ext.mkdir(parents=True), room.mkdir(parents=True)
    (ext / "refs.jsonl").write_text(json.dumps({"id": "p.A", "base": "o:1", "kind": "door", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0],
                                                "kit": {"id": "leaf", "slot": "Hall.0"}}) + "\n")
    (exp / "interactions.json").write_text(json.dumps([{"id": "leaf", "slot": "Hall.0", "key": "Great", "pos": [0, 0, 0]}]))
    (room / "room.json").write_text(json.dumps({"shell": "Hall", "title": "Hall", "turns": "radians, metres", "doors": [
        {"slot": "Hall.0", "position": [2, 0, 0, 0], "arrival": [2, 1, 0, 0]}],
        "refs": [{"mesh": "Inside", "type": "DOOR", "slot": "Hall.0", "position": [2, 0.1, 0], "yaw": 0.0, "scale": 1}]}))
    table = {"o:1": {"kit": "Great", "namespace": "n", "bounds": [[-119, 0, 0], [119, 7, 273]]},
             "o:2": {"kit": "Inside", "namespace": "n", "bounds": [[-77, 0, 0], [77, 7, 210]]}}
    monkeypatch.setattr(K, "ROOT", tmp_path)
    monkeypatch.setattr(K, "data", lambda *a, **k: None)
    monkeypatch.setattr(K, "load", lambda *a, **k: table)
    monkeypatch.setattr(K, "room_statics", lambda *a, **k: table)
    monkeypatch.setattr(K, "room_atlas", lambda *a, **k: [])
    K.rooms_paired(exp, exp, "p", ["Hall"], {"*": {"copy_of": "x/y"}}, "n")
    door = json.loads((tmp_path / "newworld/places/p/spaces/Hall/refs.jsonl").read_text())
    assert (door["base"], door["pos"], door["door"]["to_ref"]) == ("o:2", [140.0, 7.0, 0.0], "p.A")


def test_a_bed_the_placer_set_in_a_tent_stands_inside_nothing_and_a_loose_thing_does():
    from tools.places import check
    tent = {"id": "p.TENT", "kind": "static", "space": "exterior", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1, "bounds": [-200, -200, 0, 200, 200, 250]}
    bed = {"id": "LAY1PLACE", "kind": "furniture", "space": "exterior", "pos": [20, 0, 10], "rot": [0, 0, 0], "scale": 1, "bounds": [-30, -70, 0, 30, 70, 66]}
    assert not check.overlap_lines([tent, {**bed, "layout": "Mason"}], [])
    assert check.overlap_lines([tent, bed], [])


def test_a_model_made_again_has_its_rooms_atlas_made_again(tmp_path, monkeypatch):
    """Tsonac: 198 models got solid shelves, and the placing run still read the old solids. Gideon: its rooms were exported again with other benches, and
    casks stood through them, because a room of the kit's own bake was passed over."""
    import os
    meshes = tmp_path / "d/argonia-n/meshes/Argonia/N"
    meshes.mkdir(parents=True)
    for m in ("Shelf", "Floor", "ARGNnnHall"):
        (meshes / f"{m}.nif").write_bytes(b"")
    monkeypatch.setattr(K, "DERIVED", tmp_path / "d")
    for room, m in (("Old", "Shelf"), ("New", "Floor"), ("Baked", "Hall")):
        a = tmp_path / "kit/work/N/atlas/rooms" / room / "atlas"
        a.mkdir(parents=True)
        (a / "city.json").write_text(json.dumps({"pieces": {m: {"0": [["oak", 0, 3]]}, **({"Gone": {"0": [["oak", 96, 3]], "hulls": [1]}} if room == "Baked" else {})},
                                                 "layout": [[m, 1.0, 2.0, 0.5, -1.5, room, 1.0, 1.0, 1.2]], "surfaces": {"x": 1} if room == "Baked" else {}}))
        (a / "city0.bin").write_bytes(b"a" * 96 + b"b" * 96)
        t = 0 if room != "New" else (meshes / "Floor.nif").stat().st_ctime + 60
        os.utime(a / "city0.bin", (t, t))
    real, asked = K.packed, []
    monkeypatch.setattr(K, "packed", lambda models, city, old: asked.append(sorted(q.name for q in models.values())) or real({}, city, old))
    assert K.atlases_again("n", tmp_path / "kit") == ["Baked", "Old"]
    assert asked == [["ARGNnnHall.nif"], ["Shelf.nif"]]
    a = tmp_path / "kit/work/N/atlas/rooms/Baked/atlas"
    city = json.loads((a / "city.json").read_text())
    assert city["layout"][0][-1] == 1.2 and city["surfaces"]                       # every piece stands as it stood
    assert city["pieces"]["Gone"] == {"0": [["oak", 96, 3]], "hulls": [1]}         # a piece with no model here is carried over
    assert (a / "city0.bin").read_bytes() == b"a" * 96 + b"b" * 96
    assert K.atlases_again("n", tmp_path / "kit") == []


def test_every_way_in_asks_for_the_sheets(tmp_path, monkeypatch):
    """A place's models, a room's and a road's are all stopped by a sheet nobody painted (Gideon's leaf cards, the roads' silt)."""
    import inspect

    from tools.newworld import roadkit
    from tools.places import kit_intake as ki
    (tmp_path / "x/Data/meshes").mkdir(parents=True)
    (tmp_path / "x/Data/meshes/a.nif").write_bytes(b"textures\\Argonia\\Gideon\\leafcards.dds")
    monkeypatch.setattr(ki, "DERIVED", tmp_path)
    with pytest.raises(SystemExit, match="leafcards"):
        ki.painted(tmp_path / "x/Data")
    for way in (ki.data, ki._main, roadkit.lay):
        assert "painted(" in inspect.getsource(way)


def test_a_dark_passage_opens_to_the_side_its_kit_arrives_on():
    from tools.places.kit_intake import open_side
    turn = 1.0989
    assert open_side(turn + math.pi, (0, 0), (100, 17)) == pytest.approx(turn + 2 * math.pi)     # no leaf: its +y is open
    assert open_side(turn + math.pi, (0, 0), (-100, -17)) == turn + math.pi                      # a leaf: its -y


def test_a_placed_model_that_asks_for_a_sheet_nobody_holds_is_named(tmp_path, monkeypatch):
    """The draft check's rule: a model of ours that names a sheet of our own which no folder of made models holds is
    drawn purple by the game; a sheet of a mod's own family is the mod's to bring."""
    kit = tmp_path / "argonia-gideon"
    (kit / "meshes/Argonia/Gideon").mkdir(parents=True), (kit / "textures/Argonia/Gideon").mkdir(parents=True)
    (kit / "meshes/Argonia/Gideon/A.nif").write_bytes(b"textures\\Argonia\\Gideon\\leafcards.dds\0textures\\argonia\\eggs\\blue.dds")
    monkeypatch.setattr(K, "DERIVED", tmp_path)
    monkeypatch.setattr(K, "load", lambda *a, **k: {"o:1": {"namespace": "gideon", "kit": "A", "model": "Argonia/Gideon/A.nif"}})
    from tools.kits.economy import blocks
    monkeypatch.setattr(blocks, "DERIVED", tmp_path)
    (bad,) = K.unpictured([{"base": "o:1"}])
    assert "leafcards.dds" in bad
    (kit / "textures/Argonia/Gideon/leafcards.dds").write_bytes(b"")
    assert K.unpictured([{"base": "o:1"}]) == []


def test_a_cells_gate_is_hung_shut_and_an_inner_opening_stays_open(tmp_path):
    rec = {"shell": "Bond", "turns": "metres", "doors": [{"slot": "Bond.door"}], "refs": [
        {"mesh": "Leaf", "type": "DOOR", "slot": "Bond.door", "position": [0, 1, 0], "yaw": 0},
        {"mesh": "Leaf", "type": "DOOR", "slot": "Bond.inner", "position": [0, 2, 0], "yaw": 0},
        {"mesh": "CellGate", "type": "DOOR", "slot": "Bond.gate-0", "position": [2, 0, 0], "yaw": 3.14159}]}
    (tmp_path / "room.json").write_text(json.dumps(rec))
    rec, placed = K.room_files(tmp_path)
    assert [p["slot"] for p in placed] == ["Bond.door", "Bond.gate-0"]
    row, = K.gates(rec, placed, {"CellGate": "base", "Leaf": "other"}, "fort", "Bond")
    assert row["base"] == "base" and row["pos"] == [140.0, 0.0, 0.0] and row["lock"]["level"] == "Adept" and "door" not in row


def test_a_place_is_posed_once_for_every_door_and_only_what_stands_by_one_stays(monkeypatch):
    import numpy as np

    from tools.places.draft import doors as D
    asked = []

    def pose(r, base):
        asked.append(r["id"])
        return None if r["id"] == "none" else (np.array([[r["x"], 0.0, 0.0], [r["x"] + 100, 0.0, 0.0]]), None)
    monkeypatch.setattr(D, "_pose_pts", pose)
    rows = [{"id": i, "base": "b", "x": x} for i, x in (("near", 450), ("far", 5000), ("none", 0), ("both", -40))]
    got = K.standing_by(rows, {}, [[0, 0, 0], [100, 0, 0], [9000, 0, 0]], 500)
    assert [[r["id"] for r, _ in g] for g in got] == [["near", "both"], ["near", "both"], []]
    assert asked == ["near", "far", "none", "both"] and got[0][0][1] is got[1][0][1]


def test_a_rooms_door_taken_again_keeps_its_lock_its_key_and_what_the_lock_needs():
    """Coldbrine's shed and gallery stood unlocked after a second intake: their keys opened nothing."""
    from tools.places.kit_intake import taken_again
    new = {"id": "d", "kind": "door", "pos": [0, 0, 0], "flags": [], "kit": {"slot": "s"}, "door": {"to_ref": "x"}}
    there = [{**new, "flags": ["persistent"], "lock": {"level": "Novice"}, "key": {"name": "Shed Key"}, "door": {"to_ref": "o"}}]
    got = taken_again(there, [new])[0][0]
    assert got["lock"] == {"level": "Novice"} and got["key"] and got["flags"] == ["persistent"] and got["door"] == {"to_ref": "o"}
    assert taken_again([], [new])[0][0]["flags"] == []
