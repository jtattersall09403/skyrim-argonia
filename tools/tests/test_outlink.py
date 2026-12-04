"""Each tree's out/ is its own; only the heavy caches are shared (tools/places/outlink.py)."""
import json
from pathlib import Path

from tools.places import handover, outlink, publish


def _tree(tmp: Path):
    main = tmp / "main"
    (main / ".git" / "worktrees" / "lane").mkdir(parents=True)
    mp = main / "out" / "places"
    for d in ("assets", "shapes", "catalogue", "cache/hulls", "bundles/src.x", "bundles/draft.p", "shards/p/checks",
              "plugin"):
        (mp / d).mkdir(parents=True)
    for d in ("plugin", "map", "raster"):
        (main / "out" / "newworld" / d).mkdir(parents=True)
    (mp / "cache" / "sha256.json").write_text("{}")
    (mp / "shards" / "p" / "check.json").write_text('{"main": 1}')
    (mp / "shards" / "p" / "checks" / "old.json").write_text("{}")
    (mp / "plugin" / "ArgoniaNWPlaces.esp").write_bytes(b"main")
    wt = main / ".claude" / "worktrees" / "lane"
    wt.mkdir(parents=True)
    (wt / ".git").write_text(f"gitdir: {main}/.git/worktrees/lane\n")
    return main, wt


def test_worktree_out_is_its_own_with_the_heavy_caches_linked(tmp_path):
    main, wt = _tree(tmp_path)
    out = outlink.ensure(wt)
    assert out.is_dir() and not out.is_symlink()
    assert not (out / "newworld").is_symlink() and (out / "newworld/plugin").is_symlink()
    assert (out / "newworld/raster").is_symlink() and not (out / "newworld/map").exists()   # the Atlas build is its own
    for d in ("assets", "shapes", "catalogue", "cache/hulls", "bundles/src.x"):
        assert (out / "places" / d).is_symlink(), d
    for d in ("places", "places/cache", "places/bundles"):
        assert not (out / d).is_symlink(), d
    assert not (out / "places/bundles/draft.p").exists() and not (out / "places/shards").exists()
    assert not (out / "places/cache/sha256.json").exists()   # a file of the cache is per tree


def test_the_old_whole_link_becomes_a_tree_of_its_own(tmp_path):
    main, wt = _tree(tmp_path)
    (wt / "out").symlink_to(main / "out")
    outlink.ensure(wt)
    assert not (wt / "out").is_symlink() and (wt / "out/places/assets").is_symlink()


def test_main_tree_left_alone(tmp_path):
    main, wt = _tree(tmp_path)
    assert outlink.ensure(main) == main / "out" and not (main / "out").is_symlink()


def test_no_main_out_no_link(tmp_path):
    main, wt = _tree(tmp_path)
    import shutil
    shutil.rmtree(main / "out")
    outlink.ensure(wt)
    assert not (wt / "out").exists()


def test_a_lane_build_leaves_mains_built_check_byte_identical(tmp_path):
    main, wt = _tree(tmp_path)
    before = (main / "out/places/shards/p/check.json").read_bytes()
    out = handover.out_root(wt)                       # where a lane's build and checks write
    assert out == wt / "out"
    s = out / "places/shards/p"
    s.mkdir(parents=True)
    (s / "check.json").write_text('{"lane": 1}')
    assert (main / "out/places/shards/p/check.json").read_bytes() == before
    assert handover.out_root(main) == main / "out"
    assert outlink.place_out(main / "out", "p") == main / "out"   # main's gate reads main's own check


def test_a_lane_judges_its_own_build_else_mains(tmp_path):
    main, wt = _tree(tmp_path)
    out = outlink.ensure(wt)
    assert outlink.place_out(out, "p") == main / "out"            # not built in the lane: main's check, by content
    (out / "places/shards/p").mkdir(parents=True)
    (out / "places/shards/p/check.json").write_text("{}")
    assert outlink.place_out(out, "p") == out                     # built in the lane: its own


def test_a_current_check_read_from_main_is_never_kept_into_main(tmp_path, monkeypatch):
    main, wt = _tree(tmp_path)
    from tools.places import check as C
    monkeypatch.setattr(C, "stamp_stale", lambda *a: [])
    (main / "out/places/shards/p/check.json").write_text(json.dumps({"stamp": {"k": 1}}))
    kept = []
    monkeypatch.setattr(handover, "keep_by_content", lambda shard, r: kept.append(shard))
    _, ok, _ = handover.current_check(wt, outlink.ensure(wt), "p")
    assert ok and kept == []
    _, ok, _ = handover.current_check(main, main / "out", "p")
    assert ok and kept == [main / "out/places/shards/p"]


