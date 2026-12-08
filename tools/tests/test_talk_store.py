"""talk_check's place store check: files named by person id, topics known, news told, ties named."""
import json

from tools.argonia_world.talk_check import check_place_store


def _root(tmp_path, lines):
    (tmp_path / "newworld/sources/people").mkdir(parents=True)
    (tmp_path / "newworld/places/p").mkdir(parents=True)
    (tmp_path / "newworld/story/talk/p").mkdir(parents=True)
    people = [{"id": "p.a", "name": "Ana", "notes": [{"aspect": "news", "text": "x"}],
               "relations": [{"to": "p.b", "kind": "rival-of"}]}, {"id": "p.b", "name": "Bo", "notes": []}]
    (tmp_path / "newworld/sources/people/p.json").write_text(json.dumps({"people": people}))
    (tmp_path / "newworld/places/p/formids.json").write_text(json.dumps({"actor:p.a": 1, "actor:p.b": 2}))
    (tmp_path / "newworld/story/talk/topics.json").write_text(json.dumps({"talk.self": "", "talk.news": ""}))
    (tmp_path / "newworld/story/talk/p/p.a.tsv").write_text(lines)
    return tmp_path


def test_news_and_ties_reach_the_talk(tmp_path):
    assert check_place_store("p", _root(tmp_path, "talk.self\tI am Ana. Bo cheats.\ntalk.news\tThe weir is low.\n")) == 0


def test_missing_news_tie_and_bad_name(tmp_path):
    root = _root(tmp_path, "talk.self\tI am Ana.\ntalk.gossip\tHm.\n")
    (root / "newworld/story/talk/p/a.tsv").write_text("talk.self\tHello.\n")
    assert check_place_store("p", root) == 2


def test_shared_place_answers_need_the_town_faction_and_no_greeting(tmp_path):
    root = _root(tmp_path, "talk.self\tI am Ana. Bo cheats.\ntalk.news\tThe weir is low.\n")
    (root / "newworld/story/talk/p/_place.tsv").write_text("talk.self\tThis is the weir camp.\n")
    assert check_place_store("p", root) == 1
    (root / "newworld/places/p/formids.json").write_text(json.dumps({"actor:p.a": 1, "actor:p.b": 2, "fact:town": 3}))
    assert check_place_store("p", root) == 0


def test_a_pool_needs_its_faction(tmp_path):
    root = _root(tmp_path, "talk.self\tI am Ana. Bo cheats.\ntalk.news\tThe weir is low.\n")
    (root / "newworld/story/talk/p/_guard.tsv").write_text("talk.self\tKeep the peace here.\n")
    assert check_place_store("p", root) == 1
    (root / "newworld/places/p/formids.json").write_text(json.dumps({"actor:p.a": 1, "actor:p.b": 2, "fact:guard": 3}))
    assert check_place_store("p", root) == 0


def test_a_hearing_outcome_is_told_two_ways_and_by_the_halls_guard(tmp_path, monkeypatch):
    import yaml

    from tools.argonia_world import talk_names as TN
    root = _root(tmp_path, "talk.self\tI am Ana. Bo cheats.\ntalk.news\tThe weir is low.\n"
                           "talk.name:p.b\tBo carries at the landing.\n")
    (root / "newworld/story/talk/p/p.b.tsv").write_text("talk.name:p.b\tI carry at the landing.\n")
    (root / "newworld/places/p/people.jsonl").write_text(json.dumps({"id": "p.g", "role": "guard", "work": {"space": "Hall"}}) + "\n")
    (root / "newworld/story/scenes").mkdir(parents=True)
    oc = {"topic": "the load", "decided": "The elder gave Bo the fee.", "parties": [
        {"person": "p.b", "won": True, "told": "Bo won the quarrel.", "own": "The elder saw it my way."},
        {"person": "p.a", "won": False, "told": "Ana lost the quarrel.", "own": "Bo sat at the lodge."}]}
    (root / "newworld/story/scenes/p.yaml").write_text(yaml.safe_dump({"scenes": [{"id": "hearing-load", "space": "Hall", "outcome": oc}]}))
    files, topics = TN.hearing_store("p", root / "newworld/story/talk/p", root / "newworld/places/p/people.jsonl", root / "newworld/story/scenes")
    gate = "stage:ARG_SC_P_HearingLoad:20"
    assert files["p.a"][2:] == [f"talk.name:p.b\tBo carries at the landing.\t!{gate}", f"talk.name:p.b\tBo sat at the lodge.\t{gate}",
                                f"talk.name:p.b\tBo carries at the landing.\t{gate}", f"talk.name:p.a\tBo sat at the lodge.\t{gate}"]
    assert files["p.b"] == [f"talk.name:p.b\tI carry at the landing.\t!{gate}", f"talk.name:p.b\tThe elder saw it my way.\t{gate}",
                            f"talk.name:p.b\tI carry at the landing.\t{gate}", f"talk.name:p.a\tThe elder saw it my way.\t{gate}"]
    assert files["p.g"] == [f"talk.p-hearing-load\tThe elder gave Bo the fee.\t{gate}"] and topics == {"talk.p-hearing-load": "The load"}
    assert any("not as the hearings' outcomes make it" in m for m in TN.hearing_faults("p", root))
    monkeypatch.setattr(TN, "TALK", root / "newworld/story/talk")
    monkeypatch.setattr(TN, "SCENES", root / "newworld/story/scenes")
    monkeypatch.setattr(TN, "PLACES", root / "newworld/places")
    TN.write_hearings("p")
    assert TN.hearing_faults("p", root) == []
    assert TN.hearing_store("p")[0] == files   # written again, nothing changes
