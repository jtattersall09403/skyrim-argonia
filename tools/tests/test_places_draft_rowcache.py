"""tools/places/draft/rowcache.py: a row's result is kept against every file it read, shared by every worktree, and
run again exactly when one of those moved; what it did not read never reruns it."""
import json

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
    runs = []

    def row():
        runs.append(1)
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
