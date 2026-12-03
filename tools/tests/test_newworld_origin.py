"""The world's origin moved by whole cells: each store's mover on a small fixture, the proof and the round trip, the
frame's source numbering, and the field rules against the committed place files."""
import json
from pathlib import Path

import pytest

from tools.newworld import frame, origin as o

REPO = Path(__file__).resolve().parents[2]
S = o.Shift(6, 142)
UX, UY = 6 * 4096, 142 * 4096


def ap(v):
    return pytest.approx(v, abs=1e-6)


def moved(store_name: str, text: str, shift=S, rel="x/exterior/refs.jsonl") -> str:
    st = next(s for s in o.STORES if s.name == store_name)
    return o.edits_of(st, text, shift, rel).apply(text)


def test_odd_shift_refused():
    with pytest.raises(SystemExit):
        o.Shift(6, 143)


def test_numbers_edited_as_text_and_back():
    text = '{"origin_world_x": -409600.0,  "origin_world_y":-319488.0, "id": "a", "sha256": "ff", "w": 6849}\n'
    out = moved("terrain build", text)
    assert out == '{"origin_world_x": -385024.0,  "origin_world_y":262144.0, "id": "a", "sha256": "ff", "w": 6849}\n'
    assert moved("terrain build", out, S.inverse()) == text


def test_decimals_kept_exact():
    text = '{"pos":[-42092.85,-617075.8,12.5]}\n'
    out = moved("refs", text)      # the decimal sum, not the float one (-35443.80000000005)
    assert out == '{"pos":[-17516.85,-35443.8,12.5]}\n'


def test_legend_and_land_manifest():
    assert json.loads(moved("landcover legend", '{"origin_world": [-409600.0, -319488.0], "shape": [1, 2]}'))[
        "origin_world"] == [-385024.0, 262144.0]
    man = {"grid": {"origin_x": -409600.0, "origin_y": -319488.0, "cx0": -100, "cx1": 113, "cy_top": -79,
                    "cy_bottom": -258, "cells_x": 214, "width": 6849},
           "marker": {"x": -26880.0, "y": -521856.0, "z": 264.0, "cell": [-7, -128], "sample": [1581, 2990]}}
    got = json.loads(moved("land manifest", json.dumps(man)))
    assert got["grid"] == dict(man["grid"], origin_x=-385024.0, origin_y=262144.0, cx0=-94, cx1=119, cy_top=63,
                               cy_bottom=-116)
    assert got["marker"] == dict(man["marker"], x=-2304.0, y=59776.0, cell=[-1, 14])


def test_cell_keys_and_map_cells():
    cells = '{"build_id": "b", "cells": {"-100,-79": {"region": "r"}, "5,-200": {}}, "regions": {"r": {}}}'
    assert list(json.loads(moved("cells", cells))["cells"]) == ["-94,63", "11,-58"]
    assert json.loads(moved("scope", "[[-49, -128], [3, -60]]")) == [[-46, -57], [6, 11]]
    assert list(json.loads(moved("regions by cell", '{"-49,-128": "a"}'))) == ["-46,-57"]
    assert json.loads(moved("flow cells", '[{"cell": [45, -100], "flow_deg": 140}]')) == [{"cell": [51, 42], "flow_deg": 140}]
    assert json.loads(moved("paint check", '{"seam_at": [45, -183], "step_max_at": [-46, -170, 2], "n": 3}')) == {
        "seam_at": [51, -41], "step_max_at": [-40, -28, 2], "n": 3}


def test_sources():
    assert json.loads(moved("the origin", '{"about": "", "shift_cells": [0, 0]}'))["shift_cells"] == [6, 142]
    held = '{"places": {"helstrom": {"terrain_build": "t", "cells": [[-16, -149], [-15, -149]]}}}'
    assert json.loads(moved("held ground", held))["places"]["helstrom"]["cells"] == [[-10, -7], [-9, -7]]
    patch = '{"id": "patch.0001", "cell": [3, -150], "verts": [[1, 2, 3.5]]}\n'
    assert json.loads(moved("ground patches", patch)) == {"id": "patch.0001", "cell": [9, -8], "verts": [[1, 2, 3.5]]}


