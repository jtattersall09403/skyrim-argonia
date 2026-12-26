"""The bare room's survey (tools/places/placing/survey.py): surfaces and wall faces from the fabric's triangles."""
import numpy as np

from tools.tests.placing_kit import box, kit_eval, needs_kit, room, turn

SURVEY = """
from tools.places.placing.survey import Survey
sv = Survey(A['shell'], None, {'arrival': A['arrival'].tolist()})
out = sv.to_json()
"""


def _survey(tmp_path, shell, arrival=(0.0, -1.5, 0.0)):
    return kit_eval(tmp_path, SURVEY, shell=shell, arrival=np.array(arrival, float))


@needs_kit
def test_a_plain_room_is_one_floor_and_four_faces_with_their_true_ends(tmp_path):
    res = _survey(tmp_path, room(6.0, 5.0))
    floors = [s for s in res["surfaces"] if s["kind"] == "floor"]
    assert len(floors) == 1 and abs(floors[0]["area"] - 30.0) < 1.2 and abs(floors[0]["z"]) < 0.01, res["surfaces"]
    faces = res["faces"]
    assert sorted(round(f["length"], 1) for f in faces) == [5.0, 5.0, 6.0, 6.0], faces
    assert all(f["tall"] and not f["low"] and f["relief"] < 0.01 and not f["openings"] and not f["proud"] for f in faces)
    north = next(f for f in faces if abs(f["looks"] - 180) < 1)
    assert abs(north["a"][1] - 2.5) < 0.011 and abs(abs(north["a"][0]) - 3.0) < 0.011, north
    assert abs(north["room_before"] - 5.0) < 0.05 and north["floor_before"] > 4.8, north


@needs_kit
def test_a_wall_two_and_a_half_degrees_off_square_is_one_face_a_side(tmp_path):
    # the review's fixture: an 8 m wall at 2.4 degrees read as four overlapping faces by five-degree bins
    res = _survey(tmp_path, turn(room(8.0, 5.0), 2.4))
    long_ = [f for f in res["faces"] if f["length"] > 7.5]
    assert len(res["faces"]) == 4 and len(long_) == 2, [(f["label"], f["length"], f["looks"]) for f in res["faces"]]
    assert sorted(round(f["looks"], 0) for f in long_) == [178.0, 358.0], long_


@needs_kit
def test_a_gallery_over_a_hall_is_its_own_floor_with_its_own_faces(tmp_path):
    shell = np.concatenate([room(6.0, 5.0, h=5.4), box(-3.0, 0.5, 2.5, 3.0, 2.5, 2.7),          # a gallery deck
                            *[box(-3.0 + 0.3 * k, -2.5, 0.0, -2.7 + 0.3 * k, -1.5, 0.27 * (k + 1)) for k in range(10)],
                            box(0.0, -2.5, 2.5, 3.0, 0.5, 2.7)])                               # the stair's landing
    res = _survey(tmp_path, shell, (1.5, -0.5, 0.0))
    floors = sorted((s for s in res["surfaces"] if s["kind"] == "floor" and s["area"] > 3), key=lambda s: s["z"])
    assert [round(s["z"], 1) for s in floors] == [0.0, 2.7], [(s["id"], s["z"], s["area"]) for s in res["surfaces"]]
    upper = [f for f in res["faces"] if f["surface"] == floors[1]["id"] and not f["low"]]
    assert any(abs(f["looks"] - 180) < 1 and f["length"] > 5.5 and abs(f["floor"] - 2.7) < 0.02 for f in upper), upper


@needs_kit
def test_a_post_a_skirting_and_a_window_are_read_on_their_face(tmp_path):
    shell = np.concatenate([room(6.0, 5.0), box(-3.0, 2.44, 0.0, 3.0, 2.5, 0.15),   # a skirting 6 cm proud
                            box(1.0, 2.3, 0.0, 1.2, 2.5, 2.6)])                     # a post 0.2 m proud
    res = _survey(tmp_path, shell)
    north = sorted((f for f in res["faces"] if abs(f["looks"] - 180) < 1), key=lambda f: f["a"][0])
    assert len(north) == 3, [(f["label"], f["a"], f["b"], f["length"]) for f in north]   # the wall, the post, the wall
    assert abs(sum(f["length"] for f in north) - 6.0) < 0.05 and any(abs(f["length"] - 0.2) < 0.03 for f in north)
    wall = max(north, key=lambda f: f["length"])
    assert wall["proud"] and abs(wall["proud"][0]["depth"] - 0.06) < 0.015 and wall["proud"][0]["z"][1] <= 0.21, wall


