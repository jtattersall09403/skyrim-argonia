"""A room's list is counted against Skyrim's rooms of its kind before anything is placed (tools/places/placing/enough.py, contents.py)."""
from __future__ import annotations

import json

from tools.places.placing import contents, enough

PIECES = {"wide bed": dict(kind="bed", size=[2.0, 1.5]), "work table": dict(kind="table", size=[1.5, 0.8], tops=True), "stool": dict(kind="seat", size=[0.4, 0.4]), "store barrel": dict(kind="container", size=[0.7, 0.7]),
          "cupboard": dict(kind="container", size=[1.2, 0.5]), "chest": dict(kind="container", size=[1.0, 0.5]), "lidded basket": dict(kind="store", size=[0.5, 0.5]), "open shelf": dict(kind="shelf", size=[1.5, 0.4]),
          "drying frost mirriam": dict(kind="over", size=[0.3, 0.3]), "woven panel": dict(kind="hung", size=[1.0, 0.1])}


def of(*rows, **more):
    return dict(kind="home", things=[dict(id=f"t{i}", why="", **r) for i, r in enumerate(rows)], **more)


def test_a_thing_is_told_by_its_name_and_its_type():
    assert contents.what("CommonTableRound01", "FURN") == "table"
    assert contents.what("CommonBedDouble01", "FURN") == "bed" and contents.what("BedrollHay01", "FURN") == "bedroll"
    assert contents.what("FoodCabbage", "ALCH") == "food" and contents.what("RestoreHealth01", "ALCH") == "potion"
    assert contents.what("WoodenBarrel01", "STAT") == "barrel" and contents.what("RoomWallPiece", "STAT") is None


def test_what_lies_by_a_thing_is_counted_with_it():
    cat = {"t": dict(edid="CommonTable01", type="FURN"), "p": dict(edid="ClayPlate01", type="MISC"), "b": dict(edid="WoodenBarrel01", type="STAT")}
    held, near = contents.held([("t", [0, 0, 0]), ("p", [20, 0, 40]), ("b", [900, 0, 0])], cat)
    assert held == {"table": 1, "dish, cup or cooking ware": 1, "barrel": 1}
    assert near["table"]["dish, cup or cooking ware"] == 1 and near["barrel"]["table"] == 0


def test_every_kind_of_room_has_its_contents_measured():
    from tools.places.placing import fuller
    assert set(contents.read()) == set(fuller.measured())


def test_a_thin_list_is_refused_with_how_much_to_write():
    said = enough.lacks("home", 90.0, 60.0, {}, of(dict(piece="stool", put={"at": "x"})), PIECES)
    assert "m2 of floor under furniture: write to" in said[0] and "m of wall used" in said[1] and "bed" in said[2]


def test_a_full_list_is_taken_and_what_a_room_does_without_is_said():
    row = [dict(piece=p, put={"against": "w"}) for p in ("wide bed", "wide bed", "work table", "work table", "cupboard", "chest", "store barrel", "open shelf", "lidded basket")]
    full = of(*row, dict(piece="stool", put={"at": "t2"}), dict(piece="drying frost mirriam", put={"over": "t2"}), dict(piece="woven panel", put={"hung": "w"}), dict(role="goods", goods="kitchen", put={"on": "t2"}))
    assert enough.lacks("home", 36.0, 26.0, {}, full, PIECES) == []
    bedless = dict(full, things=full["things"][2:] + [dict(id="more", piece="cupboard", why="", put={"against": "w"}) for _ in range(20)])
    assert any("bed" in q for q in enough.lacks("home", 80.0, 26.0, {}, bedless, PIECES))
    assert not enough.lacks("home", 80.0, 26.0, {}, dict(bedless, without={"bed": "they sleep over the shop", "floor": "a stair fills it"}), PIECES)
    assert not any("bed" in q for q in enough.wanted("home", 80.0, {"built": {"sleeps": 0}}, bedless))


def test_a_small_room_is_not_asked_for_a_whole_houses_kinds():
    assert len(enough.wanted("home", 20.0, {}, {})) < len(enough.wanted("home", 100.0, {}, {}))


def test_a_room_left_short_is_told_all_it_wants_at_once():
    much = dict(floor_m2=50.0, wall_m=40.0, floor_bare=0.9, wall_used=0.4)
    assert "m2 of floor under furniture and" in enough.short(much, "home")
    assert enough.short(dict(much, floor_bare=0.7, wall_used=0.8), "home") == ""


def test_a_room_whose_last_run_came_to_the_mark_is_not_asked_again(tmp_path):
    much = dict(floor_m2=50.0, wall_m=40.0, floor_bare=0.7, wall_used=0.8)
    assert not enough.at_mark(tmp_path)
    (tmp_path / "taken.json").write_text(json.dumps(dict(verdict="clear", much=much, like="home")))
    assert enough.at_mark(tmp_path)
    (tmp_path / "taken.json").write_text(json.dumps(dict(verdict="clear", much=dict(much, wall_used=0.3), like="home")))
    assert not enough.at_mark(tmp_path)


