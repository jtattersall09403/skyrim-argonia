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
