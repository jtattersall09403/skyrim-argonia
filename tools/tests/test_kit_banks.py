"""A cliff of land at a kit city's foot graded back to a bank (tools/places/kit_banks.py)."""
import json

import numpy as np
import pytest

from tools.places import kit_banks as B
from tools.places import kit_ends as E
from tools.places import kit_land as L


def cliff():
    """Water to the west, a hill 900 high standing straight out of it; a wall far to the south."""
    A = np.full((60, 60), -60.0)
    A[:, 20:] = 900.0
    y, _ = np.mgrid[:60, :60]
    return A, np.minimum((y + 4) * 128.0, 2500.0)


def test_a_cliff_is_found_and_graded_to_a_bank_with_nothing_raised():
    A, near = cliff()
    pick, found = B.groups(A, near)
    assert len(found) == 1
    D = B.graded(A, pick, near)
    assert D.max() <= 0 and (D[A < B.WATER] == 0).all()
    mid = B.slopes(A + D)[15:50]
    assert np.percentile(mid[mid > 0], 90) < 50 and not B.groups((A + D)[15:50], near[15:50])[1]


def test_the_apron_of_a_piece_is_never_moved():
    A, near = cliff()
    near[30:32] = 128.0
    assert (B.graded(A, B.groups(A, near)[0], near)[30:32] == 0).all()


def test_a_spike_and_a_thin_dyke_at_the_water_are_worn_down_and_a_mound_is_left():
    A, near = np.full((40, 40), -60.0), np.full((40, 40), 900.0)
    A[10, 10] = 130.0                                    # one spike out of the water
    A[20:30, 20] = 130.0                                 # a dyke one vertex wide
    y, x = np.mgrid[:40, :40]
    A = np.maximum(A, 110 - 50 * np.hypot(y - 10, x - 30) / 2)       # a round mound
    assert B.crests(A, near)[1].any()
    D = B.worn(A, near)
    assert D.max() <= 0 and not B.crests(A + D, near)[1].any()
    assert (A + D)[10, 10] < 20 and ((A + D)[21:29, 20] < 40).all() and D[10, 30] == 0


def test_a_bank_never_takes_in_a_cell_no_place_carries():
    D = np.zeros((40, 40))
    D[5, 5] = D[5, 32] = -8.0                # inside cell 0,0; on the edge it shares with 1,0
    cells, beyond = B.by_cell(D, 0, 0, {(0, 0)})
    assert beyond == 1 and dict(cells) == {(0, 0): {(5, 5): -8.0}}
    cells, beyond = B.by_cell(D, 0, 0, {(0, 0), (1, 0)})
    assert not beyond and cells[0, 0][5, 32] == cells[1, 0][5, 0] == -8.0


def test_a_thin_low_strip_between_two_waters_goes_under_and_an_island_or_a_quay_stays():
    A, near = np.full((40, 40), -100.0), np.full((40, 40), 900.0)
    A[5:20, 10:12] = 8.0                                 # two vertices wide, just over the water
    for k in range(10):
        A[25 + k, 20 + k] = 16.0                         # one wide, on the slant: the zigzag
    A[5:10, 25:31] = 16.0                                # an island a player can stand on
    A[30:38, 5] = 16.0
    near[30:38, 5] = 0.0                                 # a quay's own ground
    A[2, 30:38] = 8.0                                    # the province's own strip
    own = np.full(A.shape, -100.0)                       # the province's ground: water, but for that strip
    own[:4] = A[:4]
    D = B.slivers(A, near, own)
    now = A + D
    assert D.max() <= 0 and (now[6:19, 10:12] < B.WATER).all() and all(now[25 + k, 20 + k] < B.WATER for k in range(10))
    assert (D[6:9, 26:30] == 0).all() and (D[30:38, 5] == 0).all() and (D[:4] == 0).all()


def dyke():
    """The province's own shore: a dyke one vertex wide and 80 high (Ysan's), one two wide, a spike; a mound with a crest on it."""
    A = np.full((60, 60), -56.0)
    A[10:30, 12], A[10:30, 24:26], A[45, 12] = 80.0, 120.0, 200.0
    A[36:56, 36:56] = 24.0
    A[38:54, 37] = 160.0
    return A, np.full(A.shape, 900.0)


def low(A, own):
    return B.strips(A) & (A <= B.CREST - 8) & (A < own)            # a step of the land or more under CREST


