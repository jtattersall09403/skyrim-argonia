"""The doors and spots a room's list is read against though its builder's record does not say them (tools/places/placing/known.py)."""
from tools.places.placing import known, run, topup

HIS = dict(arrival=[0, -0.71, 0.03, 0], doors=[dict(slot="entry.1", position=[0, -1.5, 0, 3.14159], arrival=[0, -0.71, 0.03, 0])],
           reserves=[dict(id="forge", role="Forge", position=[-3, 0, 0, 0])])


def test_a_door_upstairs_and_a_wicket_are_known_to_the_list():
    """A chest was written into a gallery's doorway and a bench across the way to a wicket; both lists had been passed."""
    got = known.record("town", "Home", HIS, dict(spots={"gallery": [3.2, -0.5, 3.4], "Forge": [-1.8, 0, 0], "Wicket": [3.3, -0.8, 0]},
                                                 doors=[dict(id="a", at=[0, -1.5, 0], turn=3.14), dict(id="b", at=[3.2, -1.5, 3.4], turn=3.14)]))
    assert len(got["doors"]) == 2 and got["doors"][1]["position"][:3] == [3.2, -1.5, 3.4]
    x, y, z, _a = got["doors"][1]["arrival"]
    assert abs(x - 3.2) < 0.01 and abs(y + 0.5) < 0.01 and z == 3.4         # a metre into the room, where its spot is
    assert set(got["checks"]) == {"gallery", "Wicket"} and len(HIS["doors"]) == 1


def test_a_room_with_nothing_more_known_is_read_as_its_builder_wrote_it():
    assert known.record("town", "Home", HIS, {}) is HIS


def test_what_a_thing_would_cut_a_way_to_is_not_in_its_way():
    """Three pieces upstairs were taken out for a chair on the ground floor that would have cut the way to them."""
    his = dict(things=[dict(id="chair", must=True, piece="chair"), dict(id="shelf", piece="shelf"), dict(id="stool", piece="stool")])
    why = "its proof failed there: it cuts a way the room's people walk: reach/gallery, reach/shelf user 1 (at 15 places), it meets stool (at 2 places)"
    assert topup.make_way(his, dict(owed=["chair"], back=dict(chair=why))) == {"stool": "chair"}


def test_the_goods_of_a_shelf_left_out_go_with_it():
    """Five things of a shelf that found no way past it were told as falling 167 cm, and their room as not done."""
    rows = [dict(id="shelf", result="OPTIONAL_OMITTED"), dict(id="egg", on="shelf", result="PLACED"), dict(id="table", result="PLACED"), dict(id="cup", on="table", result="PLACED"), dict(id="rug", on=None, result="PLACED")]
    run.go_with(rows)
    assert [r["result"] for r in rows] == ["OPTIONAL_OMITTED", "OPTIONAL_OMITTED", "PLACED", "PLACED", "PLACED"]
