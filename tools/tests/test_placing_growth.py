"""What grows on a street's walls and at their feet: found from the wall's real triangles, never over a door or a lamp."""
from types import SimpleNamespace as NS

import numpy as np
import pytest

embreex = pytest.importorskip("embreex")

from tools.places.placing import growth  # noqa: E402
from tools.places.placing.geom import Rays, box  # noqa: E402

LEAF = np.array([[[-.6, .05, -2.0], [.6, .05, -2.0], [.6, .05, 0.0]], [[-.6, .05, -2.0], [.6, .05, 0.0], [-.6, .05, 0.0]]])


def wall(*more):
    """Ten metres of wall looking south (its face at y = 0), with the floor before it."""
    tri = np.concatenate([box(0, 0, 0, 10, .5, 4), box(-1, -6, -.2, 11, 0, 0), *more])
    f = NS(id="w", a=(0.0, 0.0), b=(10.0, 0.0), into=(0.0, -1.0), tan=(1.0, 0.0), length=10.0, floor=0.0, height=4.0, tall=True, mid=(5.0, 0.0, 0.0))
    return growth.Wall(f, Rays(tri), lambda p, z: 0.0)


def climb(w, share=1.0, near=None):
    return growth._climb(w, np.full(len(w.us), 9.0) if near is None else near, share, [growth.climber("leaf", LEAF)], "seed", [])


def spans(got):
    return [(p["at"][0] - .6 * p["scale"], p["at"][0] + .6 * p["scale"]) for p in got]


def test_a_climber_lies_on_the_wall_and_hangs_from_its_top():
    got = climb(wall())
    assert got
    for p in got:
        assert p["yaw"] % 360 == pytest.approx(0)                      # its back, modelled at +y, is to the wall
        assert p["at"][1] + .05 * p["scale"] == pytest.approx(0.015, abs=.01)
        assert p["at"][2] == pytest.approx(4, abs=.3) and p["at"][2] - 2.0 * p["scale"] > 0


def test_no_climber_over_a_window_a_lamp_or_a_doorway():
    lamp = box(4.9, -.3, 2.6, 5.1, 0, 2.9)                             # in the way of what hangs from the wall's top
    got = climb(wall(lamp))
    assert got and all(b < 4.95 or a > 5.05 for a, b in spans(got))
    assert all(z > 3 for u in (4.9, 5.0, 5.1) for z in wall(lamp).ledges(u))       # nor does anything hang from the lamp
    w = wall()
    near = np.abs(w.us - 5.0)
    assert all(b < 5.0 or a > 5.0 for a, b in spans(climb(w, near=near)))


def test_the_share_says_how_much_of_the_wall_is_covered():
    few, many = climb(wall(), .15), climb(wall(), .8)
    assert 0 < len(few) < len(many)
    assert climb(wall(), 0) == []
    assert climb(wall(), .5) == climb(wall(), .5)                      # the same place grows the same


def foot(taken=None, share=1.0, kind=2):
    w = wall()
    g = NS(lo=np.array([-1.0, -6.0]), cell=.1, kind=np.full((120, 70), kind, np.uint8), z=np.zeros((120, 70)))
    base = next(iter(growth.sizes()))
    return growth._foot(w, np.full(len(w.us), 9.0), share, [[base, .5, .8]], "seed", g, g.kind, np.zeros((120, 70), bool) if taken is None else taken, (1, 2), "why")


def test_a_foot_plant_says_why_its_joint_is_planted_and_stands_before_the_wall():
    got = foot()
    assert got and all(p["kit"]["in"] == "joint" and p["kit"]["why"] == "why" and p["at"][1] < 0 for p in got)


def test_a_foot_plant_takes_no_ground_that_is_kept_or_stood_on():
    assert foot(kind=3) == []
    assert foot(taken=np.ones((120, 70), bool)) == []


def test_nothing_grows_on_a_way_in_from_the_road():
    g = NS(lo=np.array([-1.0, -6.0]), cell=.1, kind=np.full((120, 70), 2, np.uint8), z=np.zeros((120, 70)))
    line = np.column_stack((np.linspace(-2, 12, 60), np.zeros(60)))
    way = growth._on_a_way(g, [(line, np.full(60, 1.5))])
    assert way[60, 60] and not way[60, 20]                 # on the way; four metres off it
    assert foot(taken=way) == [] and foot()


def test_planting_a_joint_with_no_reason_is_refused():
    with pytest.raises(SystemExit, match="why"):
        growth.grow(None, {}, {"space": "a lane", "growth": {"foot": .5}})


def test_nothing_grows_on_the_bed_under_the_water():
    g = NS(lo=np.array([-1.0, -6.0]), cell=.1, kind=np.full((120, 70), 2, np.uint8), z=np.full((120, 70), -3.0))
    g.z[:50] = 0.0                                          # a quay's top; past it the bed, three metres down
    wet = growth._drowned(g, -1.4)
    assert not wet[:50].any() and wet[50:].all()
    assert foot(taken=wet) and all(p["at"][0] < 4.2 for p in foot(taken=wet))


