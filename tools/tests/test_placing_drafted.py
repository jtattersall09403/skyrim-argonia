"""A place with no survey is dressed from what its builder, or its own yards.json, says of its spaces."""
import json

import pytest

pytest.importorskip("shapely")

from tools.places.placing import drafted, goods, streets, stretches

YARD = {"id": "yard", "name": "The yard", "use": "yard", "for": "milling", "outline": [[0, 0], [700, 0], [700, 700], [0, 700]], "ground": 140.0}


def test_what_is_said_of_the_spaces_is_written_once_under_what_it_says(tmp_path, monkeypatch):
    monkeypatch.setattr(drafted, "named", lambda place: ([YARD], "", ""))
    d = drafted.written("a-farm", tmp_path)
    assert json.loads((d / "spaces.json").read_text())["spaces"] == [YARD] and drafted.written("a-farm", tmp_path) == d
    monkeypatch.setattr(drafted, "named", lambda place: ([dict(YARD, ground=70.0)], "", ""))
    assert drafted.written("a-farm", tmp_path) != d           # said anew: a new name, so its spaces' keys are new too
    monkeypatch.setattr(drafted, "named", lambda place: ([], "", ""))
    assert drafted.written("a-farm", tmp_path) is None


def test_its_ground_is_measured_in_metres_with_no_model_of_its_land(tmp_path, monkeypatch):
    monkeypatch.setattr(drafted, "named", lambda place: ([YARD], "", ""))
    d = drafted.written("a-farm", tmp_path)
    area, project, kind = goods.ground({"zones": ["yard"], "draft": str(d)}, "a-farm")
    assert round(area.area) == 100 and list(project) == [0, 0, 0] and kind == "space"
    assert "milling" in stretches.named(d)[0]


def test_each_row_of_its_list_says_where_that_is_written(tmp_path, monkeypatch):
    monkeypatch.setattr(streets, "draft_of", lambda place: tmp_path)
    assert streets.spaces("a-farm", {"spaces": [{"zones": ["yard"]}]})[0]["draft"] == str(tmp_path)


def test_a_places_own_way_and_the_worlds_road_are_kept_clear(tmp_path):
    """Nenria's list knew neither the road through it nor its two trodden ways: twenty-three things stood in them."""
    import numpy as np
    import shapely as sh
    from tools.places.placing import drafted
    U = drafted.UNITS
    (tmp_path / "paths.jsonl").write_text('{"id": "p.WAY", "width": %f, "points": [[0, 0], [0, %f]]}\n' % (2 * U, 10 * U))
    road = type("Paint", (), {"on": staticmethod(lambda q: (q[:, 0] > 3 * U) & (q[:, 0] < 5 * U))})()
    m = lambda p: np.asarray(p, float) / U - [0.0, 5.0]          # noqa: E731
    got = {n: g for n, g, _pad in drafted.walks_of("p", sh.box(-6, -4, 6, 4), m, tmp_path, road)}
    assert set(got) == {"walk/p.WAY", "walk/the world's road"}
    assert got["walk/p.WAY"].contains(sh.Point(1.4, 0)) and not got["walk/p.WAY"].contains(sh.Point(1.5, 0))
    assert got["walk/the world's road"].contains(sh.Point(4, 0)) and not got["walk/the world's road"].contains(sh.Point(2, 0))
