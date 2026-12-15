"""A room's sheet (`in <room> overview --walls`): the plan and the door view, then each wall at eye height from the
furnished middle, all in one call."""
import numpy as np

from tools.places.look import geom, verbs


class G:
    T = [0]

    def centres(self):   # floor along a narrow room, x 100..900 at y 300
        return np.array([[x, 300.0, 0.0] for x in (100.0, 500.0, 900.0)] + [[500.0, y, 0.0] for y in (100.0, 500.0)])


class Sc:
    space = "room"
    ground = G()


def test_each_wall_seen_from_the_floor_farthest_from_it(monkeypatch):
    monkeypatch.setattr(verbs, "first_step_in", lambda sc, at, box: np.asarray(at))
    monkeypatch.setattr(verbs, "_floor_at", lambda sc, x, y: 100.0)
    cams = verbs.wall_cams(Sc(), {"box": [[0, 0, 100], [1000, 600, 300]]}, 768, 576)
    assert [c["label"] for c in cams] == ["north wall", "east wall", "south wall", "west wall"]
    assert [c["pos"][:2] for c in cams] == [[500.0, 100.0], [100.0, 300.0], [500.0, 500.0], [900.0, 300.0]]
    assert all(c["pos"][2] == 100.0 + geom.EYE for c in cams)
    assert cams[0]["target"][1] > 100 and cams[1]["target"][0] > 100 and cams[2]["target"][1] < 500 and cams[3]["target"][0] < 900


def test_overview_takes_walls():
    src = open(verbs.__file__).read()
    assert '"walls": False' in src and "wall_cams(sc, c2, w, h)" in src


def test_at_tries_are_judged_by_ids_alone_and_only_the_good_one_is_drawn(monkeypatch):
    """`at`'s framing tries: each scored from its id buffer (no colour render); the first good one drawn whole."""
    from PIL import Image

    class S:
        def ground_under(self, lo, hi):
            return 0.0
    monkeypatch.setattr(verbs.framing, "candidates", lambda *a, **k: [("se", "eye", 1.0, False), ("sw", "eye", 1.0, False), ("ne", "eye", 1.0, False)])
    monkeypatch.setattr(verbs, "make_cam", lambda *a, **k: {"w": 8, "h": 6})
    calls = []

    def shot(c, th):
        calls.append(bool(c.get("ids_only")))
        good = len(calls) >= 3
        img = None if c.get("ids_only") else Image.new("RGB", (8, 6))
        return img, {"score": {"capture": "good" if good else "failed", "subject_seen": 0.5}}
    th = {"name": "jug", "kind": "piece", "lo": [0, 0, 0], "hi": [1, 1, 1], "pieces": []}
    out = verbs.framed(S(), "p", th, "se", "eye", 8, 6, {}, "room", "room", set(), True, shot, lambda c, t: c)
    assert calls == [True, True, True, False]          # three tries by ids, one picture
    assert out["capture"] == "good" and out["timing"]["tries"] == 3
