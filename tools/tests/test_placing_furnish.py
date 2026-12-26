"""What a room's fill lays on its furniture (tools/places/placing: lay.py's surfaces, furnish.py's goods) and what the
rooms run says of its pictures (rooms.py), on made-up pieces."""
import json
from pathlib import Path

import numpy as np
import pytest

from tools.places.placing import furnish, lay, rooms
from tools.places.placing.body import Body
from tools.tests.placing_kit import box as box6

PLACING = Path(furnish.__file__).parent


def box(a, b):
    return box6(*a, *b)


def table(w=1.2, d=0.8, edge=0.0):
    """A table of planks with a joint between them, its long edges `edge` proud of the planks."""
    planks = [box((-w / 2, y, 0.7), (w / 2, y + d / 4 - 0.004, 0.75)) for y in np.arange(4) * d / 4 - d / 2]
    rims = [box((-w / 2, s * d / 2 - 0.03, 0.7), (w / 2, s * d / 2 + 0.03, 0.75 + edge)) for s in (-1, 1)] if edge else []
    return Body.measure("table", np.concatenate([*planks, *rims, box((-0.05, -0.05, 0.0), (0.05, 0.05, 0.7))]))


def rects(got, shapes):
    out = []
    for key, (x, y, _z, yaw) in got:
        f = lay.Form(shapes[key], yaw)
        out.append((x + f.lo[0] * lay.CELL, y + f.lo[1] * lay.CELL, x + (f.lo[0] + f.mask.shape[0]) * lay.CELL, y + (f.lo[1] + f.mask.shape[1]) * lay.CELL))
    return out


@pytest.mark.parametrize("edge", [0.0, 0.03])
def test_what_is_wanted_on_a_table_finds_the_free_place_nearest(edge):
    g = lay.boards(table(edge=edge))[-1]
    assert abs(g.z - 0.75) < 0.004                      # the planks are the board, not the edge round them
    cup, dish = Body.box("cup", 0.1, 0.1, 0.12), Body.box("dish", 0.3, 0.3, 0.05)
    shapes = {"cup": cup, "dish": dish}
    got = lay.strew(g, [], ["t"], 0, wants=[([("dish", dish)], (0.0, 0.0), 0.0), ([("cup", cup)], (0.0, 0.0), 0.0)])
    assert [k for k, _ in got] == ["dish", "cup"]        # both wanted at one point: the second stands beside the first
    a, b = rects(got, shapes)
    assert a[2] <= b[0] + 0.011 or b[2] <= a[0] + 0.011 or a[3] <= b[1] + 0.011 or b[3] <= a[1] + 0.011
    assert np.hypot(*got[1][1][:2]) < 0.35
    assert all(abs(p[2] - 0.751) < 0.014 for _k, p in got)


def test_a_top_is_filled_where_there_is_room_and_no_thicker_than_said():
    shapes = {k: Body.box(k, s, s, 0.1) for k, s in (("a", 0.12), ("b", 0.16), ("c", 0.2))}
    few = lay.strew(lay.boards(table())[-1], list(shapes.items()), ["t"], 4, cover=0.6)
    full = lay.strew(lay.boards(table())[-1], list(shapes.items()), ["t"], 60, cover=0.4)
    assert len(few) == 4 and len(full) > 10
    area = sum((c - a) * (d - b) for a, b, c, d in rects(full, {k: Body.box(k, *shapes[k].hi[:2] * 2, 0.1) for k in shapes}))
    assert area < 0.4 * 0.96 * 2.2
    assert len({k for k, _ in few}) > 1                 # never one thing over and over
    assert all(k != j for (k, _), (j, _) in zip(full, full[1:]))


def test_a_top_built_into_the_room_is_read_as_a_surface():
    def cast(o, way, most):
        o = np.asarray(o)
        if way[2] > 0:
            return np.full(len(o), most)
        on = (np.abs(o[:, 0] - 5) < 0.5) & (np.abs(o[:, 1] - 3) < 0.2)         # a sill a metre long, half of what was drawn
        return np.where(on, o[:, 2] - 1.0, most)
    g = lay.Ground.built(cast, (5, 3, 1.0), np.array([1.0, 0]), np.array([0, 1.0]), (1, 1, 0.4, 0.4))
    b = Body.box("jar", 0.2, 0.2, 0.3)
    got = lay.strew(g, [("jar", b)], ["s"], 9, cover=0.9)
    assert 2 <= len(got) <= 5
    assert all(abs(x) < 0.41 and abs(y) < 0.11 and abs(z - 1.001) < 0.002 for _k, (x, y, z, _yaw) in got)


def test_a_heap_takes_another_thing_where_one_has_no_room():
    crate = Body.measure("crate", np.concatenate([box((-0.2, -0.2, 0), (0.2, 0.2, 0.02)), *(box(a, b) for a, b in (
        ((-0.2, -0.2, 0), (-0.18, 0.2, 0.3)), ((0.18, -0.2, 0), (0.2, 0.2, 0.3)), ((-0.2, -0.2, 0), (0.2, -0.18, 0.3)), ((-0.2, 0.18, 0), (0.2, 0.2, 0.3))))]))
    got = lay.heap(lay.vessel(crate), [("pole", Body.box("pole", 0.9, 0.05, 0.05)), ("egg", Body.box("egg", 0.1, 0.1, 0.1))], ["h"], 4)
    assert [k for k, _ in got] == ["egg"] * 4


# What a player expects to pick up is the game's own item. These are ours because nobody holds them and each is fixed or part of the work place:
# a bakery's tools on its board, and lights.
FIXED = {"CandleDish", "DoughBoard", "RollingPin", "BreadPeel", "LoafTin", "LeafTray", "BreadBasket", "BreadBasketLinen"}
TAKEN = ("bowl", "cup", "jug", "bottle", "plate", "pot", "pin", "tin", "peel", "tray", "dish", "board", "scoop", "besom", "pail", "roundbasket", "breadbasket")


def test_no_loose_thing_of_ours_is_laid_as_goods():
    said = " ".join((PLACING / f).read_text() for f in ("goods.json", "palettes.json", "trades.json", "palettes_outdoors.json"))
    ours = {w.split('"')[0] for w in said.split('ware:')[1:]}
    bad = {w for w in ours if w.lower().endswith(TAKEN) and not w.endswith("Cupboard")} - FIXED
    assert not bad, f"swap for the game's own items: {sorted(bad)}"


def test_a_plugins_name_may_have_blanks_in_it(monkeypatch):
    from tools.places.placing import furnish
    from tools.places.placing.furnish import asked_for
    monkeypatch.setattr(furnish, "size", lambda base: (.1, .1, .1))      # a test reads no game's shape
    rows = [dict(id="g", role="goods", items=["Black", "Marsh", "North.esp:03E3E4", "Skyrim.esm:0B9BCC"])]
    named, odd = asked_for(rows)
    assert (named, odd) == ({"g items": ["Black Marsh North.esp:03E3E4", "Skyrim.esm:0B9BCC"]}, [])


def test_a_net_or_a_fish_basket_holds_the_catch_and_nothing_baked_or_cooked():
    own = json.loads((Path(furnish.__file__).parent / "goods.json").read_text())["own"]
    for word in ("net basket", "fish basket", "eel net"):
        assert furnish.basket_of(word, own) == {"store": ["raw fish"]}, word
    for word in ("deep basket", "wicker basket", "cabinet"):
        assert furnish.basket_of(word, own) == own["baskets"], word


