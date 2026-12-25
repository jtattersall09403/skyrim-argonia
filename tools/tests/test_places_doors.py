"""tools/places/draft/doors.py (the skill place-doors) and scales.py: a door read against a person, its building and
its opening from the meshes' triangles; each of the owner's door faults as a fixture that fails the check and passes
once cured; the sources' pairing of leaves and frames; a finding owed only to an open fault row; every piece at its
source's scale."""
import json
import math

import numpy as np
import pytest

from tools.places import shape
from tools.places.draft import doors, scales


def _reg(name, *boxes):
    T = np.concatenate([shape.box_tris(lo, hi) for lo, hi in boxes])
    shape.register(name, T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3))


def _arch_wall(name, w=100.0, spring=140.0, y0=0.0, y1=16.0, dx=0.0):
    """A wall with a round-topped opening w wide, its arch springing at `spring`, as stepped boxes (moved dx)."""
    r = w / 2
    boxes = [((-300, y0, 0), (0, y1, 300)), ((w, y0, 0), (w + 300, y1, 300)), ((0, y0, spring + r), (w, y1, 300))]
    for z in np.arange(spring, spring + r, 4.0):
        half = math.sqrt(max(r * r - (z + 2 - spring) ** 2, 0.0))
        boxes += [((0, y0, z), (r - half, y1, z + 4)), ((r + half, y0, z), (w, y1, z + 4))]
    _reg(name, *[((a[0] + dx, a[1], a[2]), (b[0] + dx, b[1], b[2])) for a, b in boxes])


def _round_leaf(name, w=100.0, spring=140.0, y0=-4.0, y1=4.0):
    """A round-topped leaf w wide, as stepped boxes."""
    r = w / 2
    boxes = [((0, y0, 0), (w, y1, spring))]
    for z in np.arange(spring, spring + r, 4.0):
        half = math.sqrt(max(r * r - (z + 2 - spring) ** 2, 0.0))
        boxes.append(((r - half, y0, z), (r + half, y1, z + 4)))
    _reg(name, *boxes)


@pytest.fixture(autouse=True)
def meshes(monkeypatch):
    monkeypatch.setattr(shape, "REAL", False)
    monkeypatch.setattr(doors, "_POSED", {})
    monkeypatch.setattr(doors, "_REACH", {})
    _reg("t/door.nif", ((0, -4, 0), (100, 4, 180)))
    _reg("t/wide.nif", ((-20, -4, 0), (120, 4, 180)))
    _reg("t/narrow.nif", ((20, -4, 0), (80, 4, 170)))
    _round_leaf("t/round.nif")
    # a house: its wall from y 0 to 16 with a doorway 100 wide and 190 high, a roof overhanging to y -80 at 300
    _reg("t/house.nif", ((-300, 0, 0), (0, 16, 300)), ((100, 0, 0), (400, 16, 300)), ((0, 0, 190), (100, 16, 300)),
         ((-300, -80, 300), (400, 300, 310)), ((-300, 16, 0), (400, 300, 20)))
    # a square doorway 112 wide and 200 high (a mud house's square recess, F029)
    _reg("t/square.nif", ((-300, 0, 0), (-6, 16, 300)), ((106, 0, 0), (400, 16, 300)), ((-6, 0, 200), (106, 16, 300)))
    _arch_wall("t/arch.nif")
    _arch_wall("t/arch_off.nif", dx=-50.0)
    _arch_wall("t/bigarch.nif", w=160.0, spring=170.0)
    _reg("t/floor.nif", ((-400, -300, -10), (500, 0, 0)))
    _reg("t/rock.nif", ((20, -60, 0), (80, -20, 120)))
    yield


BASES = {"door": {"model": "t/door.nif", "edid": "Door"}, "house": {"model": "t/house.nif", "edid": "House"},
         "floor": {"model": "t/floor.nif", "edid": "Porch"}, "arch": {"model": "t/arch.nif", "edid": "MudArchEntrance"},
         "bigarch": {"model": "t/bigarch.nif", "edid": "TowerEntrance"},
         "arch_off": {"model": "t/arch_off.nif", "edid": "MudArchEntrance"}, "round": {"model": "t/round.nif", "edid": "RoundDoor"},
         "wide": {"model": "t/wide.nif", "edid": "WideDoor"}, "narrow": {"model": "t/narrow.nif", "edid": "NarrowDoor"},
         "rock": {"model": "t/rock.nif", "edid": "Rock"}, "square": {"model": "t/square.nif", "edid": "MudHouseFront"}}


def door(base="door", pos=(0, 0, 0), scale=1.0):
    return {"id": "d1", "base": base, "kind": "door", "pos": list(pos), "rot": [0, 0, 0], "scale": scale,
            "door": {"to_space": "Inside", "arrival": [pos[0] + 50, -100, 0]}}


def piece(i, base, kind="static", pos=(0, 0, 0)):
    return {"id": i, "base": base, "kind": kind, "pos": list(pos), "rot": [0, 0, 0], "scale": 1}


def place(dz=0.0, house_scale=1.0):
    return [dict(door(pos=(0, 0, dz)), door={"to_space": "Inside"}),
            dict(piece("h1", "house", "building"), scale=house_scale), piece("f1", "floor")]


def found(refs, ground=None, space="exterior"):
    return " | ".join(doors.faults(refs, BASES, ground, space=space, frames=False))


# ---------- a person and the building (measure) ----------

def test_a_door_in_its_doorway_fits_and_a_person_walks_in():
    refs = place()
    m = doors.measure(refs[0], refs, BASES)
    assert m["building"] == "House" and abs(m["sill"]) <= 8 and abs(m["plane_off"]) <= 8
    assert m["headroom"] >= 180
    assert found(refs) == ""


def test_a_raised_door_is_a_step_up_and_the_seat_move_brings_it_down():
    refs = place(dz=40)
    m = doors.measure(refs[0], refs, BASES)
    assert any(f.startswith("sill 40") for f in doors.findings(m))
    mv = doors.seat_shift(m)
    assert abs(mv[2] + 40) <= 8 and abs(mv[0]) <= 16 and abs(mv[1]) <= 16


def test_a_low_porch_roof_on_the_way_in_is_under_a_person():
    _reg("t/porch.nif", ((-100, -150, 90), (200, -10, 100)))
    refs = place() + [piece("p1", "porch")]
    m = doors.measure(refs[0], refs, dict(BASES, porch={"model": "t/porch.nif", "edid": "PorchRoof"}))
    assert abs(m["headroom"] - 90) <= 8 and m["person"]["headroom_x"] < 1
    assert any(f.startswith("headroom 9") for f in doors.findings(m))


# ---------- the leaf against its opening (outline): the owner's cases ----------


def test_a_source_leaf_as_it_ships_is_never_ours_to_cure(monkeypatch):
    refs = [door("round"), piece("h1", "house", "building"), piece("f1", "floor")]
    refs[0]["src"] = "S:1"
    m = doors.measure(refs[0], refs, BASES)
    ol = doors.outline(refs[0], refs, BASES, None, m["_pose"]["out"])
    monkeypatch.setattr(doors, "source_reading", lambda d, b=None, out=None: (m, ol))
    assert found(refs) == ""


def test_the_source_is_read_from_the_side_ours_is_read_from(monkeypatch):
    refs = [door("round"), piece("h1", "house", "building"), piece("f1", "floor")]
    refs[0]["src"] = "S:1"
    src = [dict(r, id="S:1") if r is refs[0] else r for r in refs]
    monkeypatch.setattr(doors, "_src_index", lambda b=None: {"S:1": ("src.x", "exterior")})
    monkeypatch.setattr(doors, "_source_space", lambda bid, sp, b=None: (src, BASES, None))
    for side in (1.0, -1.0):
        sm, _ = doors.source_reading(refs[0], None, side)
        assert sm["_pose"]["out"] == side


# ---------- the sources' pairing, the empty frame, restoring the frame's own leaf ----------

def test_a_frame_its_sources_fill_takes_their_leaf_at_their_offset_and_ratio(monkeypatch):
    ps = {"arch": [{"leaf": "door", "off": [0.0, 0.0, 0.0], "dyaw": 0.0, "ratio": 1.0, "n": 9, "srcs": {"S:arch": "S:door"}}]}
    monkeypatch.setattr(doors, "pairs", lambda bundles=None: ps)
    fr = dict(piece("a1", "arch", "building"), scale=0.83, src="S:arch", rot=[0, 0, 1.0])
    leaf = doors.source_leaf(fr, ps)
    assert leaf["base"] == "door" and leaf["scale"] == pytest.approx(0.83) and leaf["rot"][2] == pytest.approx(1.0)
    assert "own source leaf" in leaf["why"]
    refs = [fr, piece("f1", "floor")]
    assert any("stands empty" in f for f in doors.empty_frames(refs, BASES))
    refs.append(dict(door(), pos=leaf["pos"]))
    assert doors.empty_frames(refs, BASES) == []


def test_restoredoor_puts_the_frames_own_leaf_back_keeping_the_row(monkeypatch):
    from types import SimpleNamespace

    from tools.places.look import verbs
    ps = {"arch": [{"leaf": "round", "off": [0.0, 0.0, 0.0], "dyaw": 0.0, "ratio": 1.0, "n": 9, "srcs": {}}]}
    monkeypatch.setattr(doors, "pairs", lambda bundles=None: ps)
    refs = [door(), piece("a1", "arch", "building"), piece("f1", "floor")]
    sc = SimpleNamespace(refs={r["id"]: r for r in refs}, bases=BASES, ground=None, space="exterior")
    ops = verbs.restoredoor_ops(sc, ["d1"], {"why": "the arch's own leaf"})
    assert [o["id"] for o in ops] == ["d1"] and ops[0]["after"]["base"] == "round"
    refs[0].update({k: ops[0]["after"][k] for k in ("base", "pos", "rot", "scale")})
    assert found(refs) == ""


