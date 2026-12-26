"""A pot is modelled hanging: it goes over its own fire on the frame it hangs from, or nowhere (hung.py)."""
import json

import numpy as np
import pytest

from tools.places.placing import hung
from tools.places.placing.geom import box

POT, KPOT = "Skyrim.esm:1010B3", "King of the Murkmire.esp:1AD601"
SPIT = "Skyrim.esm:1018E3"


class Shape:
    def __init__(self, lo, hi, legs):
        self.lo, self.hi = np.array(lo, float), np.array(hi, float)
        t = []
        for x, y in legs:
            a = [[x - .01, y, lo[2]], [x + .01, y, lo[2]], [x, y, hi[2]]]
            t.append(a)
        self.tris = np.array(t, float)


@pytest.fixture(autouse=True)
def shapes(monkeypatch):
    from tools.places.placing import furnish
    frame = Shape((-.6, -.4, 0), (.6, .4, 1.5), [(x, y) for x in (-.6, .6) for y in (-.4, .4)])
    monkeypatch.setattr(furnish, "_body", lambda base, lies=True: Shape((-.2, -.2, 0), (.2, .2, .7), [(-.2, 0), (.2, 0)]) if base in (POT, KPOT) else frame)
    hung._edges.cache_clear()
    yield
    hung._edges.cache_clear()


def room(back=None, floor=lambda x, y: 0.0):
    """The rays of a floor and, where asked, a wall across y = back."""
    def cast(o, d, most=30.0):
        o, d = np.asarray(o, float).reshape(-1, 3), np.asarray(d, float)
        t = np.full(len(o), most)
        if d[2] < -.99:
            t = np.minimum(t, [q[2] - floor(q[0], q[1]) for q in o])
        if back is not None and abs(d[1]) > 1e-6:
            s = (back - o[:, 1]) / d[1]
            t = np.where((s > 0) & (s < t), s, t)
        return t
    return cast


FIRE = {"kind": "hearth", "at": [1.0, 2.0, 0.1]}


def test_bowl_hangs_over_the_flame_and_the_frame_stands_on_the_floor():
    got = hung.over(room(), POT, FIRE, 0.0)
    assert got["frame"]["base"] == SPIT
    assert got["pose"] == pytest.approx([1.0, 2.0, 0.606, 0.0])
    assert got["pose"][2] + got["frame"]["at"][2] == pytest.approx(0.0)


def test_a_raised_hearth_takes_the_frame_that_leaves_the_cook_on_the_floor():
    hearth = lambda x, y: .15 if np.hypot(x - 1, y - 2) < .56 else 0.0  # noqa: E731
    got = hung.over(room(floor=hearth), POT, dict(FIRE, at=[1.0, 2.0, .2]), 0.0)
    assert .606 - .11 <= got["pose"][2] <= .606 + .04
    foot = got["pose"][2] + got["frame"]["at"][2]
    assert foot <= .15 + .02


def test_its_cook_never_stands_in_the_wall():
    cast = room(back=2.3)
    got = hung.over(cast, POT, FIRE, np.pi)       # asked with its cook behind the hearth, in the wall
    assert got is not None
    assert not hung._crosses(cast, SPIT, (1.0, 2.0, 0.0), np.radians(got["pose"][3]), 0.0)


def test_no_level_floor_for_its_feet_is_no_place():
    assert hung.over(room(floor=lambda x, y: 0.4 * x), POT, FIRE, 0.0) is None


def test_a_frame_stands_on_the_stones_among_a_hearths_own_logs():
    """Thorn's dock tavern: the hearth is built with its logs, and one foot of the frame was over them."""
    flat = room(floor=lambda x, y: .06)

    def cast(o, d, most=30.0):
        t = flat(o, d, most)
        if d[2] < -.99 and len(t) == 8:        # the frame's feet: the first is over a log
            t[:2] -= .12
        return t
    assert hung.over(cast, POT, FIRE, 0.0) is None
    assert hung.over(cast, POT, dict(FIRE, own_logs=True), 0.0) is not None


def test_the_fire_meant_is_the_nearest_open_one():
    fires = [dict(kind="candle", at=[0, 0, 1]), dict(kind="forge", at=[0, .1, 1]), dict(kind="cook", at=[5, 0, 0]), FIRE]
    assert hung.fire_of(fires, 0, 0) is FIRE
    assert hung.fire_of(fires[:2], 0, 0) is None


