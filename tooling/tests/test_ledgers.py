"""Every ledger one row a key and no conflict marker (tooling/ledgers.py, run by the lane check); the red lessons
read by id, a closed row standing over an unclosed copy a merge left beside it."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tooling"))
import ledgers  # noqa: E402


def test_a_doubled_key_and_a_conflict_marker_fail_saying_the_file_and_key(tmp_path):
    f = tmp_path / "docs/red-lessons.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text(json.dumps({"id": "red-1", "state": "owed"}) + "\n" + json.dumps({"id": "red-1", "state": "closed"}) + "\n")
    bad = ledgers.faults(f, "docs/red-lessons.jsonl")
    assert len(bad) == 1 and "docs/red-lessons.jsonl" in bad[0] and "red-1" in bad[0] and "lines 1, 2" in bad[0]
    o = tmp_path / "newworld/places/p/footing_owed.jsonl"
    o.parent.mkdir(parents=True)
    o.write_text('{"id": "p.A", "fault": "x"}\n<<<<<<< HEAD\n{"id": "p.B", "fault": "x"}\n=======\n>>>>>>> lane\n')
    assert len(ledgers.faults(o, "newworld/places/p/footing_owed.jsonl")) == 3
    j = tmp_path / "newworld/places/p/formids.json"
    j.write_text('{"ref:a": 1, "ref:a": 2}\n')
    assert "ref:a" in ledgers.faults(j, "newworld/places/p/formids.json")[0]


def test_one_owed_door_may_owe_two_faults_but_not_one_fault_twice(tmp_path):
    o = tmp_path / "doors_owed.jsonl"
    o.write_text('{"door": "p.D", "fault": "F1"}\n{"door": "p.D", "fault": "F2"}\n')
    assert ledgers.faults(o, "newworld/places/p/doors_owed.jsonl") == []
    o.write_text('{"door": "p.D", "fault": "F1", "leaf": "old"}\n{"door": "p.D", "fault": "F1", "leaf": "new"}\n')
    assert ledgers.single("newworld/places/p/doors_owed.jsonl", o.read_text().splitlines()) == [
        '{"door": "p.D", "fault": "F1", "leaf": "new"}']


def test_a_form_id_key_in_two_parts_of_one_place_fails(tmp_path):
    p = tmp_path / "newworld/places/p"
    p.mkdir(parents=True)
    (p / "formids.json").write_text('{"ref:a": 1}\n')
    (p / "formids.1.json").write_text('{"ref:a": 1, "ref:b": 2}\n')
    bad = ledgers.split_ids(tmp_path, ["newworld/places/p/formids.json"])
    assert len(bad) == 1 and "ref:a" in bad[0]


def test_the_red_lessons_read_by_id_the_closed_row_over_an_unclosed_copy_and_write_single(tmp_path, monkeypatch):
    import red_lesson as R
    f = tmp_path / "red-lessons.jsonl"
    closed = {"id": "red-1", "key": "k", "state": "closed", "green_sha": "g", "lesson": {"commit": "c"}}
    old = {"id": "red-1", "key": "k", "state": "owed", "green_sha": None}
    again = {"id": "red-2", "key": "k2", "state": "owed", "again": 1, "green_sha": None, "lesson": {"commit": "c"}}
    was = {"id": "red-2", "key": "k2", "state": "closed", "green_sha": "g", "lesson": {"commit": "c"}}
    f.write_text("".join(json.dumps(r) + "\n" for r in (closed, again, old, was)))
    got = R.load(f)
    assert got == [closed, again]   # a reopened red stands over its earlier closing
    R.save(got, f)
    assert ledgers.faults(f, "docs/red-lessons.jsonl") == []


def test_every_ledger_on_this_tree_is_single():
    assert ledgers.main(["check"]) == 0
