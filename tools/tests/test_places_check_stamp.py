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
    monkeypatch.setattr(B, "WORLD_ESM", tmp_path / "none.esm")
    monkeypatch.setenv("ARGONIA_BUILT_CHECKS", str(tmp_path / "kept"))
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
    assert not ok and "no content stamp" in line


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
    b = {"stamp": C.check_stamp(other / "newworld/places/fen", shard)}
    (shard / "check.json").write_text(json.dumps(b))
    handover.keep_by_content(shard, b)                                                           # tree B built last
    ok, line = handover.built_check_current(root, out, "fen")
    assert ok and "another tree built the place since" in line, line
    assert handover.built_check_current(other, out, "fen")[0]
    (pdir / "spaces/exterior/refs.jsonl").write_text('{"id":"fen.a","pos":[9,0,0]}\n')   # A changes again: no check
    ok, line = handover.built_check_current(root, out, "fen")
    assert not ok and "refs.jsonl: changed" in line


def test_a_promise_edit_reruns_the_promises_check_alone(tmp_path, monkeypatch):
    root, pdir = setup(tmp_path, monkeypatch)
    shard = root / "out/places/shards/fen"
    stamp = json.loads((shard / "check.json").read_text())["stamp"]
    assert C.rechecks(stamp, pdir) == ()
    (pdir / "promises.jsonl").write_text('{"id":"p1","what":"three people"}\n')
    assert C.rechecks(stamp, pdir) == ("promises",)
    (pdir / "place.json").write_text('{"id": "fen", "x": 1}\n')    # a built file too: a build is owed
    assert C.rechecks(stamp, pdir) is None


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
    assert C.rechecks(stamp, pdir) == ()
    (talk / "fen.A.tsv").write_text("talk.services\tI sell from eight until nine.\n")
    assert C.rechecks(stamp, pdir) == ("services",)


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


def test_a_lanes_green_check_stands_on_main_after_its_worktree_is_gone(tmp_path, monkeypatch):
    """2026-12-26: five places read 27 of 27 in lanes that had landed, and the deploy check found no check of them."""
    import shutil
    monkeypatch.setenv("ARGONIA_BUILT_CHECKS", str(tmp_path / "kept"))
    lane, pdir = setup(tmp_path, monkeypatch)
    shard = lane / "out/places/shards/fen"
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
    (main / "newworld/places/fen/place.json").write_text('{"id": "fen", "x": 1}\n')
    assert not handover.built_check_current(main, main / "out", "fen")[0]


def test_an_edit_makes_the_check_owed_and_a_change_of_the_makers_code_does_not(tmp_path, monkeypatch):
    """What is built of the place is its record: an edit moves it. The code that made it is no part of the check's stamp."""
    from tools import output_versions
    from tools.places import built
    root, pdir = setup(tmp_path, monkeypatch)
    shard = root / "out/places/shards/fen"
    made = {"id": "a"}
    monkeypatch.setattr(built, "record", lambda pid, places=None: made)
    monkeypatch.setattr(built, "whole_id", lambda rec: rec["id"])
    (shard / "check.json").write_text(json.dumps({"stamp": C.check_stamp(pdir, shard)}))
    was = output_versions.version
    monkeypatch.setattr(output_versions, "version", lambda step, check=None: was(step, check) + ("" if step == "places-check" else "-later"))
    assert handover.built_check_current(root, root / "out", "fen")[0]
    made["id"] = "b"
    ok, line = handover.built_check_current(root, root / "out", "fen")
    assert not ok and "what is built of the place changed" in line
