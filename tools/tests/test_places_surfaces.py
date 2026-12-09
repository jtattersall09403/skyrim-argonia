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
              "boards": [("plank.dds", _wall(10, -100, 200, -100, 400))],
              "behind": [("plank.dds", _wall(-200, 200, 400, 0, 300))]}
    monkeypatch.setattr(surfaces, "_shapes", lambda p, cat: iter(shapes[p["id"]]))
    pieces = [{"id": k, "model": "m", "lo": [0, 0, 0], "hi": [10, 400, 300]} for k in shapes]
    op = surfaces.open_glaze(pieces, {})
    assert len(op) == 1 and op[0]["faces"] == "+x" and op[0]["at"] == 0
    assert op[0]["y"][0] >= 185 and op[0]["y"][1] <= 400  # the board's edge seen past from a slant
    assert 5.5 <= op[0]["m2"] <= 6.8                       # the north half, 200 by 300


def test_a_facing_turned_to_the_wall_hides_nothing(monkeypatch):
    shapes = {"shell": [("ceramic01teal_d.dds", _wall(0, 0, 400, 0, 300))],
              "boards": [("plank.dds", _wall(10, 0, 400, 0, 300, facing=-1))]}     # drawn on its far side only
    monkeypatch.setattr(surfaces, "_shapes", lambda p, cat: iter(shapes[p["id"]]))
    pieces = [{"id": k, "model": "m", "lo": [0, 0, 0], "hi": [10, 400, 300]} for k in shapes]
    assert surfaces.open_glaze(pieces, {})[0]["m2"] >= 11


def test_a_shape_is_posed_by_its_node_then_its_piece():
    # a door leaf whose glb node carries a hinge offset of 100 along y: its triangles stand where the node puts them
    import numpy as np

    from tools.places.assets import glb
    b = glb.Builder()
    pos = b.accessor(np.array([[0, 0, 0], [10, 0, 0], [0, 0, 10]], float), "VEC3", minmax=True)
    idx = b.accessor(np.array([0, 1, 2]), "SCALAR")
    hinge = np.eye(4)
    hinge[1, 3] = 100.0
    b.node("leaf", hinge.T.ravel().tolist(), [{"attributes": {"POSITION": pos}, "indices": idx}])
    j, buf = glb.read(b.glb())
    piece = np.eye(4)
    piece[0, 3] = 5000.0
    (d, T), = list(surfaces._posed(j, buf, piece, {"leaf": "door_d.dds"}))
    assert d == "door_d.dds" and np.allclose(T[0, :, 1], 100.0) and np.allclose(T[0, :, 0], [5000, 5010, 5000])


def test_a_shape_is_read_with_its_base_s_own_texture_swap(monkeypatch):
    # a partition whose base swaps its panels into the glaze: the swap is read by the base key, whatever the catalogue
    # says of it, so the panels count as glaze
    from tools.places import assets
    seen = {}

    def info(model, level, bounds, alt):
        seen["alt"] = alt
        return {}
    monkeypatch.setattr(assets, "mesh_info", info)
    list(surfaces._shapes({"model": "wall01.nif", "base": "K:122212", "m": [[1, 0, 0, 0]] * 4}, {"K:122212": {"key": "K:122212"}}))
    assert seen["alt"] == "K:122212"


def test_plaster_seen_between_rails_laid_across_it_is_open(monkeypatch):
    # rails 16 in front of a glazed wall, each 10 tall with 12 of plaster between: straight on a rail is nearly
    # touching the next, but from a slant the plaster shows, so most of the wall is open; boards hide it from every slant
    rails = [t for z in range(0, 300, 22) for t in _wall(16, 0, 400, z, z + 10)]
    shapes = {"shell": [("ceramic01teal_d.dds", _wall(0, 0, 400, 0, 300))], "rails": [("log.dds", np.array(rails))],
              "boards": [("plank.dds", _wall(10, -200, 600, -200, 500))]}
    monkeypatch.setattr(surfaces, "_shapes", lambda p, cat: iter(shapes[p["id"]]))
    piece = {"model": "m", "lo": [0, 0, 0], "hi": [10, 400, 300]}
    railed = surfaces.open_glaze([dict(piece, id="shell"), dict(piece, id="rails")], {})
    boarded = surfaces.open_glaze([dict(piece, id="shell"), dict(piece, id="boards")], {})
    assert sum(p["m2"] for p in railed) > 6 and sum(p["m2"] for p in boarded) < 1


def _door(x, y, yaw_faces_y=1):
    """A door piece 96 wide and 176 tall at (x, y), its leaf's normal along y."""
    return {"id": "door", "kind": "door", "base": "D", "m": [[1, 0, 0, x], [0, yaw_faces_y, 0, y], [0, 0, 1, 0],
                                                             [0, 0, 0, 1]]}


def test_open_glaze_round_a_door_is_marked_and_glaze_elsewhere_is_not():
    cat = {"D": {"bounds": [[-48, -15, 0], [48, 14, 176]]}}
    room = [_door(0, 0), {"id": "bed", "m": [[1, 0, 0, 0], [0, 1, 0, -400], [0, 0, 1, 0], [0, 0, 0, 1]]}]
    op = [{"faces": "-y", "at": -2, "x": [60, 100], "z": [0, 180], "m2": 0.7},       # beside the frame, room side
          {"faces": "-y", "at": -2, "x": [400, 600], "z": [0, 180], "m2": 0.9},      # the same wall, far along
          {"faces": "+x", "at": -50, "y": [5, 30], "z": [0, 170], "m2": 0.4},        # the reveal behind the leaf
          {"faces": "+y", "at": -400, "x": [-50, 50], "z": [0, 180], "m2": 1.0},     # the far wall, facing the door
          {"faces": "-y", "at": -2, "x": [-90, -60], "z": [0, 10], "m2": 0.02},      # a board's edge
          {"faces": "+x", "at": 60, "y": [-900, -880], "z": [0, 170], "m2": 0.3},    # a reveal far into the room
          {"faces": "-x", "at": 50, "y": [-30, -2], "z": [0, 170], "m2": 0.3}]       # the reveal on the room's side
    got = surfaces.by_doors(op, room, cat)
    assert [p.get("door") for p in got] == ["door", None, None, None, None, None, "door"]
