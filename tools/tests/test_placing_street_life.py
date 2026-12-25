"""A street is judged by what a walker sees along it."""
import json

import numpy as np
import pytest

pytest.importorskip("embreex")

from tools.places.placing import street_life as S  # noqa: E402
from tools.places.placing.geom import Rays, box  # noqa: E402


def street(*things):
    """Twenty metres of street eight wide between two walls, and the class of each triangle."""
    tri = [box(0, -4.5, 0, 20, -4, 6), box(0, 4, 0, 20, 4.5, 6), box(0, -4.5, -.2, 20, 4.5, 0)]
    mark = [np.zeros(12, np.int8)] * 3 + [np.full(12, c, np.int8) for _b, c in things]
    return Rays(np.concatenate(tri + [b for b, _c in things])), np.concatenate(mark)


AT = np.array([[x + .5, y, 0.0] for x in range(20) for y in (-2.0, 0.0, 2.0)])


def test_a_street_of_bare_walls_is_all_blank_looks():
    got = S.looks(AT, *street())
    assert got["dressed"] == 0 and got["blank"] == 1


def test_growth_up_the_walls_dresses_a_street_and_a_far_cask_does_not():
    cask = S.looks(AT, *street((box(19, 3, 0, 19.6, 3.6, .9), 2)))
    ivy = S.looks(AT, *street(*[(box(x, y, 0, x + 2, y + .1, 3), 1) for x in range(0, 20, 4) for y in (-4.0, 3.9)]))
    assert cask["blank"] > .5 > ivy["blank"] and ivy["dressed"] > .09
    assert ivy["of_it"]["plants and leaves"] == 1


def test_only_the_spaces_a_branch_changed_are_judged():
    was = {"spaces": [{"zones": ["Yard"], "sets": ["a"]}, {"space": "way 1", "street": "Way"}, {"zones": ["Old"]}]}
    now = json.loads(json.dumps(was))
    now["spaces"][0]["sets"].append("b")
    now["spaces"].append({"space": "way 2", "street": "Way"})
    assert S.changed(was, now) == {"Yard", "way 2"}
    assert S.changed({}, was) == {"Yard", "way 1", "Old"}


def test_a_whole_measure_leaves_the_places_count_for_the_chart(tmp_path):
    import json
    f = tmp_path / "outdoor-spaces.json"
    S.standing("gideon", 7, 104, "as it stands", f=f)
    S.standing("ysan", 2, 9, "as it stands", f=f)
    got = json.loads(f.read_text())
    assert (got["gideon"]["at_the_bar"], got["gideon"]["total"], got["ysan"]["total"]) == (7, 104, 9)


def test_what_is_set_down_and_opens_is_counted_once_to_the_ground():
    import shapely as sh
    things = [dict(id="cask", mid=(1, 1, 0), opens=True), dict(id="pail", mid=(12, 1, 0), opens=False), dict(id="far", mid=(40, 1, 0), opens=True)]
    a, b = (dict(kind="street", area=100, **S.stock_of(sh.box(x, 0, x + 10, 10), things)) for x in (0, 10))
    assert (a["set_down"], a["opens"], b["set_down"]) == (["cask", "pail"], ["cask"], ["pail"])
    assert S.rates([a, b]) == {"street": {"things": 1.0, "opens": 0.5}}
