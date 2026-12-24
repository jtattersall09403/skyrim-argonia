import json

from tools.places import built_first as BF
from tools.places import populations

SLEEP = [{"start": 22, "hours": 8, "kind": "sleep"}]


def _place(tmp_path, people, rooms=None, settled=True, said=None, spaces=("Home", "Hall")):
    """A kit place p: Home and Hall, a kit bed and two added beds in Home; the programme's rooms if given."""
    p, src = tmp_path / "newworld/places/p", tmp_path / "newworld/sources"
    for s in spaces:
        (p / "spaces" / s).mkdir(parents=True)
        (p / "spaces" / s / "space.json").write_text(json.dumps({"kit": {"room": s}} if rooms else {}))
    refs = [{"id": "p.kitbed", "kit": {"id": "k/1"}}, {"id": "p.added"}, {"id": "p.added2"}]
    (p / "spaces" / "Home" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in refs))
    (p / "people.jsonl").write_text("".join(json.dumps(r) + "\n" for r in people))
    (src / "people").mkdir(parents=True)
    (src / "programmes").mkdir()
    if rooms:
        (src / "programmes/p.json").write_text(json.dumps({"place": "p", "rooms": rooms}))
    doc = {"place_id": "p", "people": [{"id": k, "cast": v} for k, v in (said or {}).items()]}
    if settled:
        doc["cast_from"] = BF.mark("p", tmp_path / "newworld/places")
    (src / "people/p.json").write_text(json.dumps(doc))
    return tmp_path / "newworld/places"


def _who(i, cast, bed=None, **more):
    return {"id": f"p.{i}", "name": f"N{i}", "cast": cast, "home": "Home", "routine": SLEEP, "bed": {"ref": bed}, **more}


def _room(name, beds, *gives, use="home"):
    return {"room": name, "use": use, "beds": beds, "gives": [{"kind": g, "what": "a thing"} for g in gives]}


def test_a_quest_person_in_an_added_bed_fails_while_a_householder_holds_a_built_one(tmp_path):
    places = _place(tmp_path, [_who(1, "quest", "p.added"), _who(2, "householder", "p.kitbed")])
    assert "built_first: N1 (quest)" in BF.faults("p", places)[0]


def test_the_order_kept_passes_and_a_source_key_is_a_built_bed(tmp_path):
    places = _place(tmp_path, [_who(1, "quest", "p.kitbed"), _who(2, "householder", "p.added"),
                               _who(3, "service", "Black Marsh.esm:0001")])
    assert BF.faults("p", places) == []


def test_a_row_without_a_class_or_with_a_bad_one_fails(tmp_path):
    places = _place(tmp_path, [{"id": "p.1", "name": "N1"}, _who(2, "noble")])
    assert sum("not one of" in f for f in BF.faults("p", places)) == 2


def test_a_class_the_row_contradicts_fails(tmp_path):
    places = _place(tmp_path, [_who(1, "colour", services=[{"seq": 1}]), _who(2, "householder", role="guard"),
                               _who(3, "service"), _who(4, "faction", services=[{"seq": 2}])],
                    said={"p.3": "npc.mn.neetra-lai"})
    assert [f.split()[1] for f in BF.faults("p", places)] == ["N1", "N2", "N3"]


def test_an_added_bed_fails_while_a_built_one_is_free_but_a_guests_bed_is_never_free(tmp_path):
    folk = [_who(1, "quest", "p.kitbed"), _who(2, "householder", "p.added2", home="Yard")]
    places = _place(tmp_path / "a", folk, [_room("Home", 1), _room("Hall", 1)])
    assert "Hall has a built one free" in " ".join(BF.faults("p", places))
    places = _place(tmp_path / "b", folk, [_room("Home", 1), _room("Hall", 1, "inn-room")])
    assert not [f for f in BF.faults("p", places) if "Hall" in f]


def test_a_kit_rooms_own_beds_are_built_though_a_hand_laid_them(tmp_path):
    folk = [_who(1, "quest", "p.added"), _who(2, "householder", "p.added2")]
    assert BF.faults("p", _place(tmp_path, folk, [_room("Home", 2), _room("Hall", 1)])) == []


def test_more_asleep_at_once_than_beds_fails_and_two_shifts_share_one(tmp_path):
    rooms = [_room("Home", 1), _room("Hall", 0)]
    assert "2 people asleep at once" in BF.faults("p", _place(tmp_path / "a", [_who(1, "guard"), _who(2, "guard")], rooms))[0]
    day = _who(2, "guard", routine=[{"start": 8, "hours": 8, "kind": "sleep"}])
    assert BF.faults("p", _place(tmp_path / "b", [_who(1, "guard"), day], rooms)) == []


