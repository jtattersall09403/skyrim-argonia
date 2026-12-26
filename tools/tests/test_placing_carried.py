"""A room with no builder's list, filled from a list of its own (tools/places/placing/carried.py)."""
from types import SimpleNamespace as NS

from tools.places.placing import carried as C
from tools.places.placing import rooms

PIECES = {"wide bed": dict(kind="bed", size=[2.0, 1.5, 0.8]), "work table": dict(kind="table", size=[1.5, 0.8, 0.8]), "stool": dict(kind="seat", size=[0.4, 0.4, 0.5]), "store barrel": dict(kind="container", size=[0.7, 0.7, 1.0]),
          "open shelf": dict(kind="shelf", size=[1.5, 0.4, 1.9]), "wall shelf": dict(kind="shelf", size=[1.0, 0.3, 0.3]), "rush rug": dict(kind="rug", size=[2.0, 1.5, 0.02])}
WAS = dict(floor_m2=60.0, wall_m=40.0, floor_bare=0.95, wall_used=0.1)


def a_list(*rows, **more):
    return dict(kind="home", about="a netmaker's room", things=[dict(piece=p, put=put, **q) for p, put, q in rows], **more)


def test_what_cannot_be_read_is_told_before_anything_is_opened():
    got = C.wrong(dict(kind="palace", things=[dict(piece="wide bedd", put={"against": "one before"}), dict(piece="stool", put={"near": "door"}), dict(piece="stool", put={"free": "moon"}, goods="gold")]), PIECES)
    said = "\n".join(got)
    assert "none of Skyrim's" in said and "about:" in said and "near it: wide bed" in said and "nothing is before it" in said and "put is one of" in said and "'moon' is no feature" in said and "no goods 'gold'" in said


def test_a_thin_list_is_told_how_much_more_to_write_and_the_makers_own_pieces_count():
    d = a_list(("stool", {"free": "door"}, {}))
    said, his = C.lacks(d, WAS, set(), PIECES), C.lacks(d, WAS, {"table", "basket"}, PIECES)
    assert "table" in said[0] and "basket" in said[0] and any("m2 of floor" in q and "write to" in q for q in said)
    assert "table," not in his[0] and "basket" not in his[0]
    assert C.lacks(d, {}, set(), PIECES) == ["the room has not been measured: `placing density` first"]


def test_the_rows_are_gone_through_till_the_room_is_full_and_no_word_past_its_most():
    d = a_list(("store barrel", {"corner": "door"}, {}), ("work table", {"against": "hearth"}, dict(seats=1, goods="household")), ("open shelf", {"against": "one before"}, {}), ("rush rug", {"free": "middle"}, {}), most=2)
    got = C.layout(d, WAS, dict(race="Argonian", wealth=2), PIECES, lambda w, c: w)["things"]
    words = [t["role"] for t in got]
    assert words[:3] == ["store barrel", "work table", "stool"] and words.count("store barrel") == 2 and words.count("rush rug") == 1
    assert got[2]["at"]["of"] == got[1]["id"] and got[3]["stands"]["like"] == {got[1]["id"]: 4, "middle": 0.1}


def test_a_tall_or_hung_thing_is_not_asked_of_a_huts_low_wall():
    low = [NS(height=1.3, length=5.0, low=False)]
    d = a_list(("open shelf", {"against": "door"}, {}), ("wall shelf", {"hung": "door"}, {}))
    got = C.layout(d, WAS, dict(race="Argonian", wealth=2), PIECES, lambda w, c: w, low)["things"]
    assert {t["role"] for t in got} == {"wall shelf"} and all(t["stands"]["height"] + 0.3 < 1.3 for t in got)


def test_the_fewest_rows_that_reach_skyrims_middle_stay():
    assert C.fewest(list("abcdefgh"), lambda n: n >= 5) == 5 and C.fewest(list("abc"), lambda n: False) == 3 and C.fewest([], lambda n: True) == 0
    assert C.root("work-table-1.s0~jug") == "work-table-1"


def test_a_room_is_placed_again_for_its_list_and_with_keep_not_for_the_code():
    was = dict(stamp="list.code", verdict="clear")
    assert not rooms.stale(was, "list.code") and rooms.stale(was, "list.new") and not rooms.stale(was, "list.new", keep=True)
    assert rooms.stale(was, "new.code", keep=True) and rooms.stale(dict(was, verdict="to mend"), "list.code") and rooms.stale(None, "list.code")


def test_a_run_that_leaves_a_room_emptier_than_it_stands_is_not_written(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(rooms.enough, "_read", lambda place: {"Hall": dict(floor_m2=60.0, wall_m=40.0, floor_bare=0.8, wall_used=0.6)})
    (tmp_path / "Hall").mkdir()
    for bare, used, lost in ((0.9, 0.3, True), (0.7, 0.7, False)):
        (tmp_path / "Hall/taken.json").write_text(json.dumps(dict(like="home", much=dict(floor_m2=60.0, wall_m=40.0, floor_bare=bare, wall_used=used))))
        assert bool(rooms.emptier("town", tmp_path, "Hall")) is lost
    assert rooms.emptier("town", tmp_path, "Unmeasured") == ""


def test_nothing_stands_before_the_piece_a_room_is_known_by():
    import numpy as np
    grate = NS(name="DwarvenGrate01", model="grate.nif", render=np.array([[[2.0, 0, 0], [3.0, 0, 0], [3.0, 0.2, 2.0]]]))
    sp = NS(scene=NS(pieces=[grate]), kept=[])
    assert C.leave_free(sp, ["grate", "altar"]) == ["altar"]
    heap = np.array([[[2.2, 0.6, 0], [2.8, 0.6, 0], [2.5, 1.0, 1.0]]])
    assert len(sp.kept) == 1 and sp.kept[0].holds(heap) and not sp.kept[0].holds(heap + [0, 1.5, 0])


def test_a_rows_own_most_and_a_banner_as_wide_as_its_cloth():
    P = {**PIECES, "banner": dict(kind="hung", size=[0.3, 1.3, 2.9], front="-x")}
    assert C.across(P["banner"]) == (1.3, 0.3, 2.9) and C.across(P["open shelf"]) == (1.5, 0.4, 1.9)
    assert C.across(dict(size=[1.9, 0.9, 0.6], fallen=True)) == (0.0, 0.0, 0.6)
    d = a_list(("store barrel", {"against": "door"}, dict(most=5)), ("open shelf", {"against": "door"}, {}), most=1)
    words = [t["role"] for t in C.layout(d, dict(WAS, wall_m=90.0), dict(wealth=2), P, lambda w, c: w)["things"]]
    assert words.count("store barrel") == 5 and words.count("open shelf") == 1


def test_a_book_case_taken_out_of_a_room_has_no_base_and_is_passed_over():
    from tools.places.placing import booked
    assert booked.filled("Hall", [dict(id="a", src="a", removed=True)]) == []


def test_a_second_run_counts_what_it_lays_again_just_as_it_was():
    """Nenria's hall read at 65 per cent on its second run, which spoke only of the fifteen things it changed."""
    ops = [dict(op="ref.remove", id="a"), dict(op="ref.add", ref=dict(id="b"))]
    assert C.unchanged({"a": 1, "b": 2, "c": 3}, ops) == {"c": 3}
