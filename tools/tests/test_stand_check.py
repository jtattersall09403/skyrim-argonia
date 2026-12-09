"""A walk row's stand is a player's only on the walk and open: Karsh-Naal F019's stands were inside a carried cliff,
and three walks judged the cliff's one-sided inside as a fault no player can see."""
import numpy as np

from tools.ingame import fault_origin as FO
from tools.ingame import stand_check as SC


def _box_cloud(lo, hi, step=6.0):
    """Points over the six faces of a box: a closed solid's surface, as shape.py samples a mesh's triangles."""
    xs, ys, zs = (np.arange(a, b + step, step) for a, b in zip(lo, hi))
    pts = []
    for x in (lo[0], hi[0]):
        Y, Z = np.meshgrid(ys, zs); pts.append(np.c_[np.full(Y.size, x), Y.ravel(), Z.ravel()])
    for y in (lo[1], hi[1]):
        X, Z = np.meshgrid(xs, zs); pts.append(np.c_[X.ravel(), np.full(X.size, y), Z.ravel()])
    for z in (lo[2], hi[2]):
        X, Y = np.meshgrid(xs, ys); pts.append(np.c_[X.ravel(), Y.ravel(), np.full(X.size, z)])
    return np.vstack(pts)


def test_a_stand_inside_a_solid_is_enclosed_and_one_beside_it_is_open():
    rock = [("cliff", _box_cloud((-300, -300, -50), (300, 300, 400)))]
    shut, who = SC.enclosed([], "exterior", [0, 0, 0], clouds=rock)
    assert shut and who == ["cliff"]
    shut, _ = SC.enclosed([], "exterior", [600, 0, 0], clouds=rock)   # beside the cliff: open sky and three sides
    assert not shut


def test_plan_distance_to_a_triangle():
    A, B, C = np.array([[0.0, 0]]), np.array([[100.0, 0]]), np.array([[0.0, 100]])
    assert SC._plan_dist(np.array([10.0, 10]), A, B, C)[0] == 0
    assert abs(SC._plan_dist(np.array([-50.0, 50]), A, B, C)[0] - 50) < 1e-6


def test_a_row_cured_twice_and_open_again_is_measured_first():
    log = [{"at": "a", "state": "open"}, {"at": "b", "state": "cured"}, {"at": "c", "state": "reopened"},
           {"at": "d", "state": "cured"}, {"at": "e", "state": "reopened"}]
    rows = [{"id": "F019", "state": "reopened", "what": "shells", "log": log},
            {"id": "F020", "state": "reopened", "what": "x", "log": log[:3]}]
    assert [m["id"] for m in FO.measure_first(rows)] == ["F019"]
    text = FO.churn_text({"places": {}, "total": {"origin": {o: 0 for o in (*FO.ORIGINS, "unset")}, "found": 0, "cures": 0,
                          "seen": 0, "reopened": 0, "latest_rounds": 0, "regression_rate": None, "hold_rate": None,
                          "net": 0, "verdict": "-"}, "measure_first": {"camp": FO.measure_first(rows)}})
    assert "MEASURE THE CAUSE FIRST" in text and "F019" in text


def test_retakes_print_a_stand_not_a_players_instead_of_its_move(tmp_path):
    from tools.ingame import faults as F
    spot = {"pos": [-45300.0, 124491.0, -25.0], "heading": 250.0, "pitch": 10.0, "cell": "Wilderness 0A10600C",
            "worldspace": "ArgoniaBlackMarsh 0A000800"}
    ok = dict(spot, pos=[-45808.0, 124261.0, 0.0])
    row = {"id": "F019", "state": "reopened", "what": "rock shells", "spot": spot, "also": [{"spot": ok}],
           "log": [{"at": "2026-12-09T14:13:32Z", "state": "reopened"}],
           "stand_check": {"at": "2026-12-09", "stands": {
               "F019": {"ok": False, "why": "stand not a player's: enclosed"}, "F019-b": {"ok": True, "why": "open"}}}}
    (tmp_path / "camp").mkdir()
    F.write("camp", [row], tmp_path)
    lines = F.retakes("camp", tmp_path)
    assert lines[0].startswith("# retake-camp-F019: stand not a player's") or lines[1].startswith("# retake-camp-F019:")
    assert sum(ln.startswith("tools/ingame/hand.sh retake-camp-F019-b") for ln in lines) == 1
    assert not any(ln.startswith("tools/ingame/hand.sh retake-camp-F019 ") for ln in lines)
