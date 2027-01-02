"""The shapes of Precision's blocks are laid on the flesh: `lay` gives the multipliers that Precision turns back into the shape asked
for, and the check refuses what made shapes of 4.8 units and blows that land twice."""
import json

import numpy as np

from tools.newworld import precision as P
from tools.newworld import precision_fit as F


def _again(c: dict, capsule) -> tuple[np.ndarray, np.ndarray, float]:
    bone = {"at": np.zeros(3), "turn": np.eye(3), "scale": 1.0, "capsule": capsule, "flesh": np.zeros((0, 3))}
    return F.shape(bone, c, 1.0)


def capsule_short(near, far) -> bool:
    """A ball on a bone with a shape of its own is never quite round: its line can't be shorter than the one between its ends' directions."""
    return bool(np.allclose(near, far))


def test_lay_is_undone_by_precisions_own_sum():
    k = P.HAVOK_SCALE
    for cap in (None, (np.array([7.0, -1.0, 0.0]) / k, np.array([1.0, 2.0, -1.0]) / k, 6.0 / k)):
        for near, far in (((0, 0, 0), (30, 5, -4)), ((4, 3, 2), (4, 3, 2))):
            near, far = np.array(near, float), np.array(far, float)
            a, b, r = _again(F.lay(cap, near, far, 12.0), cap)
            assert abs(r - 12.0) < 0.1
            assert np.allclose((a + b) / 2, (near + far) / 2, atol=1.0)
            assert abs(np.linalg.norm(a - b) - np.linalg.norm(far - near)) < (3.0 if capsule_short(near, far) else 1.0)


def _with(change) -> list[str]:
    meas, blocks = json.loads(P.MEASURED.read_text()), json.loads(P.BLOCKS.read_text())
    change(next(b for b in blocks["blocks"] if b["id"] == "sabrecat"))
    return P.faults(meas, blocks)


def test_a_blow_of_several_shapes_shares_an_id_and_no_shape_says_radius():
    assert any("lands twice" in f for f in _with(lambda b: b["attacks"][0]["collisions"][0].pop("ID")))
    assert any("Radius never widens" in f for f in _with(lambda b: b["attacks"][0]["collisions"][0].update(Radius=20)))


def test_a_boss_with_a_blow_in_no_block_is_a_fault():
    assert any("xalbok-wamasu" in f and "attackStart_Attack1" in f for f in _with(lambda b: b["attacks"].pop(0)))


def test_a_waiting_block_is_not_written():
    blocks = json.loads(P.BLOCKS.read_text())
    assert "hydra-1" in {b["id"] for b in blocks["blocks"]}
    assert "Leg_L[34]" not in P.render(blocks)
