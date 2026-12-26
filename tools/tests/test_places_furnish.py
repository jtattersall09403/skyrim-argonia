"""`python -m tools.places furnish <place>` (tools/places/furnish.py): what stops it and what it says to do next."""
import json
from argparse import Namespace

import numpy as np
import pytest

from tools.places import finish as F
from tools.places import furnish as N


@pytest.fixture
def town(tmp_path, monkeypatch):
    """A made-up place of three rooms, its files and nothing of the game's."""
    monkeypatch.setattr(N, "ROOT", tmp_path)
    p = tmp_path / "newworld/places/town"
    for r in ("Shop", "Home", "Inn", "exterior"):
        (p / "spaces" / r).mkdir(parents=True)
        (p / "spaces" / r / "refs.jsonl").write_text(json.dumps({"id": f"town.{r}1", "pos": [0, 0, 0], "base": "x"}) + "\n")
    (p / "place.json").write_text("{}")
    return p


def asked(tmp_path, **more):
    a = Namespace(**{**dict(place="town", home=tmp_path / "home", src=None, kit=[], own=["Home", "Shop"], dry=False, write=None, part=None, rooms=None, spaces=[], again=False, things=None, only=None, first=[], first_spaces=[], open_spaces=[], argv=["town"], by="t"), **more})
    a.open = more.get("open", a.kit + a.own)
    return a


def goals(tmp_path, **rooms):
    f = tmp_path / "newworld/sources/furnish/town/targets.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(rooms))


SHORT = dict(kind="home", floor_m2=60.0, wall_m=40.0, floor_bare=0.95, wall_used=0.1, under=["floor", "walls"], holds=[], rows="a")


def test_a_room_with_no_list_stops_the_run_and_its_brief_says_how_much_to_write(town, tmp_path, capsys):
    goals(tmp_path, Home=SHORT, Shop=dict(SHORT, under=[]))
    assert N.do_lists(asked(tmp_path)) == 1
    last = capsys.readouterr().out.splitlines()[-1]
    assert last.startswith(N.NEXT) and "write 1 lists" in last and last.endswith("Home")
    said = (tmp_path / "home/briefs/Home.md").read_text()
    assert "m2 of floor under furniture" in said and "must have" in said and "Home.json" in said


def test_a_room_never_measured_is_not_authored_blind(town, tmp_path, capsys):
    goals(tmp_path, Home=SHORT)
    assert N.do_lists(asked(tmp_path)) == 1
    assert "Shop not measured" in capsys.readouterr().out


def test_two_rooms_that_say_the_same_things_are_told():
    row = [{"piece": w} for w in ("bed", "stool", "table", "chest", "rug", "shelf", "barrel", "crate", "cot", "desk")]
    assert N.alike({"A": {"things": row}, "B": {"things": [*row[:9], {"piece": "loom"}]}, "C": {"things": row[:4] + [{"piece": f"p{k}"} for k in range(6)]}}) == [("A", "B")]


def test_no_ground_is_bare_by_its_use():
    bad = N.grounds_wrong({"defaults": {}, "spaces": [dict(space="ring", bare=True, why="a pit is bare"), dict(space="far bank", bare=True, of="giovesse", why="the castle's"), dict(space="quay", sets=["nets"]),
                                                      dict(space="lane", why="the potters' way home")]})
    assert [q.split(":")[0] for q in bad] == ["ring", "quay", "lane"]
    assert not N.grounds_wrong({"defaults": {"growth": {"foot": 0.3}}, "spaces": [dict(space="lane", why="the potters' way home")]})


def test_a_thin_street_is_refused_before_it_is_placed():
    grown = dict(climb=0.4, foot=0.8)
    space = dict(lane=dict(want=20, stands=2, asked=6, homes=0))
    thin = lambda row, **usual: N.grounds_thin(dict(defaults=usual, spaces=[dict(space="lane", **row)]), space)   # noqa: E731
    assert "thin by about 12 things of the 20" in thin(dict(sets=["cargo"]), growth=grown)[0]
    assert thin(dict(sets=["cargo"]), growth=grown, goods=dict(casks=1)) == []
    assert "whose it is" in thin({}, growth=grown, goods=dict(casks=1))[0]
    assert "climb" in thin(dict(sets=["cargo"]), goods=dict(casks=1))[0]
    assert thin(dict(sets=["cargo"], growth=dict(climb=0, foot=0.5, why="reed walls people mend")), goods=dict(casks=1)) == []
    assert thin(dict(bare=True, of="another")) == []
    assert thin(dict(country=True, growth=dict(climb=.4, foot=.8, why="wild"), goods={})) == []        # a road through open country


