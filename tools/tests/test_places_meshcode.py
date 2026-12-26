"""The outside walking mesh is kept by a declared version (tools/output_versions.json, places-navmesh): red here while the
code that makes the mesh is not the code the row states (tools/places/meshcode.py), and each true input of a kept
mesh makes it again."""
import ast
import copy
import json

import pytest

from tools import output_versions
from tools.places import build, meshcode
from tools.places.draft import rowcache


def test_the_mesh_code_and_its_declared_version_move_together():
    m = meshcode.moved()
    assert not m, (f"the code that makes a place's outside walking mesh moved in {', '.join(m)}: if the mesh comes out otherwise, "
                   '`python3 -m tools.places.meshcode bump "<why>"`; if it comes out the same, `... same "<why>"`')


def test_what_makes_the_mesh_is_reached_and_what_does_not_is_left_out():
    got = meshcode.reached()
    fns = {f"{f[2:]}::{u}" for f, (units, _n) in got.items() for u in units}
    for at in ("tools/places/build.py::exterior_navmesh", "tools/places/build.py::join_seams", "tools/navmesh/stitch.py::run",
               "tools/navmesh/placed.py::write_rows", "tools/navmesh/nif.py::collision", "tools/places/shut_in.py::drop",
               "tools/places/walknav.py::apply_exterior", "tools/navmesh/params.py::recast"):
        assert at in fns
    for at in ("tools/places/build.py::main", "tools/places/build.py::plan_paths", "tools/places/build.py::_plan_place"):
        assert at not in fns


@pytest.fixture
def table(tmp_path, monkeypatch):
    """A copy of the versions table to edit, and rows kept in a folder of the test's own."""
    f = tmp_path / "output_versions.json"
    f.write_text(output_versions.FILE.read_text())
    monkeypatch.setattr(output_versions, "FILE", f)
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    for v in ("ARGONIA_DRAFT_NOCACHE", "ARGONIA_ROWCACHE_VERIFY"):
        monkeypatch.delenv(v, raising=False)
    return f


def test_a_changed_function_is_said_until_the_row_is_restated(table, monkeypatch):
    real = rowcache._Source.stamp
    src = rowcache._source("@/tools/navmesh/stitch.py")
    unit = src.units["run"]
    monkeypatch.setitem(src.units, "run", [*unit, unit[0].body[-1]])      # its body otherwise than the row states
    assert meshcode.moved() == ["tools/navmesh/stitch.py"]
    was = output_versions.version("places-navmesh")
    meshcode.state("the seams split otherwise", bump=True)
    assert meshcode.moved() == [] and output_versions.version("places-navmesh") != was
    monkeypatch.setitem(src.units, "run", unit)
    assert meshcode.moved() == ["tools/navmesh/stitch.py"]
    now = output_versions.version("places-navmesh")
    meshcode.state("back as it was", bump=False)
    assert meshcode.moved() == [] and output_versions.version("places-navmesh") == now
    assert rowcache._Source.stamp is real and '"checks": {"stock"' in table.read_text()


def test_what_changed_is_said_by_file_function_and_line(monkeypatch):
    src = rowcache._source("@/tools/navmesh/stitch.py")
    unit = src.units["run"]
    more = ast.parse("seam_width = 41").body
    fn = copy.deepcopy(unit[0])
    fn.body += more
    monkeypatch.setitem(src.units, "run", [fn])
    monkeypatch.setattr(meshcode, "_git", lambda *a: (rowcache.REPO / "tools/navmesh/stitch.py").read_text() if a[0] == "show" else "abc")
    got = meshcode.told(["tools/navmesh/stitch.py"], "origin/main")
    assert got == ["tools/navmesh/stitch.py: run changed", "    +    seam_width = 41"]
    monkeypatch.setitem(src.units, "run", unit)
    assert "its functions read as they did" in meshcode.told(["tools/navmesh/stitch.py"], "origin/main")[0]


def _bump(f):
    t = json.loads(f.read_text())
    t["places-navmesh"]["version"] += 1
    f.write_text(json.dumps(t))