def test_restoredoor_leaves_a_shut_door_shut_where_its_makers_leaf_is_a_load_door(monkeypatch):
    from types import SimpleNamespace

    from tools.places.look import verbs
    ps = {"arch": [{"leaf": "holeload", "off": [0.0, 0.0, 0.0], "dyaw": 0.0, "ratio": 1.0, "n": 9, "srcs": {}}]}
    monkeypatch.setattr(doors, "pairs", lambda bundles=None: ps)
    shut = {k: v for k, v in door().items() if k != "door"}     # the room beyond was not carried: no teleport
    refs = [shut, piece("a1", "arch", "building"), piece("f1", "floor")]
    bases = dict(BASES, holeload={"model": "t/holedoorload.nif", "edid": "ImpDoorExtHoleDoorLoad01"})
    sc = SimpleNamespace(refs={r["id"]: r for r in refs}, bases=bases, ground=None, space="exterior")
    with pytest.raises(ValueError, match="would open nowhere"):
        verbs.restoredoor_ops(sc, ["d1"], {"why": "its maker's door"})


def test_the_look_ops_read_a_door_and_seat_it_with_its_frame():
    from types import SimpleNamespace

    from tools.places.look import verbs
    refs = place(dz=40)
    sc = SimpleNamespace(refs={r["id"]: r for r in refs}, bases=BASES, ground=None, space="exterior")
    got = verbs.doors_read(sc, ["d1"])["doors"][0]
    assert not got["pass"] and got["sill"] == pytest.approx(40, abs=8) and got["person"]["height_x"] > 1
    ops = verbs.seatdoor_ops(sc, ["d1"], {"why": "on its floor"})
    assert [o["id"] for o in ops] == ["d1"] and ops[0]["after"]["pos"][2] == pytest.approx(0, abs=8)


# ---------- owed only to an open fault row ----------

def test_a_finding_is_owed_only_while_its_fault_row_is_open(tmp_path):
    f = ["door p.D1 (Door in exterior to Inside): crosses its frame: 30 in from the leaf's edge"]
    assert doors.owed_split(f, tmp_path) == (f, [])
    (tmp_path / doors.OWED).write_text(json.dumps({"door": "p.D1", "fault": "F029", "cure": "restoredoor"}) + "\n")
    (tmp_path / "walk-faults.jsonl").write_text(json.dumps({"id": "F029", "state": "seen"}) + "\n")
    assert doors.owed_split(f, tmp_path) == ([], f)
    (tmp_path / "walk-faults.jsonl").write_text(json.dumps({"id": "F029", "state": "cured"}) + "\n")
    assert doors.owed_split(f, tmp_path) == (f, [])


def test_a_door_on_a_mound_of_the_land_brush_is_read_on_the_mound(tmp_path):
    from tools.places.seat import Ground
    flat = {c: [0.0] * (33 * 33) for c in ((0, 0), (-1, 0), (0, -1), (-1, -1))}
    refs = [r for r in place(dz=100) if r["id"] != "f1"]           # no porch: the door is entered from the ground
    bare = Ground({k: list(v) for k, v in flat.items()}, {})
    assert doors.measure(refs[0], refs, BASES, bare)["sill"] > 90  # the bundle's ground alone: a step of 100
    here = tmp_path / "places" / "here"        # among no other place: pytest links tmp_path beside itself, a neighbour's twin
    here.mkdir(parents=True)
    (here / "land.jsonl").write_text(json.dumps(
        {"cell": [0, -1], "verts": [[row, col, 100.0] for row in (30, 31, 32) for col in (0, 1, 2)]}) + "\n")
    built = doors.with_land(Ground({k: list(v) for k, v in flat.items()}, {}), here)
    assert abs(doors.measure(refs[0], refs, BASES, built)["sill"]) <= 8


# ---------- scales ----------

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


def test_a_finding_may_be_owed_to_an_open_owner_item(tmp_path):
    pdir = tmp_path / "newworld" / "places" / "p"
    pdir.mkdir(parents=True)
    (tmp_path / "docs").mkdir()
    f = ["door p.D1 (Door in exterior to Inside): crosses its frame: 30 in from the leaf's edge"]
    (pdir / doors.OWED).write_text(json.dumps({"door": "p.D1", "fault": "#118.22"}) + "\n")
    (tmp_path / "docs" / "owner-items.jsonl").write_text(json.dumps({"kind": "item", "issue": 118, "k": 22, "state": "doing"}) + "\n")
    assert doors.owed_split(f, pdir) == ([], f)
    (tmp_path / "docs" / "owner-items.jsonl").write_text(json.dumps({"kind": "item", "issue": 118, "k": 22, "state": "done"}) + "\n")
    assert doors.owed_split(f, pdir) == (f, [])


def test_a_door_out_of_a_room_names_its_city_only_when_it_lands_in_the_citys_location(tmp_path):
    """F039: a door out of a room read the world's name, not the city's (the door-names plugin reads the city from
    the destination's location)."""
    pdir = tmp_path / "p"
    (pdir / "spaces" / "exterior").mkdir(parents=True)
    (pdir / "spaces" / "Room").mkdir(parents=True)
    (pdir / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps({"id": "out1", "kind": "door", "flags": ["persistent"]}) + "\n")
    room = {"id": "in1", "kind": "door", "door": {"to_space": "exterior", "to_ref": "out1", "to_pos": [100.0, 100.0, 0.0]}}
    (pdir / "spaces" / "Room" / "refs.jsonl").write_text(json.dumps(room) + "\n")
    loc = tmp_path / "locations.json"
    loc.write_text(json.dumps({"locations": [{"place": "p", "name": "Helstrom", "cells": [[0, 0]]}]}))
    assert doors.name_faults("p", tmp_path, loc) == []
    room["door"]["to_pos"] = [5000.0, 100.0, 0.0]
    (pdir / "spaces" / "Room" / "refs.jsonl").write_text(json.dumps(room) + "\n")
    assert "outside Helstrom's location" in " ".join(doors.name_faults("p", tmp_path, loc))


def test_a_door_out_of_a_room_whose_partner_leads_back_is_built_persistent(tmp_path):
    """The build makes both doors of a load pair persistent (build.py), so a partner that leads back needs no flag in
    its row; one that does not lead back does (Giovesse's four kit doors, 2026-12-20)."""
    pdir = tmp_path / "p"
    (pdir / "spaces" / "exterior").mkdir(parents=True)
    (pdir / "spaces" / "Room").mkdir(parents=True)
    out = {"id": "out1", "kind": "door", "flags": [], "door": {"to_space": "Room", "to_ref": "in1"}}
    (pdir / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps(out) + "\n")
    room = {"id": "in1", "kind": "door", "door": {"to_space": "exterior", "to_ref": "out1", "to_pos": [100.0, 100.0, 0.0]}}
    (pdir / "spaces" / "Room" / "refs.jsonl").write_text(json.dumps(room) + "\n")
    loc = tmp_path / "locations.json"
    loc.write_text(json.dumps({"locations": [{"place": "p", "name": "Helstrom", "cells": [[0, 0]]}]}))
    assert doors.name_faults("p", tmp_path, loc) == []
    out["door"]["to_ref"] = "elsewhere"
    (pdir / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps(out) + "\n")
    assert "is not persistent" in " ".join(doors.name_faults("p", tmp_path, loc))


def test_a_leaf_shipped_at_its_frames_origin_fits_by_construction():
    """Karsh-Naal: Skyrim's cage door (MetalCageDoor01) stands at its cage's origin and turn, as Bethesda pairs them
    (125 of the sources' 1,907 doors share their frame's origin: jail doors, Redoran frames, cages); its outline
    against the cage's open bars is never a fault."""
    _reg("t/cage.nif", ((-150, 0, 0), (12, 8, 260)), ((88, 0, 0), (250, 8, 260)), ((-150, -200, 0), (250, -192, 260)))
    bases = dict(BASES, cage={"model": "t/cage.nif", "edid": "MetalCage01"}, cagedoor={"model": "t/narrow.nif", "edid": "MetalCageDoor01"})
    refs = [door("cagedoor"), piece("c1", "cage", "static"), piece("f1", "floor")]
    assert doors.paired_with(refs[0], refs, bases) == "c1"
    assert doors.faults(refs, bases, frames=False) == []
    refs[0]["pos"] = [5, 0, 0]          # moved off its cage's origin: read as any leaf in an opening
    assert doors.paired_with(refs[0], refs, bases) is None


def test_fitleaf_puts_a_held_leaf_in_the_opening_at_the_tables_scale():
    from types import SimpleNamespace

    from tools.places.look import verbs
    refs = [door("narrow"), piece("h1", "house", "building"), piece("f1", "floor")]
    sc = SimpleNamespace(refs={r["id"]: r for r in refs}, bases=BASES, ground=None, space="exterior",
                         piece=lambda p: {"missing": p["base"] not in BASES})
    ops = verbs.fitleaf_ops(sc, ["d1", "door"], {"scale": 1.0, "why": "the leaf made for this opening"})
    assert ops[0]["after"]["base"] == "door" and ops[0]["after"]["scale"] == 1.0
    refs[0].update({k: ops[0]["after"][k] for k in ("base", "pos", "scale", "seat")})
    assert found(refs) == ""


