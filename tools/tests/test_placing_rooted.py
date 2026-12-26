"""What grows in a street stands in earth and hangs from something, or is cured where it stands."""
import numpy as np
import pytest

pytest.importorskip("embreex")

from tools.places.placing import growth, rooted  # noqa: E402
from tools.places.placing.geom import Rays, box  # noqa: E402

OUT, ACROSS = np.array([0.0, -1.0, 0.0]), np.array([0.6, 0.0, 0.0])


def held(z, *more):
    return growth.held_up(Rays(np.concatenate([box(0, 0, 0, 10, .5, 4), *more])), np.array([5.0, 0.0, z]), OUT, ACROSS)


def test_a_climber_hangs_from_a_walls_end_or_a_ledge_and_never_from_blank_wall():
    assert held(3.9) and not held(2.0)
    assert held(2.0, box(0, -.3, 2.2, 10, 0, 2.4))
    assert not held(2.0, box(0, -.3, 3.5, 10, 0, 3.7))                  # a ledge a metre and a half over it holds nothing


def test_a_climber_under_blank_wall_goes_up_to_the_ledge_over_it():
    ledge = Rays(np.concatenate([box(0, 0, 0, 10, .5, 4), box(0, -.3, 3.0, 10, 0, 3.2)]))
    top = np.array([5.0, 0.0, 2.0])
    leaf = np.array([[4.6, -.02, 1.0], [5.4, -.02, 1.0], [5.0, -.02, 2.0]])
    assert rooted.raised(ledge, leaf, top, OUT, ACROSS) == pytest.approx(.98, abs=.02)
    assert rooted.raised(Rays(box(0, 0, 0, 10, .5, 9)), leaf, top, OUT, ACROSS) is None


def test_paving_under_a_trunk_is_found_and_open_earth_is_not():
    floor = Rays(box(0, 0, -.2, 4, 4, 0))
    assert rooted.paved(floor, [2, 2, -.05]) == pytest.approx(0, abs=.01) and rooted.paved(floor, [6, 2, -.05]) is None


def row(i, why, **k):
    return {"id": i, "base": "Tree", "kind": "tree", "layout": "lane", "pos": [70.0, 0.0, 0.0], "rot": [0, 0, 1.0], "why": why, "_filed_pos": 1, **k}


def test_the_cure_beds_a_streets_tree_lifts_a_climber_and_takes_up_what_has_no_place():
    street, verge, up, blank, sound = row("a", rooted.STREET), row("b", rooted.VERGE), row("c", "with climb1"), row("d", "with climb2"), row("e", rooted.STREET)
    ops = rooted.cure([(street, "", 5.0), (verge, "", 5.0), (up, "", 90.0), (blank, "", None)], {}, [street, verge, sound])
    put, gone = {o["ref"]["id"]: o["ref"] for o in ops if o["op"] == "ref.add"}, {o["id"] for o in ops if o["op"] == "ref.remove"}
    ring, = [p for p in put.values() if p["base"] == growth.RING]
    assert ring["pos"] == [70.0, 0.0, 5.0] and put["c"]["pos"][2] == 90.0
    assert gone - set(put) == {"b", "d"} and put["a"]["still"] and put["e"]["still"]
    assert all("_filed_pos" not in p for p in put.values())
    assert {o["id"] for o in rooted.cure([(street, "", 5.0)], {"lane": {"country": True}}) if o["op"] == "ref.remove"} == {"a"}


def test_a_bed_is_laid_with_each_tree_that_stands_in_paving():
    bed = growth.bed_of({"id": "tree1", "at": [1.0, 2.0, -.05], "yaw": 30, "paving": 0.0})
    assert bed["base"] == growth.RING and bed["at"] == [1.0, 2.0, 0.0] and bed["id"] == "tree1-bed"
