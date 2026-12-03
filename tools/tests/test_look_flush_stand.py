"""`flush` (a piece set into a wall, post or roof by the target's real triangles) and the nearest free stand
(framing.free_stand, `stand --for`, `at --stand` moved), on made-up meshes."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from tools.places import shape, xform
from tools.places.look import framing, hands, verbs


def _box(lo, hi):
    return shape.box_tris(lo, hi).reshape(-1, 3, 3)


def _reg(name, T):
    T = np.asarray(T, float).reshape(-1, 3, 3)
    shape.register(name, T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3))
    return T


def _piece(pid, model, T, pos=(0, 0, 0), kind="static"):
    V = np.asarray(T, float).reshape(-1, 3)
    return {"id": pid, "base": "B" + pid, "kind": kind, "edid": "E" + pid, "model": model, "resolved": True,
            "m": xform.matrix(list(pos), [0, 0, 0], 1.0), "lo": list(V.min(0)), "hi": list(V.max(0))}


def _ring(r, z0, z1, n=48):
    T = []
    for k in range(n):
        a, b = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
        p = [[r * np.cos(t), r * np.sin(t), z] for t in (a, b) for z in (z0, z1)]
        T += [[p[0], p[2], p[1]], [p[2], p[3], p[1]]]
    return T


SIGN = _box([-30, -2, -20], [30, 2, 20])     # a plate whose face is its model +y


def _up_fwd(rot):
    return np.array(xform.up(rot)), np.array(xform.forward(rot))


def test_a_sign_on_a_flat_wall_faces_out_and_sinks_by_its_back():
    wall = _piece("w", "t/wall.nif", _reg("t/wall.nif", _box([-10, -200, 0], [10, 200, 300])))
    got = hands.flush(wall, [wall], SIGN, ("heading", 90), height=150, sink=1)
    assert got["hit"] == [10.0, 0.0, 150.0] and got["normal"] == [1.0, 0.0, 0.0]
    assert got["struck"] == "Ew (w)"
    assert got["pos"] == pytest.approx([11.0, 0.0, 150.0], abs=0.01)   # its back 2 behind its origin, 1 into the wall
    up, fwd = _up_fwd(got["rot"])
    assert fwd == pytest.approx([1, 0, 0], abs=1e-4) and up == pytest.approx([0, 0, 1], abs=1e-4)


def test_a_window_on_a_wall_leaning_in_tilts_back_with_it():
    # a low mud vault's outer face: from x=10 at the ground to x=-40 at 300, leaning in
    face = [[[10, -200, 0], [10, 200, 0], [-40, 200, 300]], [[10, -200, 0], [-40, 200, 300], [-40, -200, 300]]]
    vault = _piece("v", "t/vault.nif", _reg("t/vault.nif", face))
    got = hands.flush(vault, [vault], SIGN, ("heading", 90), height=150)
    assert got["hit"][0] == pytest.approx(-15.0, abs=0.1)
    n = np.array([300.0, 0, 50.0]) / np.linalg.norm([300.0, 0, 50.0])
    assert got["normal"] == pytest.approx(list(n), abs=1e-3)
    up, fwd = _up_fwd(got["rot"])
    assert fwd == pytest.approx(n, abs=1e-3) and abs(up @ n) < 1e-4 and up[2] > 0.98


def test_a_hanging_on_a_round_post_faces_along_the_heading():
    post = _piece("p", "t/post.nif", _reg("t/post.nif", _ring(20, 0, 400)))
    got = hands.flush(post, [post], SIGN, ("heading", 45), height=200, roll=10)
    assert math.hypot(*got["hit"][:2]) == pytest.approx(20, abs=0.2)
    assert got["normal"][:2] == pytest.approx([0.7071, 0.7071], abs=0.05)
    up, fwd = _up_fwd(got["rot"])
    assert fwd == pytest.approx(got["normal"], abs=1e-3) and up[2] == pytest.approx(math.cos(math.radians(10)), abs=1e-3)


def test_a_chimney_on_a_pitched_roof_stands_upright_on_the_low_side_of_its_footprint():
    ridge, eave = 300.0, 200.0
    roof = [[[0, -300, ridge], [200, -300, eave], [200, 300, eave]], [[0, -300, ridge], [200, 300, eave], [0, 300, ridge]],
            [[0, -300, ridge], [-200, 300, eave], [-200, -300, eave]], [[0, -300, ridge], [0, 300, ridge], [-200, 300, eave]]]
    hut = _piece("h", "t/roof.nif", _reg("t/roof.nif", roof))
    chimney = _box([-20, -20, 0], [20, 20, 100])
    got = hands.flush(hut, [hut], chimney, ("heading", 90), roof=True, along=100, sink=2)
    assert got["hit"][2] == pytest.approx(250, abs=0.1)
    assert got["pos"] == pytest.approx([100, 0, 238], abs=0.1)        # the downhill edge (x=120, z=240) less the sink
    assert got["rot"] == [0.0, 0.0, 0.0]


def test_a_ray_that_strikes_another_ref_first_is_refused_and_names_it():
    wall = _piece("w", "t/wall2.nif", _reg("t/wall2.nif", _box([-10, -200, 0], [10, 200, 300])))
    stall = _piece("s", "t/stall.nif", _reg("t/stall.nif", _box([-40, -40, 0], [40, 40, 250])), pos=(150, 0, 0))
    with pytest.raises(ValueError, match=r"struck Es \(s\) before Ew \(w\)"):
        hands.flush(wall, [wall, stall], SIGN, ("heading", 90), height=150)


def test_nothing_struck_is_no_hit():
    wall = _piece("w", "t/wall3.nif", _reg("t/wall3.nif", _box([-10, -200, 0], [10, 200, 300])))
    with pytest.raises(ValueError, match="no hit"):
        hands.flush(wall, [wall], SIGN, ("heading", 90), height=900)


class Flat:
    def height(self, x, y):
        return 0.0

    def has(self, x, y):
        return True


def test_a_stand_inside_a_stall_moves_to_the_nearest_open_spot():
    stall = _piece("s", "t/stall2.nif", _reg("t/stall2.nif", _box([-100, -100, 0], [100, 100, 250])))
    post = _piece("p", "t/post2.nif", _reg("t/post2.nif", _ring(20, 0, 400)), pos=(600, 0, 0))
    got = framing.free_stand([stall, post], Flat(), [600, 0, 200], (0, 0), skip={"p"})
    assert got["why"] == "on top of s, not a floor a person walks"   # the stall, from the ground beside it
    assert 100 < got["stand"][0] < 200 and abs(got["stand"][1]) < 1        # out of the stall's side facing the post
    assert got["heading"] == pytest.approx(90, abs=1) and got["stand"][2] == framing.STAND_EYE


def test_a_free_stand_with_a_wall_in_the_way_steps_round_it():
    wall = _piece("w", "t/wall4.nif", _reg("t/wall4.nif", _box([-10, -100, 0], [10, 100, 400])), pos=(300, 0, 0))
    got = framing.free_stand([wall], Flat(), [600, 0, 150], (0, 0))
    assert "blocked by Ew (w)" in got["why"] and got["moved"] > 0
    assert framing.free_stand([wall], Flat(), [600, 0, 150], (0, 300))["why"] is None   # already in the open: kept


def test_stand_verb_prints_position_and_heading():
    stall = _piece("s", "t/stall3.nif", _reg("t/stall3.nif", _box([-100, -100, 0], [100, 100, 250])))
    post = _piece("p", "t/post3.nif", _reg("t/post3.nif", _ring(20, 0, 400)), pos=(600, 0, 0))
    th = {"name": "p", "pieces": [post], "lo": [580, -20, 0], "hi": [620, 20, 400]}
    sc = SimpleNamespace(everything=lambda: [stall, post], ground=Flat(), resolve=lambda n: th)
    got = verbs.stand(sc, ["--for", "p", "--from", "0,0"])
    assert got["line"].startswith("stand ") and "heading 90" in got["line"] and got["moved"] > 0


def test_flush_verb_adds_one_row_and_answers_what_it_struck(tmp_path):
    wall = _piece("w", "t/wall5.nif", _reg("t/wall5.nif", _box([-10, -200, 0], [10, 200, 300])))
    _reg("t/sign.nif", SIGN)
    sc = SimpleNamespace(everything=lambda: [wall], resolve=lambda n: {"name": n, "pieces": [wall]}, space="exterior",
                         bases={"SignB": {"model": "t/sign.nif", "kind": "static"}}, place_id="ZZFlushTest", refs={}, files={})
    ops = verbs._flush(sc, ["SignB", "w", "90"], {"height": "150", "why": "the trader's sign"}, {"n": 0})
    assert ops[0]["op"] == "ref.add" and ops[0]["ref"]["pos"] == pytest.approx([12.0, 0.0, 150.0], abs=0.01)
    assert ops[0]["_flush"]["struck"] == "Ew (w)"
    with pytest.raises(ValueError, match="why"):
        verbs._flush(sc, ["SignB", "w", "90"], {}, {"n": 0})