def test_the_sample_is_one_in_eight_and_three_at_the_least_and_the_same_each_time():
    rooms = [f"r{k}" for k in range(61)]
    assert len(N.sample_of("gideon", rooms)) == 8 and N.sample_of("gideon", rooms) == N.sample_of("gideon", rooms[::-1])
    assert len(N.sample_of("ysan", rooms[:9])) == 3 and N.sample_of("ysan", rooms[:2]) == rooms[:2]


def test_a_fault_read_in_the_sample_is_answered_by_a_check_or_a_reason():
    rows = [dict(where="Inn", what="a jug floats"), dict(where="Inn", what="a plain wall", left="Skyrim's inns have such walls"), dict(where="Shop", what="a rug on a stair", check="test_x")]
    assert N.read_wrong(rows) == ["Inn: a jug floats"]


def test_rooms_and_streets_are_stated_apart_and_a_dry_run_states_nothing(tmp_path, monkeypatch):
    said = []
    monkeypatch.setattr(N, "run", lambda *w, **k: said.append(w) or 0)
    N.state(asked(tmp_path), "furnishing", 9, 11, "rooms")
    N.state(asked(tmp_path, dry=True), "dressing", 1, 2, "streets and spaces")
    assert len(said) == 1 and "furnishing=81" in said[0] and "9 of 11 rooms at Skyrim's figure for their kind" in said[0]


def test_a_bed_somebody_sleeps_in_that_is_gone_is_told(town):
    (town / "people.jsonl").write_text("\n".join(json.dumps(p) for p in (dict(id="1", name="Ako", bed=dict(space="Home", ref="town.Home1")), dict(id="2", name="Bii", bed=dict(space="Home", ref="town.GONE")))))
    assert N.lost_beds("town") == ["Bii's bed in Home"]


def test_whoever_lost_a_bed_is_given_the_one_that_stands(town):
    """Five sleepers' beds were placed again under other ids, and nothing gave them the new ones."""
    (town / "spaces/Home/refs.jsonl").write_text("\n".join(json.dumps(dict(id=i, base="bed", kind="furniture", pos=[0, 0, 0])) for i in ("LAYA", "LAYB")))
    (town / "people.jsonl").write_text("\n".join(json.dumps(p) for p in (dict(id="1", name="Ako", bed=dict(space="Home", ref="LAYB")), dict(id="2", name="Bii", bed=dict(space="Home", ref="GONE")), dict(id="3", name="Cee", bed=dict(space="Home", ref="GONE2")))))
    assert N.beds_given("town", {"bed": dict(edid="CommonBed01")}) == ["Bii sleeps in LAYA in Home"] and N.lost_beds("town") == ["Cee's bed in Home"]


def test_an_empty_shelf_a_bed_over_a_flame_and_an_urn_under_water_are_told(town, monkeypatch):
    from tools.places import layout
    from tools.places.placing import table
    box = np.array([[[-.5, -.5, 0], [.5, -.5, 0], [.5, .5, 0]], [[-.5, -.5, 1], [.5, .5, 1], [-.5, .5, 1]], [[-.5, -.5, 1], [.5, -.5, 1], [.5, .5, 1]]], float)
    monkeypatch.setattr(layout, "world_tris", lambda r, t: t + np.asarray(r["pos"], float) / 70)
    monkeypatch.setattr(table, "words", lambda: {"open shelf": dict(kind="shelf", base="shelf")})
    cat = {"shelf": dict(edid="Shelf01"), "bed": dict(edid="CommonBed01"), "fire": dict(edid="FX", model="effects/fxfirewithembers01.nif"), "urn": dict(edid="Urn01"), "jug": dict(edid="Jug01")}
    rows = [dict(id="t.S1", base="shelf", pos=[0, 0, 0]), dict(id="t.S2", base="shelf", pos=[700, 0, 0]), dict(id="t.J", base="jug", pos=[700, 0, 30]), dict(id="t.B", base="bed", pos=[0, 700, 0]),
            dict(id="t.F", base="fire", pos=[10, 690, 5]), dict(id="t.U", base="urn", pos=[0, 1400, -300], layout="Home", why="a filler"), dict(id="t.V", base="urn", pos=[70, 1400, -300], layout="Home", why="sunk when the hall flooded")]
    (town / "spaces/Home/refs.jsonl").write_text("\n".join(map(json.dumps, rows)))
    (town / "spaces/Home/space.json").write_text(json.dumps({"water": {"height": 0}}))
    got = N.out_of_place("town", ["Home"], cat, lambda b: box)
    assert {k: [q.split()[1] for q in v] for k, v in got.items()} == {"shelves with nothing on them": ["S1"], "beds over a flame": ["B"], "things under water": ["U"]}


