"""A change of the built checks' own code lands with the proving places checked by it; no other code owes a place anything."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("eps", Path(__file__).resolve().parents[1] / "every_place_stamp.py")
eps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eps)


def test_only_the_checks_own_code_is_judged(tmp_path, monkeypatch):
    assert eps.changes_check_code(["tools/places/check.py"])
    for p in ("newworld/sources/stock/scale.json", "tools/places/build.py", "docs/owner-rulings.md"):
        assert not eps.changes_check_code([p])
        assert eps.main(["check", p]) == 0            # what is built stays: no place judged
    monkeypatch.setattr(eps, "stale", lambda *a, **k: ["helstrom: built check NOT CURRENT"])
    assert eps.main(["check", "tools/places/check.py"]) == 1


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
    monkeypatch.setattr(handover, "current_check", lambda root, out, pid: (None, root.name == "ready", f"NOT CURRENT: {C.CHECK_CODE_CHANGED}"))
    for paths in (["tools/places/check.py", "newworld/places/jal-veesa/people.jsonl"], ["tools/places/check.py"]):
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
