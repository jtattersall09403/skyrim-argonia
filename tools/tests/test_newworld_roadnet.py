"""Every peopled settlement and fort has a road or a marked way (tools/newworld/roadnet.py)."""
import json

import pytest

from tools.newworld import roadnet as N


def world(tmp_path, link=False, ways=()):
    """A city and its fort 100 m apart, each at the end of a road of its own, and a hamlet off every road."""
    db = tmp_path / "db"
    db.mkdir()
    u = N.UPM
    place = lambda i, k, x, y: {"id": i, "name": i, "place_kind_id": k, "status": "inhabited", "population": 5,
                                "footprint_radius_m": 20.0, "world_x": x * u, "world_y": y * u}
    node = lambda i, x, y, pid=None: {"id": i, "kind": "place" if pid else "junction", "place_id": pid,
                                      "world_x": x * u, "world_y": y * u}
    road = lambda i, a, b, pts: ({"id": i, "from_node_id": a, "to_node_id": b,
                                  "length_m": sum(abs(q[0] - p[0]) + abs(q[1] - p[1]) for p, q in zip(pts, pts[1:]))},
                                 [{"road_id": i, "seq": k, "world_x": x * u, "world_y": y * u} for k, (x, y) in enumerate(pts)])
    nodes = [node("1", 0, 0, "city"), node("2", 100, 0, "fort"), node("3", 0, 1000), node("4", 100, 1000)]
    rows = [road("1", "1", "3", [(0, 0), (0, 500), (0, 1000)]), road("2", "2", "4", [(100, 0), (100, 50), (100, 1000)])]
    if link:
        nodes.append(node("on-2@l", 100, 50))
        rows.append(road("l", "1", "on-2@l", [(0, 0), (0, 50), (100, 50)]))
    tables = {"place": [place("city", "city", 0, 0), place("fort", "fort", 100, 0), place("hut", "hamlet", 400, 400)],
              "road_node": nodes, "road": [r for r, _ in rows], "road_vertex": [v for _, vs in rows for v in vs],
              "travel_stop": []}
    for t, rs in tables.items():
        (db / f"{t}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rs))
    f = tmp_path / "ways.jsonl"
    f.write_text("".join(json.dumps(r) + "\n" for r in ways))
    return db, f


def test_a_fort_beside_its_city_with_no_road_between_is_named_and_so_is_a_place_with_no_way(tmp_path):
    got = N.faults(*world(tmp_path))
    assert len(got) == 2
    assert "hut" in got[0] and "no road, no stop and no marked way" in got[0]
    assert "city" in got[1] and "fort" in got[1] and "100 m apart" in got[1]


def test_a_link_that_meets_a_road_part_way_joins_them(tmp_path):
    db, ways = world(tmp_path, link=True, ways=[{"place": "hut", "way": "boat", "why": "an island"}])
    assert N.faults(db, ways) == []
    _, roads, _ = N.load(db)
    assert {"2", "2~l"} <= set(roads) and roads["2"]["length_m"] == 50 and roads["2~l"]["length_m"] == 950


def test_a_row_whose_fault_is_gone_is_refused(tmp_path):
    got = N.faults(*world(tmp_path, link=True, ways=[{"place": "hut", "way": "boat", "why": "an island"},
                                                     {"place": "city", "way": "path", "why": "x"},
                                                     {"places": ["city", "fort"], "why": "x"}]))
    assert len(got) == 2 and all("drop the row" in g for g in got)


def test_a_link_end_off_its_road_stops_the_reader(tmp_path):
    db, _ = world(tmp_path, link=True)
    p = db / "road_node.jsonl"
    p.write_text(p.read_text().replace('"on-2@l"', '"on-1@l"'))
    with pytest.raises(ValueError):
        N.load(db)


def test_the_world_as_committed_has_a_way_to_every_settlement():
    assert N.faults() == []