def test_a_pot_on_the_floor_is_said(monkeypatch):
    monkeypatch.setattr(hung, "_middle", lambda b: {POT: (5, 46, 42.4), SPIT: (0, 0, -14.0)}.get(b, (0, 0, 0)))
    monkeypatch.setattr(hung, "measured", lambda b: {"tris": box(-15, -15, 0, 15, 15, 50)})      # the test's own shape: the suite has no catalogue
    pot = dict(id="p", base=POT, pos=[0, 0, 0], rot=[0, 0, 0])
    assert "made to hang" in hung.faults([pot], [])[0][1]
    spit = dict(id="s", base=SPIT, pos=[5, 46, 14.0], rot=[0, 0, 0])
    assert "no flame" in hung.faults([pot, spit], [])[0][1]
    assert hung.faults([pot, spit], [[5, 46, 10]]) == []


def test_every_pot_the_words_hold_has_its_frame():
    words = json.loads((hung.Path(hung.__file__).parent / "words.json").read_text())["pieces"]
    assert {r["base"] for w, r in words.items() if w.endswith("cooking pot")} == set(hung.frames())


def test_a_frame_its_builder_made_holds_its_pot_and_is_never_brought(monkeypatch):
    ours = next(f for f in hung.frames()[POT] if f.get("built"))
    monkeypatch.setattr(hung, "_middle", lambda b: (0, 0, 0))
    frame = dict(id="f", base=ours["base"], pos=[v * 70 for v in ours["at"]], rot=[0, 0, 0])
    assert hung.faults([dict(id="p", base=POT, pos=[0, 0, 0], rot=[0, 0, 0]), frame], [[0, 0, -10]]) == []
    monkeypatch.setattr(hung, "frames", lambda: {POT: [ours]})
    assert hung.over(room(), POT, FIRE, 0.0) is None


def test_a_lantern_skyrim_stands_on_tables_is_held_by_its_table_and_a_carried_one_is_its_makers(monkeypatch):
    from tools.places import layout
    from tools.places.placing.geom import box
    lamp = "Skyrim.esm:02D847"

    def b(lo, hi):
        return np.asarray(box(*lo, *hi), float).reshape(-1, 3, 3)
    looks = {lamp: b((-.15, -.15, 0), (.15, .15, .6)), "herbs": b((-.1, -.1, -.6), (.1, .1, 0)), "table": b((-1, -1, 0), (1, 1, .8))}
    monkeypatch.setattr(hung, "hanging", lambda: {lamp: "candle lantern", "herbs": "drying herbs"})
    monkeypatch.setattr(hung, "measured", lambda base: base)
    monkeypatch.setattr(hung, "_reach", lambda base: 100.0)
    monkeypatch.setattr(layout, "world_tris", lambda r, base: looks[base] + np.array(r["pos"]) / 70)
    table = dict(id="t", base="table", pos=[0, 0, 0])
    assert hung.untied([table, dict(id="a", base=lamp, pos=[0, 0, 56.0])]) == []
    assert [i for i, _ in hung.untied([table, dict(id="a", base=lamp, pos=[0, 0, 100.0]), dict(id="h", base="herbs", pos=[50.0, 0, 150.0])])] == ["a", "h"]
    assert hung.untied([table, dict(id="h", base="herbs", pos=[0, 0, 150.0], src="mod:1")]) == []


def test_a_pot_on_the_bar_of_a_kits_own_hearth_is_held(monkeypatch):
    from tools.places import layout
    from tools.places.placing.geom import box
    looks = {POT: np.asarray(box(-.2, -.2, 0, .2, .2, .7), float).reshape(-1, 3, 3), "hearth": np.asarray(box(-.6, -.05, 1.2, .6, .05, 1.3), float).reshape(-1, 3, 3)}
    monkeypatch.setattr(hung, "measured", lambda base: {"tris": looks[base] * 70} if base == POT else {"tris": looks[base] * 70, "base": base})
    monkeypatch.setattr(hung, "_reach", lambda base: 100.0)
    monkeypatch.setattr(layout, "world_tris", lambda r, m: looks[r["base"]] + np.array(r["pos"]) / 70)
    monkeypatch.setattr(hung, "_middle", lambda base: (0.0, 0.0, 0.0))
    pot, bar = dict(id="p", base=POT, pos=[0, 0, 35.0]), dict(id="h", base="hearth", pos=[0, 0, 0])
    assert hung.faults([pot, bar], [[0, 0, 5]]) == []
    assert hung.faults([pot], [[0, 0, 5]]) == [("p", "it is made to hang and nothing it hangs from is over it")]