def trees(walked=None, more=(), crown_at=3.0):
    g = NS(lo=np.array([-1.0, -6.0]), cell=.1, kind=np.full((120, 60), 2, np.uint8), z=np.zeros((120, 60)))
    sp = NS(ground=g, walked=np.ones((120, 60), bool) if walked is None else walked)
    tree = np.array([[[-1.5, 0, crown_at], [1.5, 0, crown_at], [0, 1.5, crown_at + .5]], [[-.1, 0, 0], [.1, 0, 0], [0, 0, crown_at]]])
    rays = Rays(np.concatenate([box(0, 0, 0, 10, .5, 8), *more]))
    return growth._trees(3.0, [["t", 1.0, 1.0]], "seed", sp, g.kind, np.zeros((120, 60), bool), np.zeros((0, 2)), rays, (1, 2), lambda b: tree, "why")


def test_a_tree_leaves_a_way_past_it_on_every_side():
    got = trees()
    assert got
    for p in got:
        x, y, _ = p["at"]
        assert -1 + growth.PASS - .1 <= x <= 11 - growth.PASS + .1 and -6 + growth.PASS - .1 <= y <= -growth.PASS + .1
    narrow = np.zeros((120, 60), bool)
    narrow[:, 20:40] = True                            # a way two metres wide has no room for one
    assert trees(narrow) == []


def test_a_tree_wants_air_for_its_crown():
    assert all(p["at"][1] < -1.2 for p in trees())
    assert trees(more=[box(-1, y, 2.0, 11, y + .1, 5) for y in (-5, -4, -3, -2, -1)]) == []


def test_a_climber_rises_from_behind_a_plinth():
    plinth = box(0, -.25, 0, 10, 0, .7)
    got = climb(wall(plinth))
    assert got and all(p["at"][1] + .05 * p["scale"] == pytest.approx(0.015, abs=.01) for p in got)     # on the wall, its foot behind the ledge


def test_a_kerb_is_no_wall_and_a_plinth_is_the_foot_of_one():
    assert wall(box(0, -.25, 0, 10, 0, .7)).stands()
    f = NS(id="k", a=(0.0, -3.0), into=(0.0, -1.0), tan=(1.0, 0.0), length=10.0, floor=0.0)
    assert not growth.Wall(f, Rays(box(0, -3, 0, 10, -2.7, .7)), lambda p, z: 0.0).stands()


def test_a_climber_hangs_from_a_ledge_and_never_from_nothing():
    shelf = box(0, -.3, 2.6, 10, 0, 2.8)
    assert {round(z, 1) for z in wall(shelf).ledges(5.0)} == {2.6, 4.0} or {round(z) for z in wall(shelf).ledges(5.0)} == {3, 4}
    tall = np.concatenate([box(0, 0, 0, 10, .5, 40), box(-1, -6, -.2, 11, 0, 0)])
    f = NS(id="w", a=(0.0, 0.0), into=(0.0, -1.0), tan=(1.0, 0.0), length=10.0, floor=0.0)
    assert climb(growth.Wall(f, Rays(tall), lambda p, z: 0.0)) == []


def test_no_tree_under_a_roof():
    assert trees(more=[box(-1, -6, 3.2, 11, 0, 3.3)]) == []


def test_a_tree_has_no_limb_at_head_height():
    trunk = [[-.1, 0, 0], [.1, 0, 0], [0, 0, 3]]
    assert growth.headroom(np.array([trunk, [[-2, 0, 3], [2, 0, 3], [0, 2, 3.5]]]), 1.0)
    assert not growth.headroom(np.array([trunk, [[-2, 0, 1.6], [2, 0, 1.6], [0, 2, 3.5]]]), 1.0)


def test_a_climber_meets_its_ledge():
    w = wall(box(0, -.4, 3.13, 10, 0, 3.3))
    assert w.under(5.0, 0.0, 3.0) == pytest.approx(3.13, abs=.01)
    assert w.under(5.0, 0.0, 2.0) == 2.0


def test_every_palettes_plant_is_one_somebody_looked_at_and_measured():
    import json
    from pathlib import Path

    from tools.places.placing import growth
    known = growth.sizes()
    for name, p in json.loads((Path(growth.__file__).parent / "palettes_outdoors.json").read_text()).items():
        for k in ("foot", "trees"):
            for base, lo, hi in (p.get("growth") or {}).get(k) or [] if isinstance(p, dict) else []:
                assert base in known and lo < hi, (name, base)


def bank(kind=1, taken=None, doors=(), each=8.0):
    g = NS(lo=np.array([0.0, 0.0]), cell=.1, kind=np.full((120, 120), kind, np.uint8), z=np.zeros((120, 120)))
    inside = np.zeros((120, 120), bool)
    inside[10:110, 10:110] = True
    base = next(iter(growth.sizes()))
    return growth._bank(each, [[base, .5, .8]], "seed", g, g.kind == 1, np.zeros((120, 120), bool) if taken is None else taken, np.array(doors, float).reshape(-1, 2), inside)