def test_a_seated_doors_ops_name_the_position_the_place_files_hold():
    """seatdoor, swap, scale and delete on a door seated `on` another piece: the scene seats it (its pos moves), but the
    studio checks an op's `before` against the place files; the ops name the filed position (EditConflict before)."""
    from types import SimpleNamespace

    from tools.places.look import verbs
    refs = place(dz=40)
    refs[0]["_filed_pos"] = [0.0, 0.0, 33.0]      # the files hold 33; the scene seated it at 40
    refs[0]["seat"] = {"mode": "on", "on": "f1", "dz": 33.0}
    sc = SimpleNamespace(refs={r["id"]: r for r in refs}, bases=BASES, ground=None, space="exterior")
    op = verbs.seatdoor_ops(sc, ["d1"], {"why": "on its floor"})[0]
    assert op["before"]["pos"] == [0.0, 0.0, 33.0]
    assert verbs._filed(refs[0])["pos"] == [0.0, 0.0, 33.0] and "_filed_pos" not in verbs._filed(refs[0])


def test_a_leaf_on_the_back_wall_of_a_vestibule_is_judged_against_that_wall():
    """Helstrom's dwelling entrances: the leaf stands on the mud wall at the back of a vestibule, behind its timber
    doorway, as Black Marsh sets its own leaf; the wall curves away above it. Open space round it that has the wall
    behind is no gap; only a hole through is."""
    _reg("t/backwall.nif", ((-300, 4, 0), (400, 20, 120)), ((-300, 60, 120), (400, 76, 300)))   # flush low, set back high
    _reg("t/porch.nif", ((-150, -200, 0), (-120, -170, 260)), ((220, -200, 0), (250, -170, 260)),
         ((-150, -200, 260), (250, -170, 280)))
    bases = dict(BASES, backwall={"model": "t/backwall.nif", "edid": "MudDome"}, porch={"model": "t/porch.nif", "edid": "Porch"})
    refs = [door(), piece("w1", "backwall", "building"), piece("p1", "porch", "static"), piece("f1", "floor")]
    m = doors.measure(refs[0], refs, bases)
    ol = doors.outline(refs[0], refs, bases, None, m["_pose"]["out"])
    assert ol["on_wall"] and ol["gap"] == 0 and not ol["thin_air"], ol


def test_a_room_door_raised_onto_its_step_fails(tmp_path, monkeypatch):
    """Helstrom's Mat-Keepers' room door, raised 27.6 onto its threshold step: the build linked it to the step's mesh
    and two people could not reach their beds. The draft check reads it from the room's carried walking mesh."""
    pdir = tmp_path / "p"
    (pdir / "spaces" / "exterior").mkdir(parents=True)
    (pdir / "spaces" / "Room").mkdir(parents=True)
    (pdir / "spaces" / "exterior" / "refs.jsonl").write_text("")
    (pdir / "spaces" / "Room" / "refs.jsonl").write_text("")
    V = [[0, 0, 0], [400, 0, 0], [0, 400, 0], [400, 400, 0]]
    T = [[0, 1, 2], [1, 3, 2]]
    door_row = {"id": "rd", "kind": "door", "base": "door", "pos": [50.0, 50.0, 30.0], "rot": [0, 0, 0],
                "door": {"to_space": "exterior"}}
    bed = {"id": "b", "kind": "furniture", "base": "bed", "pos": [300.0, 300.0, 0.0]}
    monkeypatch.setattr(doors, "room_mesh", lambda sdir, bundles: (V, T))
    monkeypatch.setattr(doors, "room_refs", lambda sdir, rows, bundles: ([door_row, bed], {**BASES, "bed": {"edid": "BedRoll"}}))
    got = doors.arrival_faults("p", tmp_path, tmp_path)
    assert any("above the floor" in f for f in got), got
    door_row["pos"] = [50.0, 50.0, 0.0]
    assert doors.arrival_faults("p", tmp_path, tmp_path) == []


def test_reach_starts_a_door_at_its_real_link_not_its_nearest_triangle():
    """The Mat-Keepers' door: raised onto its step, it still stood over the floor, so reach said yes from the triangle
    nearest it; the build links it to the triangle its navmesh names (the step's)."""
    from types import SimpleNamespace

    from tools.places import reach
    ctx = {"navs": {"n": SimpleNamespace(fk="n", doors=[(3, "D")], space="Room")},
           "_reach_refs": {"rd": {"fk": "D", "door": {"to_space": "exterior"}}}}
    assert reach.door_link(ctx, "rd") == ("n", 3)
    assert reach.door_link(ctx, "1,2,3") is None


def test_a_frames_maker_is_another_mod_before_black_marsh(monkeypatch):
    """Owner, 2026-12-08: where a piece is used in a mod other than Black Marsh & Valenwood, that mod's pairing is the
    model; Black Marsh & Valenwood's only where no other mod uses it."""
    ps = {"arch": [{"leaf": "bmv", "off": [0.0, 0.0, 0.0], "dyaw": 0.0, "ratio": 1.0, "n": 9, "srcs": {"Black Marsh.esm:1": "x"}},
                   {"leaf": "other", "off": [0.0, 0.0, 0.0], "dyaw": 0.0, "ratio": 1.0, "n": 2, "srcs": {"Other.esp:1": "y"}}]}
    for v in ps.values():
        v.sort(key=lambda p: (all(doors.is_bmv(k) for k in p["srcs"]), -p["n"]))
    assert doors.source_leaf(piece("a", "arch"), ps)["base"] == "other"


def test_restoredoor_changes_the_leafs_look_only_never_its_pair_room_lock_or_arrival(monkeypatch):
    """Owner, 2026-12-08: putting back the maker's door changes the door's look; it still leads to our room and our
    room's door comes back out to it, with its lock, owner, name and marker as our files hold them."""
    from types import SimpleNamespace

    from tools.places.edits import apply
    from tools.places.look import verbs
    ps = {"arch": [{"leaf": "round", "off": [0.0, 0.0, 0.0], "dyaw": 0.0, "ratio": 1.0, "n": 9, "srcs": {}}]}
    monkeypatch.setattr(doors, "pairs", lambda bundles=None: ps)
    d = dict(door(), lock={"level": 25, "key": "k"}, owner="o", map_marker={"name": "Ours"},
             door={"to_space": "OurRoom", "to_ref": "in1", "arrival": [50.0, -100.0, 0.0]})
    refs = [d, piece("a1", "arch", "building"), piece("f1", "floor")]
    sc = SimpleNamespace(refs={r["id"]: r for r in refs}, bases=BASES, ground=None, space="exterior")
    op = verbs.restoredoor_ops(sc, ["d1"], {"why": "its maker's door"})[0]
    assert set(op["after"]) <= {"base", "pos", "rot", "scale", "seat", "why", "swapped_from"}
    files = {"place": {}, "clear": [], "land": [], "paths": [], "people": [],
             "spaces": {"exterior": {"space": None, "refs": [copy_of(d)]},
                        "OurRoom": {"space": None, "refs": [{"id": "in1", "kind": "door", "pos": [0, 0, 0], "rot": [0, 0, 0],
                                                             "door": {"to_space": "exterior", "to_ref": "d1",
                                                                      "to_pos": [50.0, -100.0, 0.0]}}]}}}
    out = apply(files, [dict(op, n=1)])
    got = out["spaces"]["exterior"]["refs"][0]
    assert got["door"]["to_space"] == "OurRoom" and got["door"]["to_ref"] == "in1"
    assert got["lock"] == d["lock"] and got["owner"] == "o" and got["map_marker"] == d["map_marker"]
    back = out["spaces"]["OurRoom"]["refs"][0]["door"]
    assert back["to_ref"] == "d1" and back["to_pos"] == got["door"]["arrival"]


def copy_of(r):
    return json.loads(json.dumps(r))


def test_a_door_must_lead_to_our_room_and_back(tmp_path):
    pdir = tmp_path / "p"
    (pdir / "spaces" / "exterior").mkdir(parents=True)
    (pdir / "spaces" / "Room").mkdir(parents=True)
    out = {"id": "d", "kind": "door", "door": {"to_space": "Room", "to_ref": "in"}}
    (pdir / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps(out) + "\n")
    (pdir / "spaces" / "Room" / "refs.jsonl").write_text(json.dumps({"id": "in", "kind": "door", "door": {"to_ref": "d"}}) + "\n")
    assert doors.pair_faults("p", tmp_path, tmp_path) == []
    (pdir / "spaces" / "Room" / "refs.jsonl").write_text(json.dumps({"id": "in", "kind": "door", "door": {"to_ref": "SOURCE:1"}}) + "\n")
    assert doors.pair_faults("p", tmp_path, tmp_path)


def test_restoredoor_reads_its_frame_flag():
    from tools.places.look import verbs
    pos, o = verbs._opts(["d1", "--frame", "a1", "--why", "w"], {"why": True, "frame": True})
    assert pos == ["d1"] and o["frame"] == "a1"
    import inspect
    assert '"frame": True' in inspect.getsource(verbs._hand)


def test_a_door_mesh_with_its_own_porch_is_its_own_eave():
    m = {"height": 506.0, "width": 200.0, "depth": 269.0, "eave": 253.0, "at_source_size": True, "headroom": 300.0}
    assert not any("above the eave" in f for f in doors.findings(m))
    m["at_source_size"] = False
    assert any("above the eave" in f for f in doors.findings(m))


def test_the_cli_reads_an_owed_door_whose_id_has_spaces():
    import inspect
    assert "o[door_of(f)]" in inspect.getsource(doors.main)
    assert doors.door_of("door King of the Murkmire.esp:00AF7B (in StewPot): x") == "King of the Murkmire.esp:00AF7B"


