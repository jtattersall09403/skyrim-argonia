"""The encounter spacing measure (tools/newworld/ecology/spacing.py): groups, contacts, gaps, stats."""
import numpy as np

from tools.newworld.ecology import spacing as S

U = S.U


def test_groups_chain_within_group_m():
    foes = [{"x": 0, "y": 0, "reach_m": 10}, {"x": 20 * U, "y": 0, "reach_m": 15},
            {"x": 40 * U, "y": 0, "reach_m": 5}, {"x": 500 * U, "y": 0, "reach_m": 8}]
    g = sorted(S.groups_of(foes), key=lambda g: g["x"])
    assert [x["n"] for x in g] == [3, 1]
    assert g[0]["reach_m"] == 15


def test_contacts_in_order_once_per_group():
    s = S.polyline_samples([(0, 0), (1000 * U, 0)])
    groups = [{"x": 600 * U, "y": 10 * U, "reach_m": 20}, {"x": 200 * U, "y": 0, "reach_m": 20}]
    hits = S.contacts(s, groups)
    assert len(hits) == 2
    assert s[hits[0]][0] / U == 180 and s[hits[1]][0] / U == 585   # first sample inside each reach


def test_gaps_count_only_wild_way():
    wild = np.ones(201, bool)          # 200 steps of 5 m
    wild[:20] = False                  # the first 100 m in a place
    got = S.gaps(wild, [60, 120])
    assert got == [S.STEP_M * 40, S.STEP_M * 59, S.STEP_M * 80]
    assert S.gaps(wild, []) == [S.STEP_M * 181]          # nothing met: the whole wild stretch is one gap


def test_stats_minutes_from_skyrim_speeds():
    st = S.stats([100.0, 200.0, 300.0])
    assert st["median_m"] == 200 and st["longest_m"] == 300
    assert st["median_walk_min"] == round(200 / (80.1 / 70) / 60, 1)
    assert st["median_run_min"] == round(200 / (370.0 / 70) / 60, 1)
    assert S.stats([]) == {"n": 0}


def test_worst_windows_by_middle_band():
    C = S.CELL
    pts = [((0.5) * C, 0.5 * C)] * 3 + [(2.5 * C, 2.5 * C)] * 2 + [(40.5 * C, 0.5 * C)]
    got = S.worst_windows(pts, lambda cx, cy: "D1" if cx < 20 else "D2")
    assert got["D1"]["actors"] == 5          # both clusters fit one 5x5 window
    assert got["D2"]["actors"] == 1