@needs_kit
def test_the_ground_outside_the_walls_is_no_part_of_the_room(tmp_path):
    shell = np.concatenate([room(6.0, 5.0), box(-8.0, -7.0, -0.25, 8.0, 7.0, -0.2)])   # a yard all round
    res = _survey(tmp_path, shell)
    assert [s["kind"] for s in res["surfaces"] if s["area"] > 1] == ["floor"], res["surfaces"]
    assert res["counts"]["outside"] >= 1 and len(res["faces"]) == 4


POCKET = """
from tools.places.placing import scene
from tools.places.placing.body import Body, Posed
from tools.places.placing.space import Space
sp = Space(scene.synthetic(A['shell'], {}, {'arrival': [0.0, -1.5, 0.0]}, dict(routes={'0.0 stair 1': [[-1.7, 1.9, 0.0], [2.0, 1.9, 2.8]], 'desk': [[0, 0, 0], [1, 1, 0]]})))
crate = Body.box('crate', 0.6, 0.6, 0.5)
out = dict(sp.survey.to_json(), under=sp.cuts(Posed(crate, (1.7, 1.9, 0.0))), beside=sp.cuts(Posed(crate, (0.0, 0.0, 0.0))), spots=[sorted(g['spots']) for g in sp._ground or [] ] if sp.shuts_off([]) is None else None)
"""


@needs_kit
def test_the_hollow_under_a_boxed_in_stair_is_no_floor_and_the_storey_it_leads_to_is(tmp_path):
    shell = np.concatenate([room(6.0, 5.0, h=5.4), box(-1.0, 1.3, 0.0, 3.0, 1.35, 2.7), box(-1.0, 1.3, 0.0, -0.95, 2.5, 2.7),     # its skirt
                            box(-1.0, 1.3, 2.7, 3.0, 2.5, 2.8), box(-3.0, -2.5, 2.7, 3.0, -2.0, 2.8), box(1.0, -2.0, 2.7, 3.0, 1.3, 2.8)])     # the storey over it
    res = kit_eval(tmp_path, POCKET, shell=shell)
    assert [round(s["z"], 1) for s in res["surfaces"] if s["kind"] == "floor"] == [0.0, 2.8], res["surfaces"]
    assert "no floor of the room is seen" in res["under"] and res["beside"] is None, (res["under"], res["beside"])
    assert ["the head of 0.0 stair 1"] in res["spots"], res["spots"]


def test_the_packed_grid_answers_as_a_cube_a_cell_does():
    """The survey's grid a bit a cube (a cavern's was 836 MB a byte a cube): every question asked of it, against the plain one."""
    from tools.places.placing.survey import Grid, Plan, parts_with
    rng = np.random.default_rng(3)
    shape = (9, 7, 75)
    c = np.stack([rng.integers(0, n, 260) for n in shape], 1)
    plain, got = np.zeros(shape, bool), Grid(shape)
    plain[tuple(c.T)] = True
    for part in np.array_split(np.concatenate((c, c[:9])), 3):     # a cube met twice, in one part and in two
        got.fill(part)
    i, j, k = (a.ravel() for a in np.indices(shape))
    assert (got.at(i, j, k) == plain.ravel()).all()
    for a, b in ((0, 0), (3, 17), (8, 15), (60, 74), (70, 90)):
        assert (got.between(a, b) == plain[:, :, a:b + 1].any(2)).all()
    over = got.over(i, j, k, 50)
    want = [sum(1 << n for n in range(50) if z + n < shape[2] and plain[x, y, z + n]) for x, y, z in zip(i, j, k)]
    assert over.tolist() == want
    lab = np.array([[0, 1, 1], [2, 0, 3]])
    m = parts_with(lab, 3, np.array([0, 1, 0]), np.array([1, 2, 0]))
    assert m.tolist() == [[False, True, True], [False, False, True]]
    assert (Plan(m).at(np.argwhere(np.ones_like(m))) == m.ravel()).all()


