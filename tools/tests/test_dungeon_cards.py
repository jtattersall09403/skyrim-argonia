"""The cards that tell a dungeon's designer what every other dungeon already does."""
from tools.newworld import dungeon_cards as D

WHERE = {i: {"id": i, "name": i.title(), "region_id": r, "world_x": x, "world_y": 0, "danger_band_id": "D3"} for i, r, x in
         [("a", "north", 0), ("b", "north", 9), ("c", "south", 1), ("d", "south", 2), ("e", "west", 3)]}


def whole(kind="plain", **more):
    return {"kind": kind, "state": "designed", "length": "9 rooms", "rooms": 20, "puzzles": 10, "design": "CLAUDE.md", **{k: ["one"] if v[1] else "one" for k, v in D.FIELDS.items()}, "differs": {}, **more}


def test_the_likeliest_to_be_confused_come_first():
    cards = {"a": whole(), "b": whole("major"), "c": whole("major"), "d": whole(), "e": whole("stealth")}
    assert D.near("a", cards, WHERE) == ["d", "b", "c", "e"]


def test_a_card_says_how_it_differs_from_the_nearest_and_either_card_may_say_it():
    cards = {"a": whole(), "b": whole()}
    assert any("unlike B" in f for f in D.faults("a", cards, WHERE))
    cards["b"]["differs"] = {"a": "one is a mine"}
    assert D.faults("a", cards, WHERE) == []


def test_an_idea_can_be_claimed_before_anything_is_drawn():
    card = {"kind": "plain", "state": "being designed", "friend": "x", "does": "x", "idea": "x"}
    assert D.faults("a", {"a": card}, WHERE) == []
    assert any("friend" in f for f in D.faults("a", {"a": {**card, "friend": ""}}, WHERE))


def test_a_designer_reads_every_other_trick_and_none_of_their_own():
    text = D.read("a", {"a": whole(tricks=["mine"]), "e": whole("stealth", tricks=["a door that sings"])}, WHERE)
    assert "a door that sings" in text and "mine" not in text.split("## Ideas")[0]


def test_every_card_is_whole():
    where, cards = D.places(), D.cards()
    assert [f for c in cards for f in D.faults(c, cards, where)] == []


def test_the_guide_has_a_size_for_every_band_and_a_card_keeps_to_it():
    t = D.sizes()
    assert list(t) == ["D1", "D2", "D3", "D4", "D5"] and all(t[b][k] for b in t for k in ("long", "major", "puzzles")) and t["D5"]["short"] is None
    size = lambda *a, **more: " ".join(f for f in D.faults("a", {"a": whole(*a, **more)}, WHERE) if "guide has" in f or "checked" in f)
    assert not size() and not size("small puzzle", rooms=9, puzzles=7)
    assert "40 rooms" in size(rooms=40) and "16 puzzles" in size("major", rooms=26, puzzles=16)
    assert not size(rooms=40, size="a whole drowned town")
    assert "rooms isn't given" in size(rooms=None)
