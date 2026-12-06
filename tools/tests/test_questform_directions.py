"""Directions in quests: each claim measured against the world's tables (tools/questform/directions.py)."""
from tools.questform import directions as D

ASHGATE, REED, JAL, TEEL, KARSH, HELSTROM = ("outpost-m13-m65", "outpost-m11-m63", "jal-veesa", "outpost-m6-m66",
                                             "tribal-camp-m2-m68", "helstrom")


def stage(sends, journal):
    return {"id": 10, "sends": sends, "journalText": journal}


def test_a_true_road_leg_passes_and_a_wrong_heading_or_distance_fails():
    owed: list = []
    f, _ = D.leg_faults({"by": "foot", "way": "road", "heading": "south", "past": ["way:jal-veesa:north", "sign:16"]},
                        JAL, TEEL, owed)
    assert f == []
    f, _ = D.leg_faults({"by": "foot", "way": "road", "heading": "north", "distance": "a short walk",
                         "past": ["way:jal-veesa:north", "sign:16"]}, JAL, TEEL, owed)
    assert any("heading 'north'" in x for x in f) and any("'a short walk' told" in x for x in f)


def test_a_road_heading_may_be_the_way_the_road_leaves():
    # Reed-Sill lies north-east of Ashgate in a straight line; the road leaves east ("follow the road east")
    f, _ = D.leg_faults({"by": "foot", "way": "road", "heading": "east", "past": ["way:outpost-m13-m65:road"]},
                        ASHGATE, REED, [])
    assert f == []


def test_no_road_and_no_travel_route_are_faults_with_the_measured_fact():
    f, _ = D.leg_faults({"by": "foot", "way": "road", "heading": "south", "distance": "a long walk"}, JAL, HELSTROM, [])
    assert any("no road joins them" in x for x in f)
    f, _ = D.leg_faults({"by": "boat"}, JAL, HELSTROM, [])
    assert any("no such route" in x for x in f)
    f, _ = D.leg_faults({"by": "rootworm", "fare": 25}, JAL, HELSTROM, [])
    assert f == []


def test_a_far_place_needs_a_foot_route_and_the_networks_route():
    s = {"from": JAL, "to": HELSTROM, "back": True,
         "routes": [[{"by": "foot", "way": "road", "to": TEEL, "heading": "south", "distance": "a fair walk"},
                     {"by": "foot", "way": "marsh", "heading": "south", "distance": "a long walk"}]]}
    f, _ = D.check_sends(stage(s, ""), "MN05", "")
    assert any("travel network serves it" in x for x in f)


def test_the_journal_must_say_every_claim():
    s = {"from": JAL, "to": TEEL, "back": True,
         "routes": [[{"by": "foot", "way": "road", "heading": "south", "past": ["way:jal-veesa:north", "sign:16"]}]]}
    good = "Leave Jal-Veesa by the north road walks and go south along the road to the signpost; Teel-Fen Weir is there."
    assert D.check_sends(stage(s, good), "MN03", good)[0] == []
    f, _ = D.check_sends(stage(s, "Teel-Fen Weir is near."), "MN03", "Teel-Fen Weir is near.")
    assert any("does not say" in x and "south" in x for x in f)


def test_landmarks_are_held_to_the_walk_in_order_and_the_way_out_is_told():
    leg = {"by": "foot", "way": "marsh", "heading": "south-east"}
    f, _ = D.leg_faults(leg, TEEL, KARSH, [])
    assert any("does not say where it leaves" in x for x in f) and any("nothing named" in x for x in f)
    good = dict(leg, past=["way:outpost-m6-m66:road", "water:wb-1437-712", "water:wb-1571-767"])
    assert D.leg_faults(good, TEEL, KARSH, [])[0] == []
    wrong = dict(leg, past=["way:outpost-m6-m66:road", "water:wb-1571-767", "water:wb-1437-712"])
    assert any("out of order" in x for x in D.leg_faults(wrong, TEEL, KARSH, [])[0])
    assert any("not met on this way" in x for x in D.leg_faults(dict(leg, past=["nenria"]), TEEL, KARSH, [])[0])


def test_a_travel_route_alone_needs_its_why():
    s = {"from": JAL, "to": HELSTROM, "lines": [], "back": True, "routes": [[{"by": "rootworm"}]]}
    assert any("no route on foot" in x for x in D.check_sends(stage(s, ""), "MN05", "")[0])
    s["why"] = "the overland way is too dangerous yet"
    assert not any("no route on foot" in x for x in D.check_sends(stage(s, ""), "MN05", "")[0])


def test_a_road_with_no_sign_naming_its_end_is_a_world_patch_owed(monkeypatch):
    owed: list = []
    D.leg_faults({"by": "foot", "way": "road", "heading": "east", "distance": "a fair walk"}, ASHGATE, REED, owed)
    assert owed == []                                   # signed by the patch post where the road leaves Ashgate
    with monkeypatch.context() as m:
        m.setattr(D, "signs_on", lambda *a: [])
        D.leg_faults({"by": "foot", "way": "road", "heading": "east", "distance": "a fair walk"}, ASHGATE, REED, owed)
    assert owed and "Reed-Sill Weir" in owed[0]
    owed = []
    D.leg_faults({"by": "foot", "way": "road", "heading": "south", "distance": "a fair walk"}, JAL, TEEL, owed)
    assert owed == []


def test_ask_around_picks_the_way_first_and_never_the_cast():
    from tools.questform import askaround as A
    sd = {"from": TEEL, "to": KARSH, "routes": [[{"by": "foot", "way": "marsh"}]]}
    got, _ = A.pick(sd, set(), {JAL})
    assert got and got[0]["place"] == TEEL                      # a hostile camp's people never; the way first
    assert all(not any(p.get("cast") for p in A.people(g["place"]) if p["id"] == g["person"]) for g in got)
    assert len(got) <= A.MOST


def test_a_teller_open_where_no_stage_sends_there_fails():
    q = {"id": "q", "code": "T", "stages": [{"id": 10, "place": TEEL,
                                            "sends": {"from": JAL, "to": TEEL}}, {"id": 20, "place": KARSH}],
         "placements": [{"ref": "p", "formKey": f"{JAL}:actor:x"}],
         "topics": [{"id": "topic.t", "person": "p", "stages": [20], "tells": {"to": TEEL, "routes": [
             [{"by": "foot", "way": "road", "heading": "south", "distance": "a fair walk"}]]}}]}
    f, _ = D.tells_faults(q)
    assert any("no stage sends the player" in x for x in f)