def test_a_research_records_at_moves_in_any_research_file():
    st = next(s for s in o.STORES if s.name == "placed places")
    assert st.glob == "newworld/sources/research/places/*.json"
    rec = {"records": [{"id": "shipwreck-m30-m91", "name": "The Grey Heron",
                        "at": {"px": 592.0, "py": 1610.0, "cell_x": -27, "cell_y": -89,
                               "world_x": -214630.4, "world_y": -722944.0, "why": "moved"}},
                       {"id": "olvani", "name": "Olvani"}]}
    out = json.loads(moved("placed places", json.dumps(rec, indent=1), rel="west.json"))
    at = out["records"][0]["at"]
    assert (at["world_x"], at["world_y"]) == (ap(-214630.4 + UX), ap(-722944.0 + UY))
    assert (at["px"], at["py"]) == (592.0, 1610.0)
    assert out["records"][1] == {"id": "olvani", "name": "Olvani"}


def test_place_rows_exterior_moves_rooms_stay():
    ext = {"id": "a", "pos": [-100.0, -600000.0, 5.0], "rot": [0, 0, 1.0],
           "door": {"to_space": "Hut", "to_pos": [10.0, 20.0, 0.0], "arrival": [-90.0, -600010.0]},
           "seat": {"foot": [-1.0, -2.0, 3.0, 4.0]}}
    got = json.loads(moved("refs", json.dumps(ext), rel="p/spaces/exterior/refs.jsonl:1"))
    assert got["pos"] == ap([-100.0 + UX, -600000.0 + UY, 5.0]) and got["rot"] == [0, 0, 1.0]
    assert got["door"]["to_pos"] == [10.0, 20.0, 0.0] and got["door"]["arrival"] == ap([-90.0 + UX, -600010.0 + UY])
    assert got["seat"] == ext["seat"]
    room = {"id": "b", "pos": [10.0, 20.0, 0.0], "door": {"to_space": "exterior", "to_pos": [-90.0, -600010.0, 1.0],
                                                          "arrival": [11.0, 21.0]}}
    got = json.loads(moved("refs", json.dumps(room), rel="p/spaces/Hut/refs.jsonl:1"))
    assert got["pos"] == room["pos"] and got["door"]["arrival"] == [11.0, 21.0]
    assert got["door"]["to_pos"] == ap([-90.0 + UX, -600010.0 + UY, 1.0])
    person = {"work": {"space": "exterior", "pos": [-1.0, -600000.0]},
              "routine": [{"at": {"space": "Hut", "pos": [1.0, 2.0]}}, {"at": {"space": "exterior", "pos": [-2.0, -600000.0]}}],
              "patrol": {"points": [[-1.0, -600000.0], [-3.0, -600001.0]]}}
    got = json.loads(moved("place rows", json.dumps(person)))
    assert got["work"]["pos"] == ap([-1.0 + UX, -600000.0 + UY])
    assert got["routine"][0]["at"]["pos"] == [1.0, 2.0] and got["routine"][1]["at"]["pos"] == ap([-2.0 + UX, -600000.0 + UY])
    assert got["patrol"]["points"][1] == ap([-3.0 + UX, -600001.0 + UY])
    land = {"cell": [-16, -149], "verts": [[28, 32, 1.2]]}
    assert json.loads(moved("place rows", json.dumps(land))) == {"cell": [-10, -7], "verts": [[28, 32, 1.2]]}