def test_the_source_is_read_from_the_same_side_as_ours():
    import inspect
    assert 'source_reading(dict(d, src=ms), bundles, m["_pose"]["out"])' in inspect.getsource(doors.read)
def test_restoredoor_keeps_the_door_standing_on_its_building(monkeypatch):
    from types import SimpleNamespace

    from tools.places.look import verbs
    ps = {"arch": [{"leaf": "round", "off": [0.0, 0.0, 0.0], "dyaw": 0.0, "ratio": 1.0, "n": 9, "srcs": {}}]}
    monkeypatch.setattr(doors, "pairs", lambda bundles=None: ps)
    house = dict(piece("h1", "floor", "building"), pos=[0.0, 0.0, -100.0])
    refs = [dict(door(), seat={"mode": "on", "on": "h1", "dz": 100.0}), piece("a1", "arch", "building"), house]
    sc = SimpleNamespace(refs={r["id"]: r for r in refs}, bases=BASES, ground=None, space="exterior")
    seat = verbs.restoredoor_ops(sc, ["d1"], {"why": "the arch's own leaf"})[0]["after"]["seat"]
    assert seat["mode"] == "on" and seat["on"] == "h1"


def test_a_frames_own_source_leaf_comes_back_at_its_own_pose_not_the_kinds_median():
    ps = {"arch": [{"leaf": "round", "off": [0.0, 0.0, 0.0], "dyaw": 3.14159, "ratio": 0.9, "n": 9,
                    "srcs": {"S:1": "S:2"}, "each": {"S:1": {"off": [0.0, 5.0, -10.0], "dyaw": 0.0, "ratio": 1.0}}}]}
    got = doors.source_leaf({"base": "arch", "src": "S:1", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.4}, ps)
    assert got["rot"][2] == 0.0 and got["scale"] == 1.4 and got["pos"] == [0.0, 7.0, -14.0]


def test_a_black_plane_behind_an_opening_is_drawn_not_hidden_as_a_helper():
    from tools.places.look import capture
    assert capture.helper_kind({"model": "markers/blackplane01.nif", "edid": "BlackPlane01", "kind": "static"}) is None
    assert capture.helper_kind({"model": "markers/xmarker.nif", "edid": "XMarker", "kind": "static"}) == "x-marker"


def test_every_finding_about_an_owed_door_is_held_whichever_check_made_it(monkeypatch, tmp_path):
    assert doors.door_of("door helstrom.RPOUTSTEWPOT: one stepping into StewPot at x faces 111 degrees off") \
        == "helstrom.RPOUTSTEWPOT"
    assert doors.door_of("door King of the Murkmire.esp:00AF7B: one stepping") == "King of the Murkmire.esp:00AF7B"
    assert doors.door_of("door King of the Murkmire.esp:00AF7B (in StewPot): x") == "King of the Murkmire.esp:00AF7B"
    from types import SimpleNamespace

    from tools.places.draft import check
    monkeypatch.setattr(doors, "owed", lambda _pdir: {"p.OWED"})
    found = ["door p.OWED: one stepping into Hut at x faces 111 degrees off", "door p.NEW: one stepping into Hut at x faces 111 degrees off"]
    C = SimpleNamespace(pdir=tmp_path / "newworld" / "places" / "p")
    assert check._arrivals(C, found)["bad"] == found[1:]
    assert check._doors_said(C, found, found)["bad"] == found[1:]


def test_a_ruin_door_put_back_on_its_vestibules_back_wall_keeps_its_street_arrival():
    """Helstrom's WAEX and ZQSM (2026-12-08): their maker's ruin door stands about 100 behind the doorway; carried
    along, their arrival landed inside the arch, an island of the walking mesh, and their houses' rooms were cut off."""
    from tools.places.edits import apply
    from tools.places.look import verbs
    for pos, arr, leaf in (([-83105.5, 73492.1, 182.787], [-83204.7, 73444.5, 192.79], [-83015.117, 73535.718, 191.169]),
                           ([-86744.58, 73138.84, 200.16], [-86653.1, 73199.9, 210.16], [-86834.148, 73094.792, 192.023])):
        d = {"id": "d", "kind": "door", "base": "a", "pos": pos, "rot": [0, 0, 1.0], "scale": 1.0, "seat": {"mode": "free"},
             "door": {"to_space": "Room", "to_ref": "in", "arrival": arr}}
        assert verbs.keeps_arrival(d, leaf)
        files = {"place": {}, "clear": [], "land": [], "paths": [], "people": [],
                 "spaces": {"exterior": {"space": None, "refs": [json.loads(json.dumps(d))]}}}
        op = {"op": "ref.move", "n": 1, "space": "exterior", "id": "d", "call": "fault", "keep_arrival": True,
              "before": {"pos": pos}, "after": {"pos": leaf}}
        got = apply(files, [op])["spaces"]["exterior"]["refs"][0]
        assert got["door"]["arrival"] == arr and got["pos"] == leaf
    # a leaf brought out past its old arrival takes the arrival along
    d = {"pos": [0, 0, 0], "door": {"arrival": [100, 0, 0]}}
    assert not verbs.keeps_arrival(d, [80, 0, 0])


def test_a_step_out_point_inside_its_frames_arch_fails_the_fast_check():
    """A frame 100 deep round its leaf: an arrival 110 out from the leaf stands within a body of the frame's front."""
    import numpy as np
    frame = {"id": "f", "base": "arch", "kind": "building", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0}
    d = {"id": "d", "kind": "door", "base": "leaf", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0,
         "door": {"to_space": "Room", "arrival": [0, -110, 0]}}
    pts = np.array([[x, y, z] for x in (-60, 60) for y in range(-98, 1, 7) for z in (20, 60, 100)], float)
    import tools.places.draft.doors as D
    orig = (D.frame_of, D._pose_pts)
    try:
        D.frame_of = lambda door, refs, bases: frame
        D._pose_pts = lambda r, b: (pts, None)
        assert D.arch_arrivals([d, frame], {}) and "short of clear" in D.arch_arrivals([d, frame], {})[0]
        d["door"]["arrival"] = [0, -210, 0]
        assert D.arch_arrivals([d, frame], {}) == []
    finally:
        D.frame_of, D._pose_pts = orig


SISEI_XUL_BEFORE = {"SIGNHALLLBANNER": [[-70941.88, 53736.33, 437.08], 3.66344],
                    "SIGNHALLLROD": [[-70948.03, 53739.86, 439.0], 3.66345],
                    "SIGNHALLLTIEA": [[-70930.49, 53756.76, 444.6], 3.66345],
                    "SIGNHALLLTIEB": [[-70953.81, 53716.21, 444.6], 3.66345],
                    "SIGNHALLRBANNER": [[-70980.53, 53412.41, 445.08], 3.66344],
                    "SIGNHALLRROD": [[-70986.68, 53415.94, 447.0], 3.66345],
                    "SIGNHALLRTIEA": [[-70969.14, 53432.83, 452.6], 3.66345],
                    "SIGNHALLRTIEB": [[-70992.46, 53392.29, 452.6], 3.66345]}


def test_the_tree_minders_cave_door_and_its_sisei_xul_banners_beside_its_mouth_raise_no_door_finding():
    """Owner, 2026-12-08: the Tree-Minders' Hall has the Sisei-Xul banners beside its mouth. The cave door mesh
    (01CAVELOADMOSS at its source's 1.7) is its own porch and mouth; the banners, at their poses before they were
    moved, are the owner's signs on the front, never the doorway."""
    import pytest
    try:
        refs, bases, g = doors.place_inputs("helstrom")
    except (FileNotFoundError, OSError) as e:
        pytest.skip(f"Helstrom's sources are not here: {e}")
    refs = [dict(r, pos=SISEI_XUL_BEFORE[r["id"].split(".")[-1]][0],
                 rot=[0.0, 0.0, SISEI_XUL_BEFORE[r["id"].split(".")[-1]][1]])
            if r["id"].split(".")[-1] in SISEI_XUL_BEFORE else r for r in refs]
    d = next((r for r in refs if r["id"] == "helstrom.BEYD4B38BPBT4FQSB7KS4W1SW4"), None)
    if d is None:
        pytest.skip("the Tree-Minders' Hall door is not in this tree")
    got = doors.read(d, refs, bases, g)
    if got is None:
        pytest.skip("the game's meshes are not readable here")
    assert got["findings"] == [], got["findings"]


def test_a_tower_entrances_own_door_on_its_back_wall_is_its_makers_leaf(monkeypatch):
    """Black Marsh's tower entrance stands its Solitude house door on the dome's wall about 220 behind its arch, past
    the leaf-to-frame pairing's reach: the frame's own source still names it, at its own offset."""
    src_frame = {"id": "S:F", "base": "arch", "kind": "building", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.3}
    src_door = {"id": "S:D", "base": "house", "kind": "door", "pos": [0, -286, -260], "rot": [0, 0, 0], "scale": 2.04}
    monkeypatch.setattr(doors, "_built_index", lambda b=None: {"S:F": ("src.x", "exterior")})
    monkeypatch.setattr(doors, "_source_space", lambda *a: ([src_frame, src_door], {}, None))
    got = doors.own_door_of_frame({"id": "f", "base": "arch", "src": "S:F", "pos": [0, 0, 0], "rot": [0, 0, 0]})
    assert got["leaf"] == "house" and got["off"] == [0.0, -220.0, -200.0] and abs(got["ratio"] - 2.04 / 1.3) < 1e-6
    src_door["pos"] = [0, -600, 0]      # no door along its way through: an arch its maker left open
    assert doors.own_door_of_frame({"id": "f", "base": "arch", "src": "S:F", "pos": [0, 0, 0], "rot": [0, 0, 0]}) is None