def test_a_kept_mesh_is_made_again_by_each_true_input_and_by_nothing_else(table, tmp_path):
    runs = []

    def make():
        runs.append(1)
        rowcache.note(rowcache.REPO / "tools/navmesh/stitch.py")     # a source hashed for a tool's own key: code, no data
        return {"mesh": 1}

    def mesh(args=(1,)):
        return rowcache.cached("build-navmesh/x", make, args=list(args), pickled=True, code=build.MESH_STEP)
    mesh()
    assert mesh() == {"mesh": 1} and len(runs) == 1                  # nothing moved
    mesh((2,))
    assert len(runs) == 2                                                # what it is given
    _bump(table)
    mesh((2,))
    assert len(runs) == 3                                                # its declared version
    kept = json.loads(next(iter(sorted((tmp_path / "rows/build-navmesh/x").glob("*.json"),
                                       key=lambda f: -f.stat().st_mtime))).read_text())
    kinds = {(k, p) for k, p, _s in kept["reads"]}
    assert ("v", build.MESH_STEP) in kinds
    assert not [k for k in kinds if k[0] in ("c", "m") or k[1].endswith(".py")]      # no code but the version


def test_a_file_the_mesh_read_makes_it_again(table, monkeypatch, tmp_path):
    repo = tmp_path / "repo"
    (repo / "out").mkdir(parents=True)
    monkeypatch.setattr(rowcache, "REPO", repo)
    shard = repo / "out" / "refs.jsonl"
    shard.write_text("one")
    runs = []

    def mesh():
        return rowcache.cached("m", lambda: (runs.append(1), shard.read_text())[1], args=[1], code=build.MESH_STEP)
    assert mesh() == mesh() == "one" and len(runs) == 1
    shard.write_text("two")
    assert mesh() == "two" and len(runs) == 2


def test_what_a_kept_row_inside_the_mesh_read_counts_for_the_mesh(table, monkeypatch, tmp_path):
    repo = tmp_path / "repo"
    (repo / "out").mkdir(parents=True)
    monkeypatch.setattr(rowcache, "REPO", repo)
    f = repo / "out" / "model.nif"
    f.write_text("one")

    def inner():
        return rowcache.cached("inner", lambda: f.read_text(), args=[1], code=build.MESH_STEP)

    def outer():
        return rowcache.cached("outer", inner, args=[1], code=build.MESH_STEP)
    inner()                        # kept already: the outer row only takes its answer
    assert outer() == "one"
    f.write_text("two")
    assert outer() == "two"


def test_a_step_without_a_version_is_refused(table):
    with pytest.raises(KeyError):
        rowcache.cached("m", lambda: 1, code="no-such-step")


def test_a_new_mesh_version_plans_every_place_again(table, tmp_path):
    p = tmp_path / "places" / "a"
    p.mkdir(parents=True)
    assert not any("places-navmesh" in v for v in build.kind_versions(p))   # under the first, a plan keeps its key
    _bump(table)
    assert "places-navmesh-v2" in build.kind_versions(p)


def test_the_folder_a_script_runs_from_is_no_input(table, monkeypatch, tmp_path):
    """The importer lists each folder of sys.path, a script's own first: a file laid beside the script made every row
    it kept again (2026-12-25)."""
    from pathlib import Path
    here = Path(rowcache.REPO.anchor) / "nowhere-near-the-repository"
    seen: set = set()
    monkeypatch.setattr(rowcache, "_rec", [seen])
    code = compile("hook('os.listdir', (folder,))", rowcache.IMPORTER, "exec")
    exec(code, {"hook": rowcache._hook, "folder": str(here)})      # noqa: S102 (the importer's own frame, made)
    assert not seen
    rowcache._hook("os.listdir", (str(here),))
    assert seen == {("d", str(here))}


def test_a_mesh_kept_before_it_had_a_version_stands_until_the_first_bump(table, tmp_path):
    runs = []

    def make():
        runs.append(1)
        return output_versions.version("argonia")      # code of ours, so the row of before says what ran

    def mesh(code=build.MESH_STEP):
        return rowcache.cached("m", make, args=[1], code=code)
    mesh(code=None)                                    # kept by the code that ran
    f = next((tmp_path / "rows/m").glob("*.json"))
    f.write_text(json.dumps({**json.loads(f.read_text()), "v": rowcache.SAME_FORMS[0]}))
    mesh()
    assert len(runs) == 1
    _bump(table)
    mesh()
    assert len(runs) == 2


def test_a_row_of_another_form_of_the_cache_is_made_again(table, tmp_path):
    runs = []

    def row():
        return rowcache.cached("m", lambda: runs.append(1) or [1], args=[1])
    row(), row()
    assert len(runs) == 1
    f = next((tmp_path / "rows/m").glob("*.json"))
    f.write_text(json.dumps({**json.loads(f.read_text()), "v": "another form"}))
    row()
    assert len(runs) == 2
