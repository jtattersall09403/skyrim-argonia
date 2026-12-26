"""A built check is current by the content of what the build and the checks read (check.stamp_stale), never by file
times: touching a file, the time log, a studio save or prose leave it current; a changed ref makes it stale and names
the file; so does a changed promise list (the checks read it)."""
import json
import os

from tools.places import build as B
from tools.places import check as C
from tools.places import handover


def setup(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    pdir = root / "newworld/places/fen"
    (pdir / "spaces/exterior").mkdir(parents=True)
    (pdir / "place.json").write_text('{"id": "fen"}\n')
    (pdir / "spaces/exterior/refs.jsonl").write_text('{"id":"fen.a","pos":[0,0,0]}\n')
    (pdir / "promises.jsonl").write_text('{"id":"p1"}\n')
    shard = root / "out/places/shards/fen"
    shard.mkdir(parents=True)
    (shard / "world.json").write_text(json.dumps({"cells": []}))
    monkeypatch.setattr(B, "world_stamp", lambda pid, cells: {"key": "w"})
    monkeypatch.setattr(B, "place_key", lambda pdir, wk, legacy=False, code=None, once=None: "K:" + (code or "") + json.dumps(
        B.built_files(pdir, legacy) if once is None else {**B.built_files(pdir), **once}, sort_keys=True))
    (shard / "key.txt").write_text(B.place_key(pdir, "w"))
    (shard / "check.json").write_text(json.dumps({"stamp": C.check_stamp(pdir, shard)}))
    return root, pdir


def test_times_and_unread_files_never_make_it_stale(tmp_path, monkeypatch):
    root, pdir = setup(tmp_path, monkeypatch)
    ok, line = handover.built_check_current(root, root / "out", "fen")
    assert ok, line
    for f in (pdir / "place.json", pdir / "spaces/exterior/refs.jsonl"):
        os.utime(f, (2e9, 2e9))                                             # a checkout or a merge: times only
    (pdir / "timelog.jsonl").write_text('{"t":"cmd"}\n')                     # the time log
    (pdir / "edits").mkdir()
    (pdir / "edits/save.json").write_text("{}")                            # a studio save
    (pdir / "STATE.md").write_text("notes\n")                                # prose
    ok, line = handover.built_check_current(root, root / "out", "fen")
    assert ok, line


def test_a_changed_ref_or_promise_makes_it_stale_and_names_the_file(tmp_path, monkeypatch):
    root, pdir = setup(tmp_path, monkeypatch)
    (pdir / "spaces/exterior/refs.jsonl").write_text('{"id":"fen.a","pos":[8,0,0]}\n')
    ok, line = handover.built_check_current(root, root / "out", "fen")
    assert not ok and "spaces/exterior/refs.jsonl: changed" in line
    root, pdir = setup(tmp_path / "b", monkeypatch)
    (pdir / "promises.jsonl").write_text('{"id":"p2"}\n')
    ok, line = handover.built_check_current(root, root / "out", "fen")
    assert not ok and "promises.jsonl: changed" in line


def test_a_check_with_no_stamp_says_so(tmp_path, monkeypatch):
    root, pdir = setup(tmp_path, monkeypatch)
    (root / "out/places/shards/fen/check.json").write_text("{}")
    ok, line = handover.built_check_current(root, root / "out", "fen")
    assert not ok and "before content stamps" in line


def test_each_tree_is_judged_by_the_check_of_its_own_content(tmp_path, monkeypatch):
    """Two trees share one out/: a build from a tree with other place files never makes this tree's check stale, a
    build from identical files counts, and a tree whose files match no kept check is stale."""
    root, pdir = setup(tmp_path, monkeypatch)
    out, shard = root / "out", root / "out/places/shards/fen"
    handover.keep_by_content(shard, json.loads((shard / "check.json").read_text()))             # tree A's build and check
    other = tmp_path / "other"                                                            # tree B: other refs
    (other / "newworld/places/fen/spaces/exterior").mkdir(parents=True)
    for f in ("place.json", "promises.jsonl"):
        (other / "newworld/places/fen" / f).write_text((pdir / f).read_text())
    (other / "newworld/places/fen/spaces/exterior/refs.jsonl").write_text('{"id":"fen.a","pos":[8,0,0]}\n')
    (shard / "key.txt").write_text(B.place_key(other / "newworld/places/fen", "w"))   # B's build writes its plan
    b = {"stamp": C.check_stamp(other / "newworld/places/fen", shard)}
    (shard / "check.json").write_text(json.dumps(b))
    handover.keep_by_content(shard, b)                                                           # tree B built last
    ok, line = handover.built_check_current(root, out, "fen")
    assert ok and "another tree built the place since" in line, line
    assert handover.built_check_current(other, out, "fen")[0]
    (pdir / "spaces/exterior/refs.jsonl").write_text('{"id":"fen.a","pos":[9,0,0]}\n')   # A changes again: no check
    ok, line = handover.built_check_current(root, out, "fen")
    assert not ok and "refs.jsonl: changed" in line


def test_a_check_built_with_an_owed_file_in_its_key_still_stands_and_the_owed_file_never_stales_it(tmp_path, monkeypatch):
    """A plan and check made while `*_owed` files were keyed as built files stand by the old key for the same files
    (no place goes stale by the change of key itself); an edit of the owed file never makes the check stale."""
    root = tmp_path / "repo"
    pdir = root / "newworld/places/fen"
    pdir.mkdir(parents=True)
    (pdir / "place.json").write_text('{"id": "fen"}\n')
    (pdir / "edges_owed.jsonl").write_text('{"a":1}\n')
    shard = root / "out/places/shards/fen"
    shard.mkdir(parents=True)
    (shard / "world.json").write_text(json.dumps({"cells": []}))
    monkeypatch.setattr(B, "world_stamp", lambda pid, cells: {"key": "w"})
    monkeypatch.setattr(B, "place_key", lambda pdir, wk, legacy=False, code=None, once=None: "K:" + (code or "") + json.dumps(
        B.built_files(pdir, legacy) if once is None else {**B.built_files(pdir), **once}, sort_keys=True))
    old_key = B.place_key(pdir, "w", legacy=True)          # the key as it was made
    files = {**B.checked_files(pdir), "edges_owed.jsonl": B.built_files(pdir, True)["edges_owed.jsonl"]}
    (shard / "key.txt").write_text(old_key)
    (shard / "plan.json").write_text("{}")
    (shard / "files.json").write_text(json.dumps(B.built_files(pdir, True)))
    (shard / "check.json").write_text(json.dumps({"stamp": {"plan_key": old_key, "files": files,
                                                            "check_code": C.check_code_key()}}))
    ok, line = handover.built_check_current(root, root / "out", "fen")
    assert ok, line
    assert B.key_stands(old_key, pdir, "w") == B.place_key(pdir, "w")
    (pdir / "edges_owed.jsonl").write_text('{"a":2}\n')     # the owed list edited after
    assert B.plan_stale(pdir, shard) == []
    assert C.stamp_stale(json.loads((shard / "check.json").read_text())["stamp"], pdir, shard) == []
    assert (shard / "key.txt").read_text() == B.place_key(pdir, "w")      # migrated in place


def test_a_promise_edit_reruns_the_promises_check_alone(tmp_path, monkeypatch):
    root, pdir = setup(tmp_path, monkeypatch)
    shard = root / "out/places/shards/fen"
    stamp = json.loads((shard / "check.json").read_text())["stamp"]
    assert C.rechecks(stamp, pdir, shard) == ()
    (pdir / "promises.jsonl").write_text('{"id":"p1","what":"three people"}\n')
    assert C.rechecks(stamp, pdir, shard) == ("promises",)
    (pdir / "place.json").write_text('{"id": "fen", "x": 1}\n')    # a built file too: a build is owed
    assert C.rechecks(stamp, pdir, shard) is None


def test_a_talk_edit_reruns_the_services_check_alone(tmp_path, monkeypatch):
    # a trader's hours line is read by the services check alone: a talk-only change is checked again, never reused
    # (Meshu-Ka's "until nine at night" stood behind a green services check of older talk, 2026-12-11)
    root, pdir = setup(tmp_path, monkeypatch)
    shard = root / "out/places/shards/fen"
    talk = root / "newworld/story/talk/fen"
    talk.mkdir(parents=True)
    (talk / "fen.A.tsv").write_text("talk.services\tI sell from eight until eight.\n")
    stamp = json.loads((shard / "check.json").read_text())["stamp"]
    stamp = {**stamp, "files": {**stamp["files"], "talk": B.checked_files(pdir)["talk"]}}
    assert C.rechecks(stamp, pdir, shard) == ()
    (talk / "fen.A.tsv").write_text("talk.services\tI sell from eight until nine.\n")
    assert C.rechecks(stamp, pdir, shard) == ("services",)


def test_a_quest_spot_or_post_change_stales_no_plan_and_reruns_the_promises_check_alone(tmp_path, monkeypatch):
    """quests.jsonl and posts.json are read by no build step: a plan keyed while they were stands by its own record
    of them (files.json), and an edit of quests.jsonl reruns the promises check alone, never a build."""
    root = tmp_path / "repo"
    pdir = root / "newworld/places/fen"
    pdir.mkdir(parents=True)
    (pdir / "place.json").write_text('{"id": "fen"}\n')
    (pdir / "quests.jsonl").write_text('{"id": "q1"}\n')
    (pdir / "posts.json").write_text('{"posts": []}\n')
    shard = root / "out/places/shards/fen"
    shard.mkdir(parents=True)
    monkeypatch.setattr(B, "code_key", lambda: "c")
    monkeypatch.setattr(B, "travel_routes", lambda pid: {})
    monkeypatch.setattr(B, "DB", tmp_path / "db")
    from tools.places.stock import plan as stockplan
    monkeypatch.setattr(stockplan, "key", lambda pid: "s")
    was = {**B.built_files(pdir), "quests.jsonl": "old-q", "posts.json": "old-p"}   # keyed when they were built
    (shard / "files.json").write_text(json.dumps(was))
    import hashlib
    h = hashlib.sha256(("w" + "c" + "s").encode())
    h.update(json.dumps([[], {}, {}], sort_keys=True).encode())   # stops, routes, their ends
    for rel, sha in sorted(was.items()):
        h.update(f"{rel}:{sha}".encode())
    held = h.hexdigest()
    assert B.key_stands(held, pdir, "w", shard=shard) == B.place_key(pdir, "w")
    (pdir / "quests.jsonl").write_text('{"id": "q2"}\n')
    assert B.key_stands(B.place_key(pdir, "w"), pdir, "w", shard=shard) is not None
    assert "quests.jsonl" in B.CHECK_READS and not B.built_name("posts.json")


def test_a_recheck_never_calls_the_accepted_rows_of_checks_it_did_not_run_stale(tmp_path, monkeypatch):
    root, pdir = setup(tmp_path, monkeypatch)
    out = root / "out/places"
    shard = out / "shards/fen"
    rep = json.loads((shard / "check.json").read_text()) | {"results": {}}
    (shard / "check.json").write_text(json.dumps(rep))
    rows = [{"check": "overlap", "ids": ["fen.a", "fen.b"], "why": "the two pieces are one carried unit and meet as built."}]
    monkeypatch.setattr(C, "load", lambda pid, out, shared: {})
    monkeypatch.setattr(C, "accepted_checks", lambda ctx: rows)
    monkeypatch.setattr(C, "CHECKS", {**C.CHECKS, "promises": lambda ctx: []})
    assert C.recheck("fen", out, pdir.parent, ("promises",)) == 0
    assert "draft" not in json.loads((shard / "check.json").read_text())["results"]


def test_a_plan_made_again_by_other_code_that_came_out_as_it_was_leaves_its_check_standing(tmp_path, monkeypatch):
    """Owner, 2026-12-14: "a tool change must never remake every place". 2026-12-15: one bump of the plan's declared
    version planned seven places again and ran every check of every one (3,536 s), though the change touched only the
    places with a storied item. The check stands by the plan's content; a plan that came out different is checked."""
    root, pdir = setup(tmp_path, monkeypatch)
    shard = root / "out/places/shards/fen"
    (shard / "plan.json").write_text('{"refs": [1], "stats": {"plan_s": 461.9}}')
    (shard / "check.json").write_text(json.dumps({"stamp": C.check_stamp(pdir, shard)}))
    monkeypatch.setattr(B, "key_stands", lambda held, pdir, wk, *a, **k: None)      # the plan's code version moved
    assert handover.built_check_current(root, root / "out", "fen")[0] is False      # not yet made again: to plan
    (shard / "key.txt").write_text("K2")                                            # made again, the same plan
    (shard / "plan.json").write_text('{"refs": [1], "stats": {"plan_s": 12.0}}')    # in other seconds
    ok, line = handover.built_check_current(root, root / "out", "fen")
    assert ok, line
    assert json.loads((shard / "check.json").read_text())["stamp"]["plan_key"] == "K2"
    (shard / "key.txt").write_text("K3")
    (shard / "plan.json").write_text('{"refs": [1, 2]}')                            # made again, another plan
    ok, line = handover.built_check_current(root, root / "out", "fen")
    assert not ok and "changed" in line


def test_a_lanes_green_check_stands_on_main_after_its_worktree_is_gone(tmp_path, monkeypatch):
    """2026-12-26: five places read 27 of 27 in lanes that had landed, and the deploy check found no check of them."""
    import shutil
    monkeypatch.setenv("ARGONIA_BUILT_CHECKS", str(tmp_path / "kept"))
    lane, pdir = setup(tmp_path, monkeypatch)
    shard = lane / "out/places/shards/fen"
    for f in ("plan.json", "problems.json", "files.json"):
        (shard / f).write_text("{}")
    rep = json.loads((shard / "check.json").read_text())
    red = {**rep, "results": {"seat": {"ok": False, "n": 1}}}
    handover.keep_for_all(shard, red)
    assert not handover.kept_shards("fen")                                                   # a red is never kept
    (shard / "check.json").write_text(json.dumps({**rep, "results": {"seat": {"ok": True}}}))
    assert handover.keep_tree(lane) == ["fen"]
    main = tmp_path / "main"
    shutil.copytree(lane / "newworld", main / "newworld")
    shutil.rmtree(lane)
    (main / "out").mkdir()
    ok, line = handover.built_check_current(main, main / "out", "fen")
    assert ok and "another tree" in line, line
    assert B.shard_homes("fen")[-1] == handover.kept_shards("fen")[0].parents[1]              # its plan is taken as well
    (main / "newworld/places/fen/place.json").write_text('{"id": "fen", "x": 1}\n')
    assert not handover.built_check_current(main, main / "out", "fen")[0]
