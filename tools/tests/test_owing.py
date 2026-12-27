"""The Owing on the people of our places (tools/argonia_world/owing.py)."""
import json

from tools.argonia_world import owing
from tools.places import idles

OK = {"side": "works", "state": "bent", "harm": "his cart broke a rail", "set": 25, "now": 70, "owed_to": "the fort", "work": "clearing the road", "tells": ["He is a carter."]}


def test_a_fair_owing_never_grows_and_nobody_owes_for_life():
    assert not owing.row_faults({"owing": OK})
    assert owing.row_faults({"owing": {**OK, "state": "fair"}}) == ["a fair Owing never grows"]
    assert owing.row_faults({"owing": {**OK, "now": 90000}}) and owing.row_faults({"owing": {**OK, "side": "slave"}})


def test_a_misdeed_is_one_persons_alone():
    rows = {"a": [{"name": "Ada", "owing": OK}], "b": [{"name": "Bol", "owing": {**OK, "harm": "His cart  broke a rail"}}]}
    assert owing.twice(rows) == ["b Bol: the same misdeed as Ada of a"]
    rows["b"][0]["owing"]["harm"] = "none of his own: his mother's"
    assert not owing.twice(rows)


def test_the_talk_says_what_the_row_does_and_nothing_without_a_row():
    p = {"owing": OK}
    assert owing.talk_faults(p, set(), "") and not owing.talk_faults(p, {owing.TOPIC}, "We call it an Owing.")
    assert owing.talk_faults({}, {owing.TOPIC}, "") and owing.talk_faults(p, {owing.TOPIC, owing.RUMOUR}, "an Owing")


def test_a_rumour_alone_is_briefed():
    text = "\n".join(owing.brief({"owing": {"side": "works", "state": "abused", "rumour": "from a boatman"}}))
    assert owing.RUMOUR in text and "from a boatman" in text and owing.TOPIC not in text
    assert owing.brief({"owing": {"side": "works", "state": "abused"}}) == [] == owing.brief({})


def test_somebody_working_it_off_has_something_to_work_at(tmp_path):
    base = tmp_path / "newworld/places/t/spaces/exterior"
    base.mkdir(parents=True)
    stop = {"start": 7, "hours": 5, "kind": "work", "at": {"space": "exterior", "pos": [0, 0, 0], "radius": 100}}
    (base.parents[1] / "people.jsonl").write_text(json.dumps({"id": "t.a", "routine": [stop]}) + "\n")
    arms = {"id": "w", "base": idles.LABOUR["watch"][0], "kind": "marker", "pos": [10, 0, 0]}
    p = [{"id": "t.a", "name": "Ada", "owing": OK}]
    for x, bad in ((400, 1), (50, 0)):
        reed = {"id": "r", "base": idles.LABOUR["farm"][0], "kind": "marker", "pos": [x, 0, 0]}
        (base / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in (arms, reed)))
        assert len(owing.seen_faults("t", p, tmp_path)) == bad


def test_labour_is_what_the_tool_stands():
    assert owing.AT_WORK == {b for k, (b, _) in idles.LABOUR.items() if k not in ("watch", "mine")}


def test_the_built_places_pass():
    assert owing.main(["check"]) == 0
