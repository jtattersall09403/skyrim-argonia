"""A lane's build writes its named places and their neighbours alone; every other tree writes every place."""
import json
from types import SimpleNamespace

from tools.places import build as B


def _shard(out, pid, cells):
    (out / "shards" / pid).mkdir(parents=True)
    (out / "shards" / pid / "world.json").write_text(json.dumps({"cells": cells}))


def test_the_named_place_and_its_neighbours_only(tmp_path):
    _shard(tmp_path, "watch", [[-64, -8]])
    _shard(tmp_path, "near", [[-64 + B.NAV_RING + 4, -8]])
    _shard(tmp_path, "far", [[0, 0]])
    assert B.with_neighbours(tmp_path, ["watch"], ["far", "near", "watch"]) == ["near", "watch"]


def test_alone_only_in_a_lane(monkeypatch, tmp_path):
    a = SimpleNamespace(whole_plugin=False)
    monkeypatch.delenv("ARGONIA_PLACES_WHOLE", raising=False)
    monkeypatch.delenv("ARGONIA_PLACES_ALONE", raising=False)
    monkeypatch.setattr(B, "ROOT", tmp_path / ".claude" / "worktrees" / "x")
    assert B.alone_here(a)
    assert not B.alone_here(SimpleNamespace(whole_plugin=True))
    monkeypatch.setattr(B, "ROOT", tmp_path / "skyrim-argonia")
    assert not B.alone_here(a)


def test_a_fresh_worktree_builds_the_tool_before_its_first_run(monkeypatch, tmp_path):
    import contextlib
    built = []
    monkeypatch.setattr(B, "TOOL", tmp_path / "ArgoniaPlacesBuild.dll")
    monkeypatch.setattr(B, "build_tool", lambda: built.append(1))
    monkeypatch.setattr(B, "heavy_lock", lambda *_a, **_k: contextlib.nullcontext())
    monkeypatch.setattr(B.subprocess, "run", lambda *_a, **_k: SimpleNamespace(returncode=0, stdout="", stderr=""))
    B.tool("source", "x", "y", "z")
    assert built == [1]
