"""An item is told fixed only on its cure's row: with no guard named, --confirm asks for --guard-ok."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import owner_inbox as O  # noqa: E402


def test_an_unguarded_cure_is_a_gap_until_the_lead_accepts_it(tmp_path, monkeypatch):
    monkeypatch.setenv("OWNER_ITEMS", str(tmp_path / "owner-items.jsonl"))
    led = tmp_path / "red-lessons.jsonl"
    led.write_text(json.dumps({"id": "c1", "kind": "cure", "state": "cure", "key": "k", "card": "item:118.31",
                               "cure": "abc", "guard": "none - one row", "skill": "none - x"}) + "\n")
    assert O.guard_gaps(118, [31]) and O.guard_gaps(118, [32])    # an unguarded cure, and an item with no cure row
    O.accept_gaps(118, [31, 32], "a one-off row the owner named")
    assert O.guard_gaps(118, [31, 32]) == []
    rows = [json.loads(x) for x in led.read_text().splitlines()]
    assert rows[0]["guard_ok"] and any(r["card"] == "item:118.32" for r in rows)
    # the row for an item with no cure carries the lead's word as `accepted`, which the ledger's own check skips
    assert [r for r in rows if r["card"] == "item:118.32"][0]["accepted"]
    led.write_text(json.dumps({"id": "c2", "kind": "cure", "state": "cure", "key": "k", "card": "item:118.40",
                               "cure": "abc", "guard": "tools/x.py y, test_y"}) + "\n")
    assert O.guard_gaps(118, [40]) == []


def test_a_cure_under_the_pile_card_counts(tmp_path, monkeypatch):
    monkeypatch.setenv("OWNER_ITEMS", str(tmp_path / "owner-items.jsonl"))
    (tmp_path / "red-lessons.jsonl").write_text(json.dumps({"id": "c3", "kind": "cure", "state": "cure", "key": "k",
        "card": "ask:i124-5", "cure": "abc", "guard": "tools/x.py y, test_y"}) + "\n")
    assert O.guard_gaps(124, [5]) == [] and O.guard_gaps(124, [6])
