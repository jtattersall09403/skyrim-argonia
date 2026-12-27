"""The spacing checks on small fixtures: hostiles and hidden things against a place's stops, depth, indoor shares."""
from tools.places import spacing as S


class Flat:
    def __init__(self, z=0.0, hill=None):
        self.z, self.hill = z, hill

    def height(self, x, y):
        if self.hill and self.hill[0] <= x <= self.hill[1]:
            return 500.0
        return self.z


STOP = [{"name": "Hulzeeth", "pos": [0.0, 0.0], "what": "work spot"}]


def foe(x, **kw):
    return {"id": "q/foe", "name": "Unbound Sap-Taker", "what": "hostile", "pos": [x, 0.0, 0.0], "person": True} | kw


def test_a_hostile_nearer_than_the_rule_is_named_with_the_shortfall():
    got = S.hostile_findings([foe(41 * S.M)], STOP, "outpost", None)
    assert len(got) == 1 and "41 m from Hulzeeth's work spot" in got[0]["say"] and "19 m short" in got[0]["say"]


def test_a_town_asks_more_than_an_outpost_and_water_less():
    assert not S.hostile_findings([foe(65 * S.M)], STOP, "outpost", None)
    assert S.hostile_findings([foe(65 * S.M)], STOP, "town", None)
    assert not S.hostile_findings([foe(35 * S.M, water=True)], STOP, "outpost", None)


def test_far_enough_but_in_plain_sight_fails_and_a_hill_between_passes():
    seen = S.hostile_findings([foe(90 * S.M)], STOP, "outpost", S.Sight(Flat(), []))
    assert len(seen) == 1 and seen[0].get("sight") and "plain sight" in seen[0]["say"]
    hid = S.hostile_findings([foe(90 * S.M)], STOP, "outpost", S.Sight(Flat(hill=(40 * S.M, 50 * S.M)), []))
    assert not hid
    far = S.hostile_findings([foe(450 * S.M)], STOP, "outpost", S.Sight(Flat(), []))
    assert not far                                     # beyond SIGHT_M nobody of the place sees it


def test_a_hostile_held_place_keeps_its_hostiles_and_what_they_guard_among_its_people():
    things = [foe(2 * S.M), {"id": "q/jars", "name": "jars", "what": "thing", "pos": [3 * S.M, 0.0, 0.0]},
              {"id": "q/hide", "name": "hide", "what": "hidden", "pos": [5 * S.M, 0.0, 0.0]}]
    friendly = {t["id"]: t["what"] for t in S.judged(things, False)}
    assert friendly == {"q/foe": "hostile", "q/hide": "hidden", "q/jars": "hidden (guarded by a hostile)"}
    held = S.judged(things, True)
    assert [t["id"] for t in held] == ["q/hide"]
    assert S.hostile_findings(held, STOP, "tribal-camp", None)[0]["id"] == "q/hide"


def test_depth_allows_two_metres_and_an_unseen_stock_chest_fifteen():
    items = [{"id": "a", "name": "chest a", "pos": [0, 0, -100.0]},
             {"id": "b", "name": "chest b", "pos": [0, 0, -2048.0]},
             {"id": "c", "name": "stock", "pos": [0, 0, -320.0], "chest": True},
             {"id": "d", "name": "jar", "pos": [0, 0, 400.0], "check_high": True}]
    got = {f["id"]: f for f in S.depth_findings(items, Flat(), support=lambda x, y, z: None)}
    assert set(got) == {"b", "d"} and got["b"]["m"] == 29.3 and "above the ground" in got["d"]["say"]
    assert not S.depth_findings(items[3:], Flat(), support=lambda x, y, z: "a shelf")


def test_indoor_shares_name_the_empty_rooms_and_the_shortfall():
    files = {"spaces": {"exterior": {}, "Smithy": {}, "Hall": {}},
             "people": [{"id": "p1", "work": {"space": "exterior"}, "services": [{"kind": "trader-apothecary"}],
                         "routine": [{"start": 8, "hours": 12, "kind": "work", "at": {"space": "exterior"}}]},
                        {"id": "p2", "work": {"space": "Hall"}, "services": [{"kind": "trader-spells"}],
                         "routine": [{"start": 8, "hours": 12, "kind": "work", "at": {"space": "Hall"}}]}]}
    got = S.indoor_findings(files, "city")
    assert got[0]["services_in"] == 1 and got[0]["rooms_empty_by_day"] == ["Smithy"]
    says = " ".join(f["say"] for f in got[1:])
    assert "below 70%" in says and "Smithy" in says