def test_a_room_at_the_mark_with_something_to_mend_is_not_asked_for_more(tmp_path):
    """The fighting hall stood at Skyrim's floor with three benches refused; its list without them was refused as thin."""
    much = dict(floor_m2=50.0, wall_m=40.0, floor_bare=0.7, wall_used=0.8)
    (tmp_path / "town/Hall").mkdir(parents=True)
    (tmp_path / "town/Hall/taken.json").write_text(json.dumps(dict(verdict="to mend", much=much, like="home")))
    assert enough.of("town", tmp_path, ["Hall"], tmp_path) == {}


def test_a_room_that_stands_at_the_figure_is_placed_again_from_the_list_it_was_placed_from(tmp_path, monkeypatch):
    """The dyer's house, at Skyrim's figure, was to be placed again for a shelf in its wall, and its list was refused for want of a basket."""
    monkeypatch.setattr(enough, "_read", lambda _p: {"Dyer": {"under": [], "things": 87}})
    assert enough.of("town", tmp_path, ["Dyer"], tmp_path) == {}


def test_a_list_in_words_the_kit_has_not_is_refused_before_it_is_placed(tmp_path, monkeypatch):
    """Riana's house, at the figure, was written again with ten of its things left out, since the kit it was placed from had none of Thorn's words."""
    monkeypatch.setattr(enough, "table", lambda _src: {"rug": {}})
    for n, piece in (("Riana", "reed stool"), ("Dyer", "rug")):
        (tmp_path / n).mkdir()
        (tmp_path / n / "furnish.json").write_text(json.dumps({"things": [{"id": "a", "piece": piece, "role": "seat"}, {"id": "b", "role": "goods"}, {"id": "c", "piece": "new", "made": "a loom"}]}))
    got = enough.unknown(tmp_path, ["Riana", "Dyer"])
    assert list(got) == ["Riana"] and "reed stool" in got["Riana"][0]


def test_why_a_room_is_under_is_read_from_its_last_run(tmp_path):
    out = tmp_path / "town" / "Hut"
    out.mkdir(parents=True)
    assert "no run of it" in enough.why("town", "Hut", tmp_path)
    much = dict(floor_m2=50.0, wall_m=40.0, floor_bare=0.9, wall_used=0.4)
    (out / "taken.json").write_text(json.dumps(dict(verdict="clear", like="home", much=much, back={"bed-a": "left out: a stair"}, added=2)))
    got = enough.why("town", "Hut", tmp_path)
    assert "SHORT: add" in got and "bed-a: left out: a stair" in got


def test_a_list_nobody_touched_is_told_again_and_not_read_again(tmp_path):
    """Six lists were read thirteen times over, 15 to 45 seconds each time, while one of them was being cured."""
    from tools.places.placing import check_words
    for n in ("A", "B"):
        (tmp_path / n).mkdir()
        (tmp_path / n / "furnish.json").write_text("{}")
    was = [check_words._key(tmp_path / n, "town") for n in ("A", "B")]
    (tmp_path / "B/furnish.json").write_text('{"things": []}')
    assert [check_words._key(tmp_path / n, "town") for n in ("A", "B")][0] == was[0]
    assert check_words._key(tmp_path / "B", "town") != was[1]


def test_a_list_with_its_rooms_own_things_is_not_sent_back_for_amounts_alone():
    """A smithy's list was written fourteen times for metres of wall its forge, bins and windows left no plain place for."""
    pieces = {"bed": dict(kind="bed", size=[1.0, 2.0]), "chest": dict(kind="container", size=[1.0, 0.6]), "table": dict(kind="table", size=[1.5, 1.0], tops=True)}
    said = {k: "elsewhere" for k in enough.wanted("home", 30.0, {}, {}) if k not in ("bed", "chest", "table")}
    half = 0.6 * enough.counts("home", 30.0, 22.0)["covered"]
    row = lambda i, p: dict(id=i, piece=p, put={"middle": "x"})  # noqa: E731
    his = dict(kind="home", without=said, things=[row("a", "bed"), row("b", "chest"), *(row(f"t{n}", "table") for n in range(max(1, round((half - 2.6) / 1.5) + 1)))])
    assert enough.lacks("home", 30.0, 22.0, {}, his, pieces) and enough.amounts_only("home", 30.0, 22.0, {}, his, pieces)
    assert not enough.amounts_only("home", 30.0, 22.0, {}, dict(his, things=his["things"][1:2]), pieces)        # hardly begun: its author's to write