def test_place_json_links_and_source_frame():
    pj = {"fit": {"anchor": [-30000.0, -620000.0], "pivot": [-4379.5, -162783.5],
                  "clusters": {"b02": {"pivot": [1.0, 2.0], "to": [-52858.9, -503951.4], "rejoined_from": [-53213.7, -503804.4]}}},
          "wholesale": {"districts": [{"at": [5.0, 6.0]}]},
          "draft": {"add": [{"kind": "door", "pos": [-30973.1, -625647.0], "room": {"space": "Council", "arrival": [-30872.8, -625638.6]}},
                            {"kind": "door", "space": "Council", "pos": [8300.0, -5790.0, 5648.0],
                             "room": {"space": "Strongroom", "arrival": [8300.0, -5870.0, 5648.0]}}]}}
    got = json.loads(moved("place files", json.dumps(pj)))
    assert got["fit"]["anchor"] == ap([-30000.0 + UX, -620000.0 + UY]) and got["fit"]["pivot"] == pj["fit"]["pivot"]
    assert got["fit"]["clusters"]["b02"]["to"] == ap([-52858.9 + UX, -503951.4 + UY])
    assert got["fit"]["clusters"]["b02"]["rejoined_from"] == ap([-53213.7 + UX, -503804.4 + UY])
    assert got["wholesale"] == pj["wholesale"]
    a0, a1 = got["draft"]["add"]
    assert a0["room"]["arrival"] == ap([-30872.8 + UX, -625638.6 + UY])   # this side of the door: the exterior
    assert a1["pos"] == [8300.0, -5790.0, 5648.0] and a1["room"]["arrival"] == [8300.0, -5870.0, 5648.0]


def test_a_quest_forms_at_moves_outside_and_stays_inside():
    posts = {"posts": {"1": {"at": {"cell": "000800:ArgoniaNewWorld.esm", "interior": False, "x": 5200.0,
                                    "y": -469840.0, "z": 216.0, "rz": 0.0}},
                       "h": {"at": {"cell": "000801:x.esp", "interior": True, "x": 10.0, "y": 20.0, "z": 0.0}}}}
    got = json.loads(moved("place files", json.dumps(posts)))["posts"]
    assert got["1"]["at"]["y"] == ap(-469840.0 + UY) and got["1"]["at"]["z"] == 216.0
    assert got["h"]["at"] == posts["posts"]["h"]["at"]


def test_studio_edits_and_notes():
    op = {"ops": [{"op": "ref.move", "space": "exterior", "before": {"pos": [-1.0, -600000.0, 3.0]}, "after": {"pos": [-2.0, -600000.0, 3.0]}},
                  {"op": "ref.move", "space": "Hut", "before": {"pos": [1.0, 2.0, 3.0]}, "after": {"pos": [1.5, 2.0, 3.0]}},
                  {"op": "land.patch", "space": "exterior", "rows": [{"cell": [-16, -149], "verts": [[1, 2, 0.5]]}]}]}
    got = json.loads(moved("agent edits", json.dumps(op)))
    assert got["ops"][0]["before"]["pos"] == ap([-1.0 + UX, -600000.0 + UY, 3.0])
    assert got["ops"][1] == op["ops"][1]
    assert got["ops"][2]["rows"][0]["cell"] == [-10, -7]
    note = {"id": "n1", "things": [{"id": "t", "pos": [-1.0, -600000.0, 0.0]}], "view": {"at": [-5.0, -600005.0, 100.0]}}
    got = json.loads(moved("studio notes", json.dumps(note)))
    assert got["things"][0]["pos"][1] == ap(-600000.0 + UY) and got["view"]["at"] == ap([-5.0 + UX, -600005.0 + UY, 100.0])


def _tree(tmp: Path) -> dict:
    out, repo = tmp / "out", tmp / "repo"
    (out / "terrain").mkdir(parents=True)
    (out / "terrain/build.json").write_text('{"id": "t", "origin_world_x": -409600.0, "origin_world_y": -319488.0}')
    (out / "plugin/land").mkdir(parents=True)
    (out / "plugin/land/manifest.json").write_text(json.dumps(
        {"grid": {"origin_x": -409600.0, "origin_y": -319488.0, "cx0": -100, "cx1": -99, "cy_top": -79, "cy_bottom": -80},
         "shards": ["cy-079.bin", "cy-080.bin"]}, indent=1))
    (out / "plugin/land/cy-079.bin").write_bytes(b"\x01\x02")
    (out / "plugin/land/cy-080.bin").write_bytes(b"\x03")
    (out / "plugin/cells.json").write_text('{"cells": {"-100,-79": {"region": "r"}, "-99,-80": {"region": "r"}}}')
    (out / "scope_cells.json").write_text("[[-50, -40]]")
    (repo / "newworld/sources").mkdir(parents=True)
    (repo / "newworld/sources/world_origin.json").write_text('{"shift_cells": [0, 0]}\n')
    (repo / "newworld/places/p/spaces/exterior").mkdir(parents=True)
    (repo / "newworld/places/p/spaces/exterior/refs.jsonl").write_text(
        '{"id":"a","pos":[-100.5,-600000.25,3.0]}\n{"id":"b","pos":[-101,-600001,3]}\n')
    return {"out": out, "repo": repo, "autosave": None}


