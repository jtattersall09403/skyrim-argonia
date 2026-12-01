"""The shore's wave markers sit on the sea's waterline only, a spacing apart; the music-over-background rule passes a
mix at Skyrim's gap and fails one whose bed or call is too loud."""
import numpy as np

from tools.newworld.music import gap as G
from tools.newworld.world import shore_sound as W

KINDS = ["bay", "lake", "ocean", "river", "shallow-coast"]


def world():
    """60 x 200 samples: ocean on the left third, a lake inland on the right, land between."""
    kind = np.full((60, 200), KINDS.index("river"), np.uint8)
    flags = np.zeros((60, 200), np.uint8)
    flags[:, :60] = 1
    kind[:, :60] = KINDS.index("ocean")
    flags[20:40, 150:170] = 1
    kind[20:40, 150:170] = KINDS.index("lake")
    return kind, flags


def test_waterline_is_beside_the_sea_only():
    kind, flags = world()
    e = W.waterline(kind, flags, KINDS)
    cols = np.nonzero(e)[1]
    assert set(cols) == {60}            # the first land column beside the ocean, none round the lake


def test_markers_a_spacing_apart_on_the_waterline():
    kind, flags = world()
    e = W.waterline(kind, flags, KINDS)
    pts = W.pick(e, 20.0)
    assert len(pts) == 3                # 60 rows of waterline at a spacing of 20
    assert all(e[r, c] for r, c in pts)
    d = [abs(a[0] - b[0]) for a, b in zip(pts, pts[1:])]
    assert min(d) >= 10


def man(music, bed, call, kind="explore"):
    return {"kind": kind, "region": "tulmek-washes", "layers": [
        {"src": "music:x", "layer": "music", "loop": True, "lufs_in_mix": music},
        {"src": "a", "layer": "bed", "loop": True, "lufs_in_mix": bed},
        {"src": "b", "layer": "birds", "loop": False, "lufs_in_mix": call}]}


def test_rule(monkeypatch):
    monkeypatch.setattr(G, "rule", lambda: {"marsh": (9.6, 3.8), "town": (9.5, -2.2)})
    monkeypatch.setattr(G, "kind_of", lambda r: "marsh")
    rows = {r["mix"]: r for r in G.check({"ok": man(-30, -42, -36), "loud-bed": man(-30, -31, -36),
                                          "loud-call": man(-30, -42, -20), "fight": man(-30, -42, -20, "combat")})}
    assert rows["ok"]["ok"] and rows["fight"]["ok"]
    assert not rows["loud-bed"]["ok"] and not rows["loud-call"]["ok"]
    assert rows["loud-bed"]["bed_gap"] == 1.0
