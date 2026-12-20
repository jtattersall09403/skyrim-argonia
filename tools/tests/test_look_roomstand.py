"""`at` inside a room: the stand chosen inside a one-piece shell, round a partition and through bars (roomstand),
on made-up meshes."""
import numpy as np

from tools.places import shape, xform
from tools.places.look import room, roomstand


def _box(lo, hi):
    return shape.box_tris(lo, hi).reshape(-1, 3, 3)


def _piece(pid, T, kind="static"):
    T = np.asarray(T, float).reshape(-1, 3, 3)
    model = f"t/rs_{pid}.nif"
    shape.register(model, T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3))
    V = T.reshape(-1, 3)
    return {"id": pid, "base": "B" + pid, "kind": kind, "edid": "E" + pid, "model": model, "resolved": True,
            "m": xform.matrix([0, 0, 0], [0, 0, 0], 1.0), "lo": list(V.min(0)), "hi": list(V.max(0))}


def _room():
    """A shell 1000 x 600 x 300 (one piece, as a kit room's), a partition across x=500 from y=0 to 400, a bed at
    (750, 150) and a row of bars in front of it at x=650."""
    shell = _piece("shell", _box([0, 0, 0], [1000, 600, 300]))
    part = _piece("part", _box([495, 0, 0], [505, 400, 300]))
    bars = _piece("bars", np.concatenate([_box([648, y - 2, 0], [652, y + 2, 200]) for y in range(60, 250, 40)]))
    bed = _piece("bed", _box([700, 80, 0], [800, 220, 40]), kind="furniture")
    return [shell, part, bars, bed], bed


def test_the_stand_is_inside_the_shell_and_sees_the_thing_past_the_partition():
    pieces, bed = _room()
    got = roomstand.stands(room.flat_floor(0.0), pieces, [bed], bed["lo"], bed["hi"])
    assert got, "some stand round the bed is closed in by the room"
    for s in got:   # no stand outside the shell: every one is shut in
        x, y, z = s["eye"]
        assert 0 < x < 1000 and 0 < y < 600 and 0 < z < 300
    best = got[0]
    assert best["eye"][0] > 505, "never behind the partition"
    assert best["seen"] >= 0.8


def test_a_stand_outside_the_shell_is_not_shut_in():
    pieces, bed = _room()
    T = roomstand.Tris(roomstand.blockers(pieces, {"bed"}, [-5000, -5000, -500], [6000, 6000, 5000]))
    assert roomstand.shut_in(T, [900, 300, 112])
    assert not roomstand.shut_in(T, [1200, 300, 112])
    assert not roomstand.shut_in(T, [900, 300, -50])   # under the floor: nothing above but the floor, open sideways


def test_bars_hide_some_of_the_thing_but_not_all():
    pieces, bed = _room()
    near = roomstand.Tris(roomstand.blockers(pieces, {"bed"}, [-100, -100, -100], [1100, 700, 400]))
    P = roomstand.points([bed])
    through = roomstand.seen_from(near, np.array([600.0, 150.0, 112.0]), P)
    clear = roomstand.seen_from(near, np.array([900.0, 150.0, 112.0]), P)
    assert 0.0 < through < clear


def test_the_lens_holds_the_thing():
    cam = roomstand.camera([900, 150, 112], [700, 80, 0], [800, 220, 40], 1920, 1440, "R")
    assert 50 <= cam["fov"] <= roomstand.MAX_FOV and cam["target"] == [750.0, 150.0, 20.0]
