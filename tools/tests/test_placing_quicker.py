"""The kit's put.py answers the same with its slow lines done quicker (tools/places/placing/quicker.py)."""
import importlib.util
import subprocess
from pathlib import Path

import numpy as np
import pytest

from tools.places.placing import quicker
from tools.tests.test_placing_fast import boxes

KIT = Path.home() / "codex-city-kit-builder"


def load(f, name):
    spec = importlib.util.spec_from_file_location(name, f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_kits_own_answers(tmp_path):
    got = subprocess.run(["git", "-C", str(KIT), "show", "origin/main:kits/core/furnish/put.py"], capture_output=True) if KIT.exists() else None
    if got is None or got.returncode:
        pytest.skip("the kit's furnishing code is not here")
    f = tmp_path / "put.py"
    f.write_bytes(got.stdout)
    was, now = load(f, "put_was"), quicker.quicken(load(f, "put_now"))
    assert now.Boxes.inside is quicker._inside, "put.py's Boxes.inside has changed: write quicker.py from it again"
    assert now.Thing.layers is not was.Thing.layers and now.Thing.layers.__module__ == quicker.__name__, "put.py's Thing has changed: write quicker.py from it again"
    assert all(quicker.reads_the_shell_alone(was.Room, n) for n in quicker.WALLS) and not quicker.reads_the_shell_alone(was.Room, "spot")
    c, h, R = boxes()
    p = np.random.default_rng(6).random((3000, 3)) * 6
    a, b = (m.Boxes([(x, 2 * y, z) for x, y, z in zip(c, h, R)]) for m in (was, now))
    assert a.inside(p, 0.02).any() and np.array_equal(a.inside(p, 0.02), b.inside(p, 0.02))
    t = np.random.default_rng(7).random((400, 1, 3)) * 6 + np.random.default_rng(8).random((400, 3, 3))
    a, b = (m.Drawn(t, [(x, 2 * y, z) for x, y, z in zip(c, h, R)]) for m in (was, now))
    assert type(b).cast is not type(a).cast and (a.cast(p, [0.6, 0.8, 0.0], 2.0) < 2).any()
    assert all(np.array_equal(a.cast(p, d, most), b.cast(p, d, most)) for d in ([0.6, 0.8, 0.0], [0.0, 0.0, -1.0]) for most in (0.7, 30.0)) and np.array_equal(a.inside(p), b.inside(p))
    piece = dict(middle=[0.1, 0.0], layers=[dict(z=[0, 0.4], outlines=[[[-0.5, -0.2], [0.5, -0.2], [0.5, 0.2]]]), dict(z=[0.4, 1], outlines=[[[-0.5, 0], [0.1, 0], [0, 0.2]]])])
    a, b = (m.Thing(dict(id="t"), piece, [1.0, 2.0, 0.5, 0.7]) for m in (was, now))
    for _ in range(2):
        for (l0, h0, o0), (l1, h1, o1) in zip(a.layers(), b.layers()):
            assert (l0, h0) == (l1, h1) and all(np.array_equal(x, y) for x, y in zip(o0, o1))
        assert np.array_equal(a.middle(), b.middle()) and a.half((0.6, 0.8)) == b.half((0.6, 0.8))
        for t in (a, b):
            t.pose[3] = 1.9            # moved: said anew
    walls = [((x, y, 1.25), (a, b, 2.5), np.eye(3)) for x, y, a, b in ((0, 3.1, 6, 0.2), (0, -3.1, 6, 0.2), (3.1, 0, 0.2, 6), (-3.1, 0, 0.2, 6), (1, 2.8, 0.4, 0.4))]
    a, b = (object.__new__(m.Room) for m in (was, now))
    a.world, b.world = was.Boxes(walls), now.Boxes(walls)
    d, spot, half, us = np.array([0.0, 1.0]), np.array([0.0, 0.0, 0.0]), np.array([3.0, 3.0]), np.arange(-2.9, 2.9, 0.1)
    for _ in range(2):
        q = b.stands(d, spot, half, np.linspace(0.5, 1.7, 5), us)
        assert np.array_equal(q, a.stands(d, spot, half, np.linspace(0.5, 1.7, 5), us)) and np.ptp(q) > 0.2
        q[:] = 0                       # the asker's own to write on
        assert np.array_equal(a.true(d, spot, half), b.true(d, spot, half)) and a.run(d, spot, half, [0.5, 1.0]) == b.run(d, spot, half, [0.5, 1.0])


def test_a_pose_asked_again_is_the_same_one_and_is_let_go_between_rooms(monkeypatch):
    from tools.places import shape
    from tools.places.look import geom
    from tools.places.placing import quicker, rooms
    asked = []
    monkeypatch.setattr(shape, "posed", lambda p: asked.append(p["id"]) or object())
    monkeypatch.setattr(geom, "_in_world", geom._in_world)
    quicker.look_kept()
    quicker.look_kept()         # once a process, however often it is asked for
    p, q = ({"id": k, "model": "a.nif", "m": np.eye(4) * s} for k, s in (("p", 1), ("q", 2)))
    a = shape.posed(p)
    assert shape.posed(dict(p, m=np.eye(4))) is a and shape.posed(q) is not a and asked == ["p", "q"]
    rooms.forget()
    assert shape.posed(p) is not a
