"""The plugin is written from this tree's places only: the shared shards folder may hold another lane's test place."""
from tools.places.build import written_shards


def test_a_shard_of_a_place_this_tree_does_not_hold_is_left_out(tmp_path):
    for pid in ("alpha", "beta", "proving-ground"):
        (tmp_path / "shards" / pid).mkdir(parents=True)
        (tmp_path / "shards" / pid / "plan.json").write_text("{}")
    got = written_shards(tmp_path, ["alpha", "beta"])
    assert [p.split("/")[-2] for p in got] == ["alpha", "beta"]


def test_a_plan_whose_world_records_moved_is_left_out_of_the_write(tmp_path):
    """A world rebuild that moved another place's plants leaves that place's old plan out of the write (it would
    clear refs the world no longer holds); the places this build named are written."""
    for pid in ("alpha", "beta"):
        (tmp_path / "shards" / pid).mkdir(parents=True)
        (tmp_path / "shards" / pid / "plan.json").write_text("{}")
    got = written_shards(tmp_path, ["alpha", "beta"], stands=lambda pid, shard: pid == "alpha")
    assert [p.split("/")[-2] for p in got] == ["alpha"]


def test_an_unnamed_place_whose_plan_here_stands_on_a_moved_world_takes_a_standing_plan(tmp_path, monkeypatch):
    """2026-12-14: a one-place build in the main tree, whose other plans stood on an older world file, wrote a plugin
    of that place alone; each such place now takes the plan another build made of it on this world file."""
    from tools.places import build as B
    (tmp_path / "places" / "beta").mkdir(parents=True)
    (tmp_path / "places" / "beta" / "place.json").write_text("{}")
    (tmp_path / "out" / "shards" / "beta").mkdir(parents=True)
    (tmp_path / "out" / "shards" / "beta" / "plan.json").write_text("{}")
    took = []
    monkeypatch.setattr(B, "world_stands", lambda pid, shard: False)
    monkeypatch.setattr(B, "shared_shard", lambda pid, pdir, out, nonav: took.append(pid) or tmp_path)
    assert B.unnamed_from_elsewhere("beta", tmp_path / "places", tmp_path / "out", []) == tmp_path
    assert B.unnamed_from_elsewhere("beta", tmp_path / "places", tmp_path / "out", ["beta"]) is None
    monkeypatch.setattr(B, "world_stands", lambda pid, shard: True)
    assert B.unnamed_from_elsewhere("beta", tmp_path / "places", tmp_path / "out", []) is None
    assert took == ["beta"]


def test_a_new_plugin_that_leaves_out_a_place_is_named():
    from tools.places.plugin_places import missing
    assert missing({"all_places": ["a", "b"]}, {"all_places": ["a"]}) == ["b"]
    assert missing({"all_places": ["a"]}, {"all_places": ["a", "b"]}) == []
