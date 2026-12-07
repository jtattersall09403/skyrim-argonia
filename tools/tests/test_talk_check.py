"""talk_check's replies-versus-facts check: a reply names only what its speaker's facts and row back."""
from tools.argonia_world.talk_check import unbacked

BACKING = ("Lilmoth Dock lies about 365 m east of here. A gleamblossom grows about 60 m south of here. "
           "Thinks Lifts-The-Sacks loads well; guards the south side of the plantation")


def test_backed_reply_is_clean():
    assert unbacked("The dock is east. Gleamblossom grows south. Lifts-The-Sacks loads well.", BACKING) == []


def test_unknown_name_is_caught():
    assert unbacked("Ask for Rakhee-Tul at the dock.", BACKING) == ["Rakhee-Tul"]


def test_sentence_initial_word_is_not_a_name():
    assert unbacked("Halt. Mind the water. Ha.", BACKING) == []


def test_ingredient_not_in_facts_is_caught():
    assert unbacked("Nightshade grows near the dock.", BACKING) == ["nightshade"]


def test_side_not_in_row_is_caught():
    assert unbacked("They stand on the north side.", BACKING) == ["north side"]
    assert unbacked("They stand on the south side.", BACKING) == []


def test_a_shared_answer_never_names_one_who_says_it(tmp_path):
    from tools.argonia_world.talk_check import dealt, says_self
    people = {"p.weeltul": {"id": "p.weeltul", "name": "Weeltul", "role": "resident"},
              "p.guard": {"id": "p.guard", "name": "Vaxu-Teel", "role": "guard"}}
    (tmp_path / "_place.tsv").write_text("talk.directions\tWeeltul is at the shrine by the Hist.\n")
    (tmp_path / "p.guard.tsv").write_text("talk.self\tI am Vaxu-Teel.\n")
    assert says_self(tmp_path, people) == [
        "Weeltul: talk.directions from _place speaks of Weeltul by name, said by Weeltul"]
    (tmp_path / "p.weeltul.tsv").write_text("talk.directions\tYou will find me at the shrine by the Hist.\n")
    assert says_self(tmp_path, people) == []
    assert dealt(tmp_path, people)["p.guard"]["talk.directions"][0][0] == "_place"


def test_an_always_hostile_place_has_no_talk(tmp_path):
    import json
    from tools.argonia_world.talk_check import always_hostile, check_place_store
    db = tmp_path / "newworld/story/data/db"
    db.mkdir(parents=True)
    (db / "place_danger.jsonl").write_text(json.dumps({"place_id": "camp", "disposition_id": "hostile"}) + "\n"
                                          + json.dumps({"place_id": "town", "disposition_id": "friendly"}) + "\n")
    assert always_hostile("camp", tmp_path) and not always_hostile("town", tmp_path)
    store = tmp_path / "newworld/story/talk/camp"
    store.mkdir(parents=True)
    (store / "camp.p1.tsv").write_text("talk.self\tI am a raider.\n")
    assert check_place_store("camp", tmp_path) == 1