def test_a_rack_modelled_with_its_goods_is_never_bare(monkeypatch):
    from tools.places.placing import table
    from tools.places.placing.table import words
    monkeypatch.setattr(table, "kept", lambda w, _d: {"tops": [] if w == "cloth rack" else [1]})
    full = {w for w, d in words().items() if N.made_full(w, d)}
    assert {"shelf of folded cloth", "rack of cloth bolts", "weapon rack", "open sack stand", "cloth rack"} <= full and not full & {"wall shelf", "low shelf", "scroll rack", "cup rack"}


def test_a_dry_run_writes_nothing_and_a_part_of_the_rooms_takes_no_sample(town, tmp_path):
    (town / "place.json").write_text('{"kit": {"namespace": "town"}}')
    def steps(**k):
        return [s.name for s in N.steps_of(asked(tmp_path, **k)) if s.cmd]
    assert steps() == list(N.STEPS)
    assert steps(dry=True) == ["targets", "lists", "place", "count", "ground", "streets", "view"]
    assert steps(rooms="Home", part="rooms") == ["targets", "lists", "place", "move", "follow", "count"]
    assert steps(rooms="Home") == ["targets", "lists", "place", "move", "follow", "count", "check"]
    assert steps(spaces=["quay"]) == ["ground", "streets", "view", "check"]


def test_a_place_the_owner_leaves_as_it_is_is_refused(town, tmp_path, capsys):
    (town.parent / "helstrom").mkdir()
    (town.parent / "helstrom/place.json").write_text("{}")
    (tmp_path / "docs/place-progress").mkdir(parents=True)
    (tmp_path / "docs/place-progress/places.json").write_text(json.dumps([dict(id="town"), dict(id="helstrom", as_is="Leave it as it is")]))
    with pytest.raises(SystemExit):
        N.main(["helstrom"])
    assert "leaves helstrom as it is" in capsys.readouterr().err


def test_a_list_changed_while_the_rooms_were_placed_is_not_kept_as_placed(town, tmp_path):
    goals(tmp_path, Home=SHORT, Shop=SHORT)
    f = tmp_path / "newworld/sources/furnish/town/Home.json"
    f.write_text('{"things": []}')
    a = asked(tmp_path)
    was = N.reads(a, "lists")
    f.write_text('{"things": [1]}')
    assert F.moved(was, N.reads(a, "lists")) == [f"{F.BY_HAND}list Home"]


def test_a_room_whose_run_measured_it_is_not_measured_again(town, tmp_path, monkeypatch):
    from pathlib import Path
    monkeypatch.setattr(Path, "home", staticmethod(lambda: tmp_path))
    monkeypatch.setattr(N, "room_key", lambda p, r: "now")
    base = tmp_path / ".argonia/scratch/furnish/town"
    for r in ("A", "B", "C"):
        (base / r).mkdir(parents=True)
        (base / r / "taken.json").write_text(json.dumps({"much": {"floor_bare": 0.7}}))
    (base / "rooms.jsonl").write_text("\n".join(json.dumps(d) for d in (dict(room="A", rows="now"), dict(room="B", rows="before"), dict(room="C", rows="now"), dict(room="C", written=False))) + "\n")
    assert list(N.as_run("town", ["A", "B", "C"])) == ["A"]        # B's rows moved since, C was placed again and not written


def test_the_places_figure_is_of_all_its_rooms_and_not_of_those_asked_for(tmp_path, monkeypatch):
    from pathlib import Path
    monkeypatch.setattr(Path, "home", staticmethod(lambda: tmp_path))
    monkeypatch.setattr(N, "spaces", lambda p: tmp_path / "spaces")
    monkeypatch.setattr(N, "targets_of", lambda p: {"A": {"under": ["floor"]}, "D": {"under": ["floor"]}})
    for r in ("A", "B", "C", "D", "exterior"):
        (tmp_path / "spaces" / r).mkdir(parents=True)
        (tmp_path / "spaces" / r / "refs.jsonl").write_text("")
    (tmp_path / ".argonia/state").mkdir(parents=True)
    (tmp_path / ".argonia/state/furnish-density-town.json").write_text(json.dumps({"A": {"under": []}, "B": {"under": []}, "C": {"under": ["walls"]}}))
    assert N.at_figure("town") == (2, 4)


def test_a_citys_dressing_is_saved_in_parts_of_whole_spaces():
    """Gideon's first forty spaces in one save were 1.4 MB, and the landing's guard refused the file."""
    spaces = [[k] * n for k, n in enumerate((900, 800, 400, 2500, 10))]
    assert [[len(s) for s in part] for part in N.saves_of(spaces)] == [[900, 800], [400], [2500], [10]]
    assert N.saves_of([]) == []


