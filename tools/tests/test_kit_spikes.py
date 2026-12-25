"""Land that climbs through a kit wall shows as teeth before it: found, and brought down only where nobody sees it go."""
import numpy as np

from tools.places import kit_spikes as S


def box(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float)
    c = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array([c[list(t)] for a, b, d, e in q for t in ((a, b, d), (a, d, e))])


def solid(*boxes):
    return S.Solid.__new__(S.Solid).set(np.concatenate([box(*b) for b in boxes]))


def ground():
    """Low country west of x = 6 x 128, a road's bed 200 units up east of it; the road's wall stands between, at 5.6."""
    Z = np.zeros((12, 12))
    Z[:, 6:] = 200.
    return Z


WALL = ((5.6 * 128, -2000, -100), (5.7 * 128, 4000, 260))


def test_the_climb_is_brought_down_under_the_roads_own_bed():
    s = solid(WALL, ((5.6 * 128, -2000, 210), (3000, 4000, 220)))
    change, left, n = S.lowered(ground(), 0, 0, s)
    assert n and not left and {v[0] for v in change} == {6}               # the row behind the wall, and no other
    assert all(200 + d < 60 for d in change.values())


def test_open_ground_behind_a_wall_is_never_sunk():
    change, left, n = S.lowered(ground(), 0, 0, solid(WALL))
    assert n and left and not change


def test_a_slope_that_meets_no_wall_is_no_spike():
    assert not S.spikes(ground(), 0, 0, solid(((5000, 5000, 0), (5010, 5010, 10))))


def test_land_inside_a_tall_wall_is_brought_down_and_under_a_high_roof_it_is_not():
    """Thorn's palace wall is a hollow shell 1,630 units tall: the land in it stood as a heap in its blind arch."""
    Z = ground()
    Z[:, 8:] = 0.
    thick = ((5.6 * 128, -2000, -100), (8.4 * 128, 4000, 1600))
    change, left, n = S.lowered(Z, 0, 0, solid(thick))
    assert n and not left and {v[0] for v in change} <= {6, 7}
    roof = ((5.6 * 128, -2000, 1500), (3000, 4000, 1600))
    change, left, n = S.lowered(Z, 0, 0, solid(WALL, roof))
    assert n and left and not change


def test_no_step_is_made_steeper_than_the_land_record_holds_and_one_that_is_steeper_is_graded(monkeypatch):
    """Thorn's palace hill: land brought down 1,232 units beside its neighbour stopped every build beside the city."""
    Z = ground()
    Z[:, 6:] = 1400.
    s = solid(((5.6 * 128, -2000, -100), (5.7 * 128, 4000, 1500)), ((5.6 * 128, -2000, 1410), (3000, 4000, 1420)))
    change, _, _ = S.lowered(Z, 0, 0, s)
    new = Z.copy()
    for (x, y), d in change.items():
        new[y, x] += d
    assert change and max(np.abs(np.diff(new, axis=0)).max(), np.abs(np.diff(new, axis=1)).max()) <= S.L.MOST
    deep = np.zeros((8, 8))
    deep[:, 4:] = 1232.
    assert np.abs(np.diff(S.graded(deep), axis=1)).max() <= S.L.MOST


def test_a_step_the_land_record_cannot_hold_is_never_written(tmp_path, monkeypatch):
    import pytest
    monkeypatch.setattr(S.L, "ROOT", tmp_path)
    (tmp_path / "newworld/places/p").mkdir(parents=True)
    with pytest.raises(SystemExit, match="over the 1016 units"):
        S.L.record(["p"], {(4, 4): -1100.0}, {}, {}, "why", height=lambda x, y: 1200.0, sea=0.0)
    assert not (tmp_path / "newworld/places/p/land.jsonl").exists()
    S.L.record(["p"], {(4, 4): -800.0}, {}, {}, "why", height=lambda x, y: 1200.0, sea=0.0)
    assert (tmp_path / "newworld/places/p/land.jsonl").exists()


def test_the_lane_check_finds_a_step_too_steep_beside_the_places_own_ground(tmp_path, monkeypatch):
    import json
    from tools.places import lanecheck
    (tmp_path / "p").mkdir()
    row = lambda dz: json.dumps({"cell": [0, 0], "verts": [[4, 4, dz]], "by": "agent", "why": "w"}) + "\n"   # noqa: E731
    monkeypatch.setattr(S.L, "ground", lambda total: lambda x, y: total.get((x, y), 0.0))
    for dz, n in ((-1024.0, 4), (-1016.0, 0)):
        (tmp_path / "p" / "land.jsonl").write_text(row(dz))
        assert len(S.L.place_faults("p", tmp_path)) == n
    assert "land" in lanecheck.rules_reached(["land.jsonl"])


def test_ground_behind_a_wall_in_the_water_is_brought_down_to_the_water_and_not_under_it():
    """Gideon: 68 points of dry ground behind its walls went under the water."""
    Z = ground()
    Z[:, :6] = -200.
    s = solid(((5.6 * 128, -2000, -400), WALL[1]), ((5.6 * 128, -2000, 210), (3000, 4000, 220)))
    change, left, n = S.lowered(Z, 0, 0, s, 0.)
    assert n and not left and {200 + d for d in change.values()} == {0.}
    assert min(200 + d for d in S.lowered(Z, 0, 0, s)[0].values()) < 0          # with no water told, it goes on down


def test_a_step_too_steep_beside_water_is_graded_with_the_water_left():
    deep = np.full((8, 8), -200.)
    deep[:, 4:] = 1400.
    now = S.graded(deep, 0.)
    assert np.abs(np.diff(now, axis=1)).max() <= S.L.MOST and ((now < 0) == (deep < 0)).all()
    assert (S.graded(deep)[:, 3] > 0).all()                                      # with no water told, it was raised dry


def test_nothing_that_crosses_the_waterline_is_recorded(tmp_path, monkeypatch):
    import pytest
    monkeypatch.setattr(S.L, "ROOT", tmp_path)
    (tmp_path / "newworld/places/p").mkdir(parents=True)
    with pytest.raises(SystemExit, match="cell 0,0 vertex 4,4 from 80 to -40"):
        S.L.record(["p"], {(4, 4): -120.0}, {}, {}, S.WHY, height=lambda x, y: 80.0, sea=0.0)
    assert not (tmp_path / "newworld/places/p/land.jsonl").exists()


def test_ground_a_plant_of_ours_is_seated_beside_is_left(tmp_path, monkeypatch):
    import json
    from tools.places.draft import io
    d = tmp_path / "p" / "spaces" / "exterior"
    d.mkdir(parents=True)
    (d / "refs.jsonl").write_text(json.dumps({"id": "p.G", "pos": [600.0, 40.0, 0.0], "seat": {"mode": "above"}}) + "\n")
    monkeypatch.setattr(io, "PLACES", tmp_path)
    assert S.dressed(["p"], {(5, 0): -300.0, (9, 0): -300.0, (4, 0): 20.0}) == [(5, 0)]
