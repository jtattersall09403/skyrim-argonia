"""An owed row no finding names any more fails, with the one command that deletes it (tools/places/owedlist.py)."""
import json

from tools.places import owedlist
from tools.places.draft import doorplants


def test_a_stale_owed_row_fails_with_its_delete_command_and_the_command_deletes_only_it(tmp_path):
    p = tmp_path / "helstrom"
    p.mkdir()
    # a list keyed by key: "b" still found, "a" no longer
    (p / doorplants.OWED).write_text("".join(json.dumps({"key": k}) + "\n" for k in ("k1", "k2")))
    orig = doorplants.key_of
    try:
        doorplants.key_of = lambda f: f
        out = doorplants.ratchet(["k2", "new"], p)
    finally:
        doorplants.key_of = orig
    assert "new" in out and any("owed row k1 names no finding now" in x and "owedlist drop helstrom" in x for x in out)
    assert not any("k2" in x for x in out)
    assert owedlist.drop(p, doorplants.OWED, "k1") == 1
    assert [json.loads(x)["key"] for x in (p / doorplants.OWED).read_text().splitlines()] == ["k2"]


def test_a_footing_row_is_dropped_by_its_ref_and_fault_together(tmp_path):
    p = tmp_path / "helstrom"
    p.mkdir()
    rows = [{"id": "h.a", "fault": "floats", "by": 10}, {"id": "h.a", "fault": "door sunk", "by": 5}]
    (p / "footing_owed.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert owedlist.drop(p, "footing_owed.jsonl", "h.a|floats") == 1
    assert [json.loads(x)["fault"] for x in (p / "footing_owed.jsonl").read_text().splitlines()] == ["door sunk"]