def test_a_crest_of_the_provinces_own_is_worn_and_none_of_it_goes_under():
    A, near = dyke()
    assert B.crests(A, near)[1][10:30, 12].any()
    now = A + B.shore(A, near, A)
    assert ((now >= 0) == (A >= 0)).all() and (now <= A).all()
    assert not B.crests(now, near)[1].any() and not low(now, A).any()
    assert not B.shore(now, near, A).any()                       # a second run changes nothing


def test_a_cliffs_foot_that_is_a_strip_is_graded_and_stays_dry():
    A, near = cliff()
    A[:, 40:] = -60.0
    A[20:40, 45] = 900.0                                         # a wall of land one vertex wide off the hill
    now = A + B.shore(A, near, A, B.groups(A, near)[0])
    assert ((now >= 0) == (A >= 0)).all() and not low(now, A)[near < B.REACH].any()


def test_a_strip_our_own_rows_raised_goes_back_under_and_the_ground_beside_it_stays():
    own, near = dyke()
    A = own.copy()
    A[10:30, 16] = 72.0                                          # raised out of the province's water, and a crest too
    now = A + B.shore(A, near, own)
    assert (now[10:30, 16] < 0).all() and ((now >= 0) == (own >= 0)).all()
    assert not B.shore(now, near, own).any()


def test_a_strip_an_earlier_run_wore_low_is_told_and_left_dry():
    own, near = dyke()
    A = own.copy()
    A[10:30, 12] = 8.0
    assert B.worn_low(A, near, own)[12:28, 12].all()
    assert (A + B.shore(A, near, own))[10:30, 12].min() == 8.0


@pytest.fixture
def place(tmp_path, monkeypatch):
    """A place on the made-up shore, whose one row raised a strip out of the water; -> (its land.jsonl, the province)."""
    own, near = dyke()
    f = tmp_path / "newworld/places/p/land.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text(json.dumps({"cell": [0, 0], "verts": [[r, 16, 128.0] for r in range(10, 30)], "by": "kit", "why": "k"}) + "\n")

    def ground(places):
        A = own.copy()
        for (x, y), d in L.patched(places)[0].items():
            A[y, x] += d
        return A, near, 0, 0, {c: "p" for c in ((0, 0), (0, 1), (1, 0), (1, 1))}
    for m in (B, L):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    monkeypatch.setattr(B, "ground", ground)
    monkeypatch.setattr(B, "water", lambda: 0.0)
    monkeypatch.setattr(B.K, "rows_of", lambda p: [])
    return f, own


def rows(f):
    return [json.loads(ln) for ln in f.read_text().splitlines()]


def crossings(f, own):
    return L.crossings(rows(f), lambda x, y: own[y, x], lambda x, y: 0.0)


def test_the_run_writes_what_the_draft_check_passes_and_a_second_run_writes_nothing(place):
    f, own = place
    assert B.main(["p", "--write"]) == 0
    first = f.read_text()
    assert len(rows(f)) > 1 and not crossings(f, own)
    assert B.main(["p", "--write"]) == 0 and f.read_text() == first


def test_the_run_writes_nothing_where_a_vertex_would_cross(place, monkeypatch):
    f, own = place
    before, settled = f.read_text(), B.settled
    monkeypatch.setattr(B, "settled", lambda *a: np.where(own == 80.0, -120.0, settled(*a)))        # main's tool: the dyke sunk
    with pytest.raises(SystemExit, match="cross the waterline"):
        B.main(["p", "--write"])
    assert f.read_text() == before


