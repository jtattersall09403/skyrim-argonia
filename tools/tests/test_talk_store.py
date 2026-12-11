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
    told = {w: [ln for ln in files[w] if not ln.startswith("talk.p-hearing-load")] for w in ("p.a", "p.b")}
    assert files["p.a"][-1] == f"talk.p-hearing-load\tBo sat at the lodge.\t{gate}"
    assert told["p.a"][2:] == [f"talk.name:p.b\tBo carries at the landing.\t!{gate}", f"talk.name:p.b\tBo sat at the lodge.\t{gate}",
                                f"talk.name:p.b\tBo carries at the landing.\t{gate}", f"talk.name:p.a\tBo sat at the lodge.\t{gate}"]
    assert told["p.b"] == [f"talk.name:p.b\tI carry at the landing.\t!{gate}", f"talk.name:p.b\tThe elder saw it my way.\t{gate}",
                            f"talk.name:p.b\tI carry at the landing.\t{gate}", f"talk.name:p.a\tThe elder saw it my way.\t{gate}"]
    assert files["p.g"] == [f"talk.p-hearing-load\tThe elder gave Bo the fee.\t{gate}"] and topics == {"talk.p-hearing-load": "The load"}
    assert any("not as the hearings' outcomes make it" in m for m in TN.hearing_faults("p", root))
    monkeypatch.setattr(TN, "TALK", root / "newworld/story/talk")
    monkeypatch.setattr(TN, "SCENES", root / "newworld/story/scenes")
    monkeypatch.setattr(TN, "PLACES", root / "newworld/places")
    TN.write_hearings("p")
    assert TN.hearing_faults("p", root) == []
    assert TN.hearing_store("p")[0] == files   # written again, nothing changes


def test_a_walk_stand_is_one_the_talk_gives_and_answers_stay_short(tmp_path):
    from tools.argonia_world.talk_check import long_answers, walk_stand_faults
    root = _root(tmp_path, "talk.self\tI am Ana. Bo cheats.\ntalk.news\tThe weir is low.\n")
    (root / "newworld/story/talk/topics.json").write_text(json.dumps({"talk.self": "Yourself", "talk.services": "Services"}))
    store = root / "newworld/story/talk/p"
    (store / "_place.tsv").write_text("talk.services\tThe trader is in the cave.\n")
    (root / "newworld/places/p/walk-faults.jsonl").write_text(json.dumps({"id": "F1", "what": "ask a guard 'Services': the cave"}) + "\n")
    guard = {"id": "p.g", "name": "Gus", "role": "guard"}
    # a guard of the guard faction is told the shared answer (Talk.cs: town OR guard)
    people = {"p.a": {"id": "p.a", "name": "Ana", "factions": ["p.town"]}, "p.g": {**guard, "factions": ["p.guard"]}}
    assert walk_stand_faults("p", store, people, root) == []
    # one in neither faction is not: the stand cannot be met
    people["p.g"] = {**guard, "factions": ["p.crime"]}
    assert walk_stand_faults("p", store, people, root) == ["walk F1: its stand asks a guard 'Services', and no guard of the place is given talk.services"]
    assert long_answers(store) == []
    (store / "_place.tsv").write_text("".join(f"talk.services\t{'Word ' * 22}one.\n" for _ in range(9)))
    assert long_answers(store) == ["_place talk.services: 9 responses, more than 8: split it into a second topic; never drop a fact a player needs"]


def test_a_partys_line_that_speaks_of_the_hearing_to_come_is_gated_before_it(tmp_path):
    import yaml

    from tools.argonia_world import talk_names as TN
    root = _root(tmp_path, "talk.self\tI am Ana. Bo cheats.\ntalk.news\tThe weir is low.\n"
                           "talk.work\tAt one I go to the Xanmeer, where Bo and I argue before the elders.\n")
    (root / "newworld/places/p/people.jsonl").write_text("")
    (root / "newworld/story/scenes").mkdir(parents=True)
    oc = {"topic": "the load", "decided": "The elder gave Bo the fee.", "parties": [
        {"person": "p.b", "won": True, "told": "Bo won.", "own": "The elder saw it my way."},
        {"person": "p.a", "won": False, "told": "Ana lost.", "own": "Bo sat at the lodge."}]}
    (root / "newworld/story/scenes/p.yaml").write_text(yaml.safe_dump({"scenes": [{"id": "hearing-load", "space": "Hall", "outcome": oc}]}))
    assert any("talk.work: speaks of hearing-load as still to come" in m for m in TN.hearing_faults("p", root))
    files, _ = TN.hearing_store("p", root / "newworld/story/talk/p", root / "newworld/places/p/people.jsonl", root / "newworld/story/scenes")
    assert "talk.p-hearing-load\tBo sat at the lodge.\tstage:ARG_SC_P_HearingLoad:20" in files["p.a"]   # each party tells it on its topic


def test_a_person_is_placed_and_timed_by_their_day(tmp_path):
    from tools.argonia_world.talk_check import whereabouts_faults
    root = _root(tmp_path, "talk.directions\tI stand by the hut where the north road comes in.\n"
                           "talk.services\tI sell fish from six until nine.\n")
    rows = [{"id": "p.a", "routine": [{"kind": "work", "start": 8, "hours": 4}, {"kind": "work", "start": 12, "hours": 8},
                                      {"kind": "patrol", "start": 20, "hours": 2}], "services": [{"kind": "trader"}]}]
    (root / "newworld/places/p/people.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    people = {"p.a": {"id": "p.a", "name": "Ana"}}
    store = root / "newworld/story/talk/p"
    got = whereabouts_faults("p", store, people, root)
    assert any("walks a patrol" in g for g in got) and any("six until nine" in g for g in got)
    (store / "p.a.tsv").write_text("talk.directions\tUntil eight I stand by the hut, then I walk the round.\n"
                                   "talk.services\tI sell fish from eight until eight.\n")
    assert whereabouts_faults("p", store, people, root) == []
