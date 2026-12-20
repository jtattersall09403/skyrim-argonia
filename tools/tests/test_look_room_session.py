"""A room worked stroke by stroke is brought on in memory, never loaded again (2026-12-20: Gideon's BathInn)."""
import json

from tools.places.look import daemon


class _Sc:
    built = 0

    def __init__(self, place, ops, space="exterior", state=None):
        _Sc.built += 1
        self.got = []

    def advance(self, ops):
        self.got.append(ops)
        return True


def test_a_rooms_next_stroke_advances_its_scene_never_rebuilds_it(monkeypatch):
    monkeypatch.setattr(daemon, "Scene", _Sc)
    d = daemon.Daemon.__new__(daemon.Daemon)
    d.scenes, d.drew = {}, {}
    s1 = [[{"op": "ref.add", "space": "Bath", "n": 1}]]
    a = d.scene("p", s1, "Bath")
    b = d.scene("p", s1 + [[{"op": "ref.move", "space": "Bath", "n": 2}]], "Bath")
    assert a is b and _Sc.built == 1 and a.got == [[{"op": "ref.move", "space": "Bath", "n": 2}]]
    assert len(d.scenes) == 1 and json.loads(next(iter(d.scenes))[2])[-1]["n"] == 2
    monkeypatch.setattr("tools.places.look.verbs.units_aware", lambda sc, place: None)
    d.scene("p", [], "exterior")
    assert _Sc.built == 2
