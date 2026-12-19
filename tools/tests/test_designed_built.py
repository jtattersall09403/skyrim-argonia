"""tools/questform/designed_built.py: a designed quest with placed things and no built record fails."""
import json

from tools.questform import designed_built as D


def _tree(tmp_path, built, title="What the Herald Sent", code="MS01"):
    (tmp_path / "quests/side").mkdir(parents=True)
    (tmp_path / "quests/side/ms01.yaml").write_text(f"id: quest.local.ms01\ncode: {code}\ntitle: {title}\n")
    (tmp_path / "formids.json").write_text(json.dumps({"ids": {"questform": {"quest:quest.local.ms01": "0x1"} if built else {}}}))
    return tmp_path


def test_a_record_not_built_is_found(tmp_path):
    t = _tree(tmp_path, built=False)
    recs = D.records(t / "quests")
    assert [r["id"] for r in recs] == ["quest.local.ms01"]
    assert "quest.local.ms01" not in D.built_ids(t / "formids.json")


def test_a_built_record_is_found(tmp_path):
    t = _tree(tmp_path, built=True)
    assert "quest.local.ms01" in D.built_ids(t / "formids.json")


def test_the_places_table_gives_titles_and_skips_endings_and_riddles():
    rows = {}
    for p, t in D.table_rows():
        rows.setdefault(p, []).extend(t)
    assert "What the Herald Sent" in rows["Ashgate Landing"]
    assert "No Name on the Work Roll" in rows["Ashgate Landing"]
    assert all(not t.lower().startswith("the ") and "side quest" not in t.lower() for ts in rows.values() for t in ts)


def test_the_herald_is_built_and_the_owed_list_is_exact():
    assert D.faults() == []
