import json

import numpy as np

from tools.places import kit_stage


def test_each_piece_goes_to_the_place_it_stands_in(tmp_path):
    d = tmp_path / "draft"
    d.mkdir()
    dump = lambda f, v: (d / f).write_text(json.dumps(v))   # noqa: E731
    dump("bases.json", {"Wall": {"model": "a.nif", "obnd": [0] * 6}})
    refs = [("a", "curtain", 0), ("b", "MothArms.0", 0), ("c", "street", -100)]
    ring = {"id": "r", "key": "ThoTreeRing", "section": "square", "pos": [50, 50, 0], "turn": 0, "scale": 1}
    (d / "refs.jsonl").write_text("".join(json.dumps({"id": i, "key": "Wall", "section": s, "pos": [x, 0, 0], "turn": 0, "scale": 1}) + "\n" for i, s, x in refs) + json.dumps(ring) + "\n")
    dump("reservations.json", [{"role": "hist", "key": "ThoHist", "at": [5, 5, 1], "footprint": [8, 8], "height": 24},
                               {"role": "berth", "outline": [[-100, 0], [-98, 2]]}])
    dump("fires.json", [{"id": "f", "at": [-100, 1, 0], "belongs": "street"}])
    dump("plants.json", [{"id": "t", "at": [50, 50, 0], "kind": "tree"}, {"id": "u", "at": [70, 50, 0], "kind": "tree"}])
    for f in ("interactions.json", "spots.json", "spaces.json", "ground-intent.json"):
        dump(f, [])
    np.savez(d / "land.npz", z=0)
    (tmp_path / "Data/meshes/Argonia/Fort/rooms").mkdir(parents=True)
    (tmp_path / "Data/meshes/Argonia/Fort/rooms/Hall.nif").write_bytes(b"")
    room = tmp_path / "int" / "Canal04.1"
    room.mkdir(parents=True)
    (room / "room.json").write_text("{}")
    of = kit_stage.giver("Thorn", [("Fort", (-120., -10., -90., 10.))], {"Fort": ["Moth"]})
    n = kit_stage.stage(d, tmp_path / "Data", tmp_path / "int", tmp_path / "out", of)
    assert n == {"Thorn": 3, "Fort": 2, "rooms": 1}
    got = {r["id"]: r["section"] for r in map(json.loads, (tmp_path / "out/ProjectDraft/refs.jsonl").read_text().splitlines())}
    assert got == {"a": "Thorn/curtain", "b": "Fort/MothArms.0", "c": "Fort/street", "hist-0": "Thorn/hist", "r": "Thorn/square"}
    assert json.loads((tmp_path / "out/ProjectDraft/bases.json").read_text())["ThoHist"]["obnd"][5] == 1680
    assert json.loads((tmp_path / "out/ProjectDraft/fires.json").read_text())[0]["section"] == "Fort/street"
    grown = json.loads((tmp_path / "out/ProjectDraft/plants.json").read_text())
    assert [(p.get("fixture"), p.get("bed")) for p in grown] == [("ThoTreeRing", True), (None, None)]          # the square's tree stands in its ring's soil
    assert (tmp_path / "out/rooms/rooms/Canal04_1/room.json").exists()
    assert (tmp_path / "out/rooms/Data/meshes/Argonia/Fort/Hall.nif").exists()          # a room's models beside the outside's


def test_a_draft_of_two_places_gives_each_its_own_leaves():
    from tools.places.kit_intake import street_leaves
    listed = [{"slot": "Inn.0", "id": "a", "partner": "b"}, {"slot": "Fort.0", "id": "c"}]
    assert street_leaves(listed, {"a": 1, "b": 2})[0] == {"Inn.0": [1, 2]}
    assert street_leaves(listed, {"c": 3})[0] == {"Fort.0": [3]}


def test_the_kit_pieces_file_holds_one_piece_a_line():
    from tools.places.kit_table import dumped
    text = dumped({"b": {"kit": "B"}, "a": {"kit": "A", "bounds": [[0], [1]]}})
    assert json.loads(text) == {"a": {"kit": "A", "bounds": [[0], [1]]}, "b": {"kit": "B"}}
    assert len(text.splitlines()) == 4


def test_a_rooms_arrival_looks_in_whichever_way_the_kit_counts_its_turns():
    from tools.places.kit_intake import inward
    east = {"position": [2.0, 0, 0], "arrival": [0.7, 0, 0, -1.5708]}          # the door in the east wall: one looks west
    assert round(inward(east), 2) == round(inward({**east, "arrival": [0.7, 0, 0, 1.5708]}), 2) == 4.71


def test_an_arrival_in_a_wall_is_set_a_step_in_and_a_good_one_is_left():
    from tools.places.kit_intake import room_spot

    def quad(a, b, c, d):
        return [[a, b, c], [a, c, d]]
    floor = quad([-300, 0, 0], [300, 0, 0], [300, 600, 0], [-300, 600, 0])
    post = [t for z in range(0, 200, 20) for t in quad([-10, 60, z], [10, 60, z], [10, 60, z + 20], [-10, 60, z + 20])]
    tris = np.array(floor + post, float)
    assert room_spot([0, 0, 0], 0.0, [200, 200, 0], tris) is None          # open floor: the kit's own spot stands
    assert room_spot([0, 0, 147], 0.0, [0, 60, 0], tris) is None            # under a hatch: the kit's own spot at its ladder stands
    got = room_spot([0, 0, 0], 0.0, [0, 60, 0], tris)                      # in the post: the free spot nearest the door
    assert got and abs(got[0][2]) < 1 and np.hypot(got[0][0], got[0][1] - 60) > 15
    wall = quad([-300, 30, -10], [300, 30, -10], [300, 30, 300], [-300, 30, 300])          # two great triangles, no corner near
    got = room_spot([0, 40, 0], 0.0, [0, 40, 0], np.array(floor + wall, float))
    assert got and got[0][1] >= 46
