"""tools/places/draft/rowcache.py: a row's result is kept against every file it read, shared by every worktree, and
run again exactly when one of those moved; what it did not read never reruns it."""
import json
from pathlib import Path

from tools.places.draft import rowcache


def test_a_row_reruns_only_when_what_it_read_moved(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    monkeypatch.delenv("ARGONIA_DRAFT_NOCACHE", raising=False)
    monkeypatch.setattr(rowcache, "REPO", tmp_path)              # the files read stand in the repository
    monkeypatch.setattr(rowcache, "_volatile", lambda p: "rows" in p or "site-packages" in p)
    read, other, d = tmp_path / "read.json", tmp_path / "other.json", tmp_path / "dir"
    read.write_text('{"n": 1}')
    other.write_text("x")
    d.mkdir()
    code = tmp_path / "row.py"                    # the row's code, as a module of ours it ran
    code.write_text("")
    runs = []

    def row():
        runs.append(1)
        code.read_text()
        return {"n": json.loads(read.read_text())["n"], "names": sorted(p.name for p in d.iterdir())}

    assert rowcache.cached("t", row) == {"n": 1, "names": []}
    assert rowcache.cached("t", row) == {"n": 1, "names": []} and len(runs) == 1
    other.write_text("y")                         # a file the row never read
    assert rowcache.cached("t", row)["n"] == 1 and len(runs) == 1
    read.write_text('{"n": 2}')                   # a file it read
    assert rowcache.cached("t", row)["n"] == 2 and len(runs) == 2
    (d / "new").write_text("")                    # a directory it listed
    assert rowcache.cached("t", row)["names"] == ["new"] and len(runs) == 3
    read.write_text('{"n": 1}')                   # back to a state kept before: no run
    (d / "new").unlink()
    assert rowcache.cached("t", row) == {"n": 1, "names": []} and len(runs) == 3


def test_a_repository_file_is_kept_by_its_path_in_the_repository():
    assert rowcache._norm(str(rowcache.REPO / "tools" / "x.py")) == "@/tools/x.py"


def test_the_people_files_are_read_only_when_a_place_row_asks(tmp_path, monkeypatch):
    from tools.places import edits
    root = tmp_path / "places" / "p"
    (root / "spaces" / "exterior").mkdir(parents=True)
    (root / "place.json").write_text('{"place_id": "p"}')
    (root / "spaces" / "exterior" / "refs.jsonl").write_text("")
    (root / "people.jsonl").write_text('{"id": "b"}\n{"id": "a"}\n')
    full = edits.load_place(root)
    monkeypatch.setattr(edits, "PEOPLE_LAZY", True)
    lazy = edits.load_place(root)
    assert "people" in lazy._load
    assert lazy["people"] == full["people"] == [{"id": "a"}, {"id": "b"}]
    assert dict(lazy.items()) == full


def test_a_check_of_another_places_dir_is_never_kept_for_the_real_place(tmp_path):
    """PLACES_DIR at a test's or an audit's copy: its reads are outside the repository, so a kept result would stand
    for the real place however its files change."""
    from tools.places.draft import check, io
    assert check.cacheable(io.ROOT / "newworld" / "places", io.ROOT / "out" / "places" / "bundles")
    assert not check.cacheable(tmp_path / "places", io.ROOT / "out" / "places" / "bundles")
    assert not check.cacheable(io.ROOT / "newworld" / "places", tmp_path / "bundles")


def test_a_repository_file_is_an_input_even_when_the_repository_stands_under_tmp():
    assert not rowcache._volatile("@/newworld/places/x/spaces/exterior/refs.jsonl")
    assert rowcache._volatile("@/out/places/assets/x.json") and rowcache._volatile("@/tools/__pycache__/x.pyc")
    assert rowcache._volatile("/tmp/scratch.json")


def test_an_entry_that_kept_no_code_of_ours_is_never_valid():
    assert not rowcache._valid({"reads": [["d", "/home/ubuntu/.argonia", None]]})
def test_a_row_is_kept_by_what_it_was_given_and_what_it_wrote_is_no_input(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    monkeypatch.delenv("ARGONIA_DRAFT_NOCACHE", raising=False)
    monkeypatch.setattr(rowcache, "REPO", tmp_path)
    monkeypatch.setattr(rowcache, "_volatile", lambda p: "rows" in p or "site-packages" in p)
    made, code = tmp_path / "made.txt", tmp_path / "code.py"
    code.write_text("x = 1\n")
    runs = []

    def row(n):
        runs.append(n)
        code.read_text()                         # the code that ran (an entry keeps it)
        made.write_text(str(len(runs)))          # an output the row writes (and reads back)
        return {"n": n, "back": made.read_text(), "set": {n}}

    assert rowcache.cached("g", lambda: row(1), args=[1], pickled=True)["set"] == {1}
    assert rowcache.cached("g", lambda: row(1), args=[1], pickled=True)["n"] == 1 and runs == [1]
    assert rowcache.cached("g", lambda: row(2), args=[2], pickled=True)["n"] == 2 and runs == [1, 2]
    assert rowcache.cached("g", lambda: row(1), args=[1], pickled=True)["n"] == 1 and runs == [1, 2]


def test_the_machines_admission_notes_and_a_dotnet_builds_leavings_are_no_input():
    """2026-12-23: a row admitted while it ran kept the admission's notes as read, so one walking mesh of the same
    inputs was made four times in one update."""
    from pathlib import Path

    from tools.places.draft import rowcache
    locks = str(Path.home() / ".argonia/locks/heavy/running")
    assert rowcache._volatile(locks) and rowcache._volatile(locks + "/1-01-99")
    assert rowcache._volatile("@/tools/navmesh/ArgoniaNav/obj/Release/net10.0")
    assert not rowcache._volatile("@/tools/navmesh/ArgoniaNav/Program.cs")
    assert not rowcache._volatile("@/newworld/places/gideon/objects.jsonl")


def test_a_file_is_hashed_once_a_process_until_it_changes(tmp_path, monkeypatch):
    f, reads = tmp_path / "a.txt", []
    f.write_text("one")
    real = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda p: reads.append(p) or real(p))
    a = rowcache.stamp("f", str(f))
    assert rowcache.stamp("f", str(f)) == a and len(reads) == 1
    g = tmp_path / "b.txt"
    g.write_text("two")
    g.replace(f)                       # as every tool writes: whole, by rename
    assert rowcache.stamp("f", str(f)) != a and len(reads) == 2
    f.unlink()
    assert rowcache.stamp("f", str(f)) is None


def test_a_nested_run_equal_to_its_outer_run_takes_itself_out():
    outer, inner = {"a"}, {"a"}
    stack = [outer, inner]
    rowcache._drop(stack, inner)
    assert len(stack) == 1 and stack[0] is outer
    rowcache._drop(stack, outer)
    assert stack == []


def test_the_folder_a_row_works_in_is_no_input(tmp_path, monkeypatch):
    """The outdoor walking mesh keeps its cells in the output folder of the build that ran it: a lane's own folder, or its
    deletion, never makes the mesh again (2026-12-25)."""
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    monkeypatch.delenv("ARGONIA_DRAFT_NOCACHE", raising=False)
    monkeypatch.setattr(rowcache, "REPO", tmp_path)
    monkeypatch.setattr(rowcache, "_volatile", lambda p: "rows" in p or "site-packages" in p)
    runs = []

    def row(work):
        work.mkdir(exist_ok=True)
        (work / "cell").write_text("1")
        code.read_text()
        runs.append(sorted(p.name for p in work.iterdir()))
        return 1
    code = tmp_path / "row.py"
    code.write_text("")
    a, b = tmp_path / "a", tmp_path / "b"
    assert rowcache.cached("t", lambda: row(a), work=a) == 1
    (a / "cell").unlink()
    a.rmdir()
    assert rowcache.cached("t", lambda: row(b), work=b) == 1 and len(runs) == 1


def test_a_draft_bundle_made_or_a_grounding_kept_reruns_no_row(tmp_path, monkeypatch):
    """26 December 2026: of 1,121 rules judged again in nine hours 1,066 said the same; 40 ran for a draft bundle of any place in
    the folder the sources lie in, and 14 for the store of the pieces' groundings."""
    monkeypatch.setattr(rowcache, "REPO", tmp_path)
    d = tmp_path / "out" / "places" / "bundles"
    (d / "src.a").mkdir(parents=True)
    was = rowcache.stamp("d", "@/out/places/bundles")
    (d / "draft.b").mkdir()
    (d / ".draft.b.77").mkdir()
    assert rowcache.stamp("d", "@/out/places/bundles") == was
    (d / "src.c").mkdir()
    assert rowcache.stamp("d", "@/out/places/bundles") != was
    assert rowcache._volatile(rowcache.PIECES)


def test_a_rooms_answer_is_kept_by_what_it_is_given_and_by_its_meshes(tmp_path, monkeypatch):
    from tools.places.look import piecekeep
    monkeypatch.setenv("ARGONIA_DRAFT_ROWS", str(tmp_path / "rows"))
    monkeypatch.delenv("ARGONIA_DRAFT_NOCACHE", raising=False)
    mesh, runs = {"a.nif": "1"}, []
    monkeypatch.setattr(piecekeep, "mesh_key", lambda p: mesh.get(p["model"]))
    ask = lambda rows, models=("A.nif",): piecekeep.answer("t", lambda: runs.append(1) or len(rows), rows, models=models)  # noqa: E731
    assert [ask([{"id": 1}]), ask([{"id": 1}])] == [1, 1] and len(runs) == 1
    ask([{"id": 2}])
    mesh["a.nif"] = "2"
    ask([{"id": 1}])
    assert len(runs) == 3
    ask([{"id": 1}], models=("a.nif", "unknown.nif"))      # a mesh nobody knows: never kept
    ask([{"id": 1}], models=("a.nif", "unknown.nif"))
    assert len(runs) == 5
