"""A walk's corridor read on the land the place build writes (tools/places/draft/walkclear.py)."""
import json

import numpy as np

from tools.places.draft import walkclear as wc


def test_corridor_is_every_land_vertex_within_half_plus_reach():
    V = wc.corridor([[0.0, 0.0], [1280.0, 0.0]], 64.0, reach=74.0)
    assert len(V) and (np.abs(V[:, 1]) <= 138).all() and (V % 128 == 0).all()
    assert {round(y) for y in V[:, 1]} == {-128, 0, 128}


def _plan(tmp_path, grassy_on_line: float):
    out = tmp_path / "out"
    shard = out / "shards" / "p"
    shard.mkdir(parents=True)
    # cell (0, 0) quadrant 0: a grassless base, a grassy layer of the given weight on the walk's row (y = 0)
    alpha = [[i, grassy_on_line] for i in range(17)]
    land = [{"x": 0, "y": 0, "quads": [{"quadrant": 0, "base": "W:1", "layers": [{"texture": "W:2", "alpha": alpha}]}]}]
    (shard / "plan.json").write_text(json.dumps({"land": land}))
    t = out / "bundles" / "ground.p" / "spaces" / "exterior"
    t.mkdir(parents=True)
    (t / "terrain.json").write_text(json.dumps({"ltex": {"W:1": {"edid": "ANW_Ground_verge", "grasses": []},
                                                         "W:2": {"edid": "ANW_Ground_moss", "grasses": [{"key": "g"}]}}}))
    plug = tmp_path / "plugin"
    (plug / "tex").mkdir(parents=True)
    (plug / "land").mkdir()
    (plug / "tex/manifest.json").write_text(json.dumps({"max_layers": 6, "quad_bytes": 1 + 6 + 5 * 289, "key": "k"}))
    (plug / "land/manifest.json").write_text(json.dumps({"grid": {"cx0": 0, "cells_x": 1}}))
    (plug / "tex/materials.json").write_text(json.dumps([{"id": "verge", "grass": []}]))
    return out, plug


def test_any_grassy_weight_on_the_zero_set_is_a_fault_and_a_bare_vertex_is_not(tmp_path):
    out, plug = _plan(tmp_path, 0.004)        # one byte's worth: the game grows reeds at full density there
    g = wc.Ground("p", out, plug)
    G, why = g.grass_at([(2, 0), (2, 4)])
    assert abs(G[0] - 0.004) < 1e-9 and G[1] == 0 and why[0] == "ANW_Ground_moss"
    out2, plug2 = _plan(tmp_path / "b", 0.0)
    assert wc.Ground("p", out2, plug2).grass_at([(2, 0)])[0][0] == 0


def test_the_zero_set_is_the_corridor_and_every_vertex_of_a_triangle_it_touches():
    Z = wc.zero_vertices([{"points": [[0.0, 0.0], [1280.0, 0.0]], "half": 64.0}])
    assert (5, 1) in Z and (5, -1) in Z            # the corridor: within half + reach
    assert (5, 2) in Z and (6, -2) in Z            # a triangle shared with it: north, and the SE diagonal
    assert (5, 3) not in Z


def test_a_trodden_yard_painted_grassless_is_in_the_zero_set():
    rows = [{"id": "paint.0001", "texture": "W:1", "brush": "hard", "size": 300, "softness": 0, "strength": 1,
             "polygon": [[1000, 1000], [1600, 1000], [1600, 1600], [1000, 1600]], "by": "agent"}]
    Z = wc.zero_vertices([], rows, lambda k: k == "W:1")
    assert (10, 10) in Z and (8, 9) in Z           # inside, and a ring vertex beyond its edge
    assert not wc.zero_vertices([], rows, lambda k: False)


