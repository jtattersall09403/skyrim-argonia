import json

from tools.places import built_first as BF


def _place(tmp_path, people):
    p = tmp_path / "p"
    (p / "spaces" / "Home").mkdir(parents=True)
    refs = [{"id": "p.kitbed", "kit": {"id": "k/1"}}, {"id": "p.added"}]
    (p / "spaces" / "Home" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    (p / "people.jsonl").write_text("".join(json.dumps(r) + "\n" for r in people))
    return tmp_path


def _who(i, cast, bed):
    return {"id": f"p.{i}", "name": f"N{i}", "cast": cast, "bed": {"ref": bed}}


def test_a_quest_person_in_an_added_bed_fails_while_a_householder_holds_a_built_one(tmp_path):
    places = _place(tmp_path, [_who(1, "quest", "p.added"), _who(2, "householder", "p.kitbed")])
    assert "built_first: N1 (quest)" in BF.faults("p", places)[0]


def test_the_order_kept_passes_and_a_source_key_is_a_built_bed(tmp_path):
    places = _place(tmp_path, [_who(1, "quest", "p.kitbed"), _who(2, "householder", "p.added"),
                               _who(3, "service", "Black Marsh.esm:0001")])
    assert BF.faults("p", places) == []


def test_rows_without_a_cast_are_not_judged_and_a_bad_class_fails(tmp_path):
    places = _place(tmp_path, [{"id": "p.1", "bed": {"ref": "p.added"}}, _who(2, "householder", "p.kitbed")])
    assert BF.faults("p", places) == []
    places = _place(tmp_path / "b", [_who(1, "noble", "p.kitbed")])
    assert "not one of" in BF.faults("p", places)[0]


def test_a_story_persons_key_is_a_quest_person(tmp_path):
    places = _place(tmp_path, [_who(1, "npc.mn.neetra-lai", "p.added"), _who(2, "householder", "p.kitbed")])
    assert "built_first: N1 (quest)" in BF.faults("p", places)[0]
