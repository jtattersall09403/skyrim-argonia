"""The placing tool run whole on a fixed room (a floor, four walls, a chimney breast, made here from triangles): its
wall faces' names, what stands clear and each pose are pinned, so a change that moves any of them is seen before it
lands. Run by the kit's own python, as `layout check` runs it; skipped on a machine without the kit."""
import json
import subprocess

import numpy as np
import pytest

from tools.places import layout


def _box(x0, y0, z0, x1, y1, z1):
    c = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], float)
    q = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6),
         (3, 0, 4), (3, 4, 7)]
    return c[np.array(q)]


SHELL = np.concatenate([
    _box(-3.2, -2.7, -0.2, 3.2, 2.7, 0.0),      # the floor
    _box(-3.2, 2.5, 0.0, 3.2, 2.7, 2.6),        # north wall
    _box(-3.2, -2.7, 0.0, 3.2, -2.5, 2.6),      # south wall
    _box(3.0, -2.7, 0.0, 3.2, 2.7, 2.6),        # east wall
    _box(-3.2, -2.7, 0.0, -3.0, 2.7, 2.6),      # west wall
    _box(-0.6, 2.1, 0.0, 0.6, 2.5, 2.6),        # a chimney breast on the north wall
])
OLD = _box(1.2, 1.7, 0.0, 2.6, 2.48, 1.8)        # a cupboard someone stood at the north wall earlier
THINGS = [
    {"id": "settle", "extent": [1.5, 0.5, 0.9], "walls": {"w3": 0.0}},
    {"id": "table", "extent": [1.4, 0.8, 0.75], "from": {"of": "arrival", "d": [0.0, 1.6]}},
    {"id": "stool", "extent": [0.4, 0.4, 0.45], "at": {"of": "table", "side": "w"}},
    {"id": "bowl", "extent": [0.25, 0.25, 0.1], "on": "table", "where": [0.3, 0.5]},
    {"id": "chest", "extent": [0.9, 0.5, 0.5], "walls": {"w5": 0.0}, "near": "table"},
]
# clockwise from north about the room's middle: the breast's front, then the north wall's two halves and the rest
FACES = {"w1": 1.2, "w2": 2.4, "w3": 5.0, "w4": 6.0, "w5": 5.0, "w6": 2.4}
POSES = {"settle": [-2.74, 0.0, 0.004, 1.5708], "table": [0.0, -0.2, 0.004, 0.0], "stool": [-0.91, -0.2, 0.004, 0.0],
         "bowl": [-0.28, -0.2, 0.757, 0.0], "chest": [2.74, -0.2, 0.004, -1.5708]}


def _faces(res):
    got = {k: f["length"] for k, f in res["datums"]["walls"].items()}
    assert sorted(got) == sorted(FACES) and all(abs(got[k] - FACES[k]) <= 0.06 for k in FACES), got