def test_goods_name_only_roles_and_amounts_there_are():
    g = json.loads((PLACING / "goods.json").read_text())
    p = json.loads((PLACING / "palettes.json").read_text())
    known = set(g["roles"]) | {r for q in p.values() for r in q.get("roles", {})}

    def words(x):
        return [x] if isinstance(x, str) else [] if isinstance(x, int) else [w for v in (x.values() if isinstance(x, dict) else x) for w in words(v)]
    lost = {w for part in (g["kinds"], g["own"], g["trades"]) for w in words(part)} - known
    assert lost <= {"trade shelf goods", "trade goods", "trade tools", "trade stock", "trade hung", "hung goods"}, lost
    assert all(set(a) == {"fill", "table", "least", "cover", "most", "metre"} for a in g["amounts"].values())


def test_a_room_is_done_again_only_when_what_it_follows_from_changed(tmp_path):
    a, b = tmp_path / "A", tmp_path / "B"
    for f in (a, b):
        f.mkdir()
        (f / "furnish.json").write_text("{}")
    last = {"A": dict(stamp=rooms.stamp(a), verdict="clear"), "B": dict(stamp=rooms.stamp(b), verdict="to mend")}
    assert rooms.due([a, b], last) == [b]                # a room sent back is tried again
    (a / "furnish.json").write_text("[]")
    assert rooms.due([a, b], last) == [a, b]
    last = {n: dict(last[n], stamp=rooms.stamp(tmp_path / n).split(".")[0] + ".older", verdict="clear") for n in last}
    assert rooms.due([a, b], last) == [a, b] and rooms.due([a, b], last, keep=True) == []      # a cure of the code leaves what is placed


def test_a_room_nothing_changed_for_is_passed_over_whatever_is_asked(tmp_path, monkeypatch):
    src, base = tmp_path / "src", tmp_path / "base"
    for n in "AB":
        (src / n).mkdir(parents=True)
        (base / n).mkdir(parents=True)
        (src / n / "furnish.json").write_text("{}")
        (base / n / "taken.json").write_text("{}")
    around, now = {"A": "1", "B": "1"}, {"A": ["a", "b", "c"], "B": ["d"]}
    monkeypatch.setattr(rooms.roomkey, "round_about", lambda _p, f: around[f.name])
    monkeypatch.setattr(rooms.roomkey, "laid", lambda _p, n: now[n])
    monkeypatch.setattr(rooms.gives, "of", lambda *_: [])
    folders = [src / "A", src / "B"]
    last = {n: dict(stamp=rooms.stamp(src / n, "town"), verdict=v, written=False) for n, v in (("A", "clear"), ("B", "to mend"))}

    def names(**k):
        return [f.name for f in rooms.due(folders, last, place="town", base=base, **k)]
    assert names() == names(again=True) == names(keep=True) == names(again=True, keep=True) == []
    around["A"] = "2"                                   # its shell, its people or the code changed
    assert names() == names(again=True, keep=True) == ["A"] and names(keep=True) == []
    around["A"] = "1"
    (base / "A" / "laid.json").write_text('["a", "b", "z"]')
    assert names() == ["A"]                             # its strokes were made against other rows than stand there
    last["A"]["written"] = True
    assert names() == []                                # a hand moved one since: left as it put it
    now["A"] = []
    assert names() == ["A"]                             # written into another checkout, not this one
    now["A"], last["A"]["stamp"] = ["a", "b", "z"], last["A"]["stamp"].rpartition(".")[0]
    assert names() == []                                # placed before the rest was told: good for what its stamp says
    last["B"]["verdict"] = "broke"
    assert names() == ["B"]
    (base / "A" / "taken.json").unlink()
    assert names() == ["A", "B"]


def test_a_caption_says_what_the_picture_shows_and_no_more():
    seen = [rooms.counted(dict(shown=["bed", "table", "table~0.0.1", "goods.2"]), ["table~0.0.1", "goods.2", "goods.3"])]
    title, note = rooms.caption("gideon", dict(title="The guide's lodge"), "Lodge1", seen)
    assert seen == [dict(pieces=2, loose=2)] and title == "The guide's lodge, Gideon"
    assert note == "View 1 shows 2 pieces of furniture and stores and 2 loose things."


def test_a_room_furnished_from_another_export_is_refused():
    his = dict(arrival=[0, 0, 0, 0], reserves=[dict(id="berth-1", role="berth", position=[1, 2, 0, 0]), dict(role="light", position=[9, 9, 2, 0])])
    assert furnish.moved_room(his, dict(arrival=[0, 0, 0, 0], reserves=[dict(role="berth", position=[1.01, 2, 0, 0])])) == []
    assert furnish.moved_room(his, dict(arrival=[0, 0, 0, 0], reserves=[dict(role="berth", position=[1.5, 2, 0.4, 0])])) == ["berth-1"]


def test_a_still_with_a_stand_in_is_no_still(tmp_path, monkeypatch):
    said = json.dumps(dict(ok=True, png=str(tmp_path / "a.png"), census=dict(stand_in=1, failed=[dict(model="Argonia/X/Bench.nif", refs=1, why="not read")])), indent=1)
    monkeypatch.setattr(rooms, "_look", lambda *a: said)
    old = tmp_path / "view1.jpg"
    old.write_bytes(b"last run's")
    assert rooms.shoot("p", "R", dict(eye=[0, 0, 0], to=[1, 0, 0]), old) == (None, ["Bench.nif: not read"])
    assert not old.exists()
    assert rooms.not_real(json.dumps(dict(census=dict(stand_in=0, failed=[])))) == []


def test_a_carvers_shop_sells_carvings_and_works_with_chisels():
    from tools.places.placing import household
    own = household.cast(dict(what="carvers' yard stone-carver and trader in the carvers' yard trader-general", race="Argonian", wealth=2))
    pots = household.cast(dict(what="trader-general", race="Argonian", wealth=2))["trade goods"]
    assert not set(own["trade goods"]) & set(pots) and own["trade tools"]


STORY = json.loads((PLACING / "story.json").read_text())


def test_what_the_builders_words_name_is_what_lies_there():
    from tools.places.placing.furnish import told
    got, none = told("harness laid open for mending: two knives, a boot, brass buckles in a dish", STORY, {"plate": ["a"], "bowl": ["b"]})
    assert got == [STORY["things"]["harness"], STORY["things"]["knife"], STORY["things"]["boot"], ["plate", "bowl"]] and none == ["buckle"]
    assert told("what is left of the week", STORY, {}) == ([], [])


def test_a_thing_whose_role_the_palette_lacks_is_said_to_be_lacking():
    from tools.places.placing.furnish import told
    assert told("a herb", STORY, {}) == ([], ["herb"]) and told("a herb", STORY, {"herbs": "Skyrim.esm:034D2D"}) == ([["herbs"]], [])
    assert told("a rope", STORY, {}) == ([["Skyrim.esm:0800E4"]], [])        # nobody holds a loose rope: strips of leather lie there


def test_the_story_table_says_a_word_once_and_no_piece_of_ours():
    assert not set(STORY["things"]) & set(STORY["none"])
    assert not [b for q in STORY["things"].values() for b in q if b.startswith(("ware:", "ArgoniaOwn"))]


