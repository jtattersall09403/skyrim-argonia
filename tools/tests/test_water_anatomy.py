"""The water study's arithmetic on made shapes: which way a sliding texture moves and how fast, whether its loop closes, where a
plane is wet, and how a placed fall turns. No game file is read."""

import numpy as np
import pytest

from tools.water import anatomy as A
from tools.water.falls import turn
from tools.water.held import kind

# a sheet 100 wide falling 400 down its own -Z, two texture tiles down it
P = np.array([[-50, 0, 0], [50, 0, 0], [50, 0, -400], [-50, 0, -400]], float)
UV = np.array([[0, 0], [1, 0], [1, 2], [0, 2]], float)
I = np.array([[0, 1, 2], [0, 2, 3]])


def slide(rate):
    return [{"drives": "v offset", "per_second": rate}]


def test_a_falling_sheet_moves_down_at_tile_length_times_tiles_a_second():
    v = A.moves(P, UV, I, slide(-0.5), [1.0, 1.0])["v"]
    assert v["units_a_tile"] == pytest.approx(200, abs=1)
    assert v["units_per_second"] == pytest.approx(100, abs=1)
    assert v["way"][2] < -0.9


def test_the_other_sign_runs_up_and_a_scaled_texture_runs_slower():
    assert A.moves(P, UV, I, slide(0.5), [1.0, 1.0])["v"]["way"][2] > 0.9
    assert A.moves(P, UV, I, slide(-0.5), [1.0, 2.0])["v"]["units_per_second"] == pytest.approx(50, abs=1)


def test_a_stretched_sheet_runs_faster_at_the_same_setting():
    assert A.moves(P * [1, 1, 2], UV, I, slide(-0.5), [1.0, 1.0])["v"]["units_per_second"] == pytest.approx(200, abs=1)


class Made:
    def __init__(self, *blocks):
        self.blocks = blocks

    def get(self, i):
        return self.blocks[i] if 0 <= i < len(self.blocks) else None


class B(dict):
    def __init__(self, type, **f):
        super().__init__(f)
        self.type = type


def test_a_planes_wet_box_hangs_below_its_surface():
    h = 512 / A.UNITS_A_METRE
    m = {f"m{r}{c}": float(r == c) for r in "1234" for c in "1234"} | {"m34": -h}
    n = Made(B("bhkBoxShape", Dimensions=dict(x=h, y=h, z=h)), B("bhkTransformShape", Transform=m, Shape=0))
    assert A.swim_box(n, B("bhkSimpleShapePhantom", Shape=1)) == {"min": [-512, -512, -1024], "max": [512, 512, 0]}


def test_a_piece_turned_a_quarter_faces_the_way_the_repository_turns_it():
    from tools.places.xform import rotation
    r = (0.2, -0.1, np.pi / 2)
    assert np.allclose(turn(*r), np.asarray(rotation(r))[:3, :3])
    assert np.allclose(turn(0, 0, np.pi / 2) @ [0, -1, 0], [-1, 0, 0], atol=1e-6)


def test_each_held_piece_is_told_by_its_kind():
    assert kind("effects\\fxwaterfallthin512x128.nif") == "falling sheet"
    assert kind("water\\water1024.nif") == "water sheet, swum in or stood in"
    assert kind("effects\\fxrapidsringheavy.nif") == "rapids and foam"


def test_a_loop_closes_on_whole_tiles_only():
    def jump(last):
        keys = [{"Time": 0.0, "Value": 0.0}, {"Time": 2.0, "Value": last}]
        n = Made(B("NiFloatInterpolator", Data=1), B("NiFloatData", Data={"Keys": keys, "Interpolation": 1}))
        c = B("c", **{"Interpolator": 0, "Controlled Variable": 8, "Start Time": 0.0, "Stop Time": 2.0, "Frequency": 1.0, "Phase": 0.0, "Flags": 72})
        return A.track(n, c, {8: "v offset"})
    assert jump(-1.0)["jump"] == 0 and jump(-1.0)["per_second"] == -0.5
    assert jump(-0.6)["jump"] == pytest.approx(0.4)