def _run(tmp_path, extra=None, things=THINGS, shell=None, shapes=None, checks=None, pieces=None, more=None):
    try:
        work, py = layout.kit_python()
    except SystemExit:
        pytest.skip("the kit is not on this machine")
    shell = SHELL if shell is None else shell
    tris = shell if extra is None else np.concatenate([shell, extra])
    np.savez(tmp_path / "room.npz", tris=tris.astype("f"), label=np.zeros(len(tris), np.int32), n_shell=len(shell))
    job = {"things": things, "keep_free": [], "work": str(tmp_path), "out": str(tmp_path / "out.json"),
           "on_ways": [], "name": "fixture", "tris": str(tmp_path / "room.npz"), "outdoors": False,
           "arrival": [0.0, -1.8, 0.0], "checks": checks or {}, "pieces": pieces or []}
    job.update(more or {})
    if shapes:   # a thing's own triangles, about its footprint's middle and underside
        np.savez(tmp_path / "shapes.npz", **{k: v.astype("f") for k, v in shapes.items()})
        job["shapes"] = str(tmp_path / "shapes.npz")
    got = subprocess.run([str(py), str(layout.KIT_SIDE)], cwd=work, input=json.dumps(job), text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert got.returncode == 0, got.stderr[-2000:]
    return json.loads((tmp_path / "out.json").read_text())


def test_a_fixed_room_keeps_its_face_names_its_clear_things_and_their_poses(tmp_path):
    res = _run(tmp_path)
    _faces(res)
    assert not [(r["id"], r["notes"]) for r in res["things"] if r["notes"] or r.get("unplaced") or r["contacts"]]
    assert not res["pairs"] and not res["blocked_users"]
    for r in res["things"]:
        assert np.allclose(r["position"], POSES[r["id"]], atol=0.04), (r["id"], r["position"])


def test_what_stands_in_a_room_never_renames_its_faces_and_still_takes_its_run(tmp_path):
    res = _run(tmp_path, OLD, [{"id": "rack", "extent": [0.5, 0.4, 1.2], "walls": {"w6": 0.0}},
                                {"id": "press", "extent": [1.0, 0.4, 1.2], "walls": {"w6": 0.0}}])
    _faces(res)
    rack, press = res["things"]
    assert not rack["contacts"] and not res["pairs"] and not rack.get("unplaced")
    assert 0.6 <= rack["position"][0] - 0.25 and rack["position"][0] + 0.25 <= 1.2   # between breast and cupboard
    assert abs(rack["position"][1] - 2.29) < 0.03                                    # its back at the wall
    assert press.get("unplaced") and "something stands before the face" in press["notes"][-1]   # no run a metre long


def _local(res, a, m):
    """A member's middle in its anchor's own frame, from the run's poses."""
    import math
    by = {r["id"]: r["position"] for r in res["things"]}
    dx, dy = by[m][0] - by[a][0], by[m][1] - by[a][1]
    c, s = math.cos(-by[a][3]), math.sin(-by[a][3])
    return [round(c * dx - s * dy, 2), round(s * dx + c * dy, 2)]


@pytest.mark.parametrize("side,want", [("+x", [1.5, 0.4]), ("-x", [-1.5, 0.4]), ("+y", [0.4, 1.0]), ("-y", [0.4, -1.0])])
@pytest.mark.parametrize("yaw", [0, 40, 90])
def test_a_makers_member_stands_at_its_anchor_where_its_maker_stood_it_on_every_side(tmp_path, side, want, yaw):
    # furniture_kit reads `along` as the member's own-frame x (sides +y, -y) or y (sides +x, -x) from the anchor's
    # middle, and `off` as how far its middle is beyond the anchor's edge: the same pose comes back, however turned
    things = [{"id": "a", "extent": [2.0, 1.0, 0.8], "from": {"of": "arrival", "d": [0.0, 1.8]}, "yaw": yaw},
              {"id": "m", "extent": [0.3, 0.3, 0.4], "at": {"of": "a", "side": side, "along": 0.4, "off": 0.5},
               "turn_own": 0.0, "loose": True}]
    res = _run(tmp_path, None, things)
    got = _local(res, "a", "m")
    assert abs(got[0] - want[0]) <= 0.02 and abs(got[1] - want[1]) <= 0.02, got


DAIS = np.concatenate([SHELL, _box(1.0, -2.5, 0.0, 3.0, 2.5, 0.4)])   # the room with a dais along its east side


def test_a_thing_is_seated_where_it_ends_up_never_where_its_placing_started(tmp_path):
    # the stool starts its approach over the dais and is drawn in to the table on the floor below it
    things = [{"id": "table", "extent": [1.0, 1.0, 0.8], "from": {"of": "arrival", "d": [0.2, 1.8]}},
              {"id": "stool", "extent": [0.3, 0.3, 0.4], "at": {"of": "table", "side": "+x", "along": 0.0, "off": 0.0},
               "turn_own": 0.0, "loose": True}]
    res = _run(tmp_path, None, things, DAIS)
    stool = next(r for r in res["things"] if r["id"] == "stool")
    assert stool["position"][0] + 0.15 <= 1.0 and abs(stool["position"][2] - 0.004) < 0.01, stool


SHELVES = np.concatenate([_box(-0.45, -0.15, 0.0, -0.42, 0.15, 1.5), _box(0.42, -0.15, 0.0, 0.45, 0.15, 1.5),
                          _box(-0.45, -0.15, 1.0, 0.45, 0.15, 1.02), _box(-0.45, -0.15, 1.24, 0.45, 0.15, 1.26)])


@pytest.mark.parametrize("ask,board", [(1.02, 1.02), (1.26, 1.26), (1.0, 1.02), (1.2, 1.26)])
def test_a_thing_asked_onto_one_shelf_board_rests_on_that_board(tmp_path, ask, board):
    things = [{"id": "shelves", "extent": [0.9, 0.3, 1.5], "from": {"of": "arrival", "d": [0.0, 1.8]}},
              {"id": "cup", "extent": [0.1, 0.1, 0.1], "on": "shelves", "where": [0.5, 0.5], "z": ask}]
    res = _run(tmp_path, None, things, shapes={"shelves": SHELVES})
    cup = next(r for r in res["things"] if r["id"] == "cup")
    assert abs(cup["position"][2] - (board + 0.004 + 0.003)) < 0.006 and not cup["notes"], cup


def test_two_things_put_in_the_same_place_are_a_clash(tmp_path):
    things = [{"id": "table", "extent": [1.4, 0.8, 0.75], "from": {"of": "arrival", "d": [0.0, 1.6]}},
              {"id": "cup1", "extent": [0.1, 0.1, 0.1], "on": "table", "where": [0.3, 0.5]},
              {"id": "cup2", "extent": [0.1, 0.1, 0.1], "on": "table", "where": [0.3, 0.5]}]
    res = _run(tmp_path, None, things)
    assert [p for p in res["pairs"] if {p["a"], p["b"]} == {"cup1", "cup2"}], res["pairs"]


def test_a_thing_wholly_inside_another_is_a_clash(tmp_path):
    things = [{"id": "crate", "extent": [1.0, 1.0, 1.0], "from": {"of": "arrival", "d": [0.0, 1.6]}},
              {"id": "pot", "extent": [0.3, 0.3, 0.3], "from": {"of": "arrival", "d": [0.0, 1.6]}}]
    res = _run(tmp_path, None, things)
    assert [p for p in res["pairs"] if {p["a"], p["b"]} == {"crate", "pot"}], res["pairs"]


RESULTS = {"PLACED", "UNSATISFIED", "OPTIONAL_OMITTED", "UNSUPPORTED", "INVALID_INPUT", "INTERNAL_ERROR", "UNVERIFIED"}


def test_every_thing_has_a_typed_result_and_only_a_placed_thing_is_placed(tmp_path):
    things = [{"id": "table", "extent": [1.4, 0.8, 0.75], "from": {"of": "arrival", "d": [0.0, 1.6]}},
              # a maker's member whose spot is off the table's top: nothing under it
              {"id": "cup", "extent": [0.1, 0.1, 0.1], "on": "table", "where_own": [2.0, 0.0], "optional": True},
              {"id": "jug", "extent": [0.1, 0.1, 0.2], "on": "table", "where_own": [2.0, 0.0]},
              {"id": "press", "extent": [5.5, 0.5, 1.8], "walls": {"n": 0.0}},
              {"id": "bed", "extent": [2.0, 0.9, 0.5], "fills": "no such role"}]
    res = _run(tmp_path, None, things)
    by = {r["id"]: r for r in res["things"]}
    assert all(r["result"] in RESULTS and (r["result"] == "PLACED" or r["reasons"]) for r in res["things"])
    assert all(q["code"] and q["text"] for r in res["things"] for q in r["reasons"])
    assert by["table"]["result"] == "PLACED" and not by["table"].get("unplaced")
    assert by["cup"]["result"] == "OPTIONAL_OMITTED" and by["cup"]["unplaced"], by["cup"]
    assert by["jug"]["result"] == "UNSUPPORTED" and by["jug"]["unplaced"], by["jug"]
    assert by["press"]["result"] == "UNSATISFIED" and by["press"]["reasons"][0]["code"] == "NO_FREE_RUN", by["press"]
    assert by["bed"]["result"] == "INVALID_INPUT" and by["bed"]["unplaced"], by["bed"]


def test_a_face_under_a_low_soffit_is_kept_whole_and_one_broken_by_a_post_ends_at_the_post(tmp_path):
    # a stair's underside over the south wall's west half (things stand under it, people do not), and a post
    # 0.12 m wide standing 0.2 m proud of the east wall
    shell = np.concatenate([SHELL, _box(-3.0, -2.5, 1.2, -0.6, -1.5, 1.35), _box(2.8, -0.06, 0.0, 3.0, 0.06, 2.6)])
    walls = _run(tmp_path, None, [], shell)["datums"]["walls"]
    south = [f for f in walls.values() if f["looks"] == 0]
    assert len(south) == 1 and abs(south[0]["length"] - 6.0) <= 0.06, south
    east = sorted((f for f in walls.values() if f["looks"] == 270), key=lambda f: f["a"][1])
    assert len(east) == 2, east
    ends = sorted(v for f in east for v in (f["a"][1], f["b"][1]))
    assert abs(ends[1] + 0.06) <= 0.05 and abs(ends[2] - 0.06) <= 0.05, ends   # each stops at the post's own side


def test_a_wall_thing_starts_before_its_face_wherever_its_datum_lies_and_says_what_stands_in_its_way(tmp_path):
    # the datum is across the room, farther from the face than the room is deep past the bed
    things = [{"id": "bed", "extent": [1.0, 3.6, 0.6], "walls": {"w2": 0.0}, "near": "arrival"}]
    bed = _run(tmp_path, None, things)["things"][0]
    assert bed["result"] == "PLACED" and abs(bed["position"][1] - 0.69) < 0.03 and bed["position"][0] < -1.0, bed
    res = _run(tmp_path, OLD, [{"id": "press", "extent": [1.0, 0.4, 1.2], "walls": {"w6": 0.0}}], pieces=["old cupboard"])
    assert "standing there: old cupboard" in res["things"][0]["reasons"][0]["text"], res["things"]


def test_a_thing_put_in_an_open_basket_rests_on_the_baskets_floor(tmp_path):
    basket = np.concatenate([_box(-0.25, -0.25, 0.0, 0.25, 0.25, 0.02), _box(-0.25, -0.25, 0.0, -0.23, 0.25, 0.44),
                             _box(0.23, -0.25, 0.0, 0.25, 0.25, 0.44), _box(-0.25, -0.25, 0.0, 0.25, -0.23, 0.44),
                             _box(-0.25, 0.23, 0.0, 0.25, 0.25, 0.44)])
    things = [{"id": "basket", "extent": [0.5, 0.5, 0.44], "from": {"of": "arrival", "d": [0.0, 1.8]}},
              {"id": "loaf", "extent": [0.17, 0.18, 0.07], "on": "basket", "where": [0.5, 0.5]}]
    loaf = _run(tmp_path, None, things, shapes={"basket": basket})["things"][1]
    assert loaf["result"] == "PLACED" and abs(loaf["position"][2] - 0.027) < 0.006, loaf


def test_a_reserve_is_filled_once_and_only_by_a_thing_and_every_kind_of_reserve_is_read(tmp_path):
    room = {"reserves": [{"role": "bed", "position": [-2.0, -1.5, 0.0, 0.0], "extent": [2.0, 0.9, 0.5],
                          "access": [-2.0, -0.6, 0.0]}],
            "reserve": [{"use": "press", "centre": [2.0, -1.5, 0.0], "size": [1.0, 0.5, 1.8]}],
            "objects": {"vat": [2.0, 1.0, 0.0, 0.8, 0.8, 1.0]}}
    things = [{"id": "cot", "extent": [1.9, 0.8, 0.4], "fills": "bed"},
              {"id": "cot2", "extent": [1.9, 0.8, 0.4], "fills": "bed"},
              {"id": "ghost", "extent": [0.5, 0.5, 1.0], "fills": "bed access"},
              {"id": "cupboard", "extent": [1.0, 0.5, 1.8], "fills": "press"},
              {"id": "tub", "extent": [0.8, 0.8, 1.0], "fills": "vat"},
              {"id": "giant", "extent": [2.6, 1.4, 0.5], "fills": "vat"}]
    res = _run(tmp_path, None, things, more={"room": room})
    by = {r["id"]: r for r in res["things"]}
    assert by["cot"]["result"] == by["cupboard"]["result"] == by["tub"]["result"] == "PLACED", by
    assert by["cot2"]["reasons"][0]["code"] == "RESERVE_TAKEN", by["cot2"]
    assert by["ghost"]["reasons"][0]["code"] == "RESERVE_FOR_A_PERSON", by["ghost"]
    assert by["giant"]["result"] != "PLACED" and {"vat", "bed", "press"} <= set(res["datums"]["reserves"]), by["giant"]


def test_a_room_with_no_piece_known_as_architecture_is_still_surveyed_and_says_so(tmp_path):
    res = _run(tmp_path, SHELL, [{"id": "settle", "extent": [1.5, 0.5, 0.9], "walls": {"w3": 0.0}}],
               shell=np.zeros((0, 3, 3)))
    _faces(res)
    assert res["things"][0]["result"] == "PLACED" and "architecture" in res["shell_said"], res.get("shell_said")


def test_a_thing_is_placed_by_a_piece_that_already_stands_in_the_room(tmp_path):
    # an old table stands in the room; a stool is set at its west side and a bowl on its top, by its name
    old_table = np.concatenate([_box(-0.7, 0.2, 0.7, 0.7, 1.0, 0.75)] + [
        _box(x, y, 0.0, x + 0.08, y + 0.08, 0.7) for x in (-0.7, 0.62) for y in (0.2, 0.92)])
    things = [{"id": "stool", "extent": [0.4, 0.4, 0.45], "at": {"of": "old table", "side": "w"}},
              {"id": "bowl", "extent": [0.25, 0.25, 0.1], "on": "old table", "where": [0.5, 0.5]}]
    res = _run(tmp_path, old_table, things, pieces=["old table"])
    by = {r["id"]: r for r in res["things"]}
    assert by["stool"]["result"] == by["bowl"]["result"] == "PLACED", by
    assert abs(by["bowl"]["position"][2] - 0.757) < 0.006 and abs(by["bowl"]["position"][1] - 0.6) < 0.02
    assert -1.2 < by["stool"]["position"][0] < -0.85 and abs(by["stool"]["position"][1] - 0.6) < 0.05, by["stool"]


@pytest.mark.parametrize("yaw", [0, 45, 120])
def test_a_place_is_laid_before_its_sitter_in_the_tables_own_frame_however_the_table_is_turned(tmp_path, yaw):
    things = [{"id": "table", "extent": [1.6, 0.8, 0.75], "from": {"of": "arrival", "d": [0.0, 1.8]}, "yaw": yaw},
              {"id": "chair", "extent": [0.4, 0.4, 0.45], "at": {"of": "table", "side": "-y", "along": 0.4, "off": 0.3},
               "turn_own": 0.0, "loose": True},
              {"id": "plate", "extent": [0.24, 0.24, 0.02], "on": "table", "before": "chair"}]
    res = _run(tmp_path, None, things)
    got = _local(res, "table", "plate")   # 0.12 m in from the table's own edge on the chair's side, before the chair
    assert abs(got[0] - 0.4) <= 0.03 and abs(got[1] - (-0.4 + 0.12 + 0.12)) <= 0.03, got


def test_a_flat_thing_is_placed_and_never_stops_the_room(tmp_path):
    # scattered hay: two triangles with no height at all (the Gaol's first run stopped on this)
    hay = np.array([[[-0.7, -0.5, 0.0], [0.7, -0.5, 0.0], [0.7, 0.5, 0.0]],
                    [[-0.7, -0.5, 0.0], [0.7, 0.5, 0.0], [-0.7, 0.5, 0.0]]])
    things = [{"id": "hay", "extent": [1.4, 1.0, 0.0], "walls": {"w3": 0.0}},
              {"id": "hay2", "extent": [1.4, 1.0, 0.0], "from": {"of": "arrival", "d": [0.0, 1.6]}},
              {"id": "stool", "extent": [0.4, 0.4, 0.45], "from": {"of": "arrival", "d": [1.5, 0.5]}}]
    res = _run(tmp_path, None, things, shapes={"hay": hay, "hay2": hay})
    assert [r["result"] for r in res["things"]] == ["PLACED"] * 3, res["things"]


def test_a_thing_bridges_a_shallow_gutter_and_never_a_kerb(tmp_path):
    # a 3.5 cm gutter along the north wall (flagstones with a drain): a crate stands over it on the floor's own level
    gutter = np.concatenate([_box(-3.2, -2.7, -0.2, 3.2, 2.0, 0.0), _box(-3.2, 2.0, -0.2, 3.2, 2.7, -0.035),
                             SHELL[12:]])
    res = _run(tmp_path, None, [{"id": "crate", "extent": [1.2, 0.8, 0.5], "walls": {"w2": 0.0}, "users": "front"}],
               gutter)
    crate = res["things"][0]
    assert crate["result"] == "PLACED" and abs(crate["position"][2] - 0.004) < 0.004, crate
    # a 0.2 m kerb along the whole wall is a step: the crate never stands half on it
    kerb = np.concatenate([SHELL, _box(-3.2, 2.2, 0.0, 3.2, 2.7, 0.2)])
    res = _run(tmp_path, None, [{"id": "crate", "extent": [1.2, 0.8, 0.5], "walls": {"w2": 0.0}}], kerb)
    crate = res["things"][0]
    assert crate["result"] != "PLACED" or (crate["position"][1] + 0.4 <= 2.21 and crate["position"][2] < 0.01), crate
    res = _run(tmp_path, None, [{"id": "crate", "extent": [1.2, 0.8, 0.5], "walls": {"w2": 0.0}, "users": ["up"]}])
    assert res["things"][0]["result"] == "INVALID_INPUT", res["things"]

