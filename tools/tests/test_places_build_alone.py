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
