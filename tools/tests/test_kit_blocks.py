"""A kit place's street blocks in the build: used only while every piece stands as it stood."""
import json

from tools.places import kit_blocks as B
from tools.places import kit_intake as K

WALL = {"edid": "ArgoniaKitX_Wall", "model": "Argonia/X/Wall.nif", "bounds": [[0, 0, 0], [1, 1, 1]], "sig": "STAT"}


def _plan(tmp_path, monkeypatch, moved=False, files=("blocks/a.nif", "solids/Wall.nif")):
    for f in files:
        (p := tmp_path / "derived" / "argonia-x" / "meshes" / "Argonia" / "X" / f).parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"x")
    monkeypatch.setattr(B, "DERIVED", tmp_path / "derived")
    monkeypatch.setattr(B, "load", lambda: {"W": WALL})
    rows = [{"id": f"p.{i}", "base": "W", "kind": "static", "pos": [i, 0, 0], "rot": [0, 0, 0], "scale": 1, "space": "exterior",
             "cell": [0, 0], "kit": {"id": str(i)}} for i in range(3)]
    d = tmp_path / "p"
    d.mkdir()
    (d / B.FILE).write_text(json.dumps({"namespace": "x", "blocks": [{
        "name": "0_-1", "pos": [5, 5, 0], "model": "Argonia/X/blocks/a.nif", "bounds": WALL["bounds"],
        "members": {r["id"]: K.pose_key(r) for r in rows[:2]}}]}))
    rows[1]["emittance"] = "night"            # a piece with a window: the block that draws it glows by the same hour
    if moved:
        rows[1]["pos"] = [50, 0, 0]
    return rows, *B.apply(rows, d, lambda n: "fk:" + n, {(0, 0): 1}, lambda x, y: (0, 0))


def test_a_block_draws_its_pieces_and_each_piece_stays_solid(tmp_path, monkeypatch):
    rows, own, notes = _plan(tmp_path, monkeypatch)
    assert not notes and len(rows) == 4
    assert rows[3]["emittance"] == "night"
    assert [r["base"] for r in rows] == ["fk:stat:solid:W", "fk:stat:solid:W", "W", "fk:stat:block:p:0_-1"]
    assert sorted(o["model"] for o in own) == ["Argonia/X/blocks/a.nif", "Argonia/X/solids/Wall.nif"]


def test_a_moved_piece_or_a_missing_file_leaves_the_block_out(tmp_path, monkeypatch):
    rows, own, notes = _plan(tmp_path, monkeypatch, moved=True)
    assert len(rows) == 3 and not own and "p.1 has moved" in notes[0]
    (tmp_path / "2").mkdir()
    rows, own, notes = _plan(tmp_path / "2", monkeypatch, files=("blocks/a.nif",))
    assert len(rows) == 3 and not own and "solids/Wall.nif" in notes[0]


def test_a_model_taken_in_again_under_its_old_name_leaves_the_old_drawing_out(tmp_path, monkeypatch):
    import os
    _plan(tmp_path, monkeypatch)
    new = tmp_path / "2" / "derived" / "argonia-x" / "meshes" / "Argonia" / "X" / "Wall.nif"
    new.parent.mkdir(parents=True)
    new.write_bytes(b"y")
    os.utime(new, (4e9, 4e9))
    rows, own, notes = _plan(tmp_path / "2", monkeypatch)
    assert len(rows) == 3 and not own and "made again" in notes[0]


def test_the_built_checks_read_what_stands_there_never_the_block_that_draws_it(tmp_path, monkeypatch):
    """An arrival in the open street lay inside the box of its 40 m block, and 109 doors were called blocked."""
    from tools.places import check as C
    rows, *_ = _plan(tmp_path, monkeypatch)
    for i, r in enumerate(rows):
        r["fk"] = f"fk{i}"
    m = C.mine({"plan": {"refs": rows}, "dump": {"refs": [dict(r) for r in rows], "actors": [], "npcs": []}})
    assert [r["id"] for r in m["rows"].values()] == ["p.0", "p.1", "p.2"] and len(m["refs"]) == 3


def test_a_light_kits_pieces_are_joined_as_they_are_made():
    """Tsonac and Thorn carry their shade in the corners' colours; cutting them opened holes and lost it (2026-12-24)."""
    import numpy as np

    from tools.kits.economy import blocks as E
    P, U = np.array([[0., 0, 0], [1, 0, 0], [0, 1, 0]]), np.zeros((3, 2), "f4")
    N, tri, C = np.tile([0., 0, 1], (3, 1)), np.array([[0, 1, 2]], "i4"), np.full((3, 4), .5, "f4")
    memo = {"a": [(("wall.dds", "x"), "a.nif|0", P, U, N, tri, C)],
            "b": [(("wall.dds", "x"), "b.nif|0", P, U, N, tri, C * .5), (("wall.dds", "lit"), "b.nif|1", P, U, N, tri, C)]}
    got = E.whole([("a", np.zeros(3), np.eye(3)), ("b", np.array([5., 0, 0]), np.eye(3) * 2)], np.zeros(3), memo)
    assert set(got) == {("wall.dds", "x"), ("wall.dds", "lit")}          # one picture in two looks stays two shapes
    donor, p, u, n, i, c = got["wall.dds", "x"]
    assert donor == "a.nif|0" and i.tolist() == [[0, 1, 2], [3, 4, 5]] and p[4].tolist() == [7, 0, 0]
    assert np.allclose(np.linalg.norm(n, axis=1), 1) and c[:, 0].tolist() == [.5] * 3 + [.25] * 3
