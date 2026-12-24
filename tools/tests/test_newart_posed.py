"""A still body's pose: joints stay joined, limbs point where they are aimed, a later aim starts from the one above it."""
import numpy as np

from tools.newart.posed import between, pose


def test_a_pose_keeps_each_bones_length_and_points_it_where_it_is_aimed():
    at = lambda *p: np.hstack([np.eye(3), np.array(p, float)[:, None]])  # noqa: E731
    rest = {"root": ("", at(0, 0, 0)), "com": ("root", at(0, 0, 70)), "thigh": ("com", at(5, 0, 68)), "calf": ("thigh", at(5, 0, 34)),
            "foot": ("calf", at(5, 0, 6)), "toe": ("foot", at(5, 8, 2))}
    p = pose(rest, "com", (0, 10, 10), {"com": ((1, 0, 0), 10)}, {("thigh", "calf"): (0, 1, 0), ("calf", "foot"): (0, 1, -1)})
    far = lambda a, b, q: np.linalg.norm(q[b][:, 3] - q[a][:, 3])  # noqa: E731
    flat = {k: v[1] for k, v in rest.items()}
    for a, b in (("com", "thigh"), ("thigh", "calf"), ("calf", "foot"), ("foot", "toe")):
        assert abs(far(a, b, p) - far(a, b, flat)) < 1e-6
    assert np.allclose(p["calf"][:, 3] - p["thigh"][:, 3], [0, 34, 0])
    assert np.allclose(p["com"][:, 3], [0, 10, 10])
    assert np.allclose(between([0, 0, 1], [0, 0, -1]) @ [0, 0, 1], [0, 0, -1])