def test_the_one_rule_of_the_waterline():
    """A vertex is judged from the kit's ground to the ground with every row on it."""
    def judged(own, *rows):
        got = L.crossings([{"cell": [0, 0], "verts": [[3, 2, d]], "by": by, "why": why} for by, why, d in rows],
                          lambda x, y: own, lambda x, y: 0.0)
        return [(a, b) for _, _, a, b in got]
    assert judged(80.0, ("agent", B.WHY, -120.0)) == [(80.0, -40.0)]                      # Ysan's vertex
    assert judged(80.0, ("agent", B.WHY, -64.0), ("agent", L.WHY, -56.0)) == [(80.0, -40.0)]     # two rows, neither alone
    assert judged(80.0, ("agent", L.WHY, -120.0)) and judged(80.0, ("agent", "by hand", -120.0))
    assert not judged(80.0, ("kit", "k", -120.0)) and not judged(80.0, ("agent", B.WHY, -72.0))  # a harbour the kit dug; a bank
    assert not judged(-40.0, ("kit", "k", 56.0), ("agent", B.WHY, -56.0))                 # raised by the kit, taken back
    assert judged(-40.0, ("kit", "k", 56.0), ("agent", "by hand", -56.0))
    assert not judged(-40.0, ("agent", E.WHY, 80.0)) and judged(-40.0, ("agent", "by hand", 80.0))
    assert not judged(-40.0, ("agent", E.WHY, 56.0), ("agent", B.WHY, -56.0))
    assert judged(-40.0, ("kit", "k", 56.0), ("agent", "by hand", -56.0), ("agent", B.WHY, 0.0))         # the hand row's crossing
    assert judged(-40.0, ("agent", "by hand", 200.0), ("agent", E.WHY, 8.0))
    row = {"cell": [0, 0], "verts": [[3, 2, 80.0]], "by": "agent", "why": E.WHY}
    assert L.crossings([row], lambda x, y: -40.0, lambda x, y: 0.0, kit_place=False)
    assert not L.crossings([{"cell": [0, 0], "verts": [[3, 2, -90.0]]}], lambda x, y: None, lambda x, y: 0.0)


def test_land_under_paving_stops_at_the_water_where_the_province_is_dry():
    """The land under low paving at the shore went down to -8 beside the water."""
    P = np.array([[x, y, 2.0] for x in range(0, 257, 32) for y in range(0, 257, 32)], float)
    own = lambda x, y: 40.0  # noqa: E731
    assert min(40.0 + d for d in L.lowered(P, own)[0].values()) < 0
    change, over = L.lowered(P, own, floor=L.dry_floor(own, own, 0.0))
    assert over and {40.0 + d for d in change.values()} == {0.0}
    sea = lambda x, y: -40.0  # noqa: E731
    assert min(40.0 + d for d in L.lowered(P, own, floor=L.dry_floor(sea, own, 0.0))[0].values()) < 0     # ground the kit raised


def test_a_yards_ground_is_raised_but_water_in_it_is_not_raised_dry():
    X = Y = np.array([0.0, 128.0])
    at = lambda x, y: -40.0 if x else 8.0  # noqa: E731
    up = L.levelled((-10, -10, 200, 200), X, Y, np.full((2, 2), 80.0), np.ones((2, 2)), at, 0.0)
    assert up == {(0, 0): 72.0, (0, 1): 72.0}


def test_a_strip_at_a_height_between_the_lands_steps_settles_too():
    """Giovesse's kit rows leave heights that are no multiple of 8: a dyke at 93 was worn to 45, and every later run failed on it."""
    own, near = dyke()
    A = own + np.where(own == 80.0, 13.0, 0.0)
    now = A + B.settled(A, near, own)
    assert not B.crests(now, near)[1].any() and not B.worn_low(now, near, own).any() and not B.settled(now, near, own).any()


def test_a_second_run_does_nothing_where_a_cliff_gives_way_and_where_it_cannot():
    for high in (900.0, 2400.0):
        A, near = cliff()
        A[:, 20:] = high
        near[25:35] = np.minimum(near[25:35], 300.0)             # a piece close by, whose ground cannot be graded whole
        now = A + B.settled(A, near, A)
        assert not B.settled(now, near, A).any() and ((now >= 0) == (A >= 0)).all()
    A, near = cliff()
    assert B.settled(A, near, A).any()


def test_a_strip_that_this_tools_rows_wore_low_fails_the_check_until_they_are_out(place, capsys):
    f, own = place
    B.main(["p", "--write"])
    good = f.read_text()
    f.write_text(good + json.dumps({"cell": [0, 0], "verts": [[20, 12, -40.0]], "by": "agent", "why": B.WHY}) + "\n")
    assert B.main(["p"]) == 1 and "cell 0,0 vertex 20,12" in capsys.readouterr().out
    f.write_text(good + json.dumps({"cell": [0, 0], "verts": [[20, 12, -40.0]], "by": "agent", "why": "another tool"}) + "\n")
    B.main(["p"])
    assert "wore low" not in capsys.readouterr().out


