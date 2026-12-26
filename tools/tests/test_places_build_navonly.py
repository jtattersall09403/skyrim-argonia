"""A lane's write carries a navmesh group member it did not name as its exterior navmesh, land and load doors alone,
cut once per member plan (South Watch's group, 2026-12-20: the write's peak 2.05 to 1.46 GB)."""
import json

from tools.places import build as B


def _plan():
    return {"place_id": "g", "world": {}, "cells": [], "ltex": {}, "land": [{"x": 1, "y": 1}], "stats": {},
            "navmesh": {"masters": [], "self": "x", "navi": "n", "group": {},
                        "navm": [{"space": "exterior", "cell": [1, 1]}, {"space": "Hall", "cell": None}]},
            "refs": [{"id": "d", "fk": "P:1", "space": "exterior", "kind": "door", "base": "P:9", "teleport": {"to": "P:2"},
                      "lock": {"level": 25, "key": "P:7"}},
                     {"id": "i", "fk": "P:2", "space": "Hall", "kind": "door", "base": "P:9", "teleport": {"to": "P:1"}},
                     {"id": "rock", "fk": "P:3", "space": "exterior", "kind": "static", "base": "P:8"}],
            "own": [{"fk": "P:9", "kind": "modeldoor"}, {"fk": "P:8", "kind": "static"}],
            "interiors": [{"space": "Hall"}], "people": {"crime_faction": {}}, "stock": {}, "boats": [], "clear": [{}]}


def test_a_member_not_named_is_cut_to_its_seams_and_cut_once(tmp_path):
    src = tmp_path / "shards" / "g" / "plan.json"
    src.parent.mkdir(parents=True)
    src.write_text(json.dumps(_plan()))
    got = json.loads(open(B.navmesh_only_shard(tmp_path, src)).read())
    assert [n["space"] for n in got["navmesh"]["navm"]] == ["exterior"] and got["land"] == [{"x": 1, "y": 1}]
    assert [r["id"] for r in got["refs"]] == ["d"] and not {"teleport", "lock"} & set(got["refs"][0])   # its key is not written
    assert [o["fk"] for o in got["own"]] == ["P:9"]
    assert got["interiors"] == [] and got["clear"] == [] and not {"people", "stock", "boats"} & set(got)
    out = tmp_path / "navonly" / "g" / "plan.json"
    t = out.stat().st_mtime_ns
    B.navmesh_only_shard(tmp_path, src)
    assert out.stat().st_mtime_ns == t                     # the same member plan: the cut is reused
    p = _plan()
    p["land"] = []
    src.write_text(json.dumps(p))
    assert json.loads(open(B.navmesh_only_shard(tmp_path, src)).read())["land"] == []   # a changed plan: cut again