def test_a_doorstep_runs_from_each_outside_load_door_to_where_one_steps_out(tmp_path):
    p = tmp_path / "p"
    (p / "spaces" / "exterior").mkdir(parents=True)
    (p / "spaces" / "Hut").mkdir()
    ext = [{"id": "p.D1", "kind": "door", "pos": [1000.0, 1000.0, 0.0], "door": {"to_space": "Hut", "to_ref": "p.R1"}},
           {"id": "p.D2", "kind": "door", "pos": [3000.0, 1000.0, 0.0],
            "door": {"to_space": "Hut", "to_ref": "p.R2", "arrival": [3000.0, 1300.0, 0.0]}},
           {"id": "p.POST", "kind": "static", "pos": [0.0, 0.0, 0.0]}]
    hut = [{"id": "p.R1", "kind": "door", "pos": [0, 0, 0],
            "door": {"to_space": "exterior", "to_ref": "p.D1", "to_pos": [1000.0, 1250.0, 0.0]}}]
    (p / "spaces" / "exterior" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in ext))
    (p / "spaces" / "Hut" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in hut))
    got = {w["id"]: w for w in wc.doorsteps(p)}
    assert set(got) == {"doorstep p.D1", "doorstep p.D2"}
    assert got["doorstep p.D1"]["points"] == [[1000.0, 1000.0], [1000.0, 1250.0]]   # the room door's way out
    assert got["doorstep p.D2"]["points"][1] == [3000.0, 1300.0]                    # the door's own arrival wins
    Z = wc.zero_vertices([got["doorstep p.D1"]])
    assert (8, 9) in Z and (8, 8) in Z    # the porch floor between the door and its step out is bare


def test_an_outside_quest_thing_has_bare_ground_under_and_around_it(tmp_path):
    pdir = tmp_path / "p"
    pdir.mkdir()
    rows = [{"ref": "thing.note", "space": "exterior", "pos": [1000.0, 2000.0, 50.0]},
            {"ref": "npc.taker", "space": "exterior", "pos": [0.0, 0.0, 0.0]},
            {"ref": "thing.ledger", "space": "room-a", "pos": [0.0, 0.0, 0.0]}]
    (pdir / "quests.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    got = wc.quest_things(pdir)
    assert [g["id"] for g in got] == ["quest thing thing.note"]
    Z = wc.zero_vertices(got)
    assert (round(1000 / 128), round(2000 / 128)) in Z and len(Z) >= 4


def test_a_later_listed_quest_thing_is_reported_not_failed(tmp_path, monkeypatch):
    (tmp_path / wc.QUEST_THINGS_LATER).write_text(json.dumps({"rows": ["p|quest thing thing.a"]}))
    monkeypatch.setattr(wc, "place_report", lambda *a, **k: {"walks": [
        {"id": "quest thing thing.a", "grassy": 1, "vertices": 4, "worst": 1.0, "at": [0, 0], "grown_by": "g"},
        {"id": "quest thing thing.b", "grassy": 1, "vertices": 4, "worst": 1.0, "at": [0, 0], "grown_by": "g"}]})
    got = wc.place_faults("p", places=tmp_path)
    assert len(got) == 1 and "thing.b" in got[0]


def test_the_ground_under_a_kit_citys_paving_is_whole_land_squares_from_its_real_triangles():
    # it lies over squares (0,0), (1,0) and (0,1); square (1,1), which only its bounding box holds, is left alone
    T = np.array([[[10.0, 10.0, 5.0], [230.0, 10.0, 5.0], [10.0, 230.0, 5.0]]])
    got = {tuple(v) for v in wc.under(T)}
    assert {(0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (0, 2)} <= got and (2, 2) not in got
    assert wc.zero_vertices([{"id": "paving a", "points": [], "verts": sorted(got)}]) == got
    turned = wc.posed(T, {"pos": [1000.0, 0.0, 0.0], "rot": [0, 0, np.pi / 2]})
    assert np.allclose(turned[0, 1], [1010.0, -230.0, 5.0])
