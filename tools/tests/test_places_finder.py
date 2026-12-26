"""The finder puts a thing in a room at a free pose, as the owner's city kit does, never at a pose typed and tested:
from the real meshes of Gideon's kit rooms (skipped where the game data is absent), the two placings the owner saw
(2026-12-20, #131: a chest stood through by a bench in Home23, a chest lying into the hearth kerb in Home38). The rooms
are read in a fresh interpreter: the scene, shape and catalogue caches other tests fill under their own out/ would
otherwise answer for the real one."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from tools.places import interiors

ROOT = Path(__file__).resolve().parents[2]
CHEST = "King of the Murkmire.esp:08EAD7"   # ALPARusticChest01Clothes: a chest, whatever its name says
RUN = r'''
import copy, json, sys
from tools.places import finder, rooms_rest, shape
from tools.places.look.scene import Scene
from tools.tests.test_places_one_judge import _op
CHEST = "King of the Murkmire.esp:08EAD7"
BENCH = _op("Home23", "gideon.LOOK188BQPLACE", "Skyrim.esm:021374", "furniture", [215.03, 70.41, 0.33], 3.1416)
CASES = [("Home23", [BENCH], _op("Home23", "gideon.LOOK129BQPLACE", CHEST, "container", [291.0, 48.0, 41.8], 1.5708)),
         ("Home38", [], _op("Home38", "gideon.LOOK143BQPLACE", CHEST, "container", [-300.0, -60.0, 19.99], 1.5708))]
out = []
for space, ctx, op in CASES:
    try:
        sc = Scene("gideon", ctx or None, space=space)
    except Exception as e:
        print(json.dumps({"skip": str(e)})); sys.exit()
    if not shape.REAL or not any(p.get("resolved") for p in sc.pieces):
        print(json.dumps({"skip": "no meshes"})); sys.exit()
    before = [f["rule"] for f in rooms_rest.added(sc, [op])]
    got = finder.find(sc, copy.deepcopy(op["ref"]), near=op["ref"]["pos"][:2])
    after = None
    if got["pose"]:
        put = copy.deepcopy(op); put["ref"].update(got["pose"])
        after = [f["rule"] for f in rooms_rest.added(sc, [put])]
    out.append({"space": space, "before": before, "pose": got["pose"], "after": after, "typed": op["ref"]["pos"]})
print(json.dumps({"cases": out}))
'''


def test_a_chest_named_for_clothes_is_hard():
    assert not interiors.soft({"kind": "container", "edid": "ALPARusticChest01Clothes"})
    assert interiors.soft({"kind": "clutter", "edid": "ClothesPile01"})
    assert interiors.soft({"kind": "static", "edid": "CoastDriftWood01"})        # a tangle of limbs: it lies in uneven rock, its low ends sunk


def test_the_owners_two_chests_are_rejected_where_they_stood_and_put_free_by_the_finder():
    r = subprocess.run([sys.executable, "-c", RUN], cwd=ROOT, capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout.strip().splitlines()[-1])
    if "skip" in got:
        pytest.skip(f"Gideon's rooms cannot be read here: {got['skip']}")
    for c in got["cases"]:
        assert c["before"], f"{c['space']}: the pose he saw is a fault"
        assert c["pose"] is not None, c
        assert c["after"] == [], c
        assert c["pose"]["pos"][:2] != c["typed"][:2], c


def test_a_stand_with_no_height_stands_on_the_lowest_floor_under_a_loft():
    from tools.places.look.room import Floor
    lower = [[-100, -100, 0], [100, -100, 0], [0, 100, 0]]
    loft = [[-100, -100, 300], [100, -100, 300], [0, 100, 300]]
    f = Floor(lower + loft, [0, 1, 2, 3, 4, 5])
    assert f.height(0, 0) == 300 and f.lowest(0, 0) == 0


def test_a_kit_rooms_views_are_read_by_name(tmp_path):
    from tools.places import kit_intake
    (tmp_path / "room.json").write_text(json.dumps({"views": {"Hearth": [[1, 2, 1.5], [0, 0, 1], 17]}}))
    v = kit_intake.views(tmp_path)["Hearth"]
    assert v["eye"] == [70.0, 140.0, 105.0] and v["lens"] == 17


def test_a_pieces_role_is_read_from_its_name_with_the_kit_roles():
    from tools.places import maker_spots as m
    got = {w: m.role_of({"edid": w}) for w in ("berth", "wake", "family chest", "sleepingMat", "dining-table",
                                                 "ALPAClutterChestTools01", "UpperBench01", "BarrelFood01")}
    assert got == {"berth": "bed", "wake": "access", "family chest": "chest", "sleepingMat": "bedroll",
                   "dining-table": "table", "ALPAClutterChestTools01": "chest", "UpperBench01": "seat",
                   "BarrelFood01": "store"}
    spots = [{"role": "bed"}, {"role": "chest"}, {"role": "access"}]
    assert m.matching(spots, {"edid": "BarrelFood01"}) == [{"role": "chest"}]


def test_a_seat_pushed_under_its_table_is_no_cut_and_one_over_it_is():
    import numpy as np
    from tools.places import shape, xform

    def reg(model, boxes):
        T = np.concatenate([shape.box_tris(lo, hi) for lo, hi in boxes])
        shape.register(model, T.reshape(-1, 3), np.arange(len(T) * 3))

    reg("test/finder/table.nif", [([-60, -40, 70], [60, 40, 76]), ([-58, -38, 0], [-52, -32, 70]), ([52, 32, 0], [58, 38, 70])])
    reg("test/finder/chair.nif", [([-20, -20, 40], [20, 20, 44]), ([-20, -20, 44], [20, -16, 100])])
    table = {"id": "t", "kind": "furniture", "edid": "CommonTableSquare01", "model": "test/finder/table.nif",
             "m": xform.matrix([0, 0, 0], [0, 0, 0], 1)}
    under = {"id": "c", "kind": "furniture", "edid": "CommonChair01", "model": "test/finder/chair.nif",
             "m": xform.matrix([0, -45, 0], [0, 0, 0], 1)}   # seat under the top's edge, its back outside
    over = dict(under, m=xform.matrix([0, 0, 40], [0, 0, 0], 1))   # through the table top
    assert interiors.tucks(under, table)
    assert not interiors.tucks(over, table)


def test_an_outdoor_thing_is_kept_out_of_a_walks_corridor():
    """Giovesse's common: the outdoor finder put a bench, baskets, a sack and a chopping block in the walks from the
    hut doors, which the ways check then failed. The corridor is half the walk's width plus a walker's shoulder."""
    from tools.places import finder, shape
    shape.register("test/fw_crate.nif", *shape_box(20))
    walks = [("w1", [(0.0, 0.0), (1000.0, 0.0)], 70 / 2 + 32)]
    crate = {"id": "c", "kind": "static", "model": "test/fw_crate.nif", "lo": [-20, -20, 0], "hi": [20, 20, 40],
             "m": [[1, 0, 0, 500], [0, 1, 0, 60], [0, 0, 1, 0], [0, 0, 0, 1]]}
    assert finder.in_a_walk(crate, walks) == "w1"            # its near side 40 from the line, inside 67
    crate["m"] = [[1, 0, 0, 500], [0, 1, 0, 120], [0, 0, 1, 0], [0, 0, 0, 1]]
    assert finder.in_a_walk(crate, walks) is None             # 100 from the line


def shape_box(h):
    import numpy as np
    from tools.places import shape
    T = shape.box_tris([-h, -h, 0], [h, h, 2 * h]).reshape(-1, 3, 3)
    return T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3)


def test_free_space_reads_the_room_once_and_each_thing_put_becomes_an_obstacle():
    """The kit's way: a room's solid read once (freespace.Room), each spot judged on it, each thing put added."""
    import numpy as np
    from tools.places import freespace, shape, xform
    T = np.concatenate([shape.box_tris([-200, -200, -10], [200, 200, 0]),        # the floor
                        shape.box_tris([-200, 190, 0], [200, 200, 300])])         # a wall at y 190..200
    shape.register("test/fs/room.nif", T.reshape(-1, 3), np.arange(len(T) * 3))
    shape.register("test/fs/box.nif", *shape_box(20))
    room = {"id": "r", "kind": "static", "model": "test/fs/room.nif", "m": xform.matrix([0, 0, 0], [0, 0, 0], 1)}
    box = {"id": "b", "kind": "furniture", "model": "test/fs/box.nif", "m": xform.matrix([0, 0, 0], [0, 0, 0], 1)}
    R, th = freespace.Room([room], 0.0), freespace.Thing(box)
    assert R.blocked(th.at(0, 0, 0, 0)) == 0                  # free floor
    assert R.blocked(th.at(0, 185, 0, 0)) > 0                 # through the wall
    assert R.ground_under(th.at(0, 0, 0, 0)) == 0.0
    assert freespace.backed(R, th, 0, 168, 0)                 # its back 2 off the wall
    assert not freespace.backed(R, th, 0, 0, 0)
    R.add(dict(box, m=xform.matrix([0, 0, 0], [0, 0, 0], 1)))
    assert R.blocked(th.at(10, 0, 0, 0)) > 0                  # the first thing put stands in the second's way


def test_a_fitting_swapped_to_its_own_base_to_light_it_keeps_its_makers_pose(monkeypatch):
    """`swap <lamp> <its own base> --same` adds the paired light; the finder never re-poses the kit's own lamp."""
    from types import SimpleNamespace
    from tools.places.look import verbs
    monkeypatch.setattr(verbs, "seat_and_clear", lambda sc, ops: ops)
    row = {"id": "p.L", "base": "A:1", "pos": [10.0, 20.0, 30.0]}
    sc = SimpleNamespace(refs={"p.L": row}, space="exterior")
    op = {"op": "ref.move", "id": "p.L", "before": {"base": "A:1", "pos": [10.0, 20.0, 30.0]},
          "after": {"base": "A:1", "pos": [10.0, 20.0, 30.0]}}
    out = verbs.found(sc, [op], [])
    assert out[0]["after"]["pos"] == [10.0, 20.0, 30.0] and "_seated" not in out[0]


