"""tools/places/draft/doorfit.py and scales.py: an outside door measured against its building and a person from the
meshes' triangles (sill, eave, opening, wall plane, headroom), the seat move that cures it, the ratchet, and every
piece at its source's scale (a hand-placed building at the scale the sources place its base at)."""
import numpy as np
import pytest

from tools.places import shape
from tools.places.draft import doorfit, scales


def _reg(name, *boxes):
    T = np.concatenate([shape.box_tris(lo, hi) for lo, hi in boxes])
    shape.register(name, T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3))


@pytest.fixture(autouse=True)
def meshes(monkeypatch):
    monkeypatch.setattr(shape, "REAL", False)
    _reg("t/door.nif", ((0, -4, 0), (100, 4, 180)))
    # a house: its wall from y 0 to 16 with a doorway 100 wide and 190 high, a roof overhanging to y -80 at 300
    _reg("t/house.nif", ((-300, 0, 0), (0, 16, 300)), ((100, 0, 0), (400, 16, 300)), ((0, 0, 190), (100, 16, 300)),
         ((-300, -80, 300), (400, 300, 310)), ((-300, 16, 0), (400, 300, 20)))
    _reg("t/floor.nif", ((-400, -300, -10), (500, 0, 0)))
    yield


BASES = {"door": {"model": "t/door.nif", "edid": "Door"}, "house": {"model": "t/house.nif", "edid": "House"},
         "floor": {"model": "t/floor.nif", "edid": "Porch"}}


