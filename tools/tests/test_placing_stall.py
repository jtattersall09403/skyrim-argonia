"""The wares on a stall the city built whole: on its counter and its low steps, never on its roof's timbers."""
import numpy as np

from tools.places.placing import stall


def _box(lo, hi):
    (a, b, c), (d, e, f) = lo, hi
    v = np.array([(a, b, c), (d, b, c), (d, e, c), (a, e, c), (a, b, f), (d, b, f), (d, e, f), (a, e, f)], float)
    quads = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return np.array([v[list(t)] for q in quads for t in (q[:3], (q[0], q[2], q[3]))])


def _pot(_base):
    from tools.places.placing.body import Body
    from tools.places.placing.geom import box
    return Body.measure("pot", box(-0.07, -0.07, 0.0, 0.07, 0.07, 0.2))


def test_the_steps_are_filled_and_the_roof_beam_is_not():
    steps = np.concatenate([_box((-1.0, y, 0.0), (1.0, y + 0.35, z)) for y, z in ((-0.6, 0.36), (-0.25, 0.62), (0.1, 0.88))])
    beam = _box((-1.0, 0.1, 2.0), (1.0, 0.45, 2.1))
    ground = np.array([[(-6, -6, 0), (6, -6, 0), (6, 6, 0)], [(-6, -6, 0), (6, 6, 0), (-6, 6, 0)]], float)
    got = stall.stocked(np.concatenate((steps, beam)), ground, ["pot"], [], "t", _pot)
    high = {round(p[2], 1) for _b, p in got}
    assert high == {0.4, 0.6, 0.9}, high


def test_a_top_says_its_boards_own_height_and_goods_stand_on_it():
    """A stall's counter is handed over as a `top` whose height is the board itself, 0.812 m up, with an awning over it."""
    from tools.places.placing import furnish
    from tools.places.placing.geom import Rays

    class World:
        rays = Rays(np.concatenate((_box((-1.5, -0.35, 0.76), (1.5, 0.35, 0.812)), _box((-1.6, -1.0, 2.2), (1.6, 1.0, 2.25)), _box((-6, -6, -0.1), (6, 6, 0.0)))))
        solid = None

        def cast(self, o, d, most=30.0):
            t = self.rays.cast(np.asarray(o, float).reshape(-1, 3), np.asarray(d, float), most)[0]
            return np.where(np.isfinite(t), t, most)

    class Room:
        world = World()

        def part(self, _name):
            return dict(at=[0.0, 0.0, 0.812], size=[3.0, 0.7], turn=0.0, extent=[3.0, 0.7, 0.5], role="top")
    got = furnish.spread(Room(), "stall-1", dict(metre=6, least=2, table=8, cover=0.4), "t", [("pot", _pot("pot"))], None)
    assert got and {round(g[1][2], 2) for g in got} == {0.81}


def test_an_open_rack_off_the_wall_is_a_shelf_and_a_top_with_nothing_solid_under_it_is_none():
    # Gideon's relic stall, 2026-12-25: the rack stands 0.7 m off the wall by its middle; its counter was solid 20 cm lower
    rack = _box((-1.1, -0.32, 1.38), (1.1, 0.32, 1.41))
    wall = _box((-3.0, 0.7, 0.0), (3.0, 0.9, 3.0))
    ground = np.array([[(-6, -6, 0), (6, -6, 0), (6, 6, 0)], [(-6, -6, 0), (6, 6, 0), (-6, 6, 0)]], float)
    near = np.concatenate((wall, ground))
    assert stall.stocked(rack, near, ["pot"], [], "t", _pot, rack)
    assert stall.stocked(rack, near, ["pot"], [], "t", _pot, rack - [0.0, 0.0, 0.2]) == []


def test_nothing_that_looks_nordic_lies_on_show(monkeypatch):
    from tools.places import draft_bundle
    from tools.places.draft import io
    from tools.places.placing import gives
    held = {"a": {"edid": "SaxhleelAmulet03", "model": "armor/amuletsandrings/ancientnord/brokenamulet.nif"},
            "b": {"edid": "SaxhleelAmulet01", "model": "kotm/armor/amulet.nif"},
            "c": {"edid": "Ring", "model": "armor/ancientnord/ring.nif"}}
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: held)
    monkeypatch.setattr(io, "nordic_review", lambda: {"c": {"verdict": "neutral"}})
    assert gives.for_show(["a", "b", "c"]) == ["b", "c"]


def test_a_list_is_told_of_a_thing_it_gives_by_id_that_looks_nordic(monkeypatch):
    from tools.places import draft_bundle
    from tools.places.draft import io
    from tools.places.placing import check_words
    held = {"M.esp:1": {"edid": "SaxhleelAmulet03", "model": "a.nif", "nordic": True}, "M.esp:2": {"edid": "SaxhleelAmulet06", "model": "b.nif", "nordic": False}}
    monkeypatch.setattr(draft_bundle, "catalogue", lambda: held)
    monkeypatch.setattr(io, "nordic_review", lambda: {})
    his = {"things": [{"id": "table-holds", "items": ["M.esp:1", "M.esp:2"]}, {"id": "bed"}]}
    assert [w.split(":")[0] for w in check_words.nordic_items(his)] == ["table-holds"]
