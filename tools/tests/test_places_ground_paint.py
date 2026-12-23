"""Places whose ground meets write one ground in every cell they share, and the plugin's own ground shows each place's
paint (Gideon's streets under Giovesse's marsh and reeds, 2026-12-23)."""
import json

import pytest

from tools.places import build, ground_paint, neighbour_land
from tools.places import paint as pt
from tools.newworld.world import roadpaint as rp
from tools.tests.test_places_build_paths import KEY, composite, facts

SPAN = (-1, 0, 1, 2)


@pytest.fixture(autouse=True)
def forest_ground(monkeypatch):
    monkeypatch.setattr(build, "path_road_set", lambda x, y: rp.ROAD_SETS["forest"])
    build.PROBLEMS.clear()


def _member(place, texture, pts, line):
    paint = [{"id": f"{place}.paint", "op": "paint", "texture": KEY[texture], "points": pts, "radius": 900,
              "strength": 1, "softness": 0.2, "by": "agent"}]
    for r in paint:
        pt.check_row(r)
    return {"place": place, "paint": paint, "zero": set(), "cells": set(),
            "paths": [{"id": f"{place}.p", "kind": "path", "style": "dirt", "points": line, "width": 160}]}


A = _member("a", "rock", [[1500.0, 1500.0], [4600.0, 1500.0]], [[100.0, 100.0], [900.0, 100.0]])
B = _member("b", "sand", [[4000.0, 2000.0], [7000.0, 2000.0]], [[3000.0, 3000.0], [5000.0, 3000.0]])


def _plan(me, *others):
    return build.plan_paths(me["paths"], facts(("forest_floor", "moss"), span=SPAN), paint_rows=me["paint"],
                            others=[*others], pid=me["place"])


def test_two_places_write_the_same_ground_in_a_cell_they_share():
    a, b = _plan(A, B), _plan(B, A)
    both = set(a) & set(b)
    assert {(0, 0), (1, 0)} <= both and not build.PROBLEMS
    for c in both:
        assert [(q["quadrant"], q["base"], q["layers"]) for q in a[c]] == [(q["quadrant"], q["base"], q["layers"]) for q in b[c]], c


def test_a_shared_cell_holds_both_places_paint():
    quads = {q["quadrant"]: composite(q) for q in _plan(B, A)[(0, 0)]}
    assert quads[0][KEY["rock"]].reshape(17, 17)[12, 12] > 0.95     # a's stroke, in the plan of b


def test_a_place_with_none_beside_it_plans_as_before():
    f = facts(("forest_floor", "moss"), span=SPAN)
    assert build.plan_paths(A["paths"], f, paint_rows=A["paint"]) == build.plan_paths(A["paths"], f, paint_rows=A["paint"], others=[], pid="a")


def test_plans_that_disagree_on_a_cell_are_found():
    row = {"x": 0, "y": 0, "land": "L", "heights": None, "quads": [{"quadrant": 0, "base": "x", "layers": []}]}
    assert neighbour_land.disagreeing({"a": {"land": [row]}, "b": {"land": [dict(row)]}}) == []
    assert neighbour_land.disagreeing({"a": {"land": [row]}, "b": {"land": [dict(row, quads=[{"quadrant": 0, "base": "y", "layers": []}])]}})


def _ground(quads):
    return {int("ABC", 16): {q["quadrant"]: {k: v.reshape(17, 17) for k, v in composite(q).items()} for q in quads}}


def test_the_check_reads_the_plugins_ground_and_fails_when_the_paint_is_not_in_it(tmp_path):
    for m in (A, B):
        d = tmp_path / m["place"]
        d.mkdir()
        for k in ("paint", "paths"):
            (d / f"{k}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in m[k]))
    ltex = {t["fk"]: {"edid": t["edid"], "grass": t["grass"]} for t in facts()["ltex"]}
    plan = {"ltex": ltex, "land": [{"x": 0, "y": 0, "land": "W:000ABC"}]}

    def found(quads):
        return [f for f in ground_paint.faults("a", tmp_path, plan, _ground(quads)) if "cell 0,0" in f]
    assert found(_plan(A, B)[(0, 0)]) == []
    bare = [{"quadrant": q, "base": KEY["forest_floor"], "layers": []} for q in range(4)]
    bad = found(bare)
    assert any("shows the place's paint at 0.00" in f for f in bad) and any("grow grass" in f for f in bad)
    assert any("writes no ground" in f for f in ground_paint.faults("a", tmp_path, plan, {}))