def test_a_spot_its_builder_stood_a_table_on_is_no_station():
    from types import SimpleNamespace

    from tools.places.placing.validate import furnished_over
    table = SimpleNamespace(box=lambda: (np.array([-1.0, -1.0, 0.0]), np.array([1.0, 1.0, .8])))
    marks = {"central": [.2, .2, 0.0], "work": [3.0, 0.0, 0.0], "arrival": [0.0, 0.0, 0.0], "loft": [0.0, 0.0, 3.4]}
    assert furnished_over(marks, [table]) == ["central"]


def test_a_room_its_builder_furnished_keeps_its_stairs_and_reserves_and_drops_the_shells_first_spots():
    from tools.places.placing.scene import as_furnished
    rec = {"shell": "A", "reserves": [1], "checks": {"copy": [0, 0, 0]}, "objects": {"desk": [0] * 6}, "routes": {"copy": [[0, 0, 0]], "rise0": [[1, 1, 0]]}}
    assert as_furnished(rec) == {"shell": "A", "reserves": [1], "checks": {}, "routes": {"rise0": [[1, 1, 0]]}} and rec["checks"]


def test_a_bed_a_hand_stood_before_the_room_was_furnished_gives_way():
    from tools.places.placing.household import stand_ins
    rows = [{"id": "gideon.LOOK001BQPLACE"}, {"id": "gideon.LAY0", "layout": "BathInn"}, {"id": "LAY9"}, {"id": "gideon.7S48", "kit": {}}, {"id": "gideon.QST1"}]
    assert stand_ins("gideon", "BathInn", rows) == ["gideon.LOOK001BQPLACE", "LAY9"]
    assert stand_ins("gideon", "BathInn", rows, dict(bed="gideon.LOOK001BQPLACE")) == ["LAY9"]        # the bed a sentence is slept off in


def test_a_view_pressed_against_a_shelf_or_filled_by_one_piece_is_no_view_of_the_room():
    from tools.places.placing.picture import open_view
    far, who = np.full(900, 4.0), np.full(900, -1)
    assert open_view(far, who)
    near, one = far.copy(), who.copy()
    near[:40], one[:400] = 0.6, 3
    assert not open_view(near, who) and not open_view(far, one)


def test_a_great_room_is_seen_from_its_door_and_then_where_most_of_the_rest_shows():
    from types import SimpleNamespace

    from tools.places.placing.picture import of_a_great_room
    far = np.full(90, 4.0)
    sees = {4.0: (far, np.full(90, -1)), 0.8: (far, np.repeat([0, -1], [20, 70])), 3.0: (far, np.repeat([0, 1, -1], [20, 20, 50])), 2.0: (np.full(90, .4), np.repeat([1, -1], [9, 81]))}
    pic = SimpleNamespace(names=["shelf", "case"], frame=lambda eye, to: sees[abs(float(eye[1]))])
    said = {"arrival": [0, -3.5, 0, 0], "views": {"Back": [[-1, .8, 1.6], [0, -4.5, 1.7], 19], "Pressed": [[4, 2, 1.6], [6, 2, 1.7], 19],
                                                 "Nave": [[0, -4, 1.6], [0, 2.7, 1.9], 17], "Study": [[-6, 3, 1.6], [-6, 0, 1.6], 19]}}
    got = of_a_great_room(pic, said, {"shelf": 1.0, "case": 1.0})
    assert [float(e[1]) for e, _t in got] == [-4.0, 3.0]
    assert of_a_great_room(pic, {"views": {}}, {}) == []


def test_a_temples_chair_is_the_fine_one_and_a_poor_homes_is_not():
    from tools.places.placing import table as shapes
    assert shapes.fine("imperial poor", "temple")["chair"] == "Skyrim.esm:021375" == shapes.fine("well-off town")["chair"]
    assert "chair" not in shapes.fine("imperial poor", "home") and "chair" not in shapes.fine("reed lodge", "hall")


def test_a_selling_top_is_set_out_along_its_whole_length():
    """FruitReturn's eight metres of counter held six jars: a stall has some of every kind all along it, as many to a metre as Skyrim's."""
    import numpy as np

    from tools.places.placing import lay
    from tools.places.placing.body import Body
    top = np.array([[-4.0, -0.3], [4.0, 0.3]])
    g = lay.Ground.built(lambda o, d, most=30.0: np.full(len(o), 0.08 if d[2] < 0 else most), [0, 0, 0.9], np.array([1.0, 0]), np.array([0, 1.0]), (4, 4, 0.3, 0.3))
    items = [(b, Body.box(b, w, w, h)) for b, w, h in (("apple", 0.08, 0.08), ("green apple", 0.08, 0.08), ("gourd", 0.2, 0.16), ("root", 0.3, 0.12))]
    bowl = [("bowl", Body.box("bowl", 0.32, 0.32, 0.1))]
    got = lay.show(g, items, bowl, ["t"], 5.0)
    x = np.sort([p[0] for _, p, _ in got])
    assert 30 <= len(got) <= 70 and np.diff([top[0, 0], *x, top[1, 0]]).max() < 0.9
    assert {b for b, *_ in got} == {q[0] for q in (*items, *bowl)}
    assert all(got[i][2] is None for *_, i in got if i is not None) and any(got[i][0] == bowl[0][0] for *_, i in got if i is not None)
    assert len(lay.show(g, items, bowl, ["u"], 2.3)) < len(got)


def test_a_trade_with_goods_of_its_own_sells_no_supper():
    """The carvers' racks held cooked fish and wine bottles beside their amber figures."""
    from tools.places.placing.furnish import enough
    assert enough(3, True, ["trade goods"]) and not enough(2, True, ["trade goods"])
    assert not enough(3, True, ["shelf goods"]) and not enough(3, False, ["trade tools"])


def test_a_base_has_one_key_in_its_plugins_own_spelling():
    from tools.places.draft_bundle import one_spelling
    rows = {"ccBGSSSE037-Curios.esl:000D6C": 1, "ccbgssse037-curios.esl:000D6C": 2, "moonpath.esp:01ED1D": 3}
    assert one_spelling(rows) == {"ccBGSSSE037-Curios.esl:000D6C": 1, "moonpath.esp:01ED1D": 3}


def test_what_one_layout_laid_together_is_not_judged_by_its_boxes():
    from tools.places.check import _source_had
    stool, table = (dict(id=i, kind="furniture", space="R", pos=[0, 0, 0], layout="R") for i in "ab")
    assert _source_had(stool, table) and not _source_had(stool, dict(table, layout=None)) and not _source_had(stool, dict(table, layout="S"))


def test_a_thing_slides_only_as_far_as_its_own_wall_goes():
    import types

    from tools.places.placing.body import Body, Posed
    from tools.places.placing.geom import Rays
    from tools.places.placing.proposal import Placer
    chest = Body.box("chest", 1.0, 0.5, 0.6)
    room = types.SimpleNamespace(space=types.SimpleNamespace(fab_rays=Rays(np.asarray(box((-1.0, 0.3, 0.0), (1.2, 0.4, 3.0)), "f"))))
    ok = [Placer._same_wall(room, Posed(chest, (s, 0.0, 0.0)), (1.0, 0.0), s) for s in (0.0, 0.6, 0.84)]
    assert ok == [True, True, False]