def test_a_part_behind_a_shut_door_is_floor_from_the_spot_inside_that_door():
    """Coldbrine's walled gallery and older shaft: rough floor that nobody reaches from the way in was read as a ledge, and nothing could stand there."""
    from tools.places.placing.scene import synthetic
    from tools.places.placing.space import Space
    shell = np.concatenate([room(8.0, 5.0, h=3.0), box(-0.2, -2.5, 0.0, 0.2, 2.5, 3.0), box(1.4, -2.5, 0.0, 2.6, 2.5, 0.2), box(2.6, -2.5, 0.0, 4.0, 2.5, 0.35)])
    kinds = []
    for said in ({}, {"doors": [dict(slot="works/gallery", arrival=[1.0, 0.0, 0.0, 0.0])]}, {"spots": [dict(id="works.6", kind="work", at=[1.0, 0.0, 0.0])]}):
        sv = Space(synthetic(shell, marks={"arrival": [-3.0, 0.0, 0.0]}, programme=said)).survey
        kinds.append([s.reached for s in sv.surfaces if s.z < 1.0 and sv.centre(s.ij)[:, 0].min() > 0.0 and s.area > 2.0])
    assert not any(kinds[0]) and all(k and all(k) for k in kinds[1:]), kinds


def test_a_street_that_climbs_is_floor_on_each_broad_tread():
    # treads 0.45 deep, each a step up: a room's stair, where nothing stands, and out of doors the street itself
    from tools.places.placing.survey import TREAD, Survey
    stair = np.concatenate([box(-2.0, 0.45 * n, -1.0, 2.0, 0.45 * (n + 1), 0.17 * n) for n in range(8)])
    marks = {"arrival": [0.0, 1.0, 0.34]}
    assert not [s for s in Survey(stair, None, marks).surfaces if s.kind == "floor"]
    assert len([s for s in Survey(stair, None, marks, wide=TREAD).surfaces if s.kind == "floor"]) == 8


def test_a_thing_in_a_cave_stands_on_the_rock_that_is_seen_and_not_on_the_cover_over_it():
    """Highwater's lake bed: its solid is a coarse cover a third of a metre over the rock drawn, and what was set down on it hung."""
    from tools.places.placing import scene

    def floor(z, x=0.0):
        return np.array([[[x, 0, z], [x + 4, 0, z], [x + 4, 4, z]], [[x, 0, z], [x + 4, 4, z], [x, 4, z]]], "f")
    wall = np.array([[[0, 0, 0], [4, 0, 0], [0, 0, 3]]], "f")
    rock = np.concatenate((floor(0.0), wall))
    assert len(scene.less_cover(rock, np.concatenate((floor(0.31), wall)))) == 1            # the cover goes, the wall stays
    assert len(scene.less_cover(rock, np.concatenate((floor(0.02), wall)))) == 3            # a built room's solid is its floor
    ledge = np.concatenate((floor(0.31), wall, floor(1.0, 10)[:1]))
    assert len(scene.less_cover(rock, ledge)) == 2                                          # what no drawn face is under stays


def test_a_heap_of_loose_rock_lies_against_a_cave_wall_and_a_boulder_does_not():
    from tools.places import interiors
    assert interiors.soft({"kind": "static", "edid": "RockPileS02RiverMud01"}) and not interiors.soft({"kind": "static", "edid": "RockCliff03"})


def test_a_room_is_placed_while_the_world_is_written(monkeypatch, tmp_path):
    from tools.places.placing import __main__ as m
    went = []
    for n in ("HEAVY", "LOCK", "KIT_PY"):
        monkeypatch.setattr(m, n, tmp_path / n)
        (tmp_path / n).touch()
    monkeypatch.delenv("PLACING_IN_KIT", raising=False)

    def gone(_p, cmd, _env):
        went.append(cmd)
        raise SystemExit
    monkeypatch.setattr(m.os, "execvpe", gone)
    for verb in ("batch", "streets"):
        try:
            m.main([verb, "gideon"])
        except SystemExit:
            pass
    assert went[0][2:5] == ["run", "--world", "none"] and went[1][0] == str(tmp_path / "HEAVY")