def test_the_paving_check_says_why_land_stays_over_low_paving(monkeypatch, capsys):
    P = np.array([[x, y, 2.0] for x in range(0, 257, 32) for y in range(0, 257, 32)], float)
    monkeypatch.setattr(L, "patched", lambda places: ({}, {}))
    monkeypatch.setattr(L, "paving", lambda places: P)
    monkeypatch.setattr(L, "water", lambda: 0.0)
    for h in (40.0, 0.0):                                        # before its rows are written, and after
        monkeypatch.setattr(L, "ground", lambda total, places, h=h: lambda x, y: h)
        assert L.main(["p"]) == 1 and "has to be dug" in capsys.readouterr().out


def test_a_crossing_written_before_the_rule_is_owed_and_a_new_one_fails(tmp_path):
    f = [((0, 1), (3, 2), 24.0, -40.0), ((0, 1), (3, 3), 24.0, -40.0)]
    row = lambda *v: json.dumps({"key": "0,1", "verts": v, "why": "its lane's to cure"}) + "\n"
    assert len(L.owed("p", tmp_path, f)[0]) == 2
    (tmp_path / L.OWED).write_text(row([3, 2]))
    bad, n = L.owed("p", tmp_path, f)
    assert n == 1 and len(bad) == 1 and "(3,3)" in bad[0]
    bad, n = L.owed("p", tmp_path, [])                           # cured: the row goes, by the command the line gives
    assert n == 0 and "owedlist drop p" in bad[0]


def test_a_sheer_shore_is_laid_back_and_no_vertex_crosses_the_water():
    j, i = np.mgrid[0:20, 0:20]
    A = np.where(i + j < 18, -16.0, 112.0)                # a slanting lip: its water line is a stair
    near = np.full(A.shape, 1000.0)
    spot = j < 12
    D = B.laid_back(A, near, spot)
    C = A + D
    assert ((A < 0) == (C < 0)).all() and (D[A < 0] == 0).all() and (D[~spot] == 0).all() and (D % 8 == 0).all()
    lip = (i + j == 18) & spot
    assert (C[lip] == B.LOW).all()                # as far over as the bed is under: the line runs mid-square
    assert (C[(i + j > 24) & spot] == 112).all()          # the land behind stands
    assert not B.laid_back(C, near, spot).any()   # a second run finds nothing
    assert not B.laid_back(A, near * 0, spot).any()       # beside a wall nothing is taken


def test_a_stair_at_the_waters_edge_is_found_and_a_laid_shore_is_none(tmp_path, monkeypatch):
    j, i = np.mgrid[0:20, 0:20]
    A, near = np.where(i + j < 18, -16.0, 112.0), np.full((20, 20), 1000.0)
    q, = B.stairs(A, near)
    assert len(q) == 17
    assert not B.stairs(A + B.laid_back(A, near, np.ones(A.shape, bool)), near)
    assert not B.stairs(np.where(i < 9, -16.0, 112.0), near)              # a shore along the squares has no corner
    assert not B.stairs(A, near * 0) and not B.stairs(A, near + B.SEEN)   # a piece on it hides it; far off is the province's
    (tmp_path / "newworld/places/p").mkdir(parents=True)
    monkeypatch.setattr(B, "ROOT", tmp_path)
    (tmp_path / "newworld/places/p/place.json").write_text(json.dumps(
        {"draft": {"accepted_checks": [{"check": "shore", "ids": ["1000,1000"], "why": "looked at"}]}}))
    assert B.seen((1100, 1000), ["p"]) and not B.seen((3000, 1000), ["p"])


def test_a_saw_is_found_and_its_teeth_taken_out_with_no_vertex_across_the_water():
    j, i = np.mgrid[0:30, 0:30]
    d = j - i                                              # a slant the squares are not split along
    A, near = np.where(d < 0, -16.0, np.where(d < 2, 40.0, 100.0)), np.full((30, 30), 1000.0)
    assert B.teeth(A).max() >= B.TOOTH and B.stairs(A, near)
    D = B.smoothed(A, near, np.ones(A.shape, bool))
    assert ((A < 0) == (A + D < 0)).all() and (D <= 0).all() and D.min() >= -B.MOST and (D % 8 == 0).all()
    assert B.teeth(A + D).sum() < B.teeth(A).sum() / 2 and not B.stairs(A + D, near)
    assert not B.smoothed(A, near * 0, np.ones(A.shape, bool)).any()
    flat = np.where(j < 9, -16.0, 40.0)
    assert not B.teeth(flat).any()