def test_a_pot_on_a_fire_may_be_turned_about_its_flame_and_a_bed_by_a_candle_is_over_no_fire():
    record = dict(fires=[dict(kind="candle", at=[0.1, 0, 1]), dict(kind="hearth", at=[3.0, 2.0, 0])])
    assert furnish._over_fire(record, 0.0, 0.0) is None
    assert furnish._over_fire(record, 3.1, 2.0)["kind"] == "hearth"


def test_a_room_waits_only_for_a_bed_and_the_work_place_its_builder_must_have():
    assert furnish.needed(dict(role="bed")) and furnish.needed(dict(role="station", must=True))
    assert not furnish.needed(dict(role="station")) and not furnish.needed(dict(role="container", must=True))


def test_a_view_that_shows_nothing_placed_is_never_drawn():
    """Tsonac's bank walk went to the gallery with two views said to show nothing."""
    a, b, c = (dict(eye=[k, 0, 0], to=[k, 1, 0], shown=s) for k, s in ((0, []), (1, ["jar", "rack"]), (2, ["jar", "rack", "net"])))
    assert rooms.best_of([a, b, c, dict(eye=[3, 0, 0], to=[3, 1, 0], shown=["bench"])], 2)[0] == c
    assert [q["eye"][0] for q in rooms.best_of([a, b, c, dict(eye=[3, 0, 0], to=[3, 1, 0], shown=["bench"])], 2)] == [2, 3]
    assert rooms.best_of([a], 2) == []


def test_a_deep_counter_is_set_out_in_two_rows():
    """The Lower Market's fish stall: a row of cuts down the middle of a stone slab, bare before and behind it."""
    import numpy as np

    from tools.places.placing import lay
    from tools.places.placing.body import Body
    g = lay.Ground.built(lambda o, d, most=30.0: np.full(len(o), 0.08 if d[2] < 0 else most), [0, 0, 0.9], np.array([1.0, 0]), np.array([0, 1.0]), (1.2, 1.2, 0.45, 0.45))
    got = lay.show(g, [("cut", Body.box("cut", 0.13, 0.13, 0.03)), ("fish", Body.box("fish", 0.6, 0.2, 0.09))], [("tray", Body.box("tray", 0.45, 0.35, 0.09))], ["m"], 9.1)
    y = [p[1] for _, p, into in got if into is None]
    assert min(y) < -0.12 and max(y) > 0.12
    cuts = [into for key, _, into in got if key == "cut"]
    assert cuts and sum(into is not None and got[into][0] == "tray" for into in cuts) > len(cuts) / 2


def test_a_stall_has_things_hung_from_it_and_stock_round_it():
    record = dict(reserves=[dict(id="counter-fish", position=[2.0, 3.0, 0.0, 0.0], extent=[2.5, 0.6, 0.87])])
    his = [dict(id="fish-goods", role="goods", goods="for sale", put={"on": "counter-fish"}, why="the night's catch"),
           dict(id="fish-hang", role="dressing", piece="hanging fish", put={"over": "counter-fish", "where": [0.15, 0.4]}),
           dict(id="barrel", role="store", piece="crate", put={"at": "counter-fish"}), dict(id="net", role="store", piece="crate", put={"at": "barrel"})]
    got = furnish.stall_rows(dict(things=his), record, {k: {} for k in ("hanging fish", "wide basket", "crate")})
    hung, stock = [r for r in got if "over" in r["put"]], [r for r in got if "at" in r["put"]]
    assert len(hung) == 2 and len(stock) == 4                                    # with his own, three hung and six on the ground
    assert all(abs(r["put"]["where"][0] - 0.15) > 0.14 and r["piece"] == "hanging fish" for r in hung)
    assert not furnish.stall_rows(dict(things=[dict(his[0], goods="household")]), record, {"crate": {}})


def test_a_selling_top_reaches_its_slabs_own_edge_and_its_underside_is_no_shelf():
    """The Lower Market's slab is 2.9 by 0.78 m and 0.13 thick; its box said 2.5 by 0.6, and half its goods were asked to lie on its underside."""
    import types

    import numpy as np

    from tools.places.placing.geom import Rays
    from tools.tests.placing_kit import box
    world = Rays(np.concatenate([np.asarray(box(-1.45, -0.2, 0.74, 1.45, 0.58, 0.87)), np.asarray(box(-4, -4, -0.1, 4, 4, 0.0))]).reshape(-1, 3, 3).astype("f4"))
    room = types.SimpleNamespace(part=lambda _n: dict(at=[0.0, 0.0, 0.0], turn=0.0, extent=[2.5, 0.6, 0.87]),
                                 world=types.SimpleNamespace(cast=lambda o, d, most=30.0: world.cast(o, d, most)[0]))
    from tools.places.placing.body import Body
    much = dict(metre=9.1, table=20, least=8, cover=0.6)
    got = furnish.spread(room, "counter", much, "t", [("cut", Body.box("cut", 0.13, 0.13, 0.03))], None, [("tray", Body.box("tray", 0.45, 0.33, 0.09))])
    tops = [p for _, p, slide, into in got if into is None]
    assert {round(p[2], 2) for p in tops} == {0.87}
    assert max(p[0] for p in tops) > 1.0 and min(p[0] for p in tops) < -1.0 and max(p[1] for p in tops) > 0.3
    # a board the kit built into a wall says its own height, not the floor's
    room.part = lambda _n: dict(role="top", at=[0.0, 0.0, 0.87], turn=0.0, extent=[2.5, 0.6, 0.7])
    assert {round(p[2], 2) for _, p, _, _ in furnish.spread(room, "board", much, "t", [("cut", Body.box("cut", 0.13, 0.13, 0.03))])} == {0.87}


def test_every_chest_whose_lid_opens_is_known_by_the_words_its_proof_reads():
    from tools.places.placing import table
    assert table.lidded("small chest ware:OakChestSmallStore") and table.lidded("strongbox TreasLockbox01")
    assert not table.lidded("store barrel ware:OakBarrelStore") and not table.lidded("chest of drawers UpperChestofDrawers01")


def test_a_place_that_sells_is_seen_as_a_buyer_sees_it():
    wide = dict(eye=[0, 0, 0], to=[0, 1, 0], shown=["a", "b", "c", "d"])
    stall = dict(eye=[1, 0, 0], to=[1, 1, 0], shown=["a", "e"], sells=True)
    assert rooms.best_of([wide, stall], 1) == [stall] and rooms.best_of([wide, stall], 2) == [wide, stall]


