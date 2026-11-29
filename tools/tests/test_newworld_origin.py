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


def test_frame_at_no_shift_is_the_map():
    assert frame.SHIFT == (0, 0) and frame.X0_PX == 1640 and frame.Y0_PX == -1920
    assert frame.source_cell(-7, -128) == (-7, -128) and frame.source_key(3, -4) == "3,-4"
    names = ["/a/cy-079.jsonl", "/a/cy-080.jsonl", "/a/cy-258.jsonl", "/a/critters/cy-079.jsonl"]
    assert sorted(names, key=frame.source_path_key) == sorted(names)


def test_frame_moved(monkeypatch):
    monkeypatch.setattr(frame, "SHIFT", (6, 142))
    monkeypatch.setattr(frame, "SHIFT_UNITS", (UX, UY))
    assert frame.source_cell(-1, 14) == (-7, -128)
    assert frame.seed_cell(-1, 14) == (-7 & 0xFFFF, -128 & 0xFFFF)
    moved_names = ["/a/cy+063.jsonl", "/a/cy+062.jsonl", "/a/cy-116.jsonl", "/a/critters/cy+063.jsonl"]
    today = ["/a/cy-079.jsonl", "/a/cy-080.jsonl", "/a/cy-258.jsonl", "/a/critters/cy-079.jsonl"]
    order = sorted(moved_names, key=frame.source_path_key)
    assert [today[moved_names.index(n)] for n in order] == sorted(today)


def test_flora_identity_moves_with_nothing(monkeypatch):
    from tools.newworld.place import place as P
    before = P.ident("ABC:Skyrim.esm", -42092.8, -617075.8, [-11, -151])
    monkeypatch.setattr(frame, "SHIFT", (6, 142))
    monkeypatch.setattr(frame, "SHIFT_UNITS", (UX, UY))
    assert P.ident("ABC:Skyrim.esm", -42092.8 + UX, -617075.8 + UY, [-5, -9]) == before


def test_field_rules_hold_on_the_committed_places(tmp_path):
    rt = {"out": tmp_path / "none", "repo": REPO, "autosave": None}
    assert o.box_check(rt) == []
