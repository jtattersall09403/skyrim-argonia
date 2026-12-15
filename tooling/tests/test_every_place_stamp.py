"""A change to an input of every place's built check lands only with those checks made again."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("eps", Path(__file__).resolve().parents[1] / "every_place_stamp.py")
eps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eps)


def test_only_shared_inputs_are_judged(tmp_path, monkeypatch):
    assert eps.touches_shared(["newworld/sources/stock/scale.json"])
    assert eps.touches_shared(["tools/places/check.py"])
    assert not eps.touches_shared(["docs/owner-rulings.md", "tools/places/tests/test_x.py"])
    assert eps.main(["check", "docs/owner-rulings.md"]) == 0            # nothing shared: no place judged
    monkeypatch.setattr(eps, "stale", lambda *a, **k: ["helstrom: built check NOT CURRENT"])
    assert eps.main(["check", "newworld/sources/stock/scale.json"]) == 1
    assert eps.stale.__name__ == "<lambda>" and eps.stale(tmp_path) == ["helstrom: built check NOT CURRENT"]


def test_no_shared_test_tree_judges_nothing(tmp_path):
    import importlib
    spec2 = importlib.util.spec_from_file_location("eps2", Path(__file__).resolve().parents[1] / "every_place_stamp.py")
    m = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(m)
    assert m.stale(tmp_path, tmp_path / "no-ready") == []


def test_a_check_made_stale_by_mains_code_never_blocks_a_lane_that_does_not_touch_the_checks(tmp_path, monkeypatch):
    """2026-12-09: lane/hear46 changed check_people and landed; while the shared test checked every place again, a
    lane renaming a skill in tool messages was refused for every place's check."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.places import check as C, handover
    ready = tmp_path / "ready"
    for pid in ("helstrom",):
        (ready / "out/places/shards" / pid).mkdir(parents=True)
        (ready / "out/places/shards" / pid / "check.json").write_text("{}")
        (tmp_path / "root/newworld/places" / pid).mkdir(parents=True)
    monkeypatch.setattr(handover, "current_check", lambda root, out, pid: (None, root.name == "ready", f"NOT CURRENT: {C.CHECK_CODE_CHANGED}: people"))
    assert eps.stale(tmp_path / "root", ready, paths=["tools/places/finalise.py"]) == []
    assert eps.stale(tmp_path / "root", ready, paths=["tools/places/check.py"]) != []
    monkeypatch.setattr(handover, "current_check", lambda root, out, pid: (None, root.name == "ready", f"NOT CURRENT: {C.PLAN_CODE_CHANGED}"))
    assert eps.stale(tmp_path / "root", ready, paths=["tools/places/finalise.py"]) != []   # the build's own code: still judged


