"""A camera under a building's porch or eave is inside its box but not inside the building (capture.enclosed)."""
import numpy as np

from tools.places import shape
from tools.places.look import capture


class _Shell:
    """A 1000 x 600 house of walls 300 high on z 0..300 with a flat roof, and a roof-only porch 400 deep to its west."""
    def __init__(self):
        pts = []
        for z in range(0, 301, 25):
            for x in range(0, 1001, 25):
                pts += [(x, 0, z), (x, 600, z)]
            for y in range(0, 601, 25):
                pts += [(0, y, z), (1000, y, z)]
        for x in range(-400, 1001, 25):
            for y in range(0, 601, 25):
                pts.append((x, y, 320))
        self.P = np.asarray(pts, float)


def _house():
    return {"id": "h", "kind": "building", "model": "m.nif", "m": np.eye(4).tolist(), "lo": [-400, 0, 0],
            "hi": [1000, 600, 330]}


def test_inside_walls_is_enclosed_under_the_porch_is_not(monkeypatch):
    monkeypatch.setattr(shape, "posed", lambda p: _Shell())
    h = _house()
    assert capture.enclosed(h, (500, 300, 160))
    assert not capture.enclosed(h, (-200, 300, 160))   # under the porch roof, open to the west
    assert capture.camera_inside((500, 300, 160), [h], 0.0) is not None
    assert capture.camera_inside((-200, 300, 160), [h], 0.0) is None


def test_no_mesh_read_keeps_the_box(monkeypatch):
    def boom(p):
        raise FileNotFoundError
    monkeypatch.setattr(shape, "posed", boom)
    assert capture.camera_inside((-200, 300, 160), [_house()], 0.0) is not None


def test_failed_banner_leaves_the_frame_centre_clear():
    """A failed capture's banner sits at the foot of the image, so the subject framed at the centre stays readable."""
    from PIL import Image
    from tools.places.look import capture
    img = capture.banner(Image.new("RGB", (900, 600), (0, 0, 255)), "the subject fills 0.5% of the frame " * 3)
    assert img.getpixel((450, 300))[:3] == (0, 0, 255)
    assert img.getpixel((450, 595))[:3] != (0, 0, 255)


def test_scale_figure_stands_beside_a_small_subject():
    """The 1.8 m figure stands off a small subject's box, so the subject at the frame's centre is not hidden by it."""
    from tools.places.look import draw, geom
    cam = {"pos": [0.0, -500.0, 100.0], "target": [0.0, 0.0, 100.0], "w": 900, "h": 600, "fov": 50.0}
    lo, hi = [-8.0, -8.0, 90.0], [8.0, 8.0, 110.0]
    x, y = draw.figure_spot(cam, lo, hi)
    assert abs(x) >= 8 + draw.FIGURE_GAP - 1e-6 and abs(y) < 1e-6
    sub = geom.project(cam, [[0.0, 0.0, 100.0]])[0]
    fig = geom.project(cam, [[x, y, 100.0]])[0]
    assert abs(fig[0] - sub[0]) > 20


def test_scale_figure_stands_in_a_doorway_when_asked():
    """A named figure point stands the figure there (a doorway's sill, on that floor), not beside the subject on the
    ground; without a height it stands on the ground at that point."""
    from tools.places.look import draw
    cam = {"pos": [0.0, -500.0, 100.0], "target": [0.0, 0.0, 100.0], "w": 900, "h": 600, "fov": 50.0}
    sub = {"lo": [-50.0, -10.0, 0.0], "hi": [50.0, 10.0, 200.0]}
    assert draw.figure_foot(cam, lambda x, y: 5.0, dict(sub, figure=[3.0, -20.0, 94.0])) == (3.0, -20.0, 94.0)
    assert draw.figure_foot(cam, lambda x, y: 5.0, dict(sub, figure=[3.0, -20.0])) == (3.0, -20.0, 5.0)
    x, y, z = draw.figure_foot(cam, lambda x, y: 5.0, sub)
    assert abs(x) >= 50 + draw.FIGURE_GAP - 1e-6 and z == 5.0


def test_the_piece_stood_on_is_the_floor_not_an_enclosure(monkeypatch):
    """A camera on a ship's deck, rails and rigging round it, stands on the ship: it is not inside it."""
    monkeypatch.setattr(shape, "posed", lambda p: _Shell())
    h = _house()
    assert capture.camera_inside((500, 300, 160), [h], 0.0) is not None
    assert capture.camera_inside((500, 300, 160), [h], 0.0, floor={"h"}) is None


def test_every_building_of_the_ship_stood_on_is_floor(monkeypatch):
    """On a ship's deck the camera stands in its rigging's box too: the hull and the rigging are one cluster, and a
    building of another cluster round the camera still blocks."""
    from tools.places.look import framing
    monkeypatch.setattr(shape, "posed", lambda p: _Shell())
    hull = _house() | {"id": "hull", "cluster": "ship"}
    rig = _house() | {"id": "rig", "cluster": "ship"}
    other = _house() | {"id": "shed", "cluster": "b02", "m": [[1, 0, 0, 150], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]}
    class _Flat:
        def height(self, x, y):
            return 0.0
    assert framing.blocker([hull, rig], _Flat())((500, 300, 160)) is not None
    assert framing.blocker([hull, rig], _Flat())((500, 300, 160), None, "hull") is None
    assert framing.blocker([hull, rig, other], _Flat())((500, 300, 160), None, "hull") is not None
    loose = [hull | {"cluster": None}, rig | {"cluster": None}]   # no cluster: laid at one origin is one thing
    assert framing.blocker(loose, _Flat())((500, 300, 160), None, "hull") is None


def test_the_deck_stood_on_is_ground_not_an_occluder():
    """A view along a ship's deck: the deck under the camera fills most of the frame as its ground."""
    ids = np.full((30, 30), 100)
    ids[:5] = capture.NOTHING
    table = [("hull",)]
    s = capture.score(ids, table, 100, set(), None, {"hull": {"edid": "Ship", "kind": "building"}})
    assert "covers" in " ".join(s.get("why") or [s.get("capture", "")]) or s["capture"] == "failed"
    s = capture.score(ids, table, 100, set(), None, {}, floor={"hull"})
    assert s["capture"] == "good" and s["land"] > 0.8