def test_a_makers_door_at_another_size_than_its_source_is_read_against_it_in_proportion():
    """Helstrom's tower doors are Black Marsh's at 0.785 of their source's size: the source's reading is scaled."""
    ours = {"height": 292.0, "headroom": 96.0}
    src = {"height": 372.0, "headroom": 114.4}
    f = "headroom 96 on the way in, under a person's 128 (limit 101)"
    assert doors.as_source(f, ours, None, src, None, ours["height"] / src["height"])
    assert not doors.as_source(f, dict(ours, headroom=60.0), None, src, None, ours["height"] / src["height"])


def test_a_step_out_point_in_its_arch_is_never_held_as_owed(tmp_path, monkeypatch):
    monkeypatch.setattr(doors, "owed", lambda pdir: {"helstrom.D": {"fault": "F057"}})
    f = "door helstrom.D (in exterior): its step-out point [0, 0, 0] stands 3 short of clear of its frame"
    g = "door helstrom.D (in exterior): proud of its wall: its face 40 out"
    bad, held = doors.owed_split([f, g], tmp_path)
    assert bad == [f] and held == [g]


def test_a_door_at_its_makers_scale_is_in_scale(monkeypatch):
    monkeypatch.setattr(doors, "own_leaf", lambda d, b=None: {"base": "cave", "scale": 1.7})
    assert doors.makers_scale({"id": "d", "src": "S:1", "base": "cave", "scale": 1.7, "pos": [0, 0, 0]}, [], {})


def test_a_great_door_at_its_sources_size_raises_no_size_eave_or_portal_finding():
    m = {"height": 294.0, "width": 321.0, "eave": 147.0, "headroom": 300.0, "great_at_source_size": True}
    ol = {"thin_air": True, "gap": 2046, "proud": 77.0}
    assert doors.findings(m, ol) == []
    assert doors.findings(dict(m, great_at_source_size=False), ol)


def test_a_door_at_its_makers_seat_is_in_scale(monkeypatch):
    from tools.places.draft import scales
    monkeypatch.setattr(doors, "place_inputs", lambda *a, **k: ([{"id": "p.d", "kind": "door"}], {}, None))
    monkeypatch.setattr(doors, "at_makers_seat", lambda d, r, b: True)
    assert scales._makers_door("p", "piece p.d (b): scale 1.075, its source ref s stands at 1",
                               [{"id": "p.d", "kind": "door"}], {"p.d": "Room"}, None, None)


def _git(cwd, *a):
    import subprocess
    subprocess.run(["git", "-C", str(cwd), *a], check=True, capture_output=True)


