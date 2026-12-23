"""A place's programme: its page, what the builders are sent, and the check that every need and person has its space."""
import json

import pytest

from tools.places import programme


def doc(**over):
    need = dict(id="inn", kind="service", what="An inn", must=["a let bed"], firm="firm", where=["Quay"], state="missing",
                todo="Add a bed.", by="interior", source="a/file.md:3")
    person = dict(id="keeper", name="Ree-Na", role="innkeeper", race="Argonian", sleeps=["Quay"], works=["Quay"], day="all day",
                  firm="firm", state="met", todo="", source="", count=2)
    return {"place": "x", "title": "X", "sites": [], "read_at": {"exterior": "abc"}, "who": ["w"], "rule": ["r"], "soft": ["s"],
            "day": [["Night", "asleep"]], "forbidden": ["a jail"], "needs": [need], "people": [person], **over}


def kit(tmp_path, serves, sleeps):
    (tmp_path / "rooms").mkdir()
    (tmp_path / "buildings.json").write_text(json.dumps([{"id": "Quay"}]))
    (tmp_path / "rooms/Quay.json").write_text(json.dumps(
        {"building": "Quay", "built": {"sleeps": sleeps}, "rooms": [{"id": "Quay.0", "serves": serves}]}))
    return [tmp_path]


def test_the_builders_get_no_reference_into_this_repo():
    assert "source" not in programme.public(doc())["needs"][0]
    text = programme.page(doc())
    assert "a/file.md" not in text and "`inn`" in text and "Ree-Na" in text


def test_a_room_that_serves_the_need_and_has_the_beds_is_clean(tmp_path):
    assert programme.check_programme(doc(), kit(tmp_path, ["inn"], 2)) == []


def test_a_need_nothing_serves_a_wrong_id_and_a_missing_bed_are_found(tmp_path):
    out = programme.check_programme(doc(), kit(tmp_path, ["pub"], 1))
    assert any("serves pub" in x for x in out)
    assert any("need inn" in x for x in out)
    assert "keeper: 1 without a bed" in out


def test_a_bed_goes_to_the_person_with_no_other_choice(tmp_path):
    a = {**doc()["people"][0], "id": "a", "count": 1, "sleeps": ["P", "Q"]}
    b = {**a, "id": "b", "sleeps": ["P"]}
    assert programme._seated([a, b], {"P": 1, "Q": 1}) == {}


def test_a_give_with_no_need_is_found(monkeypatch):
    monkeypatch.setattr(programme, "_db", lambda t, p: [{"seq": 0, "give_kind_id": "forge"}])
    monkeypatch.setattr("tools.places.needs.story_rows", lambda p: [])
    assert programme.check_programme(doc(sites=["x"])) == ["give x/0 (forge) has no need"]


@pytest.mark.parametrize("place", sorted(p.stem for p in programme.PROGRAMMES.glob("*.json")))
def test_every_programme_covers_its_record_and_its_stories(place):
    assert programme.check_programme(programme.load(place)) == []
