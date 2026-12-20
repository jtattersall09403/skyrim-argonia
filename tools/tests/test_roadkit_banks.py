"""A kit road lies on the land: a carriageway standing over the land beside it, or a wall on dry land, is a fault
(tools/newworld/roadkit.py bank_faults)."""
import numpy as np

from tools.newworld import roadkit as rk
from tools.newworld import roadpieces as rp

U = rp.UPM


class G:
    water = -1000.0

    def __init__(self, land):
        self.land = land

    def z(self, x, y):
        return np.full(np.size(x), self.land, float)

    def wet(self, x, y):
        return np.zeros(np.size(x), bool)


def _deck(z):
    a = np.array([[-50 * U, -3 * U, z], [50 * U, -3 * U, z], [50 * U, 3 * U, z]])
    b = np.array([[-50 * U, -3 * U, z], [50 * U, 3 * U, z], [-50 * U, 3 * U, z]])
    return np.stack([a, b])


def _setup(monkeypatch, top):
    s = np.column_stack([np.linspace(-40 * U, 40 * U, 161), np.zeros(161)])
    monkeypatch.setattr(rp, "spines", lambda: ({"r": s}, {}, {}))
    monkeypatch.setattr(rk, "patch_dz", lambda x, y: np.zeros(np.size(x)))
    tris = {"road": _deck(top), "walls": _deck(top + 100)[:1]}
    monkeypatch.setattr(rk, "placed_tris", lambda r: tris[r["cls"]])


def test_road_on_the_land_passes(monkeypatch):
    _setup(monkeypatch, 15.0)
    assert rk.bank_faults(G(0.0), [{"road": "r", "cls": "road"}]) == []


def test_bank_fails(monkeypatch):
    _setup(monkeypatch, 120.0)
    f = rk.bank_faults(G(0.0), [{"road": "r", "cls": "road"}])
    assert f and "over the land beside them" in f[0]


def test_wall_on_dry_land_fails(monkeypatch):
    _setup(monkeypatch, 15.0)
    f = rk.bank_faults(G(0.0), [{"road": "r", "cls": "road"}, {"road": "r", "cls": "walls"}])
    assert any("wall piece on dry land" in x for x in f)