def test_a_stall_and_the_hist_may_stand_outdoors_and_a_guard_at_his_post_fills_a_room(monkeypatch):
    # a service refers to its give by seq: the stall is in the record's words (draft/people.give_words)
    monkeypatch.setattr("tools.places.draft.people.give_words", lambda pid: {5: "a fish-smoker's stall by the racks"})
    files = {"place": {"place_id": "p"}, "spaces": {"exterior": {}, "Barracks": {}},
             "people": [{"id": "p1", "work": {"space": "exterior"},
                         "services": [{"seq": 5, "kind": "trader-innkeeper"},
                                      {"kind": "communion"}, {"kind": "shrine-blessing"}],
                         "routine": [{"start": 8, "hours": 12, "kind": "work", "at": {"space": "exterior"}}]},
                        {"id": "g", "role": "guard", "routine": [
                            {"start": 9, "hours": 3, "kind": "work", "at": {"space": "Barracks"}},
                            {"start": 22, "hours": 11, "kind": "sleep", "at": {"space": "Barracks"}}]}]}
    got = S.indoor_findings(files, "town")
    assert got[0]["services_out"] == 0 and got[0]["rooms_empty_by_day"] == []
    files["people"][1]["routine"] = files["people"][1]["routine"][1:]
    assert S.indoor_findings(files, "town")[0]["rooms_empty_by_day"] == ["Barracks"]


def test_a_room_the_plan_states_a_reason_for_is_not_empty_but_a_household_claim_is_checked():
    files = {"spaces": {"exterior": {}, "Vault": {}, "Home": {}}, "people": [],
             "place": {"draft": {"plan": {"indoors": {"buildings": [
                 {"space": "Vault", "holds": "quest", "why": "the thieves' line's strongroom"},
                 {"space": "Home", "holds": "household", "why": "a family lives here"}]}}}}}
    assert S.indoor_findings(files, "city")[0]["rooms_empty_by_day"] == ["Home"]


def test_a_plan_whose_buildings_are_prose_states_no_room():
    files = {"spaces": {"exterior": {}, "Home": {}}, "people": [],
             "place": {"draft": {"plan": {"indoors": {"buildings": "every room holds its household by day"}}}}}
    assert S.indoor_findings(files, "town")[0]["rooms_empty_by_day"] == ["Home"]


def test_a_cave_open_over_the_eye_hides_nothing_its_triangles_do_not_cross():
    """The eye under the hole in a cave's roof looks at a thing under the roof: the cave's column stands there, floor
    to roof, but no triangle of it is crossed; a wall of the cave between them still is."""
    import numpy as np

    def quad(a, b, c, d):
        return [[a, b, c], [a, c, d]]
    floor = quad([-500, -500, 0], [500, -500, 0], [500, 500, 0], [-500, 500, 0])
    roof = quad([50, -500, 400], [500, -500, 400], [500, 500, 400], [50, 500, 400])
    wall = quad([100, -500, 0], [100, 500, 0], [100, 500, 400], [100, -500, 400])

    class Posed:
        def at(self, x, y, side):
            return 0.0 if side == "under" or x < 50 else 400.0
    from tools.places.look import rays
    for tris, want in ((floor + roof, None), (floor + roof + wall, "cave")):
        s = S.Sight(Flat(), [])
        p = {"id": "cave"}
        s.pieces, s._box = [p], {"cave": (np.array([-500., -500., 0.]), np.array([500., 500., 400.]))}
        s._posed = {"cave": Posed()}
        old, rays.world_tris = rays.world_tris, lambda _p, t=tris: np.array(t, float)
        try:
            assert s.blocker([0.0, 0.0, 120.0], [200.0, 0.0, 100.0]) == want
        finally:
            rays.world_tris = old