def test_a_city_under_skyrims_guards_fails(tmp_path):
    folk = [_who(i, "service") for i in range(12)] + [_who(20 + i, "guard", role="guard") for i in range(2)]
    places = _place(tmp_path, folk)
    db = tmp_path / "newworld/story/data/db"
    db.mkdir(parents=True)
    (db / "symbol.jsonl").write_text(json.dumps({"id": "s", "settlement_tier_id": "small-city"}) + "\n")
    (db / "place.jsonl").write_text(json.dumps({"id": "p", "place_kind_id": "city", "symbol_id": "s"}) + "\n")
    assert "2 guards for 12 other people" in BF.faults("p", places)[0]
    with (places / "p/people.jsonl").open("a") as f:
        f.write(json.dumps(_who(30, "guard", role="guard")) + "\n")
    assert BF.faults("p", places) == []


def test_guards_wanted_follow_the_size_and_stop_at_skyrims_most():
    want = populations.guards_wanted
    assert [want("large-city", 79), want("metropolis", 52), want("small-city", 45)] == [33, 22, 12]
    assert (want("large-city", 200), want("town", 14), want(None, 5)) == (38, 0, 0)


def test_a_cast_older_than_its_rooms_fails_until_it_is_settled(tmp_path):
    places = _place(tmp_path, [_who(1, "quest")], [_room("Home", 1), _room("Hall", 0)], settled=False)
    assert "not made from its rooms" in BF.faults("p", places)[0]
    assert BF.settle("p", places) == [] == BF.faults("p", places)
    prog = tmp_path / "newworld/sources/programmes/p.json"
    prog.write_text(prog.read_text().replace('"home"', '"shop"'))
    assert "not made from its rooms" in BF.faults("p", places)[0]


def test_settle_is_refused_while_a_fault_stands_and_a_room_must_say_its_beds(tmp_path):
    rooms = [_room("Home", 1), {k: v for k, v in _room("Hall", 0).items() if k != "beds"}]
    places = _place(tmp_path, [_who(1, "quest")], rooms, settled=False)
    assert "do not say their built beds" in BF.settle("p", places)[0]
    assert "cast_from" not in json.loads((tmp_path / "newworld/sources/people/p.json").read_text())


def test_a_place_still_owed_is_passed_over_and_no_place_is_added_to_the_list(tmp_path):
    places = _place(tmp_path, [_who(1, None)], settled=False)
    (tmp_path / BF.OWED).write_text(json.dumps({"p": "why"}))
    assert BF.faults("p", places) == []
    assert set(BF.owed()) <= {"helstrom"}


def test_the_beds_come_from_the_kits_rooms(tmp_path):
    places = _place(tmp_path, [], [_room("Home", 0), _room("Hall_1", 0)])
    city = tmp_path / "city/rooms"
    (city / "furnish").mkdir(parents=True)
    (city / "Home.json").write_text(json.dumps({"built": {"sleeps": 3}}))
    (city / "Hall.1.json").write_text("{}")
    (city / "furnish/Hall.1.json").write_text(json.dumps({"things": [{"role": "bed"}, {"role": "seat"}]}))
    assert BF.level_beds("p", city.parent, places) == 2
    assert {r["room"]: r["beds"] for r in BF.rooms("p", places)} == {"Home": 3, "Hall_1": 1}


def test_a_tent_furnished_out_of_doors_has_its_own_built_beds(tmp_path):
    places = _place(tmp_path, [_who(1, "service", "p.mat")], rooms=[_room("Home", 0), _room("Hall", 0), _room("Tent", 1)])
    (places / "p/spaces/exterior").mkdir()
    (places / "p/spaces/exterior/refs.jsonl").write_text(json.dumps({"id": "p.mat", "layout": "Tent"}) + "\n")
    refs = BF._refs(places / "p")
    assert refs["p.mat"]["space"] == "Tent"
    assert BF.added([_who(1, "service", "p.mat")], refs, {"Tent": 1}) == set()


def test_the_bed_an_open_shelter_was_furnished_with_is_a_built_one():
    """Highwater's guard sleeps in the dried flower, an outdoor space: its bed came from the flower's own builder."""
    refs = {"A": {"id": "A", "space": "exterior", "layout": "Flower"}, "B": {"id": "B", "space": "exterior"}}
    assert BF.added([_who(1, "guard", "A"), _who(2, "colour", "B")], refs, {}) == {"B"}