def test_a_batch_never_writes_back_an_older_door_row(tmp_path, monkeypatch):
    """Helstrom's raise batch 1ab144637: the Stew Pot's door, restored as its maker's (01loaddoorArg) on main, was
    written back to the Cipactli hut door it had before by a batch working from its own stale copy."""
    monkeypatch.delenv("GATE_BASE", raising=False)
    pdir = tmp_path / "p"
    (pdir / "spaces" / "exterior").mkdir(parents=True)
    f = pdir / "spaces" / "exterior" / "refs.jsonl"
    old = {"id": "p.RPOUTSTEWPOT", "kind": "door", "base": "Cipactli:029DC6", "pos": [0, 0, 0]}
    new = dict(old, base="Black Marsh.esm:1DE5DF", pos=[0, -11, -265])
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    f.write_text(json.dumps(old) + "\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "the door before")
    f.write_text(json.dumps(new) + "\n")
    _git(tmp_path, "commit", "-qam", "restoredoor: its maker's door")
    assert doors.written_back("p", tmp_path, base="HEAD") == []
    f.write_text(json.dumps(old) + "\n")       # the batch's stale copy
    got = doors.written_back("p", tmp_path, base="HEAD")
    assert got and "writes back the row" in got[0]
    f.write_text(json.dumps(dict(new, pos=[0, -11, -200])) + "\n")     # a change made on main's row passes
    assert doors.written_back("p", tmp_path, base="HEAD") == []


def test_a_maker_finding_on_a_surround_changed_in_this_change_is_never_held(tmp_path, monkeypatch):
    monkeypatch.setattr(doors, "owed", lambda pdir: {"p.D": {"fault": "F057"}})
    monkeypatch.setattr(doors, "changed_ids", lambda pdir, base="origin/main": {"p.F"})
    f = "door p.D (in exterior): not its maker's leaf: its frame p.F holds X at scale 1 as its maker set it; restoredoor"
    assert doors.owed_split([f], tmp_path) == ([f], [])
    monkeypatch.setattr(doors, "changed_ids", lambda pdir, base="origin/main": set())
    assert doors.owed_split([f], tmp_path) == ([], [f])


def test_a_changed_surround_has_its_doors_seated_again(monkeypatch):
    d = {"id": "p.D", "kind": "door", "base": "old", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0,
         "door": {"to_space": "Room", "arrival": [0, -150, 0]}}
    fr = {"id": "p.F", "kind": "building", "base": "frame", "pos": [0, 0, 100], "rot": [0, 0, 0], "scale": 1.0}
    monkeypatch.setattr(doors, "spaces_of", lambda *a: ["exterior"])
    monkeypatch.setattr(doors, "place_inputs", lambda *a, **k: ([d, fr], {}, None))
    monkeypatch.setattr(doors, "frame_of", lambda dd, r, b: fr)
    monkeypatch.setattr(doors, "source_leaf", lambda f: {"base": "maker", "pos": [0, 40, -87], "rot": [0, 0, 0],
                                                         "scale": 1.075, "why": "w"})
    ops, refused, done = doors.reseat_ops("p", {"p.F"})
    assert len(ops) == 1 and ops[0]["after"]["base"] == "maker" and not refused and done
    assert doors.reseat_ops("p", {"p.X"})[0] == []          # a change elsewhere leaves the door alone
    lay = dict(fr, id="p.LAY12AD2882A0PLACE", kind="static")   # a sconce the placing tool hung beside the door
    monkeypatch.setattr(doors, "place_inputs", lambda *a, **k: ([d, fr, lay], {}, None))
    assert doors.reseat_ops("p", {"p.LAY12AD2882A0PLACE"})[0] == []   # furnishing is no surround: the door stays
    monkeypatch.setattr(doors, "place_inputs", lambda *a, **k: ([d, fr], {}, None))
    monkeypatch.setattr(doors, "source_leaf", lambda f: None)
    monkeypatch.setattr(doors, "own_leaf", lambda dd, b=None: None)
    assert doors.reseat_ops("p", {"p.F"})[1]                  # no maker's pair decides: named, never silent
    ops, refused, done = doors.reseat_ops("p", {"p.F", "p.D"})  # the hand moved the door itself with its surround
    assert ops == [] and refused == [] and "seated by hand" in done[0]


def test_a_kits_door_is_never_asked_for_when_a_loose_piece_is_set_beside_it(monkeypatch):
    """A bench put by Fort Thornmoth's lock-up stopped the save: a kit's door has no source pair to seat it by."""
    kit = {"id": "thornmoth-1"}
    d = {"id": "p.D", "kind": "door", "base": "leaf", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0, "kit": kit,
         "door": {"to_space": "Room"}}
    house = {"id": "p.H", "kind": "static", "base": "house", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0, "kit": kit}
    barrel = {"id": "p.B", "kind": "static", "base": "barrel", "pos": [90, 40, 0], "rot": [0, 0, 0], "scale": 1.0}
    monkeypatch.setattr(doors, "spaces_of", lambda *a: ["exterior"])
    monkeypatch.setattr(doors, "place_inputs", lambda *a, **k: ([d, house, barrel], {}, None))
    monkeypatch.setattr(doors, "frame_of", lambda dd, r, b: house)
    monkeypatch.setattr(doors, "source_leaf", lambda f: None)
    assert doors.reseat_ops("p", {"p.B"}) == ([], [], [])
    assert doors.reseat_ops("p", {"p.H"})[1]                 # its own building moved: named, never silent


def test_a_call_over_one_checks_findings_never_judges_a_row_stale(tmp_path, monkeypatch):
    """Helstrom's lane gate called the owed rows stale on the arrivals' findings alone, then failed them as live."""
    pdir = tmp_path / "newworld" / "places" / "p"
    pdir.mkdir(parents=True)
    built = tmp_path / "out" / "places" / "shards" / "p" / "check_failures"
    built.mkdir(parents=True)
    (built / "doors.txt").write_text("")
    monkeypatch.setattr(doors, "owed", lambda d: {"p.D": {"fault": "F057"}})
    monkeypatch.setattr(doors, "changed_ids", lambda d, base="origin/main": set())
    arrival = "door p.A: one stepping into R faces 111 degrees off"
    frame = "frame p.D (MudHutDoorway02 in R): stands empty; its maker sets MudHutLDoor02 in it"
    assert doors.owed_split([arrival], pdir) == ([arrival], [])                       # no stale judgement here
    bad, held = doors.owed_split([frame], pdir, stale=True, also=[arrival])
    assert held == [frame] and bad == []


def test_a_hatch_and_its_ladder_are_read_as_skyrim_sets_them(monkeypatch):
    # a trapdoor lying flat is read against the floor it is laid in, a ladder against the floor and the ceiling over it;
    # neither is read as a door in a wall (blocks.md, A room below a hatch)
    import numpy as np
    flat = (np.array([[x, y, z] for x in (-50, 50) for y in (-50, 50) for z in (0, 9)], float), None)
    ladder = (np.array([[x, y, z] for x in (-50, 50) for y in (-40, 70) for z in (0, 393)], float), None)
    floor = np.array([[x, y, 0.0] for x in range(-300, 301, 20) for y in range(-300, 301, 20)])
    ceiling = np.array([[x, y, 410.0] for x in range(-300, 301, 20) for y in range(-300, 301, 20)])
    up, dn = np.tile([0, 0, 1.0], (len(floor), 1)), np.tile([0, 0, -1.0], (len(ceiling), 1))
    poses = {"h": flat, "l": ladder, "f": (floor, up), "c": (ceiling, dn)}

    def pose(r, b):
        P, N = poses[r["id"]]
        P = P + np.asarray(r["pos"], float)
        return P, N if N is not None else np.tile([0, 0, 1.0], (len(P), 1))
    monkeypatch.setattr(doors, "_pose_pts", pose)
    monkeypatch.setattr(doors, "_reach", lambda r, b: 400.0)
    bases = {"hatch": {"edid": "ShipTrapdoor01"}, "ladder": {"edid": "TrapdoorLadder01"}, "x": {"edid": "Floor"}}
    hatch = {"id": "h", "base": "hatch", "kind": "door", "pos": [0, 0, -4], "rot": [0, 0, 3.14]}
    lad = {"id": "l", "base": "ladder", "kind": "door", "pos": [0, 0, 0], "rot": [0, 0, 0]}
    fl = {"id": "f", "base": "x", "pos": [0, 0, 0]}
    ce = {"id": "c", "base": "x", "pos": [0, 0, 0]}
    assert doors.below_kind(hatch, bases) == "hatch" and doors.below_kind(lad, bases) == "ladder"
    assert doors.read(hatch, [hatch, fl], bases)["findings"] == []
    assert "proud" in doors.read(dict(hatch, pos=[0, 0, 40]), [fl], bases)["findings"][0]
    assert doors.read(lad, [lad, fl, ce], bases)["findings"] == []
    assert "under no ceiling" in doors.read(lad, [lad, fl], bases)["findings"][0]


def test_the_door_command_reads_accepted_doors_as_the_draft_check_does():
    import inspect
    assert "accepted_split(place_faults(pid), pdir)" in inspect.getsource(doors.main)


def test_a_carried_rooms_door_is_read_at_the_turn_and_scale_its_row_gives():
    """Helstrom's Raftwrights' room door, set at 1.075 in its doorway, was read at its source's 1.0."""
    from tools.places.draft import interiors
    src = [{"id": "S:1", "kind": "door", "base": "a", "pos": [0, 0, 0], "rot": [0, 0, 0], "scale": 1.0}]
    row = {"id": "p.1", "src": "S:1", "base": "a", "pos": [1, 0, 0], "rot": [0, 0, 3.14], "scale": 1.075}
    got = interiors.built_room(src, None, [row])[0]
    assert got["scale"] == 1.075 and got["rot"] == [0, 0, 3.14] and got["pos"] == [1, 0, 0]


# ---------- an empty inner frame: an open doorway or a frame on a wall; headroom at the maker's seat ----------

def _sheet(x0, x1, y0, y1, z0, z1, n):
    """A cloud of points over a box face, with one normal for all of them."""
    xs, ys, zs = np.linspace(x0, x1, 9), np.linspace(y0, y1, 9), np.linspace(z0, z1, 9)
    P = np.array([[x, y, z] for x in xs for y in ys for z in zs], float)
    return P, np.tile(np.asarray(n, float), (len(P), 1))


def _clouds(monkeypatch, wall_behind):
    frame = dict(piece("fr", "arch", "building"))
    floor = piece("fl", "floor")
    refs = [frame, floor] + ([piece("w", "house", "building")] if wall_behind else [])
    clouds = {"fr": _sheet(-72, 72, -8, 8, 0, 200, [0, 1, 0]),        # a doorway frame, its way through along y
              "fl": _sheet(-400, 400, -400, 400, 0, 0, [0, 0, 1]),     # one floor both sides
              "w": _sheet(-200, 200, 30, 36, 0, 260, [0, -1, 0])}      # a partition just past its face
    monkeypatch.setattr(doors, "_pose_pts", lambda r, b: clouds.get(r["id"]))
    monkeypatch.setattr(doors, "frame_normal", lambda f, b: np.pi / 2)
    return frame, refs


def test_an_empty_inner_frame_between_two_floors_is_an_open_doorway(monkeypatch):
    frame, refs = _clouds(monkeypatch, wall_behind=False)
    assert doors.opens_through(frame, refs, BASES)


def test_an_empty_frame_set_against_a_wall_is_no_doorway(monkeypatch):
    # King of the Murkmire's hut rooms: a doorway frame on a partition wall, its maker's leaf the only thing that
    # makes it read as a door (Helstrom's Market Smithy, Hide House, Net Loft and Pottery)
    frame, refs = _clouds(monkeypatch, wall_behind=True)
    assert not doors.opens_through(frame, refs, BASES)


# ---------- what a player sees at a door, whoever set it so ----------

class _Flat:
    def __init__(self, z):
        self.z = z

    def height(self, x, y):
        return self.z


def _entrance(monkeypatch, foot_z):
    ent = dict(piece("e1", "bigarch", "building"), pos=[0.0, -60.0, 0.0])
    ring = np.array([[x, y, foot_z] for x in range(-150, 151, 10) for y in (-80, -40)], float)
    monkeypatch.setattr(doors, "frame_of", lambda d, refs, bases: ent)
    monkeypatch.setattr(doors, "_pose_pts", lambda r, b: (ring, np.tile([0, 0, 1.0], (len(ring), 1))))
    return ent


def test_an_entrance_standing_over_the_ground_at_its_door_is_seen(monkeypatch):
    """Helstrom's dwellings: the mud entrance's front ended 52 over the ground, the door standing below it (walk 11174)."""
    d = dict(door(), door={"to_space": "Inside", "arrival": [0, -150, 0]})
    _entrance(monkeypatch, 52.0)
    got = doors.player_sees(d, [d], BASES, {"width": 120}, _Flat(0.0))
    assert any(f.startswith("foot over the ground") and " 52 " in f for f in got)
    assert doors.player_sees(d, [d], BASES, {"width": 120}, _Flat(40.0)) == []      # the ground at its foot
    assert doors.player_sees(d, [d], BASES, {"width": 120}, _Flat(-300.0)) == []    # on a deck or stilts


def test_a_leaf_narrower_than_its_opening_is_seen_even_as_its_maker_set_it():
    """Helstrom's council house: King of the Murkmire's door 28 narrower than its round doorway (walk 11160)."""
    d = door()
    got = doors.player_sees(d, [d], BASES, {"width": 106, "open_w": 135}, _Flat(0.0))
    assert any(f.startswith("narrower than its opening") for f in got)
    assert doors.player_sees(d, [d], BASES, {"width": 122, "open_w": 134}, _Flat(0.0)) == []
    assert doors.player_sees(d, [d], BASES, {"width": 106, "open_w": 135}, None) == []    # rooms: read by the walk


def test_a_leaf_hanging_over_our_ground_is_never_excused_as_the_sources(monkeypatch):
    """Helstrom's double door hung 36 over the ground; its source stood it on its own ground (walk 11170)."""
    monkeypatch.setattr(doors, "below_kind", lambda d, b: None)
    monkeypatch.setattr(doors, "entered_from", lambda *a, **k: None)
    monkeypatch.setattr(doors, "measure", lambda *a, **k: {"height": 170, "width": 190, "sill": 36.0,
                                                           "_pose": {"out": 1.0}})
    monkeypatch.setattr(doors, "outline", lambda *a, **k: None)
    monkeypatch.setattr(doors, "own_leaf", lambda *a, **k: None)
    monkeypatch.setattr(doors, "maker_src", lambda *a, **k: "S:1")
    monkeypatch.setattr(doors, "source_reading", lambda *a, **k: ({"height": 170, "width": 190, "sill": 36.0}, None))
    monkeypatch.setattr(doors, "paired_with", lambda *a, **k: "f1")
    monkeypatch.setattr(doors, "player_sees", lambda *a, **k: [])
    d = door()
    assert any(f.startswith("sill 36") for f in doors.read(d, [d], BASES, _Flat(0.0))["findings"])
    assert doors.read(d, [d], BASES, None, space="Inside")["findings"] == []     # a room's floor is the source's


def test_a_trapdoor_on_edge_or_under_the_floor_is_named(tmp_path, monkeypatch):
    import numpy as np
    from tools.places import surfaces
    (tmp_path / "p" / "spaces" / "Cave").mkdir(parents=True)
    (tmp_path / "p" / "spaces" / "Cave" / "refs.jsonl").write_text('{"id": "p.H", "kind": "door"}\n')
    monkeypatch.setattr(doors, "spaces_of", lambda pid, places=None: ["Cave"])

    def floor(z):
        a, b, c, d = [-500, -500, z], [500, -500, z], [500, 500, z], [-500, 500, z]
        return np.array([[a, b, c], [a, c, d]], float)
    monkeypatch.setattr(surfaces, "_shapes", lambda p, cat: iter([("dirt.dds", floor(p["z"]))]))

    class Sc:
        def __init__(self, hatch_z, rot_x):
            c, s_ = np.cos(rot_x), np.sin(rot_x)
            self.bases = {"T": {"bounds": [[-57, 0, -52], [57, 10, 52]]}}
            self.pieces = [{"id": "p.H", "kind": "door", "base": "T", "edid": "ShipTrapdoor01",
                            "m": [[1, 0, 0, 0], [0, c, -s_, 0], [0, s_, c, hatch_z], [0, 0, 0, 1]]},
                           {"id": "floor", "kind": "static", "model": "f.nif", "z": -1015.5,
                            "m": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]}]
    on_edge = doors.buried_hatches("p", tmp_path, scene=lambda sp: Sc(-1020.0, 0.0))
    assert len(on_edge) == 1 and "stands on edge" in on_edge[0]
    buried = doors.buried_hatches("p", tmp_path, scene=lambda sp: Sc(-1030.0, np.pi / 2))
    assert len(buried) == 1 and "under the floor" in buried[0]
    flush = doors.buried_hatches("p", tmp_path, scene=lambda sp: Sc(-1015.0, np.pi / 2))
    assert flush == []