def test_a_room_owed_a_locked_chest_gets_the_citys_own_where_its_builder_stood_none(tmp_path, monkeypatch):
    from types import SimpleNamespace as N

    from tools.places.placing import gives
    monkeypatch.setattr(gives, "of", lambda place, room: [{"kind": "treasure", "what": "a locked chest of coin"}])
    for n, things in (("A", [dict(id="c", piece="reed painted chest", role="container"), dict(id="b", piece="store barrel", role="container")]), ("B", [])):
        (tmp_path / n).mkdir()
        (tmp_path / n / "furnish.json").write_text(json.dumps(dict(things=things)))
    table = {"reed painted chest": {}, "store barrel": {}}
    barrel, chest_ = dict(id="b", piece="store barrel", role="container"), dict(id="c", piece="reed painted chest", role="container")
    assert gives.wanted("p", "B", tmp_path / "B", [barrel], table) == "reed painted chest"      # a barrel is no locked chest
    assert gives.wanted("p", "A", tmp_path / "A", [chest_], table) is None
    piece = dict(kind="container", size=[1.0, 0.5, 0.5], front="-y", middle=[0, 0], layers=[dict(z=[0, 0.5], outlines=[[[-0.5, -0.25], [0.5, -0.25], [0.5, 0.25], [-0.5, 0.25]]])])

    def thing(i, x, y, kind="container"):
        return N(id=i, on=None, pose=[x, y, 0.0, 0.0], piece=dict(piece, kind=kind), world=lambda p, x=x, y=y: np.array(p, float) + [x, y], middle=lambda x=x, y=y: np.array([x, y]))

    class Room:
        parts = {"zone:A": {}}
        record = dict(walls=[])
        things = {"bed": thing("bed", 0.0, 0.0, "bed")}

        def put(self, row):         # the south wall alone has places, along which it stands at 0 to 5 m
            if row["put"]["against"] != "s":
                raise ValueError("no wall")
            t = self.things["give-chest"] = thing("give-chest", 5 * row["put"]["along"], 0.0)
            return t
    got = gives.chest(Room(), [], "reed painted chest", dict(what="coin"))
    assert got["put"]["along"] == 0.35 and got["places"][0][0] == 2.5        # nearest the bed, clear of it and its floor


def test_no_hanging_or_rug_is_in_more_than_a_sixth_of_a_citys_rooms(tmp_path):
    things = [dict(id="h", piece="small hanging"), dict(id="r", piece="small rug"), dict(id="b", piece="narrow bed")]
    for n in range(30):
        (tmp_path / f"R{n}").mkdir()
        (tmp_path / f"R{n}" / "furnish.json").write_text(json.dumps(dict(things=things)))
    got = [furnish.shared_out(things, f"R{n}", tmp_path / f"R{n}", "saxhleel" if n % 2 else "", 1 + n % 4) for n in range(30)]
    for w in ("small hanging", "small rug"):
        assert sum(any(r["piece"] == w for r in g) for g in got) == 5
    assert all(any(r["piece"] == "narrow bed" for r in g) for g in got)                 # what a room is used with is nobody's to share out
    words = json.loads((PLACING / "words.json").read_text())["pieces"]
    assert all(q is None or q in words for w in words.values() for of in (w.get("else") or {}).values() for q in of)
    few = [furnish.shared_out(things[:1], "R0", tmp_path / "R0", "", 2)]
    assert len(few[0]) <= 1


def test_what_may_be_left_out_gives_way_to_a_work_place():
    from tools.places.placing import furnish
    rows = [{"id": "coal-goods", "role": "goods"}, {"id": "bench", "role": "station", "must": True}]
    said = {"anvil": "nobody has the 0.91 m to stand at it (-y: coal-goods)", "forge": "nobody has the 0.91 m to stand at it (-y: bench)"}
    assert furnish.stood_in_the_way(said, rows) == {"coal-goods": "anvil"}
    chair = [*rows, {"id": "chair", "role": "seat", "put": {"at": "coal-goods", "side": "front"}}]        # what others stand by stays
    assert furnish.stood_in_the_way(said, chair) == {}
    # a table written in after the builder's own check gives way to his chest, and his shelf never gives way to it
    rows = [{"id": "chest", "role": "container", "must": True, "pose": [0]}, {"id": "shelf", "role": "store", "pose": [0]}, {"id": "late", "role": "table"}]
    assert furnish.stood_in_the_way({"chest": "nobody has the 0.91 m to stand at it (-y: late)"}, rows) == {"late": "chest"}
    assert furnish.stood_in_the_way({"late": "nobody has the 0.91 m to stand at it (-y: shelf)"}, rows) == {}
    seated = [*rows, {"id": "chair", "role": "seat", "put": {"at": "late"}}]
    assert furnish.stood_in_the_way({"chest": "nobody has the 0.91 m to stand at it (-y: late)"}, seated) == {}      # its chair would go with it


def test_a_jar_that_shuts_a_bed_in_is_left_out_with_what_stands_by_it():
    """The kit's check says "no way" and does not say what stands in it, so a whole room was held back by a jar."""
    from tools.places.placing import furnish
    rows = [{"id": "bed-b", "role": "bed", "put": {"against": "w1"}}, {"id": "jar-a", "role": "store", "put": {"against": "w3"}}, {"id": "jar-b", "role": "store", "put": {"at": "jar-a", "side": "left"}},
            {"id": "rack", "role": "store", "put": {"against": "w3"}}, {"id": "stool", "role": "seat", "put": {"at": "rack"}}, {"id": "far", "role": "store", "put": {"against": "w4"}}]
    posed = {"bed-b": [2, 1.5, 0], "jar-a": [1.1, 0, 0], "jar-b": [1.6, 0.2, 0], "rack": [2, 0, 0], "far": [9, 0, 0]}
    said = {"bed-b": "nobody can lie down in it (+x: no way; -x: the building)"}
    ask = lambda less: {} if "jar-a" in less else said
    assert furnish.shuts_in(said, rows, posed, ask) == {"jar-a": "bed-b", "jar-b": "bed-b"}        # the rack has a seat at it and stays
    assert furnish.shuts_in(said, rows, posed, lambda less: said) == {}                               # nothing goes where nothing opens the way
    assert furnish.shuts_in({"jar-a": "nobody has the 0.91 m to stand at it (-y: no way)"}, rows, posed, ask) == {}


def test_what_stands_before_a_seat_that_must_be_there_goes_and_not_the_seat():
    from tools.places.placing import furnish
    rows = [dict(id="chair", role="seat", must=True), dict(id="desk", role="table", must=True), dict(id="table", role="table"), dict(id="table-holds", role="goods", put={"on": "table"})]
    said = {"chair": "nobody can sit on it (+y: table)"}
    assert furnish.shuts_in(said, rows, {}, lambda less: said) == {"table": "chair", "table-holds": "chair"}
    assert furnish.shuts_in({"chair": "nobody can sit on it (+y: desk)"}, rows, {}, lambda less: said) == {}         # both must stand: the list is what is wrong


def test_a_shelf_of_pots_stays_one_of_pots_and_no_bottle_is_sold_off_the_floor(monkeypatch):
    from tools.places.placing import furnish
    monkeypatch.setattr(furnish, "size", lambda b: (0.2, 0.2, 0.8 if b == "tall" else 0.1))
    sold = ["tall", *"abcdefgh"]
    assert set(furnish.wares({"id": "s", "put": {"on": "shelf"}}, sold, [])) == set(sold)
    assert len(furnish.wares({"id": "s", "put": {"on": "shelf"}}, sold, ["pot", "jug"])) == furnish.OWN
    assert furnish.wares({"id": "s", "put": {"against": "s"}}, sold, []) == ["tall"]


