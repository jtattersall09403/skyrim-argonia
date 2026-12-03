"""The clearance keeps a place's road in clear (tools/places/draft/stages.py road_ways): a road way of
approaches.json becomes a line from its route through its threshold on to the nearest street, at a road's width."""
import json
from types import SimpleNamespace

from tools.places.draft import clear as clearmod
from tools.places.draft import stages


def test_a_road_way_in_is_a_cleared_line_from_its_route_to_the_nearest_street(tmp_path):
    (tmp_path / "approaches.json").write_text(json.dumps({"ways": [
        {"id": "road", "kind": "road", "threshold": [1000, 0], "route": [[5000, 0], [3000, 0]]},
        {"id": "landing", "kind": "water", "threshold": [0, 9000]}]}))
    st = SimpleNamespace(pdir=tmp_path, place_id="p",
                         files={"paths": [{"id": "p.path.01", "points": [[0.0, 0.0], [0.0, 500.0]], "width": 128}]})
    ways = stages.road_ways(st)
    assert [w["id"] for w in ways] == ["p.way.road"]
    assert ways[0]["points"] == [[5000.0, 0.0], [3000.0, 0.0], [1000.0, 0.0], [0.0, 0.0]]
    assert ways[0]["width"] == stages.ROAD_WIDTH
    # a reed standing on the road in, between the threshold and the street, is cleared as on a street
    reed = {"id": "w.1", "base": "W.esm:000001", "kind": "plant", "pos": [500.0, 20.0, 0.0]}
    measure = {k: {"building": 0.0, "street": 64.0, "door": 0.0} for k in ("tree", "low")}
    rows = clearmod.along([reed], measure, [dict(w, laid="re-laid") for w in ways], set())
    assert [r["ref"] for r in rows] == ["w.1"]


def test_no_approaches_file_no_road_way(tmp_path):
    assert stages.road_ways(SimpleNamespace(pdir=tmp_path, place_id="p", files={"paths": []})) == []