def test_a_hatch_reads_only_the_models_over_it_and_never_a_rooms_floor(tmp_path, monkeypatch):
    """2026-12-23: Gideon's draft check held 5.5 GB: each of a hundred rooms' pieces posed for a floor the hatch rule
    never read, and every model within 43 m of a hatch."""
    import numpy as np
    from tools.places import surfaces
    from tools.places.look import room, scene
    I = np.eye(4).tolist()
    p = {"m": I, "lo": [-100, -100, 0], "hi": [100, 100, 10]}
    assert doors._over(p, np.array([150.0, 0, 0])) and not doors._over(p, np.array([200.0, 0, 0]))
    assert doors._over({**p, "lo": None}, np.array([9e3, 0, 0]))              # no extent known: its model is read
    (tmp_path / "p" / "spaces" / "Cave").mkdir(parents=True)
    (tmp_path / "p" / "spaces" / "Cave" / "refs.jsonl").write_text('{"id": "p.H", "kind": "door"}\n')
    monkeypatch.setattr(doors, "spaces_of", lambda pid, places=None: ["Cave"])
    read = []
    monkeypatch.setattr(surfaces, "_shapes", lambda q, cat: read.append(q["id"]) or iter(()))
    far = [[1, 0, 0, 900.0], *I[1:]]

    class Sc:
        bases = {"T": {"bounds": [[-57, -52, 0], [57, 52, 10]]}}
        pieces = [{"id": "p.H", "kind": "door", "base": "T", "m": I},
                  {**p, "id": "over", "kind": "static", "model": "a.nif", "resolved": True},
                  {**p, "id": "far", "kind": "static", "model": "b.nif", "resolved": True, "m": far},
                  {**p, "id": "box", "kind": "static", "model": "c.nif", "resolved": False, "m": far}]
    doors.buried_hatches("p", tmp_path, scene=lambda sp: Sc())
    assert read == ["over", "box"]
    monkeypatch.setattr(room, "pieces_floor", lambda ps: (_ for _ in ()).throw(AssertionError("the floor was read")))
    sc = object.__new__(scene.Scene)
    sc.files, sc.bases, sc.footprints, sc._no_floor = {"spaces": {"R": {"space": {"cut": {"empty": True}}, "refs": []}},
                                                       "place": {"source_id": "x"}}, {}, {}, True
    sc._room("p", "R", tmp_path)
    assert sc.pieces == []


def test_an_arrival_off_its_rooms_floor_or_in_its_wall_is_named(tmp_path):
    import numpy as np
    (tmp_path / "p" / "spaces" / "exterior").mkdir(parents=True)
    row = {"id": "p.D", "kind": "door", "door": {"to_space": "Room", "to_pos": [0.0, 0.0, 0.0]}}
    (tmp_path / "p" / "spaces" / "exterior" / "refs.jsonl").write_text(json.dumps(row) + "\n")

    def floor_and_wall(wall_x):
        a, b, c, d = [-300, -300, 0], [300, -300, 0], [300, 300, 0], [-300, 300, 0]
        F = [[a, b, c], [a, c, d]]
        w1, w2, w3, w4 = [wall_x, -300, 0], [wall_x, 300, 0], [wall_x, 300, 300], [wall_x, -300, 300]
        W = [[w1, w2, w3], [w1, w3, w4], [w1, w3, w2], [w1, w4, w3]]
        return np.array(F + W, float)

    class Sc:
        def __init__(self, wall_x):
            self.bases = {}
            self.pieces = [{"id": "shell", "kind": "static", "model": "m"}]
            self.T = floor_and_wall(wall_x)
    from tools.places import surfaces
    import pytest as _pt
    mp = _pt.MonkeyPatch()
    for wall_x, bad in ((10.0, True), (150.0, False)):
        sc = Sc(wall_x)
        mp.setattr(surfaces, "_shapes", lambda p, cat, T=sc.T: iter([("w.dds", T)]))
        got = doors.arrivals_in_rooms("p", tmp_path, scene=lambda sp, sc=sc: sc)
        assert bool(got) is bad
    mp.undo()


# ---------- the one door rule: each door its building's source door at its source seat ----------

def _seat_world(monkeypatch, door_base="L", leaf_rel=(0.0, -20.0, 0.0), turn=0.0, ratio=1.0):
    """A building B (carried, its source placement F hangs leaf L at (0, -20, 0)) and one door; the maker's placements
    stubbed so only the rule is tested."""
    bases = {"L": {"edid": "LeafA", "model": "leafa.nif"}, "K": {"edid": "LeafB", "model": "leafb.nif"},
             "B": {"edid": "Hut", "model": "hut.nif"}, "H": {"edid": "FarmTrapdoor", "model": "trapdoor.nif"},
             "LS": {"edid": "LeafAShut", "model": "leafa.nif"}}
    b = {"id": "b", "base": "B", "kind": "building", "pos": [100.0, 100.0, 0.0], "rot": [0, 0, 0], "scale": 2.0, "src": "F"}
    d = {"id": "d", "base": door_base, "kind": "door", "pos": [100.0 + 2 * leaf_rel[0], 100.0 + 2 * leaf_rel[1],
                                                              2 * leaf_rel[2]],
         "rot": [0, 0, turn], "scale": 2.0 * ratio, "door": {"to_space": "room"}}
    place = {"frame": "F", "leaf": "FL", "base": "L", "rel": [0.0, -20.0, 0.0], "turn": 0.0, "ratio": 1.0}
    monkeypatch.setattr(doors, "maker_placements", lambda bundles=None: {"hut.nif": [place]})
    monkeypatch.setattr(doors, "source_pair", lambda d, b, bundles=None: None)
    monkeypatch.setattr(doors, "door_building", lambda d, refs, bases: b if d.get("base") != "H" else None)
    monkeypatch.setattr(doors, "own_leaf", lambda d, bundles=None: None)
    return [b, d], bases


def test_a_door_at_its_source_seat_is_right_and_a_swap_or_a_shift_or_a_rescale_is_not(monkeypatch):
    refs, bases = _seat_world(monkeypatch)
    assert doors.seat_fault(refs[1], refs, bases) is None
    refs, bases = _seat_world(monkeypatch, door_base="K")
    assert "not as its building's source placement sets it" in doors.seat_fault(refs[1], refs, bases)
    refs, bases = _seat_world(monkeypatch, leaf_rel=(0.0, -26.0, 0.0))
    assert doors.seat_fault(refs[1], refs, bases)
    refs, bases = _seat_world(monkeypatch, ratio=1.1)
    assert doors.seat_fault(refs[1], refs, bases)
    refs, bases = _seat_world(monkeypatch, turn=0.1)
    assert doors.seat_fault(refs[1], refs, bases)


def test_a_door_of_ours_in_no_building_fails_and_a_hatch_in_a_floor_does_not(monkeypatch):
    refs, bases = _seat_world(monkeypatch)
    monkeypatch.setattr(doors, "door_building", lambda d, refs, bases: None)
    assert "no building of its maker's" in doors.seat_fault(refs[1], refs, bases)
    refs[1]["base"] = "H"
    assert doors.seat_fault(refs[1], refs, bases) is None
    refs[1]["base"] = "D"
    refs[1]["kit"] = {"room": "Outshut1", "slot": "entry"}   # a city kit's door, hung in its slot by the kit
    assert doors.seat_fault(refs[1], refs, bases) is None


def test_a_carried_door_keeps_its_source_rows_leaf_or_that_leaf_made_shut(monkeypatch):
    refs, bases = _seat_world(monkeypatch)
    monkeypatch.setattr(doors, "door_building", lambda d, refs, bases: None)
    refs[1]["src"] = "FL"
    refs[1]["scale"] = 1.0
    monkeypatch.setattr(doors, "own_leaf", lambda d, bundles=None: {"base": "L", "scale": 1.0})
    refs[1]["base"] = "K"
    assert "not its source door" in doors.seat_fault(refs[1], refs, bases)
    refs[1]["base"] = "LS"      # the same model made shut where its room was not carried
    assert doors.seat_fault(refs[1], refs, bases) is None


def test_a_building_whose_source_hangs_a_door_in_it_is_closed_without_one(monkeypatch):
    refs, bases = _seat_world(monkeypatch)
    assert doors.closed_buildings(refs, bases) == []
    got = doors.closed_buildings(refs[:1], bases)
    assert len(got) == 1 and "closed" in got[0] and "FL" in got[0]


def test_a_door_paired_through_kit_pieces_needs_the_makers_whole_arrangement_round_it():
    bases = {"P": {"model": "pillar.nif"}}
    d = {"id": "d", "base": "D", "kind": "door", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0}
    around = [("pillar.nif", [-120.0, 0.0, 0.0]), ("pillar.nif", [120.0, 0.0, 0.0])]
    left = {"id": "l", "base": "P", "kind": "building", "pos": [-120.0, 0.0, 0.0]}
    right = {"id": "r", "base": "P", "kind": "building", "pos": [120.0, 0.0, 0.0]}
    assert doors._around_present(d, [d, left, right], bases, around)
    far = dict(right, pos=[346.0, 0.0, 0.0])    # our pillars spaced unlike the maker's: the door between nothing
    assert not doors._around_present(d, [d, left, far], bases, around)


