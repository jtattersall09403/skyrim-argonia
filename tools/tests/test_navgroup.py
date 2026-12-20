"""Neighbouring kit places share one walking mesh (tools/places/navgroup.py): who carries a cell, the group, the
union of inputs, stored inputs found by place files, and a plan's exterior rows taken from the group's store."""
import json

from tools.places import kit_ground, navgroup


def _place(root, pid, kind, refs, land=()):
    d = root / pid
    (d / "spaces" / "exterior").mkdir(parents=True)
    (d / "place.json").write_text(json.dumps({"place_id": pid, "kind": kind}))
    (d / "spaces" / "exterior" / "refs.jsonl").write_text("".join(json.dumps({"pos": p}) + "\n" for p in refs))
    (d / "land.jsonl").write_text("".join(json.dumps({"cell": list(c), "verts": [], "by": "kit"}) + "\n" for c in land))


def test_group_joins_kit_places_within_the_ring_only(tmp_path):
    _place(tmp_path, "a", "kit", [[100, 100, 0]])
    _place(tmp_path, "b", "kit", [[4096 * 3 + 10, 100, 0]])
    _place(tmp_path, "c", "kit", [[4096 * 20, 100, 0]])
    _place(tmp_path, "d", "wholesale", [[4096 * 1, 100, 0]])
    assert navgroup.group("a", tmp_path, 3) == ["a", "b"]
    assert navgroup.group("c", tmp_path, 3) == []
    assert navgroup.group("d", tmp_path, 3) == []


def test_owner_is_the_land_holder_else_kit_grounds_nearest_pin(tmp_path):
    _place(tmp_path, "a", "kit", [[100, 100, 0]], land=[(5, 5)])
    _place(tmp_path, "b", "kit", [[4096 * 3, 100, 0]], land=[(6, 6)])
    _place(tmp_path, "c", "kit", [[4096 * 3, 4096 * 3, 0]], land=[(6, 6)])   # two holders: the nearest pin of those
    own = navgroup.owners([(5, 5), (0, 0), (3, 0), (6, 6)], ["a", "b", "c"], tmp_path)
    assert own[(5, 5)] == "a"
    pins = navgroup.pins(["a", "b", "c"], tmp_path)
    assert own[(0, 0)] == kit_ground.nearest(pins, 0.5 * 4096, 0.5 * 4096) == "a"
    assert own[(3, 0)] == "b"
    assert own[(6, 6)] == kit_ground.nearest({p: pins[p] for p in ("b", "c")}, 6.5 * 4096, 6.5 * 4096) == "c"


def test_kit_ground_gives_cells_by_the_same_nearest_rule():
    import numpy as np
    pins = {"a": (0.0, 0.0), "b": (4096 * 4.0, 0.0)}
    X = np.array([100.0, 4096 * 4 + 100.0])
    rows = kit_ground.rows_by_place(X, np.array([100.0, 100.0]), np.array([1.0, 1.0]), pins)
    for p, rs in rows.items():
        for r in rs:
            assert kit_ground.nearest(pins, (r["cell"][0] + 0.5) * 4096, (r["cell"][1] + 0.5) * 4096) == p


def test_union_takes_shared_land_from_the_carrier_and_lines_once():
    import numpy as np
    road = [(0.0, 0.0, False), (10.0, 0.0, False)]
    a = {"touched": [(0, 0)], "objects": np.zeros((1, 3, 3)), "patched": {(1, 1): 2, (40, 1): 5}, "polylines": [road],
         "cleared": [[1, 2, 3]], "walk": [], "doors": [{"id": "da"}]}
    b = {"touched": [(1, 0)], "objects": np.ones((2, 3, 3)), "patched": {(40, 1): 7},
         "polylines": [road], "cleared": [[1, 2, 3]], "walk": [], "doors": [{"id": "db"}]}
    U = navgroup.union({"a": a, "b": b}, {(0, 0): "a", (1, 0): "b"})
    assert U["touched"] == {(0, 0), (1, 0)}
    assert U["objects"].shape == (3, 3, 3)
    assert U["polylines"] == [road] and U["cleared"] == [[1, 2, 3]]
    assert U["patched"] == {(1, 1): 2, (40, 1): 7}
    assert {d["id"] for d in U["doors"]} == {"da", "db"}


def test_stored_inputs_are_found_only_for_the_same_place_files(tmp_path):
    navgroup.save_inputs(tmp_path / "shards" / "a", {"touched": [1]}, {"f": "1"})
    assert navgroup.find_inputs("a", {"f": "1"}, [tmp_path])[0] == {"touched": [1]}
    assert navgroup.find_inputs("a", {"f": "2"}, [tmp_path])[0] is None


def test_plan_takes_its_carried_rows_from_the_store(tmp_path):
    rows = [{"space": "exterior", "cell": [0, 0], "record": "A"}, {"space": "exterior", "cell": [1, 0], "record": "B"}]
    store = navgroup.save_rows(tmp_path, ["a", "b"], rows, {(0, 0): "a", (1, 0): "b"}, "k")
    plan = {"place_id": "a", "navmesh": {"group": {"store": str(store)},
                                         "navm": [{"space": "room", "record": "R"},
                                                  {"space": "exterior", "cell": [0, 0], "record": "OLD"}]}}
    assert navgroup.refresh_plan(plan)
    assert plan["navmesh"]["navm"] == [{"space": "room", "record": "R"}, {"space": "exterior", "cell": [0, 0], "record": "A"}]
    assert not navgroup.refresh_plan(plan)


def test_plan_reads_the_writing_trees_store_not_the_one_it_was_made_in(tmp_path):
    """2026-12-20: a member's plan made in another tree named that tree's store; its rows then disagreed with the
    other members' at every shared seam (Gideon's 134 links into Giovesse's 604DEF)."""
    other, here = tmp_path / "other", tmp_path / "here"
    owners = {(0, 0): "a", (1, 0): "b"}
    old = navgroup.save_rows(other, ["a", "b"], [{"space": "exterior", "cell": [0, 0], "record": "OLD"}],
                             owners, "k")
    navgroup.save_rows(here, ["a", "b"], [{"space": "exterior", "cell": [0, 0], "record": "NEW"}],
                       owners, "k")
    plan = {"place_id": "a", "navmesh": {"group": {"store": str(old)}, "navm": []}}
    assert navgroup.refresh_plan(plan, here)
    assert plan["navmesh"]["navm"] == [{"space": "exterior", "cell": [0, 0], "record": "NEW"}]