def test_a_shore_grows_in_groups_round_its_edge_and_leaves_its_middle():
    got = np.array([p["at"][:2] for p in bank()])
    assert len(got) > 16 and all(p["kit"]["in"] == "earth" for p in bank())
    assert (np.abs(got - 6.0).max(1) > 1.0).all()                      # the middle, more than the edge's reach in, stays open
    assert all(np.linalg.norm(p["at"][:2] - np.array([1.0, 6.0])) > growth.DOOR for p in bank(doors=[[1.0, 6.0]]))


def test_a_shore_group_takes_only_open_earth():
    assert bank(kind=2) == [] and bank(kind=3) == [] and bank(taken=np.ones((120, 120), bool)) == [] and bank(each=0) == []


def test_the_land_beside_a_country_road_is_planted_and_its_water_and_walls_are_not():
    """Gideon's east road stands on a bank: the land beside it is no walked ground, and thirty metres of it took one tree."""
    import shapely as sh
    wall = np.array([[[-9, 0, 2], [-5, 0, 2], [-5, 10, 2]], [[-9, 0, 2], [-5, 10, 2], [-9, 10, 2]]], "f")             # a built slab over the first metres
    sc = NS(verge=sh.box(-9, 0, 9, 10).difference(sh.box(-3, 0, 3, 10)), deep=lambda x, y: x > 6, land=lambda x, y: -1.0)
    kinds = growth.pieces_of("imperial street")
    blade = lambda base: np.array([[[-.1, 0, 0], [.1, 0, 0], [0, 0, 5]]], float)          # noqa: E731
    got = growth._verge(6.0, 10.0, kinds, "seed", sc, growth.Rays(wall), blade)
    at = np.array([p["at"] for p in got])
    assert {"tree", "foot plant"} == {p["role"] for p in got} and (np.abs(at[:, 0]) >= 3).all()
    assert (at[:, 0] <= 6).all() and not ((at[:, 0] > -9) & (at[:, 0] < -5)).any() and (at[:, 2] < -1.0).all()


def faces(*more):
    """The same ten metres of wall, surveyed in faces a metre long."""
    tri = np.concatenate([box(0, 0, 0, 10, .5, 4), box(-1, -6, -.2, 11, 0, 0), *more])
    return [growth.Wall(NS(id=f"w{k}", a=(float(k), 0.0), b=(k + 1.0, 0.0), into=(0.0, -1.0), tan=(1.0, 0.0), length=1.0, floor=0.0, height=4.0, tall=True,
                           mid=(k + .5, 0.0, 0.0)), Rays(tri), lambda p, z: 0.0) for k in range(10)]


def test_a_climber_wider_than_a_short_face_grows_where_the_wall_goes_on():
    grown = [p for w in faces() for p in climb(w)]
    assert grown and all(a > -.1 and b < 10.1 for a, b in spans(grown))          # and never past the wall's own end


def test_a_climber_never_passes_through_a_wall_that_comes_out_of_its_own():
    grown = [p for k, w in enumerate(faces(box(4.0, -3, 0, 5.0, 0, 4))) if k != 4 for p in climb(w)]          # the survey reads no face behind it
    assert grown and all(b < 4.05 or a > 4.95 for a, b in spans(grown))


def test_a_parapet_is_planted_at_its_foot_and_a_kerb_is_not():
    f = NS(id="k", a=(0.0, -3.0), into=(0.0, -1.0), tan=(1.0, 0.0), length=10.0, floor=0.0)
    low, side = (growth.Wall(f, Rays(box(0, -3, 0, 10, -2.7, h)), lambda p, z: 0.0) for h in (.7, 1.1))
    assert side.parapet() and not side.stands() and not low.parapet()


def test_a_palette_says_its_own_foot_plants_and_takes_the_climbers_of_the_street_it_is():
    port, street = growth.pieces_of("saltrice port"), growth.pieces_of("imperial street")
    assert port["climbers"] == street["climbers"] and port["trees"] == street["trees"] and port["foot"] != street["foot"]


def test_where_the_plant_meant_has_no_room_a_smaller_one_grows():
    f = NS(id="w", a=(0.0, 0.0), into=(0.0, -1.0), tan=(1.0, 0.0), length=10.0, floor=0.0)
    w = growth.Wall(f, Rays(box(0, 0, 0, 10, .5, 4)), lambda p, z: 0.0)
    g = NS(lo=np.array([-1.0, -3.0]), cell=0.1, kind=np.ones((120, 31), int), z=np.zeros((120, 31)))
    taken = np.zeros((120, 31), bool)
    taken[:, :25] = True                                              # half a metre of free ground before the wall
    wide, small = ["King of the Murkmire.esp:03A57B", .9, .9], ["King of the Murkmire.esp:03A57A", .54, .54]
    ask = lambda rows: growth._foot(w, np.full(len(w.us), 9.0), 1.0, rows, "seed", g, g.kind, taken.copy(), (1, 2), "why")          # noqa: E731
    assert ask([wide]) == [] and {p["base"] for p in ask([wide, small])} == {small[0]}
