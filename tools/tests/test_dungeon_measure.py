"""The dungeon measuring's own parts, on made-up data: no game file is read."""
import struct

import numpy as np
import pytest

from tools.dungeon_measure import describe, page, rooms, traps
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


def test_a_fire_that_asks_the_players_level_reads_as_steps():
    def effect(mag, lo, hi):
        c = [("CTDA", struct.pack("<B3xfHHIIIIi", op << 5, v, 80, 0, 0, 0, 2, 0x14, -1)) for op, v in ((3, lo), (4, hi)) if v]
        return {"sig": "MGEF", "edid": "e", "name": "Fire", "vmad": {}, "subs": c}, mag
    fx = [effect(5, 0, 6), effect(9, 6, 0)]
    subs = [("SPIT", bytes(36))]
    for i, (_, mag) in enumerate(fx):
        subs += [("EFID", struct.pack("<I", 10 + i)), ("EFIT", struct.pack("<fII", mag, 0, 2))]
    bases = {1: {"sig": "SPEL", "edid": "s", "name": None, "vmad": {}, "subs": subs}, 10: fx[0][0], 11: fx[1][0]}
    assert traps.nums({"bases": bases}, 1) == "5/9 Fire for 2 s (by the player's own level: above 6)"


def test_a_traps_six_steps_come_from_its_script():
    p = {**{f"lvldamage{i}": i * 10 for i in range(1, 7)}, **{f"lvlthreshold{i}": i for i in range(1, 6)}}
    b = {"sig": "ACTI", "edid": "T", "vmad": {"beartrap": p}, "subs": []}
    r = {"edid": "T", "damage": traps.damage({"bases": {}}, b)}
    assert page.steps(r) == "10, 20, 30, 40, 50, 60 (above level 1, 2, 3, 4, 5)"


def test_a_colour_far_from_its_floor_reads_as_far():
    import numpy as np

    from tools.dungeon_measure import visible
    assert abs(visible.lab(np.ones(3))[0] - 100) < 0.5
    assert abs(visible.lab(np.zeros(3))[0]) < 0.5
    got = visible.light_at(np.zeros(3), np.full(3, 0.1), [(np.array([100.0, 0, 0]), np.ones(3), 200.0), (np.array([900.0, 0, 0]), np.ones(3), 200.0)])
    assert abs(got["light"] - 0.6) < 1e-6 and got["lamps"] == 1


def test_a_turn_about_z_is_clockwise():
    import math

    import numpy as np

    from tools.dungeon_measure import visible
    assert np.allclose(visible.turn((0, 0, math.pi / 2)) @ [0, 1, 0], [1, 0, 0], atol=1e-9)


def test_the_edge_of_a_turned_box_is_measured_to_its_side():
    import math

    from tools.dungeon_measure import ambush
    r = {"pos": (0, 0, 0), "rot": (0, 0, math.pi / 2), "prim": ((70, 700, 70), 1)}
    assert abs(ambush.edge((770, 0, 0), r) - 1) < 1e-6
    assert abs(ambush.edge((0, 770, 0), r) - 10) < 1e-6
    assert ambush.edge((0, 0, 0), r) == 0


def test_an_attack_reads_as_its_blow_and_what_it_adds():
    from tools.dungeon_measure import beasts
    a = {"event": "attackStart_AttackLeft1", "mult": 1.5, "power": False, "knockdown": 1.0, "stagger": 0.5, "at_deg": -70, "spell": "Venom"}
    assert beasts.blow(a, 60) == "AttackLeft1 90 (knocks down, staggers, at -70°, Venom)"
    assert beasts.blow({**a, "mult": 0.0, "knockdown": 0, "stagger": 0.0, "at_deg": 0}, 60) == "AttackLeft1 no blow (Venom)"


def test_an_attack_list_is_the_same_in_any_order_and_with_any_spell():
    from tools.dungeon_measure import beasts
    a, b = {"event": "x", "mult": 1.0}, {"event": "y", "mult": 2.0}
    assert beasts.plain([a, b]) == beasts.plain([b, {**a, "spell": "Venom"}]) != beasts.plain([a, a])