def test_a_faction_s_room_shows_its_owner_on_the_tops_seen_first(monkeypatch):
    from types import SimpleNamespace as N

    from tools.places import serves, whose
    from tools.places.placing import furnish, gives
    monkeypatch.setattr(serves, "rows", lambda p: [{"room": "Hall", "whose": "o", "side": "front"}])
    monkeypatch.setattr(whose, "owners", lambda: {"o": {"signature": [
        {"what": "a ledger", "pieces": {"a": "S.esm:1"}}, {"what": "a wardrobe", "pieces": {"b": "S.esm:2"}},
        {"what": "bones", "side": "inner", "pieces": {"c": "S.esm:3"}}, {"what": "a purse", "pieces": {"d": "S.esm:4"}}]}})
    monkeypatch.setattr(furnish, "size", lambda b: (2.0, 1.0, 2.0) if b == "S.esm:2" else (0.3, 0.2, 0.1))

    def top(x, kind="table", lid=False):
        return N(piece=dict(kind=kind, tops=[1], lid=lid), pose=(x, 0, 0, 0), middle=lambda: (x, 0.0))
    room = N(record={"arrival": [0, 0, 0]}, things=dict(far=top(5), shelf=top(1, "shelf"), chest=top(0.5, lid=True), near=top(2)))
    got, owed = gives.signed("p", "Hall", room, [])
    assert got == {"near": [["S.esm:1"]], "far": [["S.esm:4"]]} and not owed
    assert gives.signed("p", "Other", room, []) == ({}, [])


def test_what_a_room_can_do_without_gives_way_to_what_it_cannot():
    from tools.places.placing.run import gives_way
    rows = {"bed": {}, "box": {"optional": True}, "desk": {}, "jar": {"optional": True}}
    assert gives_way({"bed": ["reach/box user 1", "reach/desk user 1"], "jar": ["reach/box user 1"]}, rows) == {
        "box": ["reach/box user 1"], "bed": ["reach/desk user 1"], "jar": ["reach/box user 1"]}


def test_an_urn_nobody_asked_for_that_cuts_a_way_is_left_out_and_the_room_is_done():
    from tools.places.placing.run import done_without
    cut, own = {"more-urn-7": ["reach/trestle user 1"], "desk": ["reach/chest user 1"]}, ["reach/trestle user 1", "reach/chest user 1"]
    assert done_without(cut, own, {"more-urn-7": {"optional": True}, "desk": {}}) == (
        {"more-urn-7": "it cuts a way the room's people walk: reach/trestle user 1"}, ["reach/chest user 1"])


def test_a_shelf_nobody_asked_for_behind_a_table_that_must_stand_goes_and_the_room_is_done():
    """Dibella's temple was sent back for three shelves its garland table shut in."""
    from tools.places.placing.run import done_without
    got = done_without({"garland-table": ["reach/low-shelf user 1", "reach/altar user 1"]}, ["reach/altar user 1", "reach/low-shelf user 1", "reach/urn user 1"],
                       {"low-shelf": {"optional": True}, "urn": {"optional": True}, "altar": {}, "garland-table": {}})
    assert got == ({"low-shelf": "nobody can come to it: garland-table is in the way", "urn": "nobody can come to it"}, ["reach/altar user 1"])


def test_a_word_of_ours_the_city_has_not_been_given_is_still_placed(monkeypatch):
    from tools.places.placing import furnish, table
    monkeypatch.setattr(table, "words", lambda: {"company banner": dict(base="B"), "rug": dict(base="R")})
    monkeypatch.setattr(table, "kept", lambda w, said: dict(said, measured=True))
    got = furnish.known({"rug": dict(kind="rug")}, [dict(id="a", piece="company banner"), dict(id="b", piece="rug"), dict(id="c", piece="unheard of"), dict(id="d", goods="tools")])
    assert got == {"rug": dict(kind="rug"), "company banner": dict(base="B", measured=True)}


def test_goods_on_a_thing_with_no_flat_top_are_said_back():
    from types import SimpleNamespace as N
    room = N(record={}, parts={}, things={"heap": N(piece=dict(kind="store", tops=[]))})
    _, _, odd = furnish.goods({"things": [{"id": "iron", "role": "goods", "goods": "stores", "put": {"on": "heap"}, "why": "."}]}, room, {})[:3]
    assert any("iron: 'heap' has no flat top" in q for q in odd)


def test_a_buildings_further_room_is_found_in_the_kits_index():
    from tools.places.placing import scene
    index = {"Nine.0.door": dict(shell="Nine"), "Nine.1.door": dict(shell="Nine.1")}
    assert scene.kit_row(index, "Nine_1")["shell"] == "Nine.1" and scene.kit_row(index, "Nine")["shell"] == "Nine"


def test_a_piece_modelled_off_its_middle_is_placed_by_its_middle():
    from types import SimpleNamespace
    # a rail whose model hangs 37 mm in front of its origin, turned a quarter: the kit's pose is the origin's
    t = SimpleNamespace(pose=[0.577, -0.9, 4.01, np.pi / 2], middle=lambda: np.array([0.577 + 0.037, -0.92]))
    assert np.allclose(furnish.stands_at(t), [0.614, -0.92, 4.01, 90.0])


def test_what_lies_on_a_shelf_may_be_where_its_shelf_may():
    """A shelf that takes the spot its builder kept for it: the jar on it, and what is in the jar, are no intruders there;
    a stool drawn up to it is."""
    from types import SimpleNamespace as N
    from tools.places.placing.proposal import Placer
    spot = N(id="kit:spot", key="spot", kind="access", yaw=0.0, centre=np.zeros(3), half=np.ones(3))
    space = N(kept=[spot], reserves=[dict(role="spot", kept=spot)])
    t = {i: N(id=i, raw=raw, takes=takes, parent=None) for i, raw, takes in (
        ("shelf", {}, ["spot"]), ("jar", {"on": "shelf"}, []), ("pip", {"on": "jar"}, []), ("stool", {"at": "shelf"}, []), ("crumb", {"on": "room"}, []))}
    me = Placer(space, t)
    assert [i for i in t if "kit:spot" in Placer._allow(me, t[i], N(on={}))] == ["shelf", "jar", "pip"]


def test_goods_are_asked_with_what_their_shelf_may_share():
    from types import SimpleNamespace as N
    from tools.places.placing import run
    asked = {}

    class P:
        things = {}

        def _allow(self, t, ctx):
            return {"kit:spot"}

        def check(self, t, p, ctx, on=None, floor=True, against=(), allow=()):
            asked[t.id] = set(allow)
    pose = N(world=lambda q: q, yaw=0.0)
    res = dict(things=[dict(id="shelf", pose=pose)], ctx=N(on={}, placed={}), placer=P())
    body = Body.box("jar", 0.1, 0.1, 0.1)
    run.lay_on(res, [dict(id="jar", on="shelf", laid=[0, 0, 1, 0])], {"jar": body}, {})
    assert asked == {"jar": {"kit:spot"}} and res["things"][1]["result"] == "PLACED"


def test_a_given_book_lies_on_a_desks_writing_board_not_on_its_pigeonholes():
    from types import SimpleNamespace as N
    from tools.places.placing import compose, gives
    boards = [N(name="writing", zone=np.array([[-0.7, -0.35], [0.7, 0.1]])), N(name="pigeonholes", zone=np.array([[-0.7, 0.1], [0.7, 0.34]]))]
    said = gives.laid(N(piece=dict(kind="table", tops=[{}])), "book")
    cls = next(c for c in vars(compose).values() if hasattr(c, "_ground"))
    me = N(out=[dict(id="desk", base="x")], said=[], _g={"desk": dict(boards=boards, vessel=None)})
    assert cls._ground(me, "desk", said["on"]) == [boards[0]]


