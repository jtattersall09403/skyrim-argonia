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


def _riddle(tmp_path, after, built):
    (tmp_path / "rs.yaml").write_text(f"id: quest.local.rs09\nstartsAfter: {after}\n")
    recs = [{"id": "quest.main.mn09", "code": "MN09", "title": "", "path": ""},
            {"id": "quest.local.rs09", "code": "RS09", "title": "", "path": "rs.yaml"}]
    return D.riddle_faults([{"giver": "an Unbound", "with": "MN09", "record": "RS09"}], recs, built, tmp_path)


def test_a_built_main_quest_needs_its_riddle_start(tmp_path):
    both = {"quest.main.mn09", "quest.local.rs09"}
    assert _riddle(tmp_path, "quest.main.mn09", set()) == []           # its main quest is not built yet
    assert _riddle(tmp_path, "quest.main.mn09", both) == []
    assert _riddle(tmp_path, "quest.main.mn09", {"quest.main.mn09"})   # the riddle is a record and not built
    assert _riddle(tmp_path, "quest.main.mn08", both)                  # it waits for another main quest
    owed = [{"giver": "an Unbound", "with": "MN09", "record": "owed"}]
    assert D.riddle_faults(owed, [{"id": "quest.main.mn09", "code": "MN09", "title": "", "path": ""}], both)


def test_section_six_says_which_main_quest_each_riddle_is_built_with():
    rows = {r["with"]: r["record"] for r in D.riddle_rows()}
    assert rows["MN05"] == "RS01" and rows["MN04"] == "RS02" and len(rows) == 6


def test_a_start_alone_rests_until_its_place_is_built():
    """Only the start of a riddle errand is written: its last stage needs no way on while its place is unbuilt, and does once it stands."""
    from tools.questform import rules
    stage = {"results": [], "ending": "none", "shown": True}
    f = {"quest": {"id": "q", "start": {"by": "game", "stage": 0}, "waits_for_place": "no-such-place"}, "stages": [{**stage, "number": 0}],
         "objectives": [], "refs": [], "lines": [], "triggers": [], "must_live": []}
    assert not rules._graph(rules.Form(f))
    f["quest"]["waits_for_place"] = "jal-veesa"
    assert any("is built now" in m for _, m in rules._graph(rules.Form(f)))