def test_prove_and_round_trip(tmp_path, capsys):
    rt = _tree(tmp_path)
    assert o.prove(rt, S, tmp_path / "scratch") == 0
    said = capsys.readouterr().out
    assert "every difference is the offset" in said and "round trip: byte-identical" in said
    before = o.dump(rt)
    o.apply(rt, S)
    after = o.dump(rt)
    assert o.compare(before, after, S) == []
    assert (rt["out"] / "plugin/land/cy+063.bin").read_bytes() == b"\x01\x02"
    assert (rt["out"] / "plugin/land/cy+062.bin").read_bytes() == b"\x03"
    assert '"cy+063.bin"' in (rt["out"] / "plugin/land/manifest.json").read_text()
    assert o.compare(before, after, o.Shift(6, 140)) != []          # a wrong offset is caught
    o.apply(rt, S.inverse())
    assert o.dump(rt) == before


def test_apply_refuses_the_main_tree():
    assert o.main(["apply", "6", "142", "--repo", str(REPO)]) == 2


def _at(monkeypatch, dx, dy):
    """The frame as it reads for an origin at (dx, dy): a test never forms its expectation from the live origin."""
    monkeypatch.setattr(frame, "SHIFT", (dx, dy))
    monkeypatch.setattr(frame, "SHIFT_UNITS", (dx * 4096, dy * 4096))
    x0, y0 = frame.px_origin((dx, dy))
    monkeypatch.setattr(frame, "X0_PX", x0)
    monkeypatch.setattr(frame, "Y0_PX", y0)