def test_a_piers_cap_its_builder_left_free_is_no_shelf():
    from tools.places.placing.furnish import shelves_built
    assert shelves_built({}) and shelves_built({"left_free": [{"id": "open", "at": "zone:A"}]})
    assert not shelves_built({"left_free": [{"id": "caps", "at": "built", "why": "the piers' caps"}]})


def test_a_great_pot_stands_over_a_fire_or_not_at_all():
    from types import SimpleNamespace as N
    from tools.places.placing import furnish as F
    pot = N(piece=dict(kind="station", front="-y"), pose=[0.0, 0.0, 0.0, 0.0], on=None, id="pot", middle=lambda: np.array([0.0, 0.0]), way=lambda d: np.array([0.0, -1.0]))
    room = N(things={"pot": pot}, parts={}, world=None)
    said = dict(things=[dict(id="pot", piece="thorn great pot", role="store", put={"against": "n"}, why="the common pot")])
    assert F.things(dict(fires=[dict(kind="hearth", at=[4.0, 0.0])]), said, room, {"thorn great pot": "X.esp:000001"}) == []
    assert "no fire" in room.unhung["pot"]


def test_an_owner_whose_things_lie_on_no_table_is_said_never_passed_over(monkeypatch):
    from types import SimpleNamespace as N
    from tools.places import serves, whose
    from tools.places.placing import furnish as F, gives
    monkeypatch.setattr(serves, "rows", lambda place: [dict(room="Shed", whose="smugglers")])
    monkeypatch.setattr(whose, "owners", lambda: {"smugglers": {}})
    monkeypatch.setattr(whose, "signature", lambda of, side: [dict(pieces={"a": "X.esp:000001"})])
    monkeypatch.setattr(F, "_has_shape", lambda b: True)
    monkeypatch.setattr(F, "size", lambda b: (3.0, 2.0, 2.0))
    at, owed = gives.signed("p", "Shed", N(record={}, things={}), [])
    assert at == {} and len(owed) == 1 and "smugglers" in owed[0]


def test_a_shelf_built_into_the_wall_gets_what_a_shelf_that_deep_takes(monkeypatch):
    from types import SimpleNamespace as N
    from tools.places.placing import furnish as F
    wide, small, seen = "X.esp:00WIDE", "X.esp:0SMALL", {}
    monkeypatch.setattr(F, "size", lambda b: (0.38, 0.38, 0.43) if b == wide else (0.15, 0.15, 0.2))
    monkeypatch.setattr(F, "_body", lambda b: b)
    monkeypatch.setattr(F, "spread", lambda room, at, much, seed, items, *a: seen.setdefault(at, items) and [])
    table = json.loads((Path(F.__file__).parent / "goods.json").read_text())
    roles = {w: [wide] if w in ("work bowl", "meal pot") else [small] for k in table["kinds"].values() for of in k.values() if isinstance(of, list) for q in of for w in ([q] if isinstance(q, str) else q)}
    room = N(record={}, things={}, parts={"shelf-1": dict(size=[1.5, 0.32], extent=[1.5, 0.32, 1.6]), "counter-1": dict(size=[1.8, 0.7], extent=[1.8, 0.7, 0.98])})
    F.goods(dict(kind="works", things=[dict(id=f"on-{at}", role="goods", put={"on": at}, goods="kitchen", amount="full", why="supper") for at in room.parts]), room, roles)
    assert seen["shelf-1"] and all(b == small for b, _ in seen["shelf-1"])
    assert any(b == wide for b, _ in seen["counter-1"])


def test_a_front_room_never_shows_what_its_owner_hides(monkeypatch):
    from types import SimpleNamespace as N
    from tools.places import serves
    from tools.places.placing import furnish as F
    from tools.places.placing import gives
    roll = "Skyrim.esm:033761"
    monkeypatch.setattr(serves, "rows", lambda place: [dict(room="Shop", whose="house-cardruhn", side="front"), dict(room="Vault", whose="house-cardruhn", side="inner")])
    from tools.places import whose
    monkeypatch.setattr(whose, "owners", lambda: {"house-cardruhn": dict(signature=[dict(side="inner", pieces={"PaperRoll": roll}), dict(side="front", pieces={"Cup": "S:1"})])})
    assert gives.hidden("p", "Shop") == {roll} and gives.hidden("p", "Vault") == set()
    assert F.seen_there({"paper": [roll, "S:2"], "roll": roll, "cup": {"base": "S:1"}}, {roll}) == {"paper": ["S:2"], "cup": {"base": "S:1"}}
    # and none is chosen for a top there, whatever the builder's words speak of
    asked = {}
    monkeypatch.setattr(F, "size", lambda b: (0.1, 0.1, 0.1))
    monkeypatch.setattr(F, "_body", lambda b: b)
    monkeypatch.setattr(F, "spread", lambda room, at, much, seed, items, *a: asked.setdefault(at, items) and [])
    room = N(record={}, things={}, parts={"desk-top": dict(size=[1.5, 0.7], extent=[1.5, 0.7, 0.8])})
    F.goods(dict(kind="home", hidden={roll}, things=[dict(id="p", role="goods", put={"on": "desk-top"}, goods="papers", amount="full", why="papers, a scroll and a roll of paper")]), room, {})
    assert asked["desk-top"] and roll not in [b for b, _ in asked["desk-top"]]


def test_a_rooms_key_reads_what_lays_rooms_and_nothing_of_the_streets(monkeypatch, tmp_path):
    from tools.places.placing import roomkey, rooms
    got = roomkey.laid_by()
    assert {"body.py", "run.py", "solver.py", "walls.py", "fast.py", "validate.py", "sets.json", *rooms.CODE} <= set(got)
    assert not {"outdoors.py", "growth.py", "streets.py", "street_life.py", "draw.py", "picture.py", "sets_outdoors.json"} & set(got)
    for n, said in (("furnish.py", "from . import a, b\nHERE / 'x.json'\n"), ("a.py", "    from .c import q\n"), ("b.py", ""), ("c.py", ""), ("x.json", ""), ("new.py", ""), ("growth.py", "")):
        (tmp_path / n).write_text(said)
    monkeypatch.setattr(roomkey, "HERE", tmp_path)
    assert roomkey.laid_by() == ["a.py", "b.py", "c.py", "furnish.py", "x.json"]


def test_a_file_that_answers_as_before_moves_no_rooms_key(monkeypatch):
    from tools.places.placing import roomkey, rooms
    was, said = roomkey._code.__wrapped__(), rooms._code
    monkeypatch.setattr(rooms, "_code", lambda f: said(f) + (b"\nQ = 1\n" if f.name == "body.py" else b""))
    assert roomkey._code.__wrapped__() != was


