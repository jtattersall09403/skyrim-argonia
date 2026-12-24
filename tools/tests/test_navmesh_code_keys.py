"""The navmesh caches' code keys read only the code that makes their bytes (codekey.defs_code): an edit elsewhere in
the same files keeps every stitched cell, placed row and check part; an edit to the code that makes them moves it."""
import shutil
from pathlib import Path

from tools.navmesh.memo import Memo
from tools.newworld import codekey

HERE = Path(__file__).resolve().parents[1]
KEYS = {"stitch": ("tools.navmesh.stitch", ("_run",)), "rows": ("tools.navmesh.placed", ("_part_job", "row_key")),
        "check": ("tools.navmesh.checks", ("_cell",)), "seams": ("tools.navmesh.province", ("seam_open_edges",))}


def _repo(tmp_path):
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "__init__.py").write_text("")
    shutil.copytree(HERE / "navmesh", tmp_path / "tools" / "navmesh", ignore=shutil.ignore_patterns("ArgoniaNav", "__pycache__"))
    return tmp_path


def _keys(repo):
    return {k: codekey.defs_code(m, n, repo) for k, (m, n) in KEYS.items()}


def _edit(repo, name, old, new):
    p = repo / "tools" / "navmesh" / name
    s = p.read_text()
    assert old in s
    p.write_text(s.replace(old, new, 1))


def test_an_edit_to_code_no_cache_runs_keeps_every_key(tmp_path):
    repo = _repo(tmp_path)
    before = _keys(repo)
    _edit(repo, "stitch.py", "def read_navm(out: Path, raw: bool = False):", "def read_navm(out: Path, raw: bool = False):\n    _ = 1")
    _edit(repo, "placed.py", "def shard_files(", "def _unused():\n    return 2\n\n\ndef shard_files(")
    _edit(repo, "__main__.py", "SAMPLES = {", "UNUSED = 3\nSAMPLES = {")
    assert _keys(repo) == before


def test_an_edit_to_code_a_cache_runs_moves_its_key(tmp_path):
    repo = _repo(tmp_path)
    before = _keys(repo)
    _edit(repo, "stitch.py", "def finish(m: Mesh, grid: Grid, world_local: int) -> tuple[bytes, bytes, dict]:",
          "def finish(m: Mesh, grid: Grid, world_local: int) -> tuple[bytes, bytes, dict]:\n    _ = 1")
    after = _keys(repo)
    assert after["stitch"] != before["stitch"] and after["rows"] == before["rows"]
    _edit(repo, "solid.py", "def paint(", "def _x():\n    return 1\n\n\ndef paint(")
    assert _keys(repo)["rows"] == before["rows"]          # a new definition nothing calls
    s = (repo / "tools" / "navmesh" / "solid.py").read_text()
    i = s.index("def paint(")
    j = s.index(":\n", i) + 2
    (repo / "tools" / "navmesh" / "solid.py").write_text(s[:j] + "    _ = 2\n" + s[j:])
    assert _keys(repo)["rows"] != before["rows"]


def test_a_memo_kept_under_the_older_key_is_taken_and_rekeyed(tmp_path):
    m = Memo(tmp_path, "t", b"old")
    m.get(m.key(b"rec", 1), lambda: "a")
    m.save()
    m = Memo(tmp_path, "t", b"new", legacy=b"old")
    assert m.get(m.key(b"rec", 1), lambda: "b") == "a"
    m.save()
    m = Memo(tmp_path, "t", b"new")
    assert m.get(m.key(b"rec", 1), lambda: "c") == "a"


def test_a_cells_check_part_reads_only_the_object_triangles_round_it():
    import types

    import numpy as np

    from tools.navmesh import checks
    from tools.navmesh import world as su
    C = su.CELL_UNITS

    def ras(tris):
        return types.SimpleNamespace(tris=np.asarray(tris, np.float64))
    deck = [[10, 10, 0], [100, 10, 0], [10, 100, 0]]                       # in cell (0, 0)
    far = [[5 * C + 10, 10, 0], [5 * C + 100, 10, 0], [5 * C + 10, 100, 0]]  # in cell (5, 0)
    a, b = ras([deck]), ras([deck, far])
    key = checks.Rasters.tris_key
    assert key(a, 0, 0, 64) == key(b, 0, 0, 64)
    assert key(a, 5, 0, 64) != key(b, 5, 0, 64)
    assert key(b, -1, 0, 64) != b"-" and key(b, 2, 0, 64) == b"-"          # within the pad of a seam, and not past it


def test_check_parts_are_rekeyed_before_the_objects_change(tmp_path, monkeypatch):
    from tools.navmesh import checks
    (tmp_path / "in").mkdir()
    (tmp_path / "in" / "grid.json").write_text("{}")
    (tmp_path / "navm").mkdir()
    old = Memo(tmp_path, "cells", b"old")
    for c in range(3):
        old.get(old.key(b"cell", c), lambda: c)    # kept under the older key (it hashes every cell's objects)
    old.save()
    monkeypatch.setattr(checks, "Rasters", lambda d: None)
    monkeypatch.setattr(checks, "cell_memo", lambda out: Memo(out, "cells", b"new", legacy=b"old"))

    def keys(out, ras, memo):
        for c in range(3):
            yield c, 0, "", None, b"", None, memo.key(b"cell", c, b"own", legacy_parts=(b"cell", c))
    monkeypatch.setattr(checks, "cell_keys", keys)
    assert checks.rekey(tmp_path) == 3
    m = Memo(tmp_path, "cells", b"new")
    assert [m.get(m.key(b"cell", c, b"own"), lambda: "built") for c in range(3)] == [0, 1, 2]


def test_the_code_that_makes_a_key_is_no_part_of_it(tmp_path):
    """An edit to codekey.defs_code moved the stitch's key and staled all 12,375 cells, whose bytes it never touched."""
    from tools.newworld import codekey as c
    repo = _repo(tmp_path)
    (repo / "tools" / "newworld").mkdir()
    (repo / "tools" / "newworld" / "__init__.py").write_text("")
    f = repo / "tools" / "newworld" / "codekey.py"
    f.write_text(Path(c.__file__).read_text())
    before = _keys(repo)
    f.write_text(f.read_text().replace("    parts: dict = {}\n", "    parts: dict = {}\n    _ = 1\n", 1))
    _edit(repo, "stitch.py", 'if legacy:\n', 'if legacy:\n        _ = 1\n')
    after = _keys(repo)
    assert after["stitch"] == before["stitch"] and after["rows"] == before["rows"]


def test_older_code_is_taken_only_while_the_code_it_was_proven_against_stands():
    from tools.navmesh.memo import same_code
    import json
    rows = json.loads((HERE / "navmesh" / "same-code.json").read_text())
    for cache, now in rows.items():
        for code, old in now.items():
            assert same_code(cache, code) == old
            assert same_code(cache, code + "x") == []
