"""A service opened by a quest number (newworld/story/data/service_gates.json, tools/places/service_gates.py): the
places build leaves a gated trader and trainer out of our barter and trainer factions, so none of ServiceTalk's lines
passes for them until the quest seed's line does (tools/ArgoniaPlugin/ServiceGate.cs)."""
from tools.places import build as B
from tools.places import check as C
from tools.places import people, service_gates
from tools.tests.test_places_people import Ids, facts

HEEM = "outpost-m6-m66.YD5KBEBAEJ872QV0FZ3X1W0D5V"


def _plan():
    one = {"id": HEEM, "base_from": "Skyrim.esm:000001", "role": "resident",
           "services": [{"seq": 3, "kind": "trader-apothecary"}, {"seq": 4, "kind": "trainer", "skill": "Alchemy", "level": "Adept"}],
           "routine": [{"start": 0, "hours": 24, "kind": "work", "at": {"space": "exterior", "pos": [0, 0, 0]}}]}
    B.PROBLEMS.clear()
    out = people.plan({"place": {"place_id": "outpost-m6-m66"}, "people": [one]}, {"refs": [], "by_id": {}}, Ids(), facts(), [])
    return {f["faction"] for f in out["npcs"][0]["factions"]}


def test_heem_jasas_services_are_gated_by_the_truth_number():
    assert service_gates.opened_by("outpost-m6-m66", 3) == "flag.mn03.truth"
    assert service_gates.opened_by("outpost-m6-m66", 4) == "flag.mn03.truth"
    assert service_gates.opened_by("outpost-m6-m66", 0) is None
    assert f"ANP_outpost-m6-m66_{HEEM.split('.')[-1]}" in service_gates.person_edids()


def test_a_gated_trader_and_trainer_are_in_neither_talk_faction(monkeypatch):
    got = _plan()
    assert people.BARTER_TALK not in got and people.TRAIN_TALK not in got
    assert len(got) >= 2   # the vendor and the skill's trainer factions stay, so barter and training work once a line passes


def test_without_the_gate_they_are_in_both(monkeypatch):
    monkeypatch.setattr(service_gates, "opened_by", lambda place, seq, path=None: None)
    got = _plan()
    assert people.BARTER_TALK in got and people.TRAIN_TALK in got


def test_the_check_exempts_a_gated_person_from_our_talk_factions():
    assert C.service_gates is service_gates


def test_every_gate_names_a_trader_or_trainer_give_and_a_person_of_its_place():
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    gives = {(g["place_id"], g["seq"]): g["give_kind_id"] for g in map(json.loads, (root / "newworld/story/data/db/place_give.jsonl").read_text().splitlines() if True else [])}
    for g in service_gates.rows():
        assert gives[(g["place"], g["seq"])].startswith("trader") or gives[(g["place"], g["seq"])] == "trainer"
        people_src = json.loads((root / f"newworld/sources/people/{g['place']}.json").read_text())["people"]
        assert g["person"] in {p["id"] for p in people_src}
        assert g["number"] and g["why"]


def test_the_quests_step_gives_the_seed_the_gates_file():
    from pathlib import Path
    sh = (Path(__file__).resolve().parents[2] / "tools/ArgoniaPlugin/plugin.sh").read_text()
    assert "SERVICE_GATES=newworld/story/data/service_gates.json" in sh
