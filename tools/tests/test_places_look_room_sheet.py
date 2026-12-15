"""A room's sheet (`in <room> overview --walls`): the plan and the door view, then each wall at eye height from the
furnished middle, all in one call."""
import numpy as np

from tools.places.look import geom, verbs


class Sc:
    space = "room"


def test_four_walls_at_eye_height_from_the_middle(monkeypatch):
    monkeypatch.setattr(verbs, "first_step_in", lambda sc, at, box: np.asarray(at))
    monkeypatch.setattr(verbs, "_floor_at", lambda sc, x, y: 100.0)
    cams = verbs.wall_cams(Sc(), {"box": [[0, 0, 100], [1000, 600, 300]]}, 768, 576)
    assert [c["label"] for c in cams] == ["north wall", "east wall", "south wall", "west wall"]
    for c in cams:
        assert c["pos"] == [500.0, 300.0, 100.0 + geom.EYE] and c["space"] == "room"
    assert cams[0]["target"][1] > 300 and cams[1]["target"][0] > 500 and cams[2]["target"][1] < 300 and cams[3]["target"][0] < 500


def test_overview_takes_walls():
    src = open(verbs.__file__).read()
    assert '"walls": False' in src and "wall_cams(sc, c2, w, h)" in src
