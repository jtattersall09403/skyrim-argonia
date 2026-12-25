import numpy as np

from tools.places import kit_ends as E

ROAD = {(x, y): 400. for x in range(6) for y in range(2)}          # a road's bed, its end at x = 5


def test_the_land_rises_to_a_roads_open_end_and_falls_away_at_a_walkable_pitch():
    """Gideon's Blackwood Road ended 4.8 m over the country it should run out onto."""
    top, = E.ends(ROAD, lambda x, y: 80., lambda a, b, z: False)
    assert all(top[v] == 400. for v in ROAD)
    run = [top.get((x, 0), 80.) for x in range(5, 20)]
    assert run[-1] == 80. and max(-np.diff(run)) <= E.PITCH * E.STEP + 1e-6


def test_a_road_shut_in_by_walls_is_left():
    assert not E.ends(ROAD, lambda x, y: 80., lambda a, b, z: a in ROAD and b not in ROAD)


def test_only_paving_on_the_rim_of_the_kits_ground_is_asked():
    P = np.array([[64., 64., 400.], [704., 64., 400.], [704., 64., 900.]])          # inside; on the rim; a deck over it
    bed = E.beds(P, lambda p: np.full(len(p), 390.), lambda p: np.where(p[:, 0] < 128, 1., .5))
    assert set(bed) == {(5, 0), (6, 0), (5, 1), (6, 1)} and set(bed.values()) == {400. - E.UNDER}


def test_the_land_raised_to_a_roads_end_stops_at_the_waters_edge():
    wet = lambda x, y: y > 2  # noqa: E731
    top, = E.ends(ROAD, lambda x, y: -40. if wet(x, y) else 80., lambda a, b, z: False, wet)
    assert not any(wet(*v) for v in top) and all(top[v] == 400. for v in ROAD) and (5, 2) in top
    assert any(wet(*v) for v in E.ends(ROAD, lambda x, y: -40. if wet(x, y) else 80., lambda a, b, z: False)[0])
    assert not E.ends(ROAD, lambda x, y: -40., lambda a, b, z: False, lambda x, y: True)        # a bridge or a landing
