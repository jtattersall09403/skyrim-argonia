"""A world run brings level the places whose ground it moved and commits their changed files with the run."""
import subprocess
from types import SimpleNamespace

from tools.newworld import rebuild as R


def test_world_run_levels_and_commits_the_places_it_moved(tmp_path, monkeypatch):
    for p in ("a", "b"):
        (tmp_path / "newworld/places" / p).mkdir(parents=True)
        (tmp_path / "newworld/places" / p / "place.json").write_text("{}")
    calls = []

    def run(cmd, **kw):
        calls.append(cmd)
        if cmd[:2] == [R.sys.executable, "-c"]:
            assert cmd[3:] == ["a", "b"]           # every drafted place is asked; bring_level keeps the moved ones
            return SimpleNamespace(returncode=0, stdout="refresh a: ...\na\n", stderr="")
        if "status" in cmd:
            return SimpleNamespace(returncode=0, stdout=" M newworld/places/a/clear.jsonl\n", stderr="")
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(subprocess, "run", run)
    assert R.level_places(SimpleNamespace(repo=tmp_path)) == ["a"]
    commit = calls[-1]
    assert commit[1].endswith("lane_commit.sh") and commit[-1] == "newworld/places/a/clear.jsonl"
