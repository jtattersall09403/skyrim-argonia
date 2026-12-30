"""The dungeon measuring's own parts, on made-up data: no game file is read."""
import numpy as np
import pytest

from tools.dungeon_measure import describe, page, rooms
from tools.dungeon_measure.kinds import kind


def floor(rects: list[tuple[float, float, float, float]], step: float = 100.0) -> dict:
    """A walking mesh over rectangles (x0, y0, x1, y1) of whole squares, joined where squares touch."""
    cells = {(i, j) for x0, y0, x1, y1 in rects for i in range(int(x0 / step), int(x1 / step)) for j in range(int(y0 / step), int(y1 / step))}
    vs: dict = {}

    def v(i, j):
        return vs.setdefault((i, j), len(vs))
    t = []
    for i, j in sorted(cells):
        a, b, c, d = v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)
        t += [(a, b, c), (a, c, d)]
    edge: dict = {}
    for n, tri in enumerate(t):
        for k in range(3):
            edge.setdefault(frozenset((tri[k], tri[(k + 1) % 3])), []).append((n, k))
    e = np.full((len(t), 3), -1)
    for two in edge.values():
        if len(two) == 2:
            (a, i), (b, j) = two
            e[a][i], e[b][j] = b, a
    return {"v": np.array([(i * step, j * step, 0.0) for i, j in vs]), "t": np.array(t), "e": e, "f": np.zeros(len(t), int), "links": [], "doors": []}


def test_two_rooms_and_the_passage_between_them():
    parts = rooms.cut(rooms.mesh({1: floor([(0, 0, 800, 800), (800, 300, 1800, 500), (1800, 0, 2600, 800)])}))["parts"]
    assert sum(p["room"] for p in parts) == 2
    assert sum(p["m2"] for p in parts) == pytest.approx((2 * 800 * 800 + 1000 * 200) / 4900, rel=0.01)


def test_one_square_hall_is_one_room():
    assert [p["room"] for p in rooms.cut(rooms.mesh({1: floor([(0, 0, 1000, 1000)])}))["parts"]] == [True]


@pytest.mark.parametrize("edid,group", [("TrapTripwire01", "trigger"), ("TrapSpear01", "trap"), ("NorPortcullis", "barrier"), ("TrapBoneAlarmVertical", "alarm")])
def test_kinds(edid, group):
    assert kind({"sig": "ACTI", "edid": edid, "model": None, "vmad": {}})[0] == group


def test_plural_and_table():
    assert describe.count(["bear trap", "bear trap"]) == "2 bear traps"
    assert page.table(["a"], [["x|y"]]).splitlines()[-1] == "| x/y |"


def test_put_fills_only_between_the_marks(tmp_path, monkeypatch):
    p = tmp_path / "p.md"
    p.write_text("before\n<!-- table:x -->\nold\n<!-- /table -->\nafter\n")
    monkeypatch.setattr(page, "PAGE", p)
    page.put("x", "new")
    assert p.read_text() == "before\n<!-- table:x -->\nnew\n<!-- /table -->\nafter\n"