def test_code_said_to_lay_the_same_rooms_answers_as_mains_does(monkeypatch, tmp_path):
    import subprocess

    from tools.places.placing import roomkey
    here = tmp_path / "places/placing"
    here.mkdir(parents=True)

    def git(*a):
        return subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, text=True).stdout.strip()
    (here / "furnish.py").write_text("from . import a, b\n")
    (here / "a.py").write_text("A = 1\n")
    (here / "b.py").write_text("B = 1\n")
    (here / "as_before.json").write_text("{}")
    git("init", "-q")
    git("add", ".")
    git("commit", "-qm", "main", "--no-verify")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    was = git("rev-parse", "HEAD:places/placing/a.py")
    (here / "a.py").write_text("A = 1  # sooner\n")
    (here / "b.py").write_text("B = 2\n")
    monkeypatch.setattr(roomkey, "HERE", here)
    monkeypatch.setattr(roomkey, "BESIDE", ())
    assert roomkey.same_rooms(["a.py"]) == 0 and roomkey.same_rooms(["gone.py"]) == 1
    assert json.loads((here / "as_before.json").read_text()) == {"a.py": [git("hash-object", str(here / "a.py")), was]}


def test_the_rim_of_a_boiling_pan_is_no_shelf():
    """Coldbrine's pan house: cups, garlic and ingots lay in the brine and along the fire trenches, taken for the room's own shelves."""
    from tools.places.placing.furnish import has_shelves
    assert has_shelves({"kind": "works"}) and has_shelves({"kind": "home", "shelves": True})
    assert not has_shelves({"kind": "works", "shelves": False}) and not has_shelves({"kind": "mine"})


def test_a_made_coffer_is_opened_from_its_front_and_nothing_is_over_its_lid():
    """Forty of Thorn's coffers stood where nobody could open them: their kit had measured them as stores."""
    row = dict(form="thorn:FurnitureThornCoffer", kind="store", size=[.692, .407, .463], middle=[0., -.012], front="-y")
    got = furnish.known({"thorn coffer": row, "thorn sack pile": dict(row, form="thorn:FurnitureThornSackPile")}, [])
    assert got["thorn coffer"]["kind"] == "container" and got["thorn coffer"]["lid"] == .407
    assert got["thorn coffer"]["use"][0]["stand"][1] < -.5
    assert got["thorn sack pile"]["kind"] == "store"


def test_a_stand_is_where_a_person_fits_on_ground_they_can_walk_about_on():
    """Skyrim's stands are its walking mesh's; ours are held to the same, so a hollow wall's inside judges no street."""
    import shapely as sh

    from tools.places.placing import street_life
    from tools.places.placing.geom import Rays

    def wall(x0, y0, x1, y1, h=3.0):
        a, b, c, d = [x0, y0, 0], [x1, y1, 0], [x1, y1, h], [x0, y0, h]
        return [[a, b, c], [a, c, d]]
    # a street 6 m wide and 12 long, and south of it a wall of two faces 1 m apart, closed at its ends
    t = np.array(wall(0, 0, 12, 0) + wall(0, -1, 12, -1) + wall(0, -1, 0, 0) + wall(12, -1, 12, 0) + wall(0, 6, 12, 6), "f")
    rays = Rays(t)
    at = street_life.walked(sh.box(0, -1, 12, 6), 0.0, rays, rays)
    assert len(at) and at[:, 1].min() > 0.3 and at[:, 1].max() < 5.7
    assert len(at) >= 15                                  # the whole street is stood on, two metres a step


def test_a_stair_is_stood_on_from_its_foot_to_its_head():
    """Thorn's Claims Stair climbs nineteen metres: at one height for all of it, over half its stands were in its steps or the air."""
    import shapely as sh

    from tools.places.placing import street_life
    from tools.places.placing.geom import Rays
    a, b, c, d = [0, 0, 0], [30, 0, 18], [30, 4, 18], [0, 4, 0]
    rays = Rays(np.array([[a, b, c], [a, c, d]], "f"))
    line = np.array([[0, 2, 0], [30, 2, 18]], float)
    at = street_life.walked(sh.box(0, 0, 30, 4), line, rays, rays)
    assert at[:, 2].max() > 15 and at[:, 2].min() < 3 and np.abs(at[:, 2] - at[:, 0] * 0.6).max() < 0.1


def test_a_road_through_open_country_is_left_out_of_the_goods_a_city_is_counted_by():
    from tools.places.placing import street_life
    got = street_life.country("gideon")
    assert "east 1" in got and "quayside 5" not in got and street_life.country("no such place") == set()


def test_what_a_hand_set_in_a_room_is_never_taken_by_its_next_placing(monkeypatch):
    """Dibellaseum's altar and shrine carried the room's own `layout`, were in no list, and went at its next placing."""
    from tools.places.placing import run
    rows = [dict(id=i, layout="Temple") for i in ("LAYD1BE11A5HR1NEPLACE", "town.LAY0302AC0879PLACE", "LAY0302AC0879PLACEL")]
    monkeypatch.setattr(run, "_rows", lambda *_a: rows)
    assert [r["id"] for r in run._old("town", "Temple", None, set(), "Temple")] == ["town.LAY0302AC0879PLACE", "LAY0302AC0879PLACEL"]


def test_a_seat_goes_with_its_table_wherever_the_table_is_stood():
    """A bank clerk's table was stood 2.84 m off, against a wall, and her chair left where it had been."""
    from types import SimpleNamespace

    from tools.places.placing import relations
    from tools.places.placing.proposal import with_it
    r = {"pose": [1.0, 0.0, 0.0, 0.0], "or": [[1.2, 0.0, 0.0, 0.0]], "with": ["t", [0.0, 0.0, 0.0, 180.0]], "along": [0.0, 1.0]}
    got = with_it(r, SimpleNamespace(at=np.array([5.0, 5.0, 0.0]), yaw=270.0))
    assert np.allclose(got["pose"], [5.0, 6.0, 0.0, 90.0]) and np.allclose(got["or"][0][:2], [5.0, 6.2]) and np.allclose(got["along"], [-1.0, 0.0])
    assert np.allclose(with_it(r, SimpleNamespace(at=np.zeros(3), yaw=180.0))["pose"], r["pose"])
    things, order, wrong = relations.compile_layout([dict(id="s", put_at=dict(pose=r["pose"], **{"with": r["with"]})), dict(id="t", put_at=dict(pose=[0, 0, 0, 180.0]))])
    assert not wrong and things["s"].needs == {"t"} and [getattr(q, "id", q) for q in order][0] == "t"


def test_a_thick_rug_lies_under_a_table():
    assert Body.box("rug", 2.0, 2.7, 0.049).flat and not Body.box("bench", 2.0, 0.4, 0.049).flat and not Body.box("table", 2.0, 1.0, 0.7).flat


def test_a_great_stair_is_walked_on_its_steps_from_its_one_height():
    import shapely as sh

    from tools.places.placing import street_life
    from tools.places.placing.geom import Rays
    from tools.tests.placing_kit import box
    # thirty steps of 0.6 m climbing 8.7 m, hollow over the land they stand on; the ground's one height is its middle's
    steps = np.concatenate([box(0, 0.6 * n, 0.3 * n - 0.2, 6, 0.6 * (n + 1), 0.3 * n) for n in range(30)] + [box(-5, -5, -3.2, 11, 23, -3.0)])
    at = street_life.walked(sh.box(0, 0, 6, 18), 4.4, Rays(steps), Rays(steps[:1]))
    want = 0.3 * np.floor(at[:, 1] / 0.6)
    assert len(at) > 15 and np.abs(at[:, 2] - want).max() < 0.02, at
    eye, to = np.array(street_life.look_along(at)) / 70
    assert np.linalg.norm(eye - to) > 14 and min(eye[2], to[2]) < 3 and max(eye[2], to[2]) > 7