def place(dz=0.0, house_scale=1.0):
    return [{"id": "d1", "base": "door", "kind": "door", "pos": [0, 0, dz], "rot": [0, 0, 0], "scale": 1,
             "door": {"to_space": "Inside"}},
            {"id": "h1", "base": "house", "kind": "building", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": house_scale},
            {"id": "f1", "base": "floor", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1}]


def test_a_door_in_its_doorway_fits_and_a_person_walks_in():
    refs = place()
    m = doorfit.measure(refs[0], refs, BASES)
    assert m["building"] == "House" and abs(m["sill"]) <= 8 and abs(m["plane_off"]) <= 8
    assert abs(m["open_w"] - 100) <= 16 and abs(m["open_h"] - 190) <= 16 and m["headroom"] >= 180
    assert doorfit.findings(m) == []
    assert doorfit.faults(refs, BASES) == []


def test_a_raised_door_is_a_step_up_and_the_seat_move_brings_it_down():
    refs = place(dz=40)
    m = doorfit.measure(refs[0], refs, BASES)
    got = doorfit.findings(m)
    assert any(f.startswith("sill 40") for f in got), got
    mv = doorfit.seat_shift(m)
    assert abs(mv[2] + 40) <= 8 and abs(mv[0]) <= 16 and abs(mv[1]) <= 16


def test_a_shrunk_house_leaves_no_headroom_and_a_door_before_it_shows_its_excess():
    refs = place(house_scale=0.7)        # its doorway 70 wide and 133 high round a door 100 by 180
    m = doorfit.measure(refs[0], refs, BASES)
    got = " | ".join(doorfit.findings(m))
    assert "headroom" in got and "over the opening" not in got, got     # the leaf behind the wall hides its excess
    refs[0]["pos"] = [0, -24, 0]         # the door stood out in front of the wall face: its excess shows round the hole
    got = " | ".join(doorfit.findings(doorfit.measure(refs[0], refs, BASES)))
    assert "height 180 over the opening 13" in got, got


def test_a_low_porch_roof_on_the_way_in_is_under_a_person():
    _reg("t/porch.nif", ((-100, -150, 90), (200, -10, 100)))
    refs = place() + [{"id": "p1", "base": "porch", "kind": "static", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1}]
    m = doorfit.measure(refs[0], refs, dict(BASES, porch={"model": "t/porch.nif", "edid": "PorchRoof"}))
    assert abs(m["headroom"] - 90) <= 8 and m["person"]["headroom_x"] < 1
    assert any(f.startswith("headroom 9") for f in doorfit.findings(m))


def test_the_check_fails_only_on_a_finding_the_place_does_not_owe(tmp_path):
    found = doorfit.faults(place(dz=40), BASES)
    assert found and doorfit.ratchet(found, tmp_path) == found
    (tmp_path / doorfit.OWED).write_text("".join(f'{{"key": "{doorfit.key_of(f)}"}}\n' for f in found))
    assert doorfit.ratchet(found, tmp_path) == []
    assert "doorfit d1 sill" in {doorfit.key_of(f) for f in found}


def test_every_piece_keeps_its_sources_scale(monkeypatch):
    monkeypatch.setattr(scales, "_BY_ID", {"S:1": {"scale": 1.3, "base": "house", "bundle": "src.x"},
                                           "S:2": {"scale": 1.3, "base": "other", "bundle": "src.x"}})
    monkeypatch.setattr(scales, "_BY_BASE", {"house": {1.3: 4}})
    refs = [{"id": "a", "base": "house", "kind": "building", "scale": 1.0, "src": "S:1"},
            {"id": "b", "base": "house", "kind": "building", "scale": 1.3, "src": "S:1"},
            {"id": "c", "base": "house", "kind": "building", "scale": 1.0},          # added by hand at 1
            {"id": "d", "base": "house", "kind": "building", "scale": 1.3},
            {"id": "e", "base": "swap", "kind": "building", "scale": 1.0, "src": "S:2"}]   # swapped: its own scale
    got = scales.faults(refs)
    assert [g.split()[1] for g in got] == ["a", "c"]
    assert scales.source_scale("house") == 1.3 and scales.source_scale("none") is None


def test_a_hand_placed_building_takes_the_sources_scale(monkeypatch):
    from tools.places.draft import adds
    from tools.places.look import verbs
    monkeypatch.setattr(scales, "_BY_ID", {"x": {}})
    monkeypatch.setattr(scales, "_BY_BASE", {"house": {1.3: 4}})
    assert verbs._source_scale("house") == 1.3 and verbs._source_scale("unknown") == 1.0
    assert adds._source_scale("house") == 1.3


def test_the_look_ops_read_a_door_and_seat_it_with_its_frame():
    from types import SimpleNamespace

    from tools.places.look import verbs
    refs = place(dz=40)
    sc = SimpleNamespace(refs={r["id"]: r for r in refs}, bases=BASES, ground=None, space="exterior")
    got = verbs.doorfit_read(sc, ["d1"])["doors"][0]
    assert not got["pass"] and got["sill"] == pytest.approx(40, abs=8) and got["person"]["height_x"] > 1
    ops = verbs.seatdoor_ops(sc, ["d1"], {"why": "on its floor"})
    assert [o["id"] for o in ops] == ["d1"] and ops[0]["after"]["pos"][2] == pytest.approx(0, abs=8)


def test_a_door_on_a_mound_of_the_land_brush_is_read_on_the_mound(tmp_path):
    import json
    from tools.places.seat import Ground
    flat = {c: [0.0] * (33 * 33) for c in ((0, 0), (-1, 0), (0, -1), (-1, -1))}
    refs = [r for r in place(dz=100) if r["id"] != "f1"]           # no porch: the door is entered from the ground
    bare = Ground({k: list(v) for k, v in flat.items()}, {})
    assert doorfit.measure(refs[0], refs, BASES, bare)["sill"] > 90  # the bundle's ground alone: a step of 100
    # the brush raises the ground in front of the door (cell 0,-1's top rows, y -256 to 0) by 100
    (tmp_path / "land.jsonl").write_text(json.dumps(
        {"cell": [0, -1], "verts": [[row, col, 100.0] for row in (30, 31, 32) for col in (0, 1, 2)]}) + "\n")
    built = doorfit.with_land(Ground({k: list(v) for k, v in flat.items()}, {}), tmp_path)
    assert abs(doorfit.measure(refs[0], refs, BASES, built)["sill"]) <= 8


def test_a_door_through_its_surround_is_never_owed_on_the_baseline_alone(tmp_path):
    """Helstrom's Market Cave (owner, film helstrom-4 at 1:15): its double door passed up through its arch's underside;
    doorfit read the head 160 over the eave, but the baseline had listed that finding as owed, so it never failed."""
    from tools.places.draft import doorfit
    (tmp_path / doorfit.OWED).write_text(
        '{"key": "doorfit p.CAVE eave"}\n{"key": "doorfit p.SHIP eave", "why": "a hatch on its deck, looked at"}\n'
        '{"key": "doorfit p.CAVE wide"}\n')
    found = ["door p.CAVE (Door to Cave, frame None, building Arch): head 320 above the eave 160 by 160 (limit 93)",
             "door p.CAVE (Door to Cave, frame None, building Arch): door 357 wide (Skyrim's doors: 88 to 208)",
             "door p.SHIP (Hatch to Ship, frame None, building Ship): head 277 above the eave 139 by 137 (limit 93)"]
    assert doorfit.ratchet(found, tmp_path) == found[:1]
