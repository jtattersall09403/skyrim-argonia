"""A road point under a kit road's paving is judged by the kit road's own centre on the walking mesh
(tools/navmesh/checks.py kit_walked)."""
import numpy as np
from scipy.spatial import cKDTree

from tools.navmesh import checks


class Ras:
    def __init__(self, top):
        self.top = top

    def top_dist(self, x, y, z, margin):
        return np.abs(np.asarray(z, float) - self.top)


def _mesh(z):
    v = np.array([[-500.0, -500.0, z], [500.0, -500.0, z], [0.0, 500.0, z]])
    return v, np.array([[0, 1, 2]])


def test_point_under_walked_kit_road_passes(monkeypatch):
    monkeypatch.setitem(checks._KIT, "t", cKDTree(np.array([[0.0, 0.0], [0.0, 100.0]])))
    pts = np.array([[120.0, 0.0]])            # 1.7 m off the centre, under the kerb: not on the mesh itself
    v, tv = _mesh(50.0)
    assert checks.kit_walked(pts, np.array([False]), v, tv, Ras(50.0)).all()


def test_blocked_kit_road_fails(monkeypatch):
    monkeypatch.setitem(checks._KIT, "t", cKDTree(np.array([[2000.0, 0.0]])))
    pts = np.array([[2100.0, 0.0]])
    v, tv = _mesh(50.0)                        # no walking mesh at the kit road's centre: blocked there
    assert not checks.kit_walked(pts, np.array([False]), v, tv, Ras(50.0)).any()


def test_mesh_off_the_paving_height_fails(monkeypatch):
    monkeypatch.setitem(checks._KIT, "t", cKDTree(np.array([[0.0, 0.0]])))
    v, tv = _mesh(50.0)
    assert not checks.kit_walked(np.array([[120.0, 0.0]]), np.array([False]), v, tv, Ras(400.0)).any()


def test_far_from_any_kit_road_unchanged(monkeypatch):
    monkeypatch.setitem(checks._KIT, "t", cKDTree(np.array([[0.0, 0.0]])))
    v, tv = _mesh(50.0)
    assert not checks.kit_walked(np.array([[900.0, 0.0]]), np.array([False]), v, tv, Ras(50.0)).any()