def test_a_leaf_behind_a_pillar_from_its_arrival_gives_no_prompt(monkeypatch):
    from tools.places import signhang
    leaf = np.array([[0.0, y, z] for y in (-50, 50) for z in (0, 200)])
    d = {"id": "d", "base": "D", "kind": "door", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0],
         "door": {"to_space": "room", "arrival": [200.0, 0.0, 0.0]}}
    pillar = {"id": "p", "base": "P", "kind": "building", "pos": [100.0, 0.0, 0.0]}

    def mesh(r, bases):
        x, y = r["pos"][0], r["pos"][1]
        c = np.array([[x - 10, y - 20, 0], [x - 10, y + 20, 0], [x - 10, y, 300]])
        return np.array([c, c[[0, 2, 1]]])
    monkeypatch.setattr(doors, "_pose_pts", lambda r, b: (leaf, None))
    monkeypatch.setattr(signhang, "_mesh", mesh)
    assert doors.hidden_leaves([d, pillar], {})
    pillar["pos"] = [100.0, 400.0, 0.0]            # beside the way, not across it
    assert not doors.hidden_leaves([d, pillar], {})


def test_an_arrivals_facing_is_read_from_where_the_leaf_is_drawn(monkeypatch):
    from tools.places.draft import arrivals
    door = {"id": "d", "base": "B", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "space": "room"}
    monkeypatch.setattr(arrivals, "leaf_at", lambda d: [0.0, 270.0, 0.0])    # drawn 270 in front of its origin
    rows = {"d": door, "out": {"id": "out", "space": "exterior", "pos": [0, 0, 0],
                               "door": {"to_space": "room", "to_ref": "d", "to_pos": [0.0, 130.0, 0.0],
                                        "to_rot": [0, 0, 0.0]}}}
    assert arrivals.faults(rows)            # facing the drawn leaf 140 ahead, though away from the origin
    rows["out"]["door"]["to_rot"] = [0, 0, 3.14159]
    assert not arrivals.faults(rows)


def _maker_world(monkeypatch, building_turn=0.0):
    """A source door S at the origin, turned 0, whose maker's arrival stands 100 out along +Y facing 0; our copy of
    S stands at (1000, 0) turned `building_turn`."""
    from tools.places.draft import arrivals
    src = {"id": "S", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0.0]}
    monkeypatch.setattr(arrivals, "makers_arrivals", lambda bundles=None: {"S": [([0.0, 100.0, 0.0], 0.0)]})
    monkeypatch.setattr(doors, "_src_index", lambda bundles=None: {"S": ("b", "room")})
    monkeypatch.setattr(doors, "_source_space", lambda b, sp, bundles=None: ([src], {}, None))
    to = {"id": "ours", "src": "S", "pos": [1000.0, 0.0, 0.0], "rot": [0, 0, building_turn], "space": "room"}
    return arrivals, to


def test_a_carried_arrival_is_its_makers_spot_and_turn_under_the_buildings_move(monkeypatch):
    import math
    arrivals, to = _maker_world(monkeypatch, building_turn=math.pi / 2)
    # turned a quarter clockwise, the maker's +Y arrival lands at +X, facing a quarter turn round
    ok = {"id": "out", "space": "exterior", "door": {"to_ref": "ours", "to_space": "room",
                                                     "to_pos": [1100.0, 0.0, 0.0], "to_rot": [0, 0, math.pi / 2]}}
    assert arrivals.turn_faults({"ours": to, "out": ok}) == []
    turned = dict(ok, door=dict(ok["door"], to_rot=[0, 0, 0.0]))          # the turn zeroed
    assert "turned 90 degrees" in arrivals.turn_faults({"ours": to, "out": turned})[0]
    raw = dict(ok, door=dict(ok["door"], to_pos=[1000.0, 100.0, 0.0]))    # the building's turn not applied
    assert "stands" in arrivals.turn_faults({"ours": to, "out": raw})[0]
    kept = dict(raw, arrival_kept="the maker's spot stands in a wall of ours")
    assert arrivals.turn_faults({"ours": to, "out": kept}) == []


def test_an_auto_load_door_no_walker_s_feet_reach_fails_unless_another_door_serves_its_room():
    """The Boatmen's Lodge (F134): Black Marsh North's auto-load door at 0.2 has a box 149 to 200 high over a deck
    walked at 75, so no walker's feet enter it; the ship's own door beside it serves the room."""
    from types import SimpleNamespace

    import numpy as np

    from tools.places.draft import doors as D
    deck = SimpleNamespace(space="exterior", verts=np.array([[-50, -50, 75], [50, -50, 75], [0, 50, 75]], float),
                           tri=np.array([[0, 1, 2]]))
    auto = {"fk": "A", "space": "exterior", "pos": [0.0, 0.0, 149.0], "scale": 0.2, "model": "meshes/autoloadmarker01.nif",
            "bounds": [-600, -600, 0, 600, 600, 256], "door": {"to_ref": "R"}}
    room = {"fk": "R", "space": "01Ship", "door": {"to_ref": "A"}}
    refs = {"A": auto, "R": room}
    assert "no walked surface" in D.autoload_unreached(auto, {"n": deck}, refs)
    low = {**auto, "pos": [0.0, 0.0, 70.0]}                        # its box from 70: a walker's feet at 75 are in it
    assert D.autoload_unreached(low, {"n": deck}, {**refs, "A": low}) is None
    ship = {"fk": "S", "space": "exterior", "door": {"to_ref": "R"}}   # the ship's own door into the same room
    assert D.autoload_unreached(auto, {"n": deck}, {**refs, "S": ship}) is None


def test_a_door_with_its_own_surround_stands_in_a_wall_never_free(monkeypatch):
    """King of the Murkmire's Xanmeer door carries its own surround: set in a building's wall face it has a building;
    standing free on the ground with only its side posts round it, it is 'a door of ours in no building'."""
    import numpy as np
    leaf = np.array([[x, y, z] for x in range(-160, 161, 20) for y in (235, 302) for z in range(0, 291, 30)], float)
    wall = np.array([[x, y, z] for x in range(-400, 401, 20) for y in (330,) for z in range(-50, 400, 25)], float)
    post = np.array([[x, y, z] for x in (100, 130) for y in range(250, 320, 10) for z in range(0, 291, 30)], float)
    pts = {"door": leaf, "wall": wall, "post": post}
    monkeypatch.setattr(doors, "_pose_pts", lambda r, b: (pts[r["base"]] + np.asarray(r["pos"], float), None))
    d = {"id": "p.D", "kind": "door", "base": "door", "pos": [0, 0, 0], "rot": [0, 0, 0], "door": {"to_space": "R"}}
    p = {"id": "p.P", "kind": "building", "base": "post", "pos": [0, 0, 0], "rot": [0, 0, 0]}
    w = {"id": "p.W", "kind": "building", "base": "wall", "pos": [0, 0, 0], "rot": [0, 0, 0]}
    assert doors.wall_behind(d, [d, p, w], {})["id"] == "p.W"
    assert doors.wall_behind(d, [d, p, dict(w, pos=[0, 400, 0])], {}) is None     # 4 m in front of the wall


def test_release_lets_go_of_the_door_checks_held_readings():
    """The draft check calls doors.release() after the door check: every per-run reading it held is let go."""
    from tools.places import shape
    doors._POSED["x"] = 1
    doors._DOOR_PLACEMENTS["b"] = {}
    doors._SRC_SPACE[("s", "exterior", "r")] = ([], {}, None)
    shape._POSED["p"] = 1
    doors.release()
    assert not doors._POSED and not doors._DOOR_PLACEMENTS and not doors._SRC_SPACE and not shape._POSED


def test_source_spaces_held_are_bounded(monkeypatch, tmp_path):
    from tools.places.draft import io as dio

    class B:
        spaces, bases = {}, {}
    monkeypatch.setattr(dio, "peek", lambda bid, root=None: B())
    doors._SRC_SPACE.clear()
    for i in range(doors.SRC_KEPT + 5):
        doors._source_space(f"src.{i}", "room", tmp_path)
    assert len(doors._SRC_SPACE) == doors.SRC_KEPT


def test_an_auto_load_door_a_walk_reaches_beside_an_activated_door_fails_until_removed():
    """The Boatmen's Lodge (owner #128 item 74): walking to the pier's end loaded the lodge through the maker's
    auto-load door, though the ship's own door beside it leads into the same room; a boat is boarded by its door."""
    from types import SimpleNamespace

    import numpy as np

    from tools.places.draft import doors as D
    dock = SimpleNamespace(space="exterior", verts=np.array([[-50, -50, 158], [50, -50, 158], [0, 50, 158]], float),
                           tri=np.array([[0, 1, 2]]))
    auto = {"fk": "A", "space": "exterior", "pos": [0.0, 0.0, 149.0], "scale": 0.2, "model": "meshes/autoloadmarker01.nif",
            "bounds": [-600, -600, 0, 600, 600, 256], "door": {"to_ref": "R"}}
    room = {"fk": "R", "space": "01Ship", "door": {"to_ref": "S"}}
    ship = {"fk": "S", "space": "exterior", "door": {"to_ref": "R"}}
    refs = {"A": auto, "R": room, "S": ship}
    assert "a walk reaches" in D.autoload_beside_a_door(auto, {"n": dock}, refs)
    assert D.autoload_beside_a_door({**auto, "removed": True}, {"n": dock}, refs) is None
    assert D.autoload_beside_a_door(auto, {"n": dock}, {"A": auto, "R": {**room, "door": {"to_ref": "A"}}}) is None