def test_a_builder_code_change_is_proved_on_one_large_and_one_small_place(tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.places import check as C, handover
    ready = tmp_path / "ready"
    for pid in ("helstrom", "outpost-m6-m66", "jal-veesa"):
        (ready / "out/places/shards" / pid).mkdir(parents=True)
        (ready / "out/places/shards" / pid / "check.json").write_text("{}")
        (tmp_path / "root/newworld/places" / pid).mkdir(parents=True)
    monkeypatch.setattr(handover, "current_check", lambda root, out, pid: (None, root.name == "ready", f"NOT CURRENT: {C.PLAN_CODE_CHANGED}"))
    got = eps.stale(tmp_path / "root", ready, paths=["tools/places/build.py"])
    assert sorted(b.split(":")[0] for b in got) == ["helstrom", "outpost-m6-m66"]   # jal-veesa: the shared test's


def test_a_check_code_change_is_proved_on_the_places_check_my_place_checks(tmp_path, monkeypatch):
    """2026-12-10: the gate asked seven places of a check.py change while check_my_place (place_set) checked two."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.places import check as C, handover
    ready = tmp_path / "ready"
    for pid in ("helstrom", "outpost-m6-m66", "jal-veesa"):
        (ready / "out/places/shards" / pid).mkdir(parents=True)
        (ready / "out/places/shards" / pid / "check.json").write_text("{}")
        (tmp_path / "root/newworld/places" / pid).mkdir(parents=True)
    monkeypatch.setattr(handover, "current_check", lambda root, out, pid: (None, root.name == "ready", f"NOT CURRENT: {C.CHECK_CODE_CHANGED}: x"))
    got = eps.stale(tmp_path / "root", ready, paths=["tools/places/check.py"])
    assert sorted(b.split(":")[0] for b in got) == sorted(eps.PROVING)


def test_the_gate_asks_for_exactly_the_places_check_my_place_checks(tmp_path, monkeypatch):
    """One rule (2026-12-10): the lane check asks for the set place_set gives, the same function, never more."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import place_set
    from tools.places import check as C, handover
    ready = tmp_path / "ready"
    for pid in ("helstrom", "outpost-m6-m66", "jal-veesa", "proving-ground"):
        (ready / "out/places/shards" / pid).mkdir(parents=True)
        (ready / "out/places/shards" / pid / "check.json").write_text("{}")
        (tmp_path / "root/newworld/places" / pid).mkdir(parents=True)
    monkeypatch.setattr(handover, "current_check", lambda root, out, pid: (None, root.name == "ready", f"NOT CURRENT: {C.PLAN_CODE_CHANGED}"))
    for paths in (["tools/places/check.py", "newworld/places/jal-veesa/people.jsonl"], ["tools/places/build.py"],
                  ["newworld/places/jal-veesa/people.jsonl"]):
        got = sorted(b.split(":")[0] for b in eps.stale(tmp_path / "root", ready, paths=paths))
        assert got == place_set.needed(paths, tmp_path / "root") == eps.owed_places(paths, tmp_path / "root")


def test_a_places_notes_owe_no_check(tmp_path):
    """2026-12-10: a commit of six walk-trials files and the later list ran four places' draft checks for 35 minutes."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import land_gate as G
    (tmp_path / "newworld/places/helstrom").mkdir(parents=True)
    notes = ["newworld/places/helstrom/walk-trials-F110.md", "newworld/places/helstrom/walk-faults.jsonl",
             "newworld/places/helstrom/timelog.jsonl", "newworld/places/helstrom/STATE.md", "docs/later.jsonl"]
    assert eps.owed_places(notes, tmp_path) == []
    assert eps.owed_places(notes + ["newworld/places/helstrom/spaces/exterior/refs.jsonl"], tmp_path) == ["helstrom"]
    assert eps.place_reads("newworld/places/helstrom/promises.jsonl") and eps.place_reads("newworld/places/helstrom/rulings.jsonl")
    assert G.places_of(["newworld/places/helstrom/walk-trials-F110.md"]) == []


def test_a_check_not_current_on_main_itself_is_mains_to_make_current(tmp_path, monkeypatch):
    """2026-12-10: after the world file changed, every lane touching tools/places was refused for outpost m6's check,
    which was not current on main either: the shared test's to make current, not the lane's."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.places import check as C, handover
    ready = tmp_path / "ready"
    (ready / "out/places/shards/outpost-m6-m66").mkdir(parents=True)
    (ready / "out/places/shards/outpost-m6-m66/check.json").write_text("{}")
    (tmp_path / "root/newworld/places/outpost-m6-m66").mkdir(parents=True)
    monkeypatch.setattr(handover, "current_check", lambda root, out, pid: (None, False, f"NOT CURRENT: {C.PLAN_CODE_CHANGED}"))
    assert eps.stale(tmp_path / "root", ready, paths=["tools/places/heavy_lock.py"]) == []


def test_a_rebase_onto_other_lanes_code_keeps_the_lanes_own_check(tmp_path, monkeypatch):
    """2026-12-15: the barge lane checked its seven places green, rebased onto four landings of other lanes' build
    code, and make land called all seven NOT CURRENT: a 1.5 hour rerun that the next landing would stale again."""
    import subprocess
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.places import check as C, handover
    root, ready = tmp_path / "root", tmp_path / "ready"
    g = lambda *a: subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True)
    root.mkdir()
    g("init", "-q", "-b", "main"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    (root / "tools/places").mkdir(parents=True)
    (root / "tools/places/build.py").write_text("a = 1\n")
    (root / "tools/places/util.py").write_text("u = 1\n")
    for pid in ("barge", "helstrom", "outpost-m6-m66"):
        (root / "newworld/places" / pid).mkdir(parents=True)
        (root / "newworld/places" / pid / "refs.jsonl").write_text("{}\n")
        (ready / "out/places/shards" / pid).mkdir(parents=True)
        (ready / "out/places/shards" / pid / "check.json").write_text("{}")
        (root / "out/places/shards" / pid).mkdir(parents=True)
        (root / "out/places/shards" / pid / "check.json").write_text("{}")
    g("add", "tools", "newworld"); g("commit", "-qm", "A")
    g("checkout", "-qb", "lane")
    (root / "tools/places/util.py").write_text("u = 2\n")          # the lane's own shared-code change
    (root / "newworld/places/barge/refs.jsonl").write_text("{\"x\": 1}\n")
    g("commit", "-qam", "lane"); monkeypatch.setenv("GATE_BASE", "main")
    eps.record(["barge", "helstrom", "outpost-m6-m66"], root)       # check_my_place green at base A
    g("checkout", "-q", "main")
    (root / "tools/places/build.py").write_text("a = 2\n")          # another lane's landed build code
    g("commit", "-qam", "B"); g("checkout", "-q", "lane"); g("rebase", "-q", "main")
    monkeypatch.setattr(handover, "current_check", lambda r, out, pid: (None, r == ready, f"NOT CURRENT: {C.PLAN_CODE_CHANGED}"))
    paths = ["tools/places/util.py", "newworld/places/barge/refs.jsonl"]
    assert eps.stale(root, ready, paths=paths) == []                # rebased only: the lane's checks stand
    (root / "tools/places/util.py").write_text("u = 3\n")           # the lane edits shared code again
    assert sorted(b.split(":")[0] for b in eps.stale(root, ready, paths=paths)) == ["barge", "helstrom", "outpost-m6-m66"]
