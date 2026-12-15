"""The new world's LOD settings and expected terrain LOD files (tools/newworld/world/mapdata.py)."""
import struct

from tools.newworld.world import mapdata
from tools.newworld.world import units as su


def grid(cx0, cy_top, nx, ny):
    return su.Grid("t", nx * 32 + 1, ny * 32 + 1, cx0 * 4096.0, (cy_top + 1) * 4096.0, 0.0)


def test_lod_settings_follow_valenwoods_rule():
    # the SW corner on the level-32 grid, the stride the power of two over the span (Valenwood: -32,-32,128,4,32)
    g = grid(-84, -95, 182, 148)  # the current build's grid
    x0, y0, stride, lo, hi = mapdata.lod_settings(g)
    assert (x0, y0, lo, hi) == (-96, -256, 4, 32)
    assert x0 % 32 == 0 and y0 % 32 == 0 and stride == 256
    assert len(struct.pack("<hhiii", x0, y0, stride, lo, hi)) == 16


def test_expected_covers_every_cell_once_per_level():
    g = grid(-3, 4, 10, 6)  # cells x -3..6, y -1..4
    exp = mapdata.expected(g)
    for lvl, files in exp.items():
        btr = [f for f in files if f.endswith(".btr")]
        assert len(files) == 3 * len(btr)
        covered = set()
        for f in btr:
            _, L, x, y, _ = f.rsplit("\\", 1)[1].split(".")
            assert int(L) == lvl and int(x) % lvl == 0 and int(y) % lvl == 0
            covered |= {(cx, cy) for cx in range(int(x), int(x) + lvl) for cy in range(int(y), int(y) + lvl)}
        assert {(cx, cy) for cx in range(-3, 7) for cy in range(-1, 5)} <= covered


PLAN = {"mainland": {"edid": "ArgoniaBlackMarsh", "limit_box": [-64, -64, 63, 63]},
        "isles": [{"edid": "Aphon", "map_box": [-9, -13, 8, 12]}, {"edid": "Skeith", "map_box": [-9, -11, 8, 10]}]}


def test_pan_boxes_reach_south_of_each_border_as_tamriels_does():
    # Tamriel's box sits 7.6 cells south of its border; the owner could not pan the HUD off the south
    from tools.newworld import worldspaces
    plan = {"mainland": PLAN["mainland"], "isles": [
        {"edid": "Aphon", "map_box": worldspaces.pan_box([-9, -13, 8, 12])},
        {"edid": "Skeith", "map_box": worldspaces.pan_box([-9, -11, 8, 10])}]}
    g = grid(-108, 88, 215, 181)  # the built cells x -108..106, y -92..88
    boxes = worldspaces.map_boxes(plan, [g.cx0, g.cy_bottom, g.cx0 + g.cells_x - 1, g.cy_top])
    assert boxes == {"ArgoniaBlackMarsh": {"nw": [-64, 63], "se": [63, -72]},
                     "Aphon": {"nw": [-9, 12], "se": [8, -21]}, "Skeith": {"nw": [-9, 10], "se": [8, -19]}}
    assert mapdata.map_box(g, [-64, -64, 63, 63])["se"] == [63, -72]
    assert mapdata.camera(mapdata.map_box(g, [-64, -64, 63, 63]))["max_height"] == 160000


def test_a_pan_box_is_held_inside_the_built_cells():
    from tools.newworld import worldspaces
    assert worldspaces.pan_box([-5, -5, 5, 5], [-10, -10, 10, 10]) == [-5, -10, 5, 5]


def test_wrld_mnam_is_read_from_the_esm_itself(tmp_path):
    def sub(sig, data):
        return sig.encode() + struct.pack("<H", len(data)) + data
    def rec(sig, fid, body):
        return sig.encode() + struct.pack("<IIIIHH", len(body), 0, fid, 0, 44, 0) + body
    def grup(label, body):
        return b"GRUP" + struct.pack("<I4sIIHH", 24 + len(body), label, 0, 0, 0, 0) + body
    mnam = struct.pack("<2i4h3f", 0, 0, -76, -103, 87, -232, 50000.0, 160000.0, 50.0)
    other = rec("WRLD", 0x801, sub("EDID", b"Other\0") + sub("MNAM", struct.pack("<2i4h3f", 0, 0, 1, 1, 2, 0, 1.0, 2.0, 3.0)))
    ours = rec("WRLD", 0x800, sub("EDID", b"ArgoniaBlackMarsh\0") + sub("MNAM", mnam))
    esm = tmp_path / "w.esm"
    esm.write_bytes(rec("TES4", 0, sub("HEDR", b"\0" * 12)) + grup(b"STAT", rec("STAT", 0x900, sub("EDID", b"S\0")))
                    + grup(b"WRLD", other + grup(b"\0\0\0\0", b"") + ours))
    m = mapdata.wrld_mnam(esm)
    assert m["nw"] == [-76, -103] and m["se"] == [87, -232] and m["max_height"] == 160000.0


