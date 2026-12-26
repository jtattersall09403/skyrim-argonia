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


def test_street_blocks_that_no_longer_show_what_stands_there_fail_the_place(tmp_path, monkeypatch):
    """A rewrite remembered by hand is forgotten: a moved piece, a new one and a model made again each turn the check red."""
    _plan(tmp_path, monkeypatch, files=("Wall.nif", "blocks/a.nif", "solids/Wall.nif"))
    monkeypatch.setattr(B.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(B, "FEW", 5)
    monkeypatch.setattr(B, "looks", lambda raw: raw.partition(b"|")[0].decode())          # what is drawn, then what is solid
    d = tmp_path / "p"
    rows = [{"id": f"p.{i}", "base": "W", "kind": "static", "pos": [i, 0, 0], "rot": [0, 0, 0], "scale": 1, "kit": {"id": str(i)}} for i in range(2)]
    plan = json.loads((d / B.FILE).read_text())
    plan["blocks"][0]["drawn"] = B.drawn([WALL["model"]])
    (d / B.FILE).write_text(json.dumps(plan))
    assert B.stale(d, rows) == []
    assert "p.1 has moved" in B.stale(d, [rows[0], {**rows[1], "pos": [9, 0, 0]}])[0]
    assert "leave out 1 kit pieces, p.7" in B.stale(d, [*rows, {**rows[0], "id": "p.7"}])[0]
    (tmp_path / "derived/argonia-x/meshes/Argonia/X/Wall.nif").write_bytes(b"x|a shelf made solid")
    assert B.stale(d, rows) == []                     # other solids and the same look: the drawing stands
    (tmp_path / "derived/argonia-x/meshes/Argonia/X/Wall.nif").write_bytes(b"glowing")
    assert "made again" in B.stale(d, rows)[0]
    (tmp_path / "derived/argonia-x/meshes/Argonia/X/Wall.nif").unlink()
    assert B.stale(d, rows) == []                     # a machine without the kit's models judges the placements alone
    (d / B.FILE).unlink()
    assert B.stale(d, rows) == [] and "leave out 6" in B.stale(d, [{**rows[0], "id": f"q{i}"} for i in range(6)])[0]


def test_the_key_reads_what_a_model_shows(monkeypatch):
    import numpy as np

    from tools.places.assets import nifglb
    shape = {"P": np.zeros((3, 3)), "tex": ["wall.dds"], "pos": 10, "col": -1}
    monkeypatch.setattr(nifglb, "dump", lambda raw: {"shapes": [raw]})
    assert B.looks(shape) == B.looks(shape | {"pos": 99}) != B.looks(shape | {"tex": ["glow.dds"]})
    assert B.looks(shape) != B.looks(shape | {"P": np.ones((3, 3))})


def test_a_few_shaded_pieces_do_not_make_a_kit_light(monkeypatch):
    """Some of Gideon's models carry colours in their corners; joined whole for it, its streets were 11.6 million triangles."""
    from tools.kits.economy import blocks as E
    monkeypatch.setattr(E, "shaded", lambda f: f.startswith("s"))
    assert not E.light({"s1", "a", "b"}) and E.light({"s1", "s2", "a"})


def test_a_painted_part_of_a_cut_kit_keeps_its_paint(tmp_path, monkeypatch):
    """The red strakes of Gideon's boats were plain cedar once their street was one model."""
    import numpy as np

    from tools.kits.economy import blocks as E
    P, U, tri = np.eye(3, dtype="f4"), np.zeros((3, 2), "f4"), np.array([0, 1, 2])
    np.savez(tmp_path / "a.npz", **{f"{k}{i}": v for i in (0, 1) for k, v in (("P", P), ("U", U), ("I", tri))},
             C0=np.ones((3, 4), "f4"), C1=np.tile(np.array([.72, .18, .18, 1], "f4"), (3, 1)))
    monkeypatch.setattr(E.K, "decoded", lambda f: (tmp_path / "a.npz", ["t/cedar.dds", "t/cedar.dds"]))
    plain, red = E.shapes(tmp_path / "a.nif")
    assert plain == "t/cedar.dds" and E.Path(red).stem == "cedar" and not E.paint(plain, 3)
    assert np.allclose(E.paint(red, 3)[0][0], [.72, .18, .18, 1], atol=.04)


def test_a_piece_whose_model_is_only_its_collision_is_a_fault_and_is_not_taken_in(tmp_path, monkeypatch):
    """65 of Gideon's models were overwritten by their `solids` copies: walls stood solid and nobody could see them."""
    import pytest
    home = tmp_path / "derived" / "argonia-x" / "meshes" / "Argonia" / "X"
    (home / "solids").mkdir(parents=True)
    (home / "solids" / "Wall.nif").write_bytes(b"solid")
    (home / "Wall.nif").write_bytes(b"solid and its faces")
    monkeypatch.setattr(B, "DERIVED", tmp_path / "derived")
    monkeypatch.setattr(K, "DERIVED", tmp_path / "derived")
    monkeypatch.setattr(B, "load", lambda: {"W": WALL | {"namespace": "x"}})
    rows = [{"id": "p.1", "base": "W", "kind": "static", "kit": {"id": "1"}}]
    assert B.unseen(rows) == []
    export = tmp_path / "export" / "Data" / "meshes" / "Argonia" / "X"
    export.mkdir(parents=True)
    (export / "Wall.nif").write_bytes(b"solid")
    with pytest.raises(SystemExit, match="Wall.nif"):
        K.data(tmp_path / "export", "x")
    assert B.unseen(rows) == []
    (home / "Wall.nif").write_bytes(b"solid")
    assert "p.1 would not be seen" in B.unseen(rows)[0]


def _walk(folder, monkeypatch, *places):
    """The small file of each place, written by `tools.cloud_inputs walk` from two made-up walking meshes; those, in metres."""
    import numpy as np

    from tools import cloud_inputs as C
    from tools.kits.economy import blocks as E
    was = [np.array([[[0, 0, 0], [7, 0, 0], [0, 7, 1]], [[7, 0, 0], [7, 7, 1], [0, 7, 1]]]) * 10., np.array([[[9, 9, 2], [12, 9, 2], [9, 12, 2.5]]]) * 10.]
    (folder / "their.esp").write_bytes(b"")
    with monkeypatch.context() as m:
        m.setattr(C, "DATA", folder)
        m.setattr(C, "kit_built", lambda place: True)
        m.setattr(E, "ways", lambda *_: was)
        for p in places:
            C.walk(p, str(folder / "their.esp"))
    monkeypatch.setattr(E, "WALKS", folder / "walk")
    monkeypatch.setattr(E, "built", lambda: folder / "none.esp")
    return was


def test_with_no_built_plugin_the_walk_is_the_small_files(tmp_path, monkeypatch, capsys):
    import numpy as np
    import pytest

    from tools.kits.economy import blocks as E
    was = _walk(tmp_path, monkeypatch, "a", "c")
    file = tmp_path / "walk" / "a.npz"
    got = E.ways(["a"])
    assert len(got) == len(was) and all(np.array_equal(a, b) for a, b in zip(got, was))
    said, made = capsys.readouterr(), str(np.load(file)["built"])
    assert not said.out and said.err.count("\n") == 1 and str(file) in said.err and made in said.err
    spots = E.eyes(["a"], np.zeros(3))
    assert len(spots) and spots[:, 2].min() == 1.7 and made in capsys.readouterr().err       # said on every run
    assert len(E.ways(["a", "c"])) == len(was)                  # a walking mesh two neighbours both hold is there once
    with pytest.raises(SystemExit, match="b.npz"):              # one place of two has no file: never the other alone
        E.ways(["a", "b"])
    np.savez(file, V=np.zeros((0, 3), "f4"), T=np.zeros((0, 3), "u4"), ends=np.zeros(0, "u4"), built=np.array(made))
    with pytest.raises(SystemExit, match="holds no walking mesh"):
        E.ways(["a"])


def test_a_plugin_given_or_built_is_read_before_the_small_file(tmp_path, monkeypatch):
    from tools.kits.economy import blocks as E
    _walk(tmp_path, monkeypatch, "a")
    assert E.walked(["a"]) == [tmp_path / "walk" / "a.npz"]
    assert E.walked(["a"], tmp_path / "given.esp") == tmp_path / "given.esp"
    (tmp_path / "built.esp").write_bytes(b"")
    monkeypatch.setattr(E, "built", lambda: tmp_path / "built.esp")
    assert E.walked(["a"]) == tmp_path / "built.esp"


def _streets(tmp_path, monkeypatch):
    """A light kit's street of two squares, each with a wall of its own model, both blocks made."""
    import numpy as np

    from tools.kits.economy import blocks as E, nifs
    from tools.places import built
    home = tmp_path / "derived/argonia-x/meshes/Argonia/X"
    home.mkdir(parents=True)
    table = {k: {"model": f"Argonia/X/{k}.nif", "namespace": "x", "edid": k, "bounds": [[0] * 3, [1] * 3]} for k in ("A", "B")}
    for k in table:
        (home / f"{k}.nif").write_bytes(k.encode())
    for m in (B, E):
        monkeypatch.setattr(m, "DERIVED", tmp_path / "derived")
        monkeypatch.setattr(m, "load", lambda *a: table)
    monkeypatch.setattr(built, "derived", lambda: tmp_path / "derived")
    monkeypatch.setattr(E, "ROOT", tmp_path)
    monkeypatch.setattr(E, "LEAKS", tmp_path / "leaks")
    monkeypatch.setattr(B.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(B, "FEW", 1)
    monkeypatch.setattr(B, "looks", lambda raw: raw.decode())
    monkeypatch.setattr(E, "when_free", lambda: None)
    monkeypatch.setattr(E, "light", lambda files: True)
    tri = (np.zeros((3, 3)), np.zeros((3, 2), "f4"), np.tile([0., 0, 1], (3, 1)), np.array([[0, 1, 2]], "i4"), np.ones((3, 4), "f4"))
    monkeypatch.setattr(E, "as_made", lambda f: [(("wall.dds", "x"), f"{f.name}|0", *tri)])
    wrote = []

    def out(paths, text):
        for p in paths:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
            wrote.append(p.name)
    monkeypatch.setattr(nifs, "write_blocks", lambda models, jobs=1: out([m["path"] for m in models], maker[0]))
    monkeypatch.setattr(nifs, "write_solids", lambda pairs, jobs=1: out([s for _, s in pairs], maker[0]))
    maker = ["as first made"]
    d = tmp_path / "newworld/places/p"
    (d / "spaces/exterior").mkdir(parents=True)
    pin = tmp_path / "newworld/story/data/db/place.jsonl"
    pin.parent.mkdir(parents=True)
    pin.write_text('{"id": "p", "world_x": 0, "world_y": 0}\n')
    rows = [{"id": f"p.{k}", "base": k, "kind": "static", "pos": [x, 100, 0], "rot": [0, 0, 0], "scale": 1, "kit": {"id": k}} for k, x in (("A", 100), ("B", 4000))]

    def stand(rs):
        (d / "spaces/exterior/refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rs))
    stand(rows)
    assert E.main(["p", "--write"]) == 0 and len(wrote) == 4
    wrote.clear()
    return E, d, home, rows, stand, wrote, maker


def test_a_changed_piece_makes_its_own_block_and_no_other(tmp_path, monkeypatch):
    E, d, home, rows, stand, wrote, maker = _streets(tmp_path, monkeypatch)
    maker[0] = "by another code"            # what the code would make of the rest reaches none of it
    assert E.main(["p", "--write"]) == 0 and wrote == []
    was = {b["name"]: b for b in json.loads((d / B.FILE).read_text())["blocks"]}
    stand([rows[0], {**rows[1], "pos": [4100, 100, 0]}])
    assert list(B.owed(d, E.rows_of("p"))) == ["1_0"]
    assert E.main(["p", "--write"]) == 0 and wrote == ["p_1_0.nif"]          # its piece's own collision stands
    now = {b["name"]: b for b in json.loads((d / B.FILE).read_text())["blocks"]}
    assert now["0_0"] == was["0_0"] and now["1_0"] != was["1_0"] and B.owed(d, E.rows_of("p")) == {}
    assert (home / "blocks/p_0_0.nif").read_text() == "as first made"


def test_a_square_left_empty_loses_its_block_and_one_with_a_new_piece_gains_it(tmp_path, monkeypatch):
    E, d, home, rows, stand, wrote, _ = _streets(tmp_path, monkeypatch)
    stand([rows[0], {**rows[1], "pos": [4000, 4000, 0]}])
    assert E.main(["p", "--write"]) == 0 and wrote == ["p_1_1.nif"]
    assert [b["name"] for b in json.loads((d / B.FILE).read_text())["blocks"]] == ["0_0", "1_1"]
    (home / "A.nif").write_bytes(b"glowing")
    assert list(B.owed(d, E.rows_of("p"))) == ["0_0"]


def test_every_square_is_made_again_only_when_it_is_asked_for(tmp_path, monkeypatch):
    E, d, home, rows, stand, wrote, maker = _streets(tmp_path, monkeypatch)
    maker[0] = "by another code"
    assert E.main(["p", "--write", "--squares", "0_0"]) == 0 and wrote == ["p_0_0.nif"]
    assert E.main(["p", "--write", "--all"]) == 0 and len(wrote) == 5
