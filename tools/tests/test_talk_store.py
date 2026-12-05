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