def test_camera_height_follows_the_box_from_tamriels():
    assert mapdata.camera({"nw": [-30, 15], "se": [40, -40]})["max_height"] == 80000  # Tamriel's own box
    assert mapdata.camera({"nw": [-76, -103], "se": [87, -232]})["max_height"] == 160000  # at most twice
    assert mapdata.camera({"nw": [0, 10], "se": [10, 0]})["max_height"] == 80000  # never below Tamriel's


def test_a_marker_stands_over_the_ground_in_game_units():
    import numpy as np
    h = np.array([[20, -30]], np.int32)  # limited.npy: VHGT steps (Helstrom's marsh is 20 steps, 160 units)
    assert mapdata.marker_z(h, 0, 0, 0.0) == 160.0 + 64.0
    assert mapdata.marker_z(h, 0, 1, 0.0) == 64.0  # over the water where the ground is under it


def test_an_isle_without_its_distant_land_fails_the_check():
    d = "argoniatestisle"
    full = {f"lodsettings\\{d}.lod", f"meshes\\terrain\\{d}\\objects\\{d}.4.0.0.bto", f"meshes\\terrain\\{d}\\trees\\{d}.4.0.0.btt"}
    for lvl in mapdata.LEVELS:
        stem = f"{d}.{lvl}.0.0"
        full |= {f"meshes\\terrain\\{d}\\{stem}.btr", f"textures\\terrain\\{d}\\{stem}.dds", f"textures\\terrain\\{d}\\{stem}_n.dds"}
    assert mapdata.check_world("ArgoniaTestIsle", full, terrain=True) == 0
    for gone in (f"lodsettings\\{d}.lod", f"meshes\\terrain\\{d}\\trees\\{d}.4.0.0.btt", f"textures\\terrain\\{d}\\{d}.8.0.0_n.dds"):
        assert mapdata.check_world("ArgoniaTestIsle", full - {gone}, terrain=True) == 1
    assert mapdata.check_world("ArgoniaTestIsle", set(), terrain=True) == 1 + len(mapdata.LEVELS) + 2


def test_a_marker_stands_at_the_places_designed_arrival(tmp_path):
    import json
    (tmp_path / "town").mkdir()
    (tmp_path / "town" / "arrival.json").write_text(json.dumps({"x": 10.0, "y": 20.0, "face": [10.0, 900.0], "why": "gate"}))
    assert mapdata.marker_xy({"id": "town", "world_x": 1.0, "world_y": 2.0}, tmp_path) == (10.0, 20.0)
    assert mapdata.marker_xy({"id": "other", "world_x": 1.0, "world_y": 2.0}, tmp_path) == (1.0, 2.0)


def test_every_place_has_a_map_marker_type_the_plugin_can_parse():
    import json
    rows = [json.loads(ln) for ln in (mapdata.DB / "place.jsonl").read_text().splitlines() if ln.strip()]
    kinds = {json.loads(ln)["id"] for ln in (mapdata.DB / "place_kind.jsonl").read_text().splitlines() if ln.strip()}
    assert kinds <= set(mapdata.MARKER_TYPE), sorted(kinds - set(mapdata.MARKER_TYPE))
    assert set(mapdata.MARKER_TYPE.values()) | set(mapdata.MARKER_TYPE_OF.values()) <= mapdata.MARKER_TYPES
    ids = {p["id"] for p in rows}
    assert set(mapdata.MARKER_TYPE_OF) <= ids, sorted(set(mapdata.MARKER_TYPE_OF) - ids)
    assert all(mapdata.marker_type(p) in mapdata.MARKER_TYPES for p in rows)
    assert mapdata.marker_type({"id": "outpost-2-m68", "place_kind_id": "outpost"}) == "Docks"
