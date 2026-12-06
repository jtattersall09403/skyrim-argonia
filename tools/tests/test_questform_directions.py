"""Directions in quests: each claim measured against the world's tables (tools/questform/directions.py)."""
from tools.questform import directions as D

ASHGATE, REED, JAL, TEEL, KARSH, HELSTROM = ("outpost-m13-m65", "outpost-m11-m63", "jal-veesa", "outpost-m6-m66",
                                             "tribal-camp-m2-m68", "helstrom")


def stage(sends, journal):
    return {"id": 10, "sends": sends, "journalText": journal}


def test_a_true_road_leg_passes_and_a_wrong_heading_or_distance_fails():
    owed: list = []
    f, _ = D.leg_faults({"by": "foot", "way": "road", "heading": "south", "distance": "a fair walk"}, JAL, TEEL, owed)
    assert f == []
    f, _ = D.leg_faults({"by": "foot", "way": "road", "heading": "north", "distance": "a short walk"}, JAL, TEEL, owed)
    assert any("heading 'north'" in x for x in f) and any("'a short walk' told" in x for x in f)


def test_a_road_heading_may_be_the_way_the_road_leaves():
    # Reed-Sill lies north-east of Ashgate in a straight line; the road leaves east ("follow the road east")
    f, _ = D.leg_faults({"by": "foot", "way": "road", "heading": "east", "distance": "a fair walk"}, ASHGATE, REED, [])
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
         "routes": [[{"by": "foot", "way": "road", "heading": "south", "distance": "a fair walk"}]]}
    good = "Teel-Fen Weir is a good walk south of Jal-Veesa along the road."
    assert D.check_sends(stage(s, good), "MN03", good)[0] == []
    f, _ = D.check_sends(stage(s, "Teel-Fen Weir is near."), "MN03", "Teel-Fen Weir is near.")
    assert any("does not say" in x and "south" in x for x in f)


def test_a_landmark_must_lie_on_the_way_and_be_built():
    f, _ = D.leg_faults({"by": "foot", "way": "marsh", "heading": "north-west", "distance": "a long walk",
                         "past": [TEEL]}, KARSH, JAL, [])
    assert f == []
    f, _ = D.leg_faults({"by": "foot", "way": "marsh", "heading": "north-west", "distance": "a long walk",
                         "past": [HELSTROM]}, KARSH, JAL, [])
    assert any("off the way" in x for x in f)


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