def test_a_room_short_only_by_what_was_refused_is_filled_in_the_same_run(tmp_path, monkeypatch):
    from tools.places import furnish as F
    log = tmp_path / ".argonia/scratch/furnish/town/rooms.jsonl"
    log.parent.mkdir(parents=True)
    log.write_text("".join(json.dumps(r) + "\n" for r in (
        dict(room="Seat", verdict="clear", short="1.5 m of wall used", owed=[]), dict(room="Pit", verdict="to mend", short="", owed=["bench"]),
        dict(room="Court", verdict="clear", short="2 m of wall used", owed=["judge's chair"]), dict(room="Inn", verdict="clear", short="", owed=[]))))
    monkeypatch.setattr(F.Path, "home", staticmethod(lambda: tmp_path))
    assert F.its_own("town", ["Seat", "Pit", "Court", "Inn", "New"]) == ["Seat", "Court"]


def test_a_list_short_of_amounts_alone_is_made_up_by_the_command(town, tmp_path, monkeypatch, capsys):
    """Its author wrote what the room is known by; metres of wall are the command's to find."""
    from tools.places.placing import carried, enough, topup
    src = tmp_path / "rooms"
    for r in ("Home", "Shop"):
        (src / r).mkdir(parents=True)
        (src / r / "room.json").write_text("{}")
        (src / r / "furnish.json").write_text(json.dumps({"things": []}))
    goals(tmp_path, Home=SHORT, Shop=SHORT)
    monkeypatch.setattr(N, "stale_table", lambda _s: "")
    monkeypatch.setattr(N, "brief", lambda _p, r, *_a: tmp_path / f"{r}.md")
    monkeypatch.setattr(N, "tool", lambda *_a, **_k: 0)
    monkeypatch.setattr(enough, "of", lambda _p, _s, names: {r: ["6.0 m of wall used"] for r in names})
    monkeypatch.setattr(enough, "made_up", lambda _p, _s, names: [r for r in names if r == "Home"])
    added = []
    monkeypatch.setattr(topup, "main", lambda _p, _s, names: added.extend(names))
    monkeypatch.setattr(N, "due", lambda _a: ([], []))
    monkeypatch.setattr(carried, "unready", lambda *_a: {})
    a = asked(tmp_path, src=src, kit=["Home", "Shop"], own=[])
    assert N.do_lists(a) and "add what is told above to 1 lists: Shop" in capsys.readouterr().out and not added
    a = asked(tmp_path, src=src, kit=["Home"], own=[])
    assert N.do_lists(a) == 0 and added == ["Home"] and "ARE ADDED TO" in capsys.readouterr().out
    assert N.do_lists(a) == 0 and added == ["Home"]          # as the command wrote it: not asked again


def test_a_second_write_puts_down_only_what_the_first_did_not():
    """A list changed in six rows wrote the other fifteen spaces' things again and stopped at the first that stood already."""
    def row(i, x):
        return dict(id=i, base="b", pos=[x, 0, 0], rot=[0, 0, 0], scale=1.0)

    def add(i, x):
        return dict(op="ref.add", ref=row(i, x))

    def out(i):
        return dict(op="ref.remove", id=i)
    stands = {i: row(i, 1) for i in ("A", "OLD", "MOVED", "TURNED")}
    strokes = [out("GONE"), add("A", 1), out("OLD"), add("NEW", 2), add("MOVED", 9), out("TURNED"), add("TURNED", 5)]
    assert N.still_to_do(strokes, stands) == [out("OLD"), add("NEW", 2), out("TURNED"), add("TURNED", 5)]


def test_things_of_a_furnished_room_are_placed_by_that_step_alone_and_the_room_whole_only_on_his_words(town, tmp_path, monkeypatch, capsys):
    a = asked(tmp_path, things="bench-1", rooms="Home", open=["Home"])
    assert [s.name for s in N.steps_of(a) if s.cmd] == ["place", "check"]
    a = asked(tmp_path, things="stall", spaces=["quay"], open_spaces=["quay"])
    assert [s.name for s in N.steps_of(a) if s.cmd] == ["streets", "check"]
    monkeypatch.setattr("tools.places.placing.asked.furnished", lambda p: {"Home"})
    monkeypatch.setattr("tools.places.placing.asked.dressed", lambda p: set())
    monkeypatch.setattr(N, "rooms_of", lambda *a: ([], ["Home"]))
    monkeypatch.setattr(N, "spaces_listed", lambda p: [])
    for more in ([], ["--again", "--write", "the tool is better now"]):
        with pytest.raises(SystemExit):
            N.main(["town", "--rooms", "Home", *more])
        assert "furnished already" in capsys.readouterr().err
