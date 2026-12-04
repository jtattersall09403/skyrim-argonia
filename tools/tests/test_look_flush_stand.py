"""`flush` (a piece set into a wall, post or roof by the target's real triangles) and the nearest free stand
(standpoint.find, `stand --for`, `at --stand` moved), on made-up meshes."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from tools.places import shape, xform
from tools.places.look import framing, hands, rays, standpoint, verbs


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
    got = standpoint.find([stall, post], Flat(), standpoint.subject([post]), start=(0, 0), near=True)
    assert math.dist(got["stand"][:2], (0, 0)) < 400 and got["in_view"] >= 0.9
    assert framing.inside_mesh([stall], got["stand"]) is None


def test_a_porch_building_is_seen_whole_from_its_door_side_at_ten_metres_or_more():
    """Jal-Veesa's general store, dockmaster's and bunkhouse (large buildings on decks) had no stand: the search
    kept near a start inside them. A building is stood off to fit the frame, square on its door's side."""
    house = _piece("h", "t/house.nif", _reg("t/house.nif", _box([-500, -300, 0], [500, 300, 600])), kind="building")
    sub = standpoint.subject([house], door=(500, 0))
    got = standpoint.find([house], Flat(), sub)
    assert got["distance"] >= standpoint.BUILDING_OFF and got["in_view"] >= 0.9
    assert got["stand"][0] > 500 and got["heading"] == pytest.approx(270, abs=30)   # east, on the door's side


def test_a_fire_high_beside_a_great_trunk_is_looked_up_at_past_the_trunk():
    """Row C3H45S7D7E4D8PAXR0CAVT3517: a fire high beside the great tree, where the walk's stand saw only trunk and
    deck: the stand has the fire in view, not the trunk, and pitches up to it."""
    trunk = _piece("t", "t/trunk.nif", _reg("t/trunk.nif", _ring(150, 0, 1500)), pos=(-300, 0, 0), kind="tree")
    fire = _piece("f", "t/fire.nif", _reg("t/fire.nif", _box([-40, -40, 0], [40, 40, 60])), pos=(0, 0, 700))
    got = standpoint.find([trunk, fire], Flat(), standpoint.subject([fire]), start=(-700, 0))
    assert got["in_view"] >= 0.9 and got["pitch"] > 20
    assert standpoint.in_view(rays.Boxes([trunk, fire]), standpoint.subject([fire]), [-700, 0, 120])[0] < 0.5


def test_the_underside_of_a_deck_is_looked_up_at_from_beside_it():
    """The elders' deck's underside: the walk's stand stood under the deck facing away (only sand in frame). The
    stand faces the deck's centre, pitched up, with the deck in view."""
    deck = _piece("d", "t/deck.nif", _reg("t/deck.nif", _box([-300, -300, 300], [300, 300, 330])))
    got = standpoint.find([deck], Flat(), standpoint.subject([deck]))
    c = np.array([0, 0, 315])
    to = c[:2] - np.array(got["stand"][:2])
    assert got["pitch"] > 0 and got["in_view"] >= 0.9
    assert got["heading"] == pytest.approx(math.degrees(math.atan2(to[0], to[1])) % 360, abs=1)


def test_stand_verb_prints_position_heading_pitch_and_share_in_view():
    stall = _piece("s", "t/stall3.nif", _reg("t/stall3.nif", _box([-100, -100, 0], [100, 100, 250])))
    post = _piece("p", "t/post3.nif", _reg("t/post3.nif", _ring(20, 0, 400)), pos=(600, 0, 0))
    th = {"name": "p", "pieces": [post], "lo": [580, -20, 0], "hi": [620, 20, 400]}
    sc = SimpleNamespace(everything=lambda: [stall, post], ground=Flat(), resolve=lambda n: th, space="exterior")
    got = verbs.stand(sc, ["--for", "p", "--from", "0,0"])
    assert got["line"].startswith("stand ") and " pitch " in got["line"] and "in view" in got["line"]
    assert got["in_view"] >= 0.9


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


def test_a_hearth_is_sized_by_what_stands_above_the_land():
    """Karsh-Naal's Campfire01LandBurningRocks01: its ground disc 4.7 m wide lies under the land; the stand fits the
    fire and its stones, not the buried disc."""
    hearth = _piece("c", "t/hearth.nif", _reg("t/hearth.nif", np.concatenate(
        [_box([-165, -165, -30], [165, 165, -10]), _box([-50, -50, 0], [50, 50, 60])])))
    whole, above = standpoint.subject([hearth]), standpoint.subject([hearth], ground=Flat())
    assert above["radius"] < 80 < whole["radius"]
    assert standpoint.stand_off(above) < 250 < standpoint.stand_off(whole)
