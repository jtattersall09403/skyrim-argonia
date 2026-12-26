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
    from tools.places import shape, use_space
    from tools.places.look import geom
    from tools.places.placing import quicker, rooms
    asked = []
    monkeypatch.setattr(shape, "posed", lambda p: asked.append(p["id"]) or object())
    monkeypatch.setattr(geom, "_in_world", geom._in_world)
    monkeypatch.setattr(use_space, "_others", use_space._others)
    quicker.look_kept()
    quicker.look_kept()         # once a process, however often it is asked for
    p, q = ({"id": k, "model": "a.nif", "m": np.eye(4) * s} for k, s in (("p", 1), ("q", 2)))
    a = shape.posed(p)
    assert shape.posed(dict(p, m=np.eye(4))) is a and shape.posed(q) is not a and asked == ["p", "q"]
    rooms.forget()
    assert shape.posed(p) is not a


def test_the_open_floor_is_read_as_the_kit_reads_it_with_each_thing_taken_away(tmp_path, monkeypatch):
    got = subprocess.run(["git", "-C", str(KIT), "archive", "origin/main", "--", ":(glob)kits/core/**/*.py"], capture_output=True) if KIT.exists() else None
    if got is None or got.returncode:
        pytest.skip("the kit's furnishing code is not here")
    subprocess.run(["tar", "-x", "-C", str(tmp_path)], input=got.stdout, check=True)
    monkeypatch.syspath_prepend(str(tmp_path / "kits/core"))
    old, new = (load(tmp_path / "kits/core/furnish/check.py", n) for n in ("check_was", "check_now"))
    quicker.quicken_check(new)
    assert new.Floors.maps.__module__ == quicker.__name__, "check.py's Floors has changed: write quicker.quicken_check from it again"
    rng = np.random.default_rng(3)
    shape = 90, 70
    bare = [np.zeros(shape, bool) for _ in range(3)]            # a floor, a floor of two rooms, and one nobody stands on
    bare[0][5:80, 4:66] = True
    bare[1][10:40, 10:50] = bare[1][44:70, 20:60] = True
    things = {k: rng.integers([5, 5], [70, 60], 2) + np.stack(np.meshgrid(np.arange(8), np.arange(6), indexing="ij"), -1).reshape(-1, 2) for k in range(12)}

    def floors(m):
        F = object.__new__(m.Floors)
        F.z, F.bare, F.lo = [0.0, 3.0, 6.0], bare, np.zeros(2)
        F.under = lambda t, q, _shape: things[t] if (t % 2) * 3.0 == q else np.zeros((0, 2), int)
        return F
    a, b = floors(old), floors(new)
    for gone in (None, *things):
        with_ = [t for t in things if t != gone]
        one, two = a.maps(with_), b.maps(with_)
        for x, y in zip(one, two):
            for p, q in zip(x, y):
                assert p.dtype == q.dtype and np.array_equal(p, q)
                for spot in rng.uniform([0, 0], [90 * old.CELL, 70 * old.CELL], (6, 2)):
                    assert a.at(p, spot, 0.6) == b.at(q, spot, 0.6) == b.at(q, spot, 0.6)
    assert len(b._parts) <= 1 + len(things) + 2


def test_a_piece_stands_in_the_world_as_the_look_has_it(monkeypatch):
    from tools.places import shape, use_space
    from tools.places.look import geom, outline
    from tools.places.placing import quicker
    t = np.random.default_rng(5).random((40, 3, 3)).astype("f") * 200
    monkeypatch.setattr(outline, "model_tris", lambda k, *_: None if k == "none.nif" else t)
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = [[0.6, -0.8, 0], [0.8, 0.6, 0], [0, 0, 1.3]], [1234.5, -77.25, 3.1]
    was = geom._in_world.__wrapped__("a.nif", m.tobytes())
    monkeypatch.setattr(shape, "posed", lambda p: p)
    monkeypatch.setattr(geom, "_in_world", geom._in_world)
    monkeypatch.setattr(use_space, "_others", use_space._others)
    quicker.look_kept()
    now = geom._in_world("a.nif", m.tobytes())
    assert all(np.array_equal(a, b) and a.dtype == b.dtype for a, b in zip(was, now)) and geom._in_world("none.nif", m.tobytes()) is None


def test_what_stands_about_a_piece_is_found_once_for_the_three_that_ask(monkeypatch):
    from tools.places import shape, use_space
    from tools.places.look import geom
    from tools.places.placing import quicker, rooms
    asked = []
    monkeypatch.setattr(shape, "posed", lambda p: p)
    monkeypatch.setattr(geom, "_in_world", geom._in_world)
    monkeypatch.setattr(use_space, "_others", lambda p, ps: asked.append(1) or iter([(q, None) for q in ps if q is not p]))
    quicker.look_kept()
    p, q, r = {"id": "p"}, {"id": "q"}, {"id": "r"}
    room = [p, q]
    assert [list(use_space._others(p, room)) for _ in range(3)] == [[(q, None)]] * 3 and len(asked) == 1
    room.append(r)
    assert list(use_space._others(p, room)) == [(q, None), (r, None)] and list(use_space._others(q, room)) == [(p, None), (r, None)] and len(asked) == 3
    assert list(use_space._others(q, [q, r])) == [(r, None)]
    rooms.forget()
    assert use_space._others.last[0] is None


def test_a_worktrees_link_to_a_file_is_that_file(tmp_path):
    from tools.places import cold
    (tmp_path / "main").mkdir()
    (tmp_path / "main" / "a.jsonl").write_text("{}")
    (tmp_path / "lane").symlink_to(tmp_path / "main")
    assert cold.stat_of(tmp_path / "lane" / "a.jsonl") == cold.stat_of(tmp_path / "main" / "a.jsonl")
    assert cold.stat_of(tmp_path / "none")[0][1:] == (None, None)