def test_a_copied_room_is_read_with_what_its_source_left_there(monkeypatch, tmp_path):
    from tools.places import draft_bundle, leftovers
    from tools.places.placing import borne
    monkeypatch.setattr(draft_bundle, "BUNDLES", tmp_path)
    monkeypatch.setattr(leftovers, "split", lambda srows, rows, bases: (srows, []))
    monkeypatch.setattr(leftovers, "bases_of", lambda src: {})
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: {})
    src, at = tmp_path / "src.s" / "spaces/Barn", tmp_path / "p/spaces/Barn"
    src.mkdir(parents=True)
    at.mkdir(parents=True)
    (src / "refs.jsonl").write_text("\n".join(json.dumps(dict(id=i, base="T", pos=[0, 0, 0])) for i in ("table", "gone")))
    (tmp_path / "p/place.json").write_text(json.dumps({"source_id": "s"}))
    (at / "space.json").write_text(json.dumps({"copy_of": "s/Barn"}))
    (at / "refs.jsonl").write_text("\n".join(map(json.dumps, (dict(id="gone", src="gone", removed=True), dict(id="fish", base="F", pos=[0, 0, 9])))))
    assert {r["id"] for r in borne.stood(at / "refs.jsonl")} == {"table", "fish"}


def test_a_loop_over_a_beam_is_held_and_one_with_no_beam_is_not(monkeypatch):
    from tools.places import layout
    shape = {"fish": np.asarray(box(-.05, -.05, 0, .05, .05, 1.0), float).reshape(-1, 3, 3), "beam": np.asarray(box(-2, -.02, .72, 2, .02, .78), float).reshape(-1, 3, 3)}
    monkeypatch.setattr(hung, "hanging", lambda: {"fish": "hanging fish"})
    monkeypatch.setattr(hung, "measured", lambda b: b)
    monkeypatch.setattr(hung, "_reach", lambda b: 150)
    monkeypatch.setattr(layout, "world_tris", lambda r, m: shape[m] + np.asarray(r["pos"], float) / 70)
    fish, beam = dict(id="f", base="fish", pos=[0, 0, 0]), dict(id="b", base="beam", pos=[0, 0, 0])
    assert hung.untied([fish, beam]) == []
    assert hung.untied([fish, dict(beam, pos=[0, 0, -40])])
    # a run leaves out what it hung on a hook that did not stand in the end
    assert list(hung.let_down({"f": fish}, [dict(beam, pos=[0, 0, -40])])) == ["f"]
    assert hung.let_down({"f": fish}, [beam]) == {}


def test_a_pots_frame_with_no_pot_is_found_and_its_pot_hung_where_the_frame_is_made_for_it(monkeypatch):
    ours = next(f for f in hung.frames()[POT] if f.get("built"))
    monkeypatch.setattr(hung, "_middle", lambda b: (3.0, 2.0, 1.0) if b == POT else (0.0, 5.0, 0.0))
    for turn in (0.0, 4.71239, 2.0):
        frame = dict(id="f", base=ours["base"], pos=[100.0, 50.0, 10.0], rot=[0.0, 0.0, turn])
        assert hung.empty([frame]) == [frame]
        pot = hung.pot_of(frame, "R")[0]
        assert hung.empty([frame, pot]) == []
        bowl = hung._world([(3.0, 2.0, 1.0)], pot["pos"], -turn)[0]
        assert hung.faults([pot, frame], [[bowl[0], bowl[1], bowl[2] - 10]]) == []


def test_a_placed_room_gets_a_pot_at_its_hearths_open_side_and_never_a_second(monkeypatch):
    from tools.places import draft_bundle
    from tools.places.draft import fires
    from tools.places.placing import walled
    wall = lambda y, x0, x1: np.array([[[x0, y, 0], [x1, y, 0], [x1, y, 2.0]], [[x0, y, 0], [x1, y, 2.0], [x0, y, 2.0]]], float)      # noqa: E731
    side = lambda x: wall(0, -0.4, 0.4)[:, :, [1, 0, 2]] + [x, 0, 0]      # noqa: E731
    hearth = np.concatenate([wall(0.4, -0.5, 0.5), side(-0.5), side(0.5)])          # open to -y
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: {})
    monkeypatch.setattr(fires, "is_flame", lambda r, _c: r["base"] == "fire")
    monkeypatch.setattr(walled, "world", lambda r: hearth)
    asked = []
    monkeypatch.setattr(hung, "over", lambda cast, base, fire, yaw: asked.append(yaw) or dict({"or": [[0, 0, 0.6, 0.0]]}, pose=[0, 0, 0.6, 180.0], frame=hung.frames()[base][0]))
    monkeypatch.setattr(hung, "_middle", lambda b: (0.0, 0.0, 0.0))
    room = [dict(id="h", base="hearth", kind="static", pos=[0, 0, 0]), dict(id="f", base="fire", kind="other", pos=[0, 0, 7])]
    frame, pot = hung.set_up(room, "R")[:2]
    assert abs(np.sin(asked[0])) < 0.3 and np.cos(asked[0]) > 0      # its cook at the open side
    assert pot["rot"][2] == 0.0      # not the pose whose cook stands in the hearth's back
    assert abs(pot["pos"][2] - frame["pos"][2] + 70 * hung.frames()[pot["base"]][0]["at"][2]) < 0.1
    assert hung.set_up([*room, pot], "R") == []