def test_a_move_by_d_changes_positions_by_exactly_d(monkeypatch):
    _at(monkeypatch, 0, 0)
    px = (1700.5, 2100.5)
    a, c0 = frame.px_to_world(*px), frame.px_to_cell(*px)
    for d in ((6, 142), (-8, 166)):
        _at(monkeypatch, *d)
        w = frame.px_to_world(*px)
        assert w == ap((a[0] + d[0] * 4096, a[1] + d[1] * 4096))
        assert frame.px_to_cell(*px) == (c0[0] + d[0] // 2, c0[1] + d[1] // 2)   # a map cell is two Skyrim cells
        assert frame.source_xy(*w) == ap(a)


def test_the_live_origin_file_reads_as_its_shift():
    assert frame.SHIFT == tuple(json.loads(frame.ORIGIN_FILE.read_text())["shift_cells"])
    assert frame.px_origin(frame.SHIFT) == (frame.X0_PX, frame.Y0_PX)


def test_frame_at_no_shift_is_the_map(monkeypatch):
    _at(monkeypatch, 0, 0)
    assert frame.X0_PX == 1640 and frame.Y0_PX == -1920
    assert frame.source_cell(-7, -128) == (-7, -128) and frame.source_key(3, -4) == "3,-4"
    names = ["/a/cy-079.jsonl", "/a/cy-080.jsonl", "/a/cy-258.jsonl", "/a/critters/cy-079.jsonl"]
    assert sorted(names, key=frame.source_path_key) == sorted(names)


def test_frame_moved(monkeypatch):
    _at(monkeypatch, 6, 142)
    assert frame.source_cell(-1, 14) == (-7, -128)
    assert frame.seed_cell(-1, 14) == (-7 & 0xFFFF, -128 & 0xFFFF)
    moved_names = ["/a/cy+063.jsonl", "/a/cy+062.jsonl", "/a/cy-116.jsonl", "/a/critters/cy+063.jsonl"]
    today = ["/a/cy-079.jsonl", "/a/cy-080.jsonl", "/a/cy-258.jsonl", "/a/critters/cy-079.jsonl"]
    order = sorted(moved_names, key=frame.source_path_key)
    assert [today[moved_names.index(n)] for n in order] == sorted(today)


def test_flora_identity_moves_with_nothing(monkeypatch):
    from tools.newworld.place import place as P
    _at(monkeypatch, 0, 0)
    before = P.ident("ABC:Skyrim.esm", -42092.8, -617075.8, [-11, -151])
    assert before.startswith("flora/-11,-151/")
    for d in ((6, 142), (-8, 166)):
        _at(monkeypatch, *d)
        assert P.ident("ABC:Skyrim.esm", -42092.8 + d[0] * 4096, -617075.8 + d[1] * 4096,
                       [-11 + d[0], -151 + d[1]]) == before


def test_the_band_proof_is_refused_once_the_origin_has_moved(tmp_path):
    rt = {"out": tmp_path / "none", "repo": tmp_path, "autosave": None}
    (tmp_path / "newworld/sources").mkdir(parents=True)
    org = tmp_path / "newworld/sources/world_origin.json"
    org.write_text('{"shift_cells": [0, 0]}')
    assert o.band_refusal(org) is None
    org.write_text('{"shift_cells": [-8, 166]}')
    got = o.box_check(rt)
    assert len(got) == 1 and "band proof of the field rules is void" in got[0]
    assert o.band_refusal(org) == got[0]


def test_every_position_the_field_lists_name_is_inside_the_world(tmp_path):
    rt = {"out": tmp_path / "none", "repo": REPO, "autosave": None}
    assert o.field_extent_check(rt) == []


def test_a_studio_frame_stamp_is_not_a_position_in_the_world(tmp_path):
    """A save's `frame.pos` is the origin's shift (4096 a cell, frames.py): far outside the world, never a fault."""
    d = tmp_path / "newworld/places/p1/edits"
    d.mkdir(parents=True)
    (d / "s.json").write_text(json.dumps({"save_id": "s", "frame": {"space": "exterior", "pos": [-32768, 679936]},
                                          "ops": [{"op": "ref.move", "frame": {"space": "exterior", "pos": [-32768, 679936]}}]}))
    rt = {"out": tmp_path / "none", "repo": tmp_path, "autosave": None}
    assert o.field_extent_check(rt) == []
    assert o.is_frame_stamp("s.frame.pos") and o.is_frame_stamp("s.ops[].frame.pos") and not o.is_frame_stamp("s.pos")


def test_database_rows_move_by_their_kinds():
    row = '{"id":"outpost-m13-m65","cell_x":-13,"cell_y":-65,"px":1,"py":2,"world_x":-102202.3,"world_y":-527470.0}\n'
    got = json.loads(moved("db place", row))
    assert got["id"] == "outpost-m13-m65" and (got["px"], got["py"]) == (1, 2)
    assert (got["cell_x"], got["cell_y"]) == (-10, 6) and got["world_y"] == ap(-527470.0 + UY)
    frame_row = '{"id":"pt3","px_per_cell":40,"cell_x0_px":1640,"cell_y0_px":-1920}\n'
    got = json.loads(moved("db map_frame", frame_row))
    assert (got["cell_x0_px"], got["cell_y0_px"]) == (1640 - 120, -1920 + 2840)   # 20 map pixels a cell


def test_generated_rows_move_positions_and_cells_alone():
    r = {"base": "b", "x": -409273.2, "y": -490624.7, "z": 502.0, "rx": -0.01, "rz": 1.17, "cell": [-100, -120],
         "pos": [-409273.2, -490624.7, 502.0], "rot": [-0.01, 0.0, 1.17], "id": "flora/-100,-120/e0ad461905",
         "fid": "57D6A2"}
    got = json.loads(moved("placed refs", json.dumps(r) + "\n"))
    assert got["cell"] == [-94, 22] and got["pos"] == ap([-409273.2 + UX, -490624.7 + UY, 502.0])
    assert got["x"] == ap(-409273.2 + UX) and got["y"] == ap(-490624.7 + UY)
    same = ("z", "rx", "rz", "rot", "id", "fid", "base")
    assert {k: got[k] for k in same} == {k: r[k] for k in same}
    tel = {"teleports": [{"cell": [55, -195], "place_cell": [55, -195], "x": 227072.0, "y": -797568.0, "z": 192.0,
                          "sample": [3735, 4974]}]}
    t = json.loads(moved("teleports", json.dumps(tel)))["teleports"][0]
    assert t["cell"] == t["place_cell"] == [61, -53] and t["sample"] == [3735, 4974]


def test_the_map_moves_its_boxes_and_makes_its_lod_grid_again():
    m = {"land_cells": [-100, 83, -229, -79], "nw": [-76, -103], "se": [87, -232],
         "province_cells": [-76, 87, -232, -103], "bounds": [-100, -258, 114, -78], "lod": [-128, -288, 256, 4, 32],
         "usable": [0, 0]}
    assert list(o.lod_of(m["bounds"])) == m["lod"]
    text = json.dumps(m)
    got = json.loads(moved("map", text, o.Shift(-10, 164)))
    assert got["bounds"] == [-110, -94, 104, 86] and got["lod"] == list(o.lod_of(got["bounds"]))
    assert moved("map", json.dumps(got), o.Shift(10, -164)) == text


def _navm_b64(cell=(-26, -120), xs=(-102400.5, -102300.25, -102350.0), y0=-489034.1):
    import base64
    import struct
    import numpy as np
    from tools.navmesh import esm as E, nvnm
    tri = np.zeros(1, nvnm.TRI)
    tri[0]["v"] = (0, 1, 2)
    n = nvnm.Nvnm(world=0x3C, grid_xy=cell, cell=None,
                  verts=np.array([[xs[0], y0, 10.0], [xs[1], y0 + 100, 12.0], [xs[2], y0 + 50, 11.0]], "<f4"), tris=tri)
    nvnm.build_grid(n)
    subs = E.pack_subrecord(b"NVNM", nvnm.encode(n))
    return base64.b64encode(struct.pack("<4sIIIIHH", b"NAVM", len(subs), 0, 0x600001, 0, 44, 0) + subs).decode()


def test_an_encoded_navmesh_moves_its_cell_vertices_and_bounds_alone():
    import base64
    from tools.navmesh import esm as E
    b0 = _navm_b64()
    b1 = o.navm_moved(b0, S)
    p0 = dict(E.subrecords(base64.b64decode(b0)[24:]))[b"NVNM"]
    p1 = dict(E.subrecords(base64.b64decode(b1)[24:]))[b"NVNM"]
    assert o._nvnm_moved_ok(p0, p1, S, 0.07) is None
    assert o._nvnm_moved_ok(p0, p0, S, 0.07) == "its cell"
    assert o.navm_moved(b0, o.Shift(0, 0)) == b0


def test_a_navi_moves_its_locations_and_pathing_cells():
    import base64
    import struct
    from tools.navmesh import esm as E, nvnm
    mi = nvnm.nvmi(0x600001, (-102400.0, -489000.0, 10.0), [0x600002], [], 0x3C, (-26, -120))
    subs = E.pack_subrecord(b"NVER", struct.pack("<I", 12)) + E.pack_subrecord(b"NVMI", mi)
    b0 = base64.b64encode(struct.pack("<4sIIIIHH", b"NAVI", len(subs), 0, 0x12FB4, 0, 44, 0) + subs).decode()
    b1 = o.navi_moved(b0, S)
    got = dict(E.subrecords(base64.b64decode(b1)[24:]))[b"NVMI"]
    assert struct.unpack_from("<f", got, 8)[0] == ap(-102400.0 + UX)
    assert struct.unpack_from("<hh", got, len(got) - 4) == (-120 + 142, -26 + 6)
    assert o.navi_moved(b1, S.inverse()) == b0


def _small_build(tmp: Path) -> dict:
    import hashlib
    rt = _tree(tmp)
    plug = rt["out"] / "plugin"
    (plug / "placed/flora").mkdir(parents=True)
    rows = [{"base": "b", "x": -100.5, "y": -600000.25, "z": 3.0, "cell": [-1, -147],
             "pos": [-100.5, -600000.25, 3.0], "id": "flora/-1,-147/a"}]
    (plug / "placed/flora/cy-147.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    h = hashlib.sha256((plug / "placed/flora/cy-147.jsonl").read_bytes()).hexdigest()[:16]
    (plug / "placed/flora/manifest.json").write_text(json.dumps({"key": "k", "refs": 1, "shard_sha256": h}, indent=1))
    rt["db"] = tmp / "db"
    rt["db"].mkdir()
    (rt["db"] / "place.jsonl").write_text('{"id":"p","cell_x":-1,"cell_y":-74,"world_x":-100.5,"world_y":-600000.25}\n')
    return rt


def test_the_stages_digests_are_made_as_the_stage_makes_them(tmp_path):
    import hashlib
    rt = _small_build(tmp_path)
    assert o.digests_fixed(rt["out"]) == []                       # unmoved: the stage's own digest, its own bytes
    o.apply(rt, S)
    man = json.loads((rt["out"] / "plugin/placed/flora/manifest.json").read_text())
    shard = (rt["out"] / "plugin/placed/flora/cy-005.jsonl").read_bytes()
    assert man["shard_sha256"] == hashlib.sha256(shard).hexdigest()[:16]


def test_the_move_never_writes_into_a_file_a_copy_shares(tmp_path):
    import os
    rt = _small_build(tmp_path)
    keep = tmp_path / "kept"
    keep.mkdir()
    held = {}
    for p in [*rt["out"].rglob("*"), *rt["repo"].rglob("*"), *rt["db"].rglob("*")]:
        if p.is_file():
            q = keep / f"{len(held)}"
            os.link(p, q)
            held[q] = p.read_bytes()
    o.apply(rt, S)
    assert all(q.read_bytes() == b for q, b in held.items())     # every old file stands, though its name moved on


def test_a_store_shared_by_a_hard_link_is_refused(tmp_path, capsys):
    import os
    rt = _small_build(tmp_path)
    os.link(rt["out"] / "plugin/placed/flora/manifest.json", tmp_path / "a lane's link")
    assert o.prove(rt, S, tmp_path / "scratch") == 2
    assert "is shared with another name" in capsys.readouterr().err
    assert not (tmp_path / "scratch").exists()


def test_prove_covers_the_stages_outputs_and_the_database(tmp_path, capsys):
    rt = _small_build(tmp_path)
    assert o.prove(rt, S, tmp_path / "scratch") == 0
    said = capsys.readouterr().out
    assert "the stages' shard digests, made again unmoved, are the stages' own" in said
    assert "round trip: byte-identical" in said


def test_a_store_moved_wrongly_is_caught(tmp_path):
    rt = _small_build(tmp_path)
    was = o._copy(rt, tmp_path / "was")
    o.apply(rt, S)
    p = rt["out"] / "plugin/placed/flora/cy-005.jsonl"
    p.write_text(p.read_text().replace('"z": 3.0', '"z": 4.0', 1))
    bad, _ = o.verify_move(was, rt, S)
    assert any("cy-147.jsonl" in b and "other than a position" in b for b in bad)


def test_prove_with_the_database_inside_the_repo(tmp_path, capsys):
    """The real layout: the database is a folder of the repo and a root of its own; a copy files it under its own."""
    import shutil
    rt = _small_build(tmp_path)
    inside = rt["repo"] / "newworld/story/data/db"
    if rt["db"] != inside:
        inside.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(rt["db"]), str(inside))
        rt["db"] = inside
    assert o.prove(rt, S, tmp_path / "scratch") == 0
    assert "round trip: byte-identical" in capsys.readouterr().out
