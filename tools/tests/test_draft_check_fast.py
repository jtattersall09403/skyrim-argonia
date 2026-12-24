"""The draft check in the lane check's time (2026-12-09: Helstrom's took 1,031 s, 907 s of it measuring the plain walls
of 54 rooms afresh in each worktree): the rooms' walls kept in one store every worktree shares, a seat judged to the
ground's own step, and a rule-scoped run for the look after a hand change."""
import inspect

from tools.places import rulings
from tools.places.draft import check as C


def test_a_rooms_walls_are_measured_once_for_every_worktree(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_GLAZE_STORE", str(tmp_path / "glaze"))
    places = tmp_path / "places"
    sdir = places / "p" / "spaces" / "Hut"
    sdir.mkdir(parents=True)
    (sdir / "refs.jsonl").write_text('{"id": "p.A"}\n')
    calls = []
    import tools.places.interiors as I
    monkeypatch.setattr(I, "room_open_glaze", lambda place, space: calls.append(space) or [{"m2": 0.5}])
    assert rulings._glaze_cached("p", "Hut", places, None) == [{"m2": 0.5}]
    assert rulings._glaze_cached("p", "Hut", places, None) == [{"m2": 0.5}] and calls == ["Hut"]   # kept
    assert list((tmp_path / "glaze" / "p").glob("Hut.*.json"))
    (sdir / "refs.jsonl").write_text('{"id": "p.A"}\n{"id": "p.B"}\n')                           # the room changed
    rulings._glaze_cached("p", "Hut", places, None)
    assert calls == ["Hut", "Hut"]


def test_a_seat_is_judged_to_the_grounds_own_step():
    """LOOK115HORSE and LOOK115PLACE failed 1.7 units off their rule: the game's ground heights come in steps of 8
    units (VHGT), as the build's seat check uses; a miss under that is never seen."""
    from tools.places import check as BC
    assert C.SEAT_TOL == BC.SEAT_TOL == 8.0


def test_the_scoped_run_names_its_rules_and_refuses_others(capsys):
    assert C.main(["helstrom", "--only", "nonsense"]) == 2
    assert "--only" in capsys.readouterr().out
    for name in C.SCOPES:                          # each rule it offers is one the scoped run reads and says what it is
        assert f'"{name}" in names' in inspect.getsource(C.scoped), name


def test_check_my_place_passes_a_scoped_run_through():
    from pathlib import Path
    s = (Path(__file__).resolve().parents[2] / "tooling/check_my_place.sh").read_text()
    assert 'draft check "$1" --only' in s


def test_a_read_only_run_parses_each_bundle_once_and_scenes_share_the_place_read(tmp_path, monkeypatch):
    """2026-12-10: a Helstrom draft check parsed bundles 1,397 times and deep-copied the whole place for each of 150
    scenes (235 s uncached; 143 s after, the same findings)."""
    from tools.places import edits
    from tools.places.draft import check as Ck, io
    calls = []
    monkeypatch.setattr(io, "_load", lambda bdir: calls.append(bdir) or object())
    b = tmp_path / "b"
    b.mkdir()
    (b / "bundle.json").write_text("{}")
    assert Ck._read_only(lambda: [io.load("b", tmp_path), io.load("b", tmp_path)])[0] is not None
    assert len(calls) == 1 and not io.READ_ONLY and not io._LOADED          # once in the run, cleared after it
    io.load("b", tmp_path); io.load("b", tmp_path)
    assert len(calls) == 3                                                   # outside a read-only run: every time
    p = tmp_path / "pl"
    (p / "spaces/exterior").mkdir(parents=True)
    (p / "place.json").write_text('{"source_id": "s"}')
    (p / "spaces/exterior/refs.jsonl").write_text('{"id": "a", "pos": [0, 0, 0]}\n')
    monkeypatch.setattr(edits, "PEOPLE_LAZY", True)
    first = edits.load_place(p)
    shared = edits.load_place(p, share=True)
    again = edits.load_place(p, share=True)
    assert shared["spaces"] is again["spaces"] and first["spaces"] is not shared["spaces"]


def test_a_hang_asked_in_the_models_frame_answers_as_the_posed_cloud():
    """hung_from asks an upright piece in its own frame (no cloud posed): the same answer as the posed cloud."""
    import numpy as np
    from types import SimpleNamespace
    from tools.places.look import geom
    rng = np.random.default_rng(3)
    for _ in range(200):
        P = rng.uniform(-300, 300, (400, 3)).astype(np.float32)
        a, sc = rng.uniform(0, 6.3), rng.uniform(0.5, 2.0)
        M = np.eye(4)
        M[:2, :2] = sc * np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        M[2, 2] = sc
        M[:3, 3] = rng.uniform(-1000, 1000, 3)
        mod = SimpleNamespace(P=P, cols=np.ones((1, 6)))
        world = P.astype(float) @ M[:3, :3].T + M[:3, 3]
        T = SimpleNamespace(M=M, _mod=mod, tilted=False, P=world)
        x, y, z = world[rng.integers(len(world))] + rng.uniform(-40, 40, 3)
        d = np.hypot(world[:, 0] - x, world[:, 1] - y)
        want = bool(((d <= geom.HANG_REACH) & (world[:, 2] >= z - 20) & (world[:, 2] <= z + 30)).any())
        assert geom._holds_near(T, x, y, z - 20, z + 30) == want
