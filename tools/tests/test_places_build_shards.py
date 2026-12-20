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
    monkeypatch.setattr(B, "shared_shard", lambda pid, pdir, out, nonav, free=False: took.append(pid) or tmp_path)
    assert B.unnamed_from_elsewhere("beta", tmp_path / "places", tmp_path / "out", []) == tmp_path
    assert B.unnamed_from_elsewhere("beta", tmp_path / "places", tmp_path / "out", ["beta"]) is None
    monkeypatch.setattr(B, "world_stands", lambda pid, shard: True)
    assert B.unnamed_from_elsewhere("beta", tmp_path / "places", tmp_path / "out", []) is None
    assert took == ["beta"]


def test_a_new_plugin_that_leaves_out_a_place_is_named():
    from tools.places.plugin_places import missing
    assert missing({"all_places": ["a", "b"]}, {"all_places": ["a"]}) == ["b"]
    assert missing({"all_places": ["a"]}, {"all_places": ["a", "b"]}) == []


def test_a_fast_update_takes_an_unnamed_plan_of_the_same_files_whatever_code_made_it(tmp_path, monkeypatch):
    """2026-12-14: a change of build.py moved the code key, so a fast update waited 2758 s on the shared test for
    every unnamed place to be planned again. Under ARGONIA_PLACES_ANY_CODE a plan of the same place files, world,
    stock and travel stands under the code key it recorded; a plan of other files never does."""
    from tools.places import build as B
    pdir = tmp_path / "beta"
    pdir.mkdir()
    shard = tmp_path / "shard"
    shard.mkdir()
    (shard / "keyparts.json").write_text('{"code": "oldcode000000000"}')
    monkeypatch.setattr(B, "place_key", lambda pdir, wk, legacy=False, code=None, once=None:
                        f"{wk}|{code or 'newcode'}|{'L' if legacy else ''}|{pdir.name}")
    old = "w|oldcode000000000||beta"   # a plan keyed by the source hash before versions: stands by its files
    assert B.key_stands(old, pdir, "w", "", shard) == "w|newcode||beta"
    assert B.key_stands("w|oldcode000000000||gamma", pdir, "w", "", shard, code_free=True) is None
    (shard / "keyparts.json").write_text('{"code": "places-plan-v0"}')   # an older declared version: stale
    old = "w|places-plan-v0||beta"
    assert B.key_stands(old, pdir, "w", "", shard) is None
    assert B.key_stands(old, pdir, "w", "", shard, code_free=True) == "w|newcode||beta"
    monkeypatch.setenv(B.ANY_CODE_ENV, "1")
    assert B.any_code()


def test_a_group_member_planned_in_this_tree_is_taken_by_a_draft_checks_own_out(tmp_path, monkeypatch):
    """2026-12-20: a draft check builds into its own out dir; `build gideon` run in the tree, as the refusal told,
    planned Gideon in the tree's out, and the write still refused. A member's plan of the same place files in the
    tree's own out is now taken."""
    import json
    from tools.places import build as B, navgroup
    root = tmp_path / "places"
    (root / "south").mkdir(parents=True)
    (root / "gid").mkdir(parents=True)
    (root / "gid" / "place.json").write_text("{}")
    files = B.built_files(root / "gid")
    tree_out = tmp_path / "out"
    sh = tree_out / "shards" / "gid"
    sh.mkdir(parents=True)
    (sh / "plan.json").write_text("{}")
    (sh / "files.json").write_text(json.dumps(files))
    check_out = tmp_path / "draft_check"
    (check_out / "shards").mkdir(parents=True)
    monkeypatch.setattr(B, "OUT", tree_out)
    monkeypatch.setattr(navgroup, "MAIN_OUT", tmp_path / "main")
    monkeypatch.setattr(navgroup, "READY_OUT", tmp_path / "ready")
    monkeypatch.setattr(navgroup, "group", lambda pid, r, ring: ["south", "gid"])
    monkeypatch.setattr(navgroup, "refresh_plan", lambda plan, out: False)
    (check_out / "shards" / "south").mkdir()
    (check_out / "shards" / "south" / "plan.json").write_text("{}")
    games = B.group_shards(check_out, root, ["south"], ["south"])
    assert (check_out / "shards" / "gid" / "plan.json").exists()
    assert "gid" in games
