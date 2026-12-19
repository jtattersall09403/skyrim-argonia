"""A canopy tree with root arches under a closed trunk is seated by the trunk's base (audit._trunk, audit.ring_of)."""
import math

import numpy as np

from tools.newworld.place import audit as A

U = A.UPM


def _tube(r, z0, z1, n=16):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    V = np.array([[r * math.cos(t), r * math.sin(t), z] for z in (z0, z1) for t in a]) * U
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [[i, j, n + i], [j, n + j, n + i]]
    return V, np.array(F)


def _join(*parts):
    V, F, off = [], [], 0
    for v, f in parts:
        V.append(v)
        F.append(f + off)
        off += len(v)
    return np.concatenate(V), np.concatenate(F)


def _legs(r, z0, z1, sectors):
    """Thin vertical arches (slivers) standing at the given sectors of eight, at radius r."""
    parts = []
    for k in sectors:
        t = (k + 0.5) * math.pi / 4 - math.pi
        c = np.array([r * math.cos(t), r * math.sin(t)])
        v, f = _tube(0.03, z0, z1, 4)
        parts.append((v + np.r_[c * U, 0], f))
    return _join(*parts)


def test_a_closed_trunk_over_arched_roots_is_seated_by_its_base():
    V, F = _join(_tube(0.5, 0.4, 3.0), _legs(0.5, -1.0, 0.4, range(5)))
    ring, foot = A._trunk(V, F)
    assert foot is not None
    assert abs(foot[0, 2] / U - 0.4) <= 0.11           # the trunk's base
    assert ring[0, 2] / U < foot[0, 2] / U - A.FOOT_RISE_M + 1e-6   # the arches' ring is lower
    prof = {"trunk": ring, "foot": foot}
    assert A.ring_of(prof, "canopy_tree") is foot and A.ring_of(prof, "palm") is ring


def test_a_trunk_closed_to_its_foot_keeps_its_ring():
    V, F = _tube(0.5, -0.5, 3.0)
    ring, foot = A._trunk(V, F)
    assert foot is None
