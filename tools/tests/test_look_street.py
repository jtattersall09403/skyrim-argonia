"""`at <thing> --street D` (a stand on a path's centre line, D metres walked from the thing's door, the street with the
thing most in front) and `--noon` (every still of a call lit at midday), on a made-up place."""
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools.places.look import street, verbs


def _files():
    """A door at the origin facing +y (its arrival 1.5 m out); a street running east-west 3 m in front of it, a lane
    off the street's west end going south behind the house, and a field path that is not joined to either."""
    door = {"id": "d", "kind": "door", "pos": [0, 0, 0]}
    inner = {"id": "di", "kind": "door", "door": {"to_ref": "d", "to_pos": [0, 105, 0]}}
    paths = [{"id": "spur", "points": [[0, 105, 0], [0, 210, 0]]},
             {"id": "street", "points": [[-3000, 210, 0], [6000, 210, 0]]},
             {"id": "lane", "points": [[-3000, 210, 0], [-3000, -3000, 0]]},
             {"id": "field", "points": [[700, -700, 0], [1500, -700, 0]]}]
    return {"spaces": {"exterior": {"refs": [door]}, "room": {"refs": [inner]}}, "paths": paths}


def _thing(pos=(0, 0, 0)):
    return {"name": "house", "pieces": [{"id": "h"}], "lo": [pos[0] - 300, pos[1] - 600, 0], "hi": [pos[0] + 300, pos[1], 400]}


def test_the_stand_is_walked_along_the_ways_not_through_a_field():
    got = street.find(_files(), _thing(), 15)
    assert got["door"] == "d"
    assert got["way"] == "street"
    assert abs(got["walked_m"] - 15) < 2
    assert got["stand"][1] == 210   # on the street's centre line
    assert got["ahead"] > 0.1       # in front of the door, not on the field path behind the house


def test_the_street_with_the_thing_most_in_front_wins():
    got = street.find(_files(), _thing(), 60)   # 60 m: on the street far east, or round the corner on the lane
    ways = {s["way"] for s in got["streets"]}
    assert {"street", "lane"} <= ways
    assert got["way"] == "street"
    assert got["streets"][0]["ahead"] >= got["streets"][-1]["ahead"]


def test_too_far_for_the_ways_says_so():
    got = street.find(_files(), _thing(), 500)
    assert got["stand"] is None and "reach only" in got["why"]


def test_no_paths_says_so():
    f = _files() | {"paths": []}
    f["spaces"] = {"exterior": {"refs": []}}
    assert street.find(f, _thing(), 10)["stand"] is None


def test_noon_is_taken_off_every_verb_and_sent_with_each_shot():
    d = SimpleNamespace()
    seen = {}

    def fake_view(d_, place, strokes, verb, args, space="exterior"):
        seen["args"] = args
        return {}
    orig = verbs.view
    verbs.view = fake_view
    try:
        verbs.run(d, "p", {"strokes": []}, "at", ["thing", "--noon"])
    finally:
        verbs.view = orig
    assert d.noon is True and seen["args"] == ["thing"]


def test_the_daemon_sends_noon_to_the_page():
    from tools.places.look.daemon import Daemon
    sent = {}

    class Page:
        def evaluate(self, js, cam):
            sent.update(cam)
            raise StopIteration
    d = Daemon.__new__(Daemon)
    d.page, d.noon = Page(), True
    with pytest.raises(StopIteration):
        d.shot({"pos": [0, 0, 0]})
    assert sent["noon"] is True


def test_the_page_lights_noon_by_the_weather_day():
    root = Path(__file__).resolve().parents[1] / "places" / "studio" / "web" / "js"
    lighting, agent = (root / "lighting.js").read_text(), (root / "agent.js").read_text()
    assert "export function noonOutside" in lighting and "'Day'" in lighting
    assert "this.mode === 'noon'" in lighting
    assert "setMode('noon')" in agent and "cam.noon" in agent
