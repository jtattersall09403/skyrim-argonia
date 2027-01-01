"""The published pages are the lead's: a landing's gate skips them and records what is owed, and a page is built and
marked as one thing, however main moves in between."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pages  # noqa: E402


def test_consistency_leaves_the_pages_to_the_lead(monkeypatch, tmp_path):
    from tools.newworld import consistency
    monkeypatch.setattr(consistency, "digest_stale", lambda r: [])
    monkeypatch.setenv("PAGES_DEFERRED", "1")
    assert consistency.generated_state(tmp_path) == {"digest": []}


def test_owe_records_only_what_is_behind(monkeypatch, tmp_path):
    monkeypatch.setattr(pages, "OWED", tmp_path / "owed.json")
    monkeypatch.setattr(pages, "behind", lambda t: {"atlas": "Atlas behind: x"})
    pages.owe(tmp_path)
    assert json.loads((tmp_path / "owed.json").read_text()) == {"atlas": {"why": "Atlas behind: x"}}
    assert pages.main(["status"]) == 1
    monkeypatch.setattr(pages, "behind", lambda t: {})
    pages.owe(tmp_path)
    assert pages.main(["status"]) == 0


def test_the_landing_gate_picks_few_tests():   # its budget: test_machine_memory.py
    import land_gate
    many = [f"tools/places/m{i}.py" for i in range(200)] + ["ruff.toml", "tools/__init__.py", "Makefile"]
    assert len(land_gate.tests_for(many)) <= land_gate.MAX_TESTS
    assert land_gate.tests_for(["ruff.toml", "tools/__init__.py", "tooling/tests/conftest.py"]) == []


@pytest.fixture
def tree(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    (repo / "tools/newworld").mkdir(parents=True)
    (repo / "src.txt").write_text("one")
    (repo / "build.py").write_text("import pathlib\nd = pathlib.Path('out/map'); d.mkdir(parents=True, exist_ok=True)\n"
                                   "(d / 'index.html').write_text(open('src.txt').read())\n(d / 'same.json').write_text('{}')\n")
    (repo / "tools/newworld/atlas.json").write_text(json.dumps({"url": "u", "published_hash": "old", "version": "v1"}))
    subprocess.run("git init -q && git add tools && git -c user.email=a@b -c user.name=a commit -qm one", shell=True, cwd=repo, check=True)
    (repo / "tooling").mkdir()
    (repo / "tooling/lane_commit.sh").write_text("exit 0\n")
    for k, v in {"REPO": repo, "OWED": tmp_path / "owed.json", "BUILT": tmp_path / "built.json", "BUILDS": tmp_path / "builds.json",
                 "STAGE": tmp_path / "stage", "PAGES": {"atlas": {"out": "out/map", "build": ["build.py"]}}}.items():
        monkeypatch.setattr(pages, k, v)
    monkeypatch.setattr(pages, "sources_hash", lambda page: (repo / "src.txt").read_text())
    monkeypatch.setattr(pages, "behind", lambda t: {} if json.loads((repo / "tools/newworld/atlas.json").read_text())[
        "published_hash"] == (repo / "src.txt").read_text() else {"atlas": "behind"})
    return repo


def rec(repo):
    return json.loads((repo / "tools/newworld/atlas.json").read_text())


def test_a_moving_main_never_voids_a_mark_and_the_page_is_owed_again(tree, tmp_path, capsys):
    assert pages.main(["owed"]) == 0
    assert "over base_version v1" in capsys.readouterr().out
    (tree / "src.txt").write_text("two")                    # main moves between the build and the mark
    (tree / "out/map/index.html").write_text("two")         # and another build writes the same folder
    assert (tmp_path / "stage/atlas/index.html").read_text() == "one"      # what is published is what was built
    assert pages.main(["mark", "atlas", "--version", "v2"]) == 0
    assert (rec(tree)["published_hash"], rec(tree)["version"]) == ("one", "v2")
    assert "owed again" in capsys.readouterr().out and pages.main(["status"]) == 1
    pad = tmp_path / "scratchpad"
    assert pages.main(["owed", "--out", str(pad)]) == 0                     # where publish_files may send from
    out = capsys.readouterr().out
    assert str(pad / "atlas/index.html") in out and (pad / "atlas/index.html").read_text() == "two"
    assert "over base_version v2 (1 changed of 2 files)" in out and "same.json" not in out
    assert pages.main(["mark", "atlas", "--version", "v3"]) == 0 and pages.main(["status"]) == 0
    assert not (pad / "atlas").exists()


def test_a_mark_needs_a_build_and_the_new_version(tree):
    assert pages.main(["mark", "atlas", "--version", "v2"]) == 1    # nothing was built
    pages.main(["owed"])
    assert pages.main(["mark", "atlas"]) == 2
    assert pages.main(["mark", "atlas", "--version", "v1"]) == 2    # the version it was published over: no publish happened
    assert rec(tree)["published_hash"] == "old"


def test_a_page_unchanged_to_the_byte_is_marked_with_nothing_to_publish(tree, capsys):
    pages.main(["owed"])
    pages.main(["mark", "atlas", "--version", "v2"])
    (tree / "build.py").write_text((tree / "build.py").read_text().replace("open('src.txt').read()", "'one'"))
    (tree / "src.txt").write_text("two")
    assert pages.main(["owed"]) == 0
    assert "nothing to publish" in capsys.readouterr().out
    assert rec(tree)["published_hash"] == "two" and rec(tree)["version"] == "v2" and pages.main(["status"]) == 0


def test_a_page_that_differs_only_by_its_build_stamp_is_not_sent_again(tmp_path):
    """The explorer's index was sent at every build for the hour and the version written in it."""
    a, b, c = (tmp_path / x for x in "abc")
    a.write_text('{"version":"a59e5d08ff0630dd","generated":"2026-12-25 19:23 UTC","docs":[1]}')
    b.write_text('{"version":"5acc1580e4c2e172","generated":"2026-12-25 21:00 UTC","docs":[1]}')
    c.write_text('{"version":"5acc1580e4c2e172","generated":"2026-12-25 21:00 UTC","docs":[2]}')
    assert pages.content(a) == pages.content(b) != pages.content(c)


def test_a_part_published_by_hand_moves_the_version_and_the_page_stays_owed(tree, capsys):
    assert pages.main(["version", "atlas", "v2"]) == 0
    assert (rec(tree)["published_hash"], rec(tree)["version"]) == ("old", "v2")
    assert pages.main(["owed"]) == 0 and "over base_version v2" in capsys.readouterr().out
