"""The update's tree builds the commit it was given: its refresh writes no place file, and a tree's own old copy of a
place's ground is replaced by main's level one, never read as what the world was before."""
import json

import pytest

from tools.places import build as B
from tools.places import draft, extract, outlink
from tools.places import refresh as R
from tools.places import worldparts as WP


def _trees(tmp_path, monkeypatch, own="old", mains="new"):
    main, lane = tmp_path / "main", tmp_path / "lane"
    for root, stamp in ((main, mains), (lane, own)):
        d = root / "out/places/bundles/ground.p"
        d.mkdir(parents=True)
        (d / "bundle.json").write_text(json.dumps({"world": {"s": stamp}}))
    monkeypatch.setattr(B, "OUT", lane / "out/places")
    monkeypatch.setattr(WP, "BUNDLES", lane / "out/places/bundles")
    monkeypatch.setattr(WP, "changed", lambda st: [] if st["s"] == "new" else ["1 cell"])
    monkeypatch.setattr(outlink, "main_tree", lambda root: main)
    return main / "out/places/bundles/ground.p", lane / "out/places/bundles/ground.p"


def test_an_old_copy_of_the_ground_gives_way_to_mains_level_one(tmp_path, monkeypatch):
    theirs, own = _trees(tmp_path, monkeypatch)
    R.owed_mark("p").parent.mkdir(parents=True)
    R.owed_mark("p").write_text("x")
    assert R.take_main_ground("p") and own.is_symlink() and own.resolve() == theirs.resolve()
    assert not R.owed_mark("p").exists() and list(own.parent.iterdir()) == [own]
    assert not R.take_main_ground("p") and (theirs / "bundle.json").exists()


def test_a_level_copy_and_one_main_cannot_better_are_left(tmp_path, monkeypatch):
    _, own = _trees(tmp_path / "a", monkeypatch, own="new")
    assert not R.take_main_ground("p") and not own.is_symlink()
    _, own = _trees(tmp_path / "b", monkeypatch, mains="old")
    assert not R.take_main_ground("p") and not own.is_symlink()


def _update(tmp_path, monkeypatch, behind):
    import subprocess
    repo, wrote = tmp_path / "r", []
    (repo / "newworld/places/p").mkdir(parents=True)
    for n in ("refs.jsonl", "formids.json"):
        (repo / "newworld/places/p" / n).write_text("{}\n")
    for c in (["init", "-q"], ["add", "-A"], ["-c", "user.email=a@b", "-c", "user.name=a", "commit", "-qm", "b"]):
        subprocess.run(["git", "-C", str(repo), *c], check=True)
    monkeypatch.setenv("READY_IN_TREE", "1")
    monkeypatch.setenv("ARGONIA_REFRESH_NO_CHECKS", "1")
    monkeypatch.setattr(R, "take_main_ground", lambda pid: False)
    monkeypatch.setattr(R, "ground_behind", lambda pid: behind)
    monkeypatch.setattr(R, "bring_level", lambda ids: wrote.append("levelled") or (0, ids))
    monkeypatch.setattr(R, "plan_all", lambda *a: 0)
    monkeypatch.setattr(R, "after_write", lambda: None)
    monkeypatch.setattr(B, "main", lambda argv: wrote.append("built") or 0)
    return repo, wrote, lambda: R.main(["p", "--places-dir", str(repo / "newworld/places"), "--out", str(tmp_path / "out")])


def test_the_update_stops_at_a_place_behind_the_world_and_builds_nothing(tmp_path, monkeypatch, capsys):
    _, wrote, run = _update(tmp_path, monkeypatch, True)
    assert run() == R.STOPPED and wrote == []
    assert "p is behind the world: main's to level" in capsys.readouterr().err


def test_the_update_builds_committed_rows_and_stops_at_any_other(tmp_path, monkeypatch, capsys):
    repo, wrote, run = _update(tmp_path, monkeypatch, False)
    (repo / "newworld/places/p/formids.json").write_text('{"a": 1}\n')      # the build's own to add
    (repo / "newworld/places/p/formids.1.json").write_text('{"b": 2}\n')    # ... and the further part of a big place's ids
    assert run() == 0 and wrote == ["built"]
    (repo / "newworld/places/p/refs.jsonl").write_text('{"id": "moved"}\n')
    assert run() == R.STOPPED and wrote == ["built"]
    assert "newworld/places/p/refs.jsonl is not as committed" in capsys.readouterr().err


def test_the_updates_tree_holds_no_ground_of_its_own(tmp_path, monkeypatch):
    main, tree = tmp_path / "main", tmp_path / "tree"
    for r in (main, tree):
        (r / "out/places/bundles/ground.p").mkdir(parents=True)
        (r / "out/places/bundles/ground.p/bundle.json").write_text(r.name)
    (tree / "out/places/bundles/ground.gone").mkdir()
    (tree / ".git").write_text(f"gitdir: {main}/.git/worktrees/tree\n")
    b = tree / "out/places/bundles"
    outlink.ensure(tree)
    assert not (b / "ground.p").is_symlink()                                 # a lane's copy is take_main_ground's to judge
    monkeypatch.setenv("READY_IN_TREE", "1")
    outlink.ensure(tree)
    assert (b / "ground.p/bundle.json").read_text() == "main" and not (b / "ground.gone").exists()
    with pytest.raises(SystemExit, match="refused in the update's build"):
        extract.main(["--ground", "p"])
    with pytest.raises(SystemExit, match="refused in the update's build"):
        draft.main(["clearance", "p", "--whole"])