def test_a_relit_fitting_changes_no_surround_so_no_door_is_reseated():
    from tools.places.look import verbs
    same = {"op": "ref.move", "id": "p.L", "before": {"base": "A:1", "pos": [1, 2, 3], "why": "a"},
            "after": {"base": "A:1", "pos": [1, 2, 3], "why": "lit"}}
    moved = {"op": "ref.move", "id": "p.M", "before": {"base": "A:1", "pos": [1, 2, 3]}, "after": {"base": "A:1", "pos": [5, 2, 3]}}
    light = {"op": "ref.add", "ref": {"id": "p.LSWAPL"}}
    assert verbs.touched_ids([[same, moved, light]]) == {"p.M", "p.LSWAPL"}


def test_the_outdoor_finder_judges_at_most_limit_poses(monkeypatch):
    """South Watch, 2026-12-20: a rock moved beside a kit wall found no free pose, and 12 rings at four turns (2,500
    poses, a tenth of a second each against the wall) held the look call over four minutes."""
    from types import SimpleNamespace

    from tools.places import finder, settle
    calls = []
    monkeypatch.setattr(finder, "_posed", lambda sc, r: {"id": r["id"], "model": "m"})
    monkeypatch.setattr(settle, "cut", lambda q, hard, g=None: (calls.append(1), (99.0, "wall"))[1])
    sc = SimpleNamespace(pieces=[{"id": "wall", "model": "w", "kind": "static"}], refs={}, files={}, ground=None)
    got = finder.find_out(sc, {"id": "rock", "kind": "groundcover", "pos": [0.0, 0.0, 0.0]})
    assert got["pose"] is None and got["tried"] == finder.LIMIT == len(calls)