def test_publish_moves_the_lanes_current_places_into_main(tmp_path, monkeypatch):
    main, wt = _tree(tmp_path)
    out = outlink.ensure(wt)
    s = out / "places/shards/p"
    s.mkdir(parents=True)
    (s / "check.json").write_text('{"lane": 1}')
    (out / "places/maps").mkdir()
    (out / "places/maps/p.json").write_text("{}")
    (out / "places/plugin").mkdir()
    (out / "places/plugin/build.json").write_text("{}")
    (out / "places/plugin/ArgoniaNWPlaces.esp").write_bytes(b"lane")
    from tools.places import variant
    monkeypatch.setattr(variant, "game_places", lambda root: ["p"])
    monkeypatch.setattr(handover, "current_check", lambda root, o, pid: ({}, True, ""))
    assert publish.publish(wt) == ["p"]
    mp = main / "out/places"
    assert (mp / "shards/p/check.json").read_text() == '{"lane": 1}'
    assert (mp / "shards/p/checks/old.json").exists()           # checks kept by content stay
    assert (mp / "maps/p.json").exists() and (mp / "plugin/ArgoniaNWPlaces.esp").read_bytes() == b"lane"
    assert not s.exists() and not (out / "places/plugin").exists()


def test_publish_moves_nothing_stale(tmp_path, monkeypatch):
    main, wt = _tree(tmp_path)
    out = outlink.ensure(wt)
    (out / "places/shards/p").mkdir(parents=True)
    (out / "places/shards/p/check.json").write_text('{"lane": 1}')
    from tools.places import variant
    monkeypatch.setattr(variant, "game_places", lambda root: ["p"])
    monkeypatch.setattr(handover, "current_check", lambda root, o, pid: ({}, False, ""))
    assert publish.publish(wt) == []
    assert (main / "out/places/shards/p/check.json").read_text() == '{"main": 1}'


def test_the_old_newworld_link_becomes_a_folder_of_its_own(tmp_path):
    main, wt = _tree(tmp_path)
    (wt / "out").mkdir()
    (wt / "out/newworld").symlink_to(main / "out/newworld")
    outlink.ensure(wt)
    assert not (wt / "out/newworld").is_symlink() and (wt / "out/newworld/plugin").is_symlink()
    (wt / "out/newworld/map").mkdir()
    (wt / "out/newworld/map/index.html").write_text("lane")
    assert not (main / "out/newworld/map/index.html").exists()


def test_mains_stale_check_of_a_place_the_lane_did_not_touch_is_mains_to_owe(tmp_path):
    import subprocess

    def g(cwd, *a):
        subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True)
    main = tmp_path / "main"
    (main / "newworld/places/p").mkdir(parents=True)
    (main / "newworld/places/p/place.json").write_text("{}")
    g(tmp_path, "init", "-q", "-b", "main", str(main))
    g(main, "config", "user.email", "t@t"), g(main, "config", "user.name", "t")
    g(main, "add", "-A"), g(main, "commit", "-qm", "base")
    (main / "out/places/shards/p").mkdir(parents=True)
    (main / "out/places/shards/p/check.json").write_text("{}")
    wt = tmp_path / "lane"
    g(main, "worktree", "add", "-q", "-b", "lane", str(wt))
    out = outlink.ensure(wt)
    assert handover.main_owes(wt, out, "p", base="main")              # untouched by the lane: main's to owe
    (main / "newworld/places/p/place.json").write_text('{"main": 1}')
    g(main, "commit", "-qam", "a place landing moves main on")
    assert handover.main_owes(wt, out, "p", base="main")              # still main's, though the lane is behind
    (wt / "newworld/places/p/place.json").write_text('{"x": 1}')
    g(wt, "commit", "-qam", "the lane edits the place")
    assert not handover.main_owes(wt, out, "p", base="main")          # the lane changed it: its own to build
    (out / "places/shards/p").mkdir(parents=True)
    (out / "places/shards/p/check.json").write_text("{}")
    assert not handover.main_owes(wt, out, "p", base="main")          # the lane built it: judged as its own
    assert not handover.main_owes(main, main / "out", "p", base="main")   # main's own gate never excuses itself
