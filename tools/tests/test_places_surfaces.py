import numpy as np

from tools.places import surfaces


def _wall(x, y0, y1, z0, z1, facing=1):
    """Two triangles of a wall in the plane x = x, its face looking along +x (facing 1) or -x."""
    a, b, c, d = [x, y0, z0], [x, y1, z0], [x, y1, z1], [x, y0, z1]
    t = [[a, b, c], [a, c, d]] if facing > 0 else [[a, c, b], [a, d, c]]
    return np.array(t, float)


def test_textures_sorted_into_glaze_stone_and_other():
    assert surfaces.kind_of("textures/argonia/ceramic01orange_d.dds") == "glaze"
    assert surfaces.kind_of("textures/architecture/whiterun/wrstonewall01.dds") == "stone"
    assert surfaces.kind_of("textures/argonia/blackwood/plankwall01.dds") == "other"
    assert surfaces.kind_of("textures/clutter/choppingblock01.dds") == "other"
    assert surfaces.kind_of("textures/dungeons/ruins/ruinsceilinglamp.dds") == "other"


def test_glazed_triangles_group_into_wall_planes_by_side():
    T = np.concatenate([_wall(100, 0, 400, 0, 300, 1), _wall(500, 0, 300, 0, 300, -1), _wall(900, 0, 50, 0, 50, 1)])
    p = surfaces.planes(T)
    assert [(r["faces"], r["at"], r["m2"]) for r in p] == [("+x", 100, 12.0), ("-x", 500, 9.0)]   # the trim left out
    assert p[0]["along"] == [0, 400] and p[0]["z"] == [0, 300]


def test_room_shares_count_true_triangle_area(monkeypatch):
    shapes = {"shell": [("ceramic01orange_d.dds", _wall(0, 0, 400, 0, 300)), ("wood01.dds", _wall(10, 0, 1200, 0, 300))],
              "jar": [("ceramic01orange_d.dds", _wall(0, 0, 4000, 0, 300))]}
    monkeypatch.setattr(surfaces, "_shapes", lambda p, cat: iter(shapes[p["id"]]))
    pieces = [{"id": "shell", "model": "m", "lo": [0, 0, 0], "hi": [10, 1200, 300]},
              {"id": "jar", "model": "m", "lo": [0, 0, 0], "hi": [30, 30, 40]}]      # clutter, not structure
    r = surfaces.room(pieces, {}, with_planes=True)
    assert (r["glaze"], r["stone"]) == (25, 0)
    assert r["glaze_tex"] == ["ceramic01orange_d.dds"] and r["planes"][0]["m2"] == 12.0


def test_open_glaze_is_what_nothing_stands_in_front_of(monkeypatch):
    # a glazed wall at x = 0 looking east, 400 long and 300 tall; boards 10 in front of its south half only, and a
    # board 200 behind its north half (behind a wall covers nothing)
    shapes = {"shell": [("ceramic01teal_d.dds", _wall(0, 0, 400, 0, 300))],
              "boards": [("plank.dds", _wall(10, 0, 200, 0, 300))],
              "behind": [("plank.dds", _wall(-200, 200, 400, 0, 300))]}
    monkeypatch.setattr(surfaces, "_shapes", lambda p, cat: iter(shapes[p["id"]]))
    pieces = [{"id": k, "model": "m", "lo": [0, 0, 0], "hi": [10, 400, 300]} for k in shapes]
    op = surfaces.open_glaze(pieces, {})
    assert len(op) == 1 and op[0]["faces"] == "+x" and op[0]["at"] == 0
    assert op[0]["y"][0] >= 200 and op[0]["y"][1] <= 400
    assert 5.5 <= op[0]["m2"] <= 6.5                       # the north half, 200 by 300


def test_a_facing_turned_to_the_wall_hides_nothing(monkeypatch):
    shapes = {"shell": [("ceramic01teal_d.dds", _wall(0, 0, 400, 0, 300))],
              "boards": [("plank.dds", _wall(10, 0, 400, 0, 300, facing=-1))]}     # drawn on its far side only
    monkeypatch.setattr(surfaces, "_shapes", lambda p, cat: iter(shapes[p["id"]]))
    pieces = [{"id": k, "model": "m", "lo": [0, 0, 0], "hi": [10, 400, 300]} for k in shapes]
    assert surfaces.open_glaze(pieces, {})[0]["m2"] >= 11
