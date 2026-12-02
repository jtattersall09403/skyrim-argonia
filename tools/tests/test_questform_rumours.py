"""A quest record's rumours (talk-write rule 6) compile into its form, each naming a person of the place's people source."""
import yaml

from tools.questform import compile as qc

MN19 = qc.db.REPO / "newworld/story/quests/main/mn19.yaml"


def _compiler(rec):
    return qc.Compiler(qc.db.open(), rec["id"], rec)


def test_rumours_compile_with_their_tellers():
    rec = yaml.safe_load(MN19.read_text())
    out = _compiler(rec).rumours()
    assert out and all(set(r) == {"place", "person", "text"} for r in out)
    assert {r["place"] for r in out} <= set(rec["anchorPlaces"])


def test_a_rumour_of_no_place_person_is_refused():
    rec = yaml.safe_load(MN19.read_text())
    rec["rumours"] = [{"place": "outpost-m6-m66", "person": "outpost-m6-m66.NOBODY", "text": "A line."},
                      {"place": "outpost-m6-m66", "person": rec["rumours"][0]["person"], "text": " "}]
    c = _compiler(rec)
    assert c.rumours() == []
    assert [r[0] for r in c.refused] == ["rumour person", "rumour text"]
