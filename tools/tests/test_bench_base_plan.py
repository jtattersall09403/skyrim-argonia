"""A rooms-only bench splices onto the last bench plan only when the same tree made it (the bench folder is shared)."""
from pathlib import Path

from tools.places import bench


def test_base_plan_is_never_another_trees(tmp_path, monkeypatch):
    monkeypatch.setattr(bench, "BENCH", tmp_path / "bench")
    monkeypatch.setattr(bench.B, "OUT", tmp_path / "out")
    sh = tmp_path / "bench" / "shards" / "p"; sh.mkdir(parents=True)
    (sh / "plan.json").write_text("{}")
    built = tmp_path / "out" / "shards" / "p"; built.mkdir(parents=True)
    (built / "plan.json").write_text("{}")
    (sh / "tree.txt").write_text("/other/tree")
    assert bench.base_plan("p", Path("/my/tree")) == built / "plan.json"
    (sh / "tree.txt").write_text("/my/tree")
    assert bench.base_plan("p", Path("/my/tree")) == sh / "plan.json"


def test_other_places_older_than_the_world_are_left_out(tmp_path, monkeypatch):
    import os
    world = tmp_path / "w.esm"
    world.write_text("")
    monkeypatch.setattr(bench.B, "WORLD_ESM", world)
    old, new, me = (tmp_path / n / "plan.json" for n in ("old", "new", "me"))
    for p in (old, new, me):
        p.parent.mkdir()
        p.write_text("{}")
    os.utime(old, (1, 1))
    assert bench.current_others("me", [old, new, me]) == [str(new)]
