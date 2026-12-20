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


def _run(tmp_path, extra=None, things=THINGS):
    try:
        work, py = layout.kit_python()
    except SystemExit:
        pytest.skip("the kit is not on this machine")
    tris = SHELL if extra is None else np.concatenate([SHELL, extra])
    np.savez(tmp_path / "room.npz", tris=tris.astype("f"), label=np.zeros(len(tris), np.int32), n_shell=len(SHELL))
    job = {"things": things, "keep_free": [], "work": str(tmp_path), "out": str(tmp_path / "out.json"),
           "on_ways": [], "name": "fixture", "tris": str(tmp_path / "room.npz"), "outdoors": False,
           "arrival": [0.0, -1.8, 0.0], "checks": {}}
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
