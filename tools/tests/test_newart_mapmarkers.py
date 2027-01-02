"""The map markers' glyphs read as fill at map size: line share within Skyrim's (tools/newart/mapmarkers.py)."""
import io
import json

from tools.newart import mapmarkers as mm


def test_committed_glyphs_pass_the_line_share_check():
    out = io.StringIO()
    assert mm.check(out=out), out.getvalue()
    assert out.getvalue().count(" ok") == 21


def test_every_type_has_its_glyph_and_a_skyrim_counterpart():
    lim = mm.limits()
    assert len(lim) == 21
    assert all((mm.ART / f"{t}.svg").exists() for t in lim)
    assert all(r["share24"] > 0 and r["share32"] > 0 for r in lim.values())


def test_a_glyph_cut_into_pieces_fails_the_check(tmp_path):
    # a ring of many small holes is all line at map size
    rings = [[(0, 0), (1000, 0), (1000, 1000), (0, 1000)]]
    for i in range(7):
        for j in range(7):
            x, y = 20 + i * 140, 20 + j * 140
            rings.append([(x, y), (x + 110, y), (x + 110, y + 110), (x, y + 110)])
    d = "".join("M" + " ".join(f"{x} {y}" for x, y in r) + "Z" for r in rings)
    svg = f'<svg viewBox="0 0 1024 1024"><path fill="#fff" fill-rule="evenodd" d="{d}"/></svg>'
    for t in mm.limits():
        (tmp_path / f"{t}.svg").write_text(svg)
    assert not mm.check(art=tmp_path, out=io.StringIO())


def test_edge_and_glow_numbers_are_the_chosen_ones():
    assert (mm.EDGE, mm.GLOW) == (0.031, 0.010)   # the edge measured on the design page's chosen card (c83db827f)
    assert json.loads(mm.SKY.read_text())["skyrim_max_rim_share"] == 0.605


def test_every_glyph_has_a_solid_core_and_fill_above_skyrims_lowest():
    for t in mm.limits():
        rings = mm.parse(mm.ART / f"{t}.svg")
        assert mm.core(rings) >= mm.CORE_FLOOR, t
        assert all(1 - v >= mm.FILL_FLOOR for v in mm.shares(rings).values()), t


def test_a_glyph_of_thin_strokes_fails_the_check(tmp_path):
    bars = "".join(f"M{20 + i * 120} 20 L{70 + i * 120} 20 L{70 + i * 120} 1000 L{20 + i * 120} 1000 Z" for i in range(8))
    svg = f'<svg viewBox="0 0 1024 1024"><path fill="#fff" fill-rule="evenodd" d="{bars}"/></svg>'
    for t in mm.limits():
        (tmp_path / f"{t}.svg").write_text(svg)
    out = io.StringIO()
    assert not mm.check(art=tmp_path, out=out)
    assert " OVER" in out.getvalue()


def test_the_update_builds_and_lays_the_patched_swf_from_a_derived_folder():
    from pathlib import Path
    sh = (Path(mm.__file__).resolve().parents[2] / "infra/gpu-box/places_deploy.sh").read_text()
    assert "tools.newart.mapmarkers build" in sh
    assert "lay_step mapmarkers" in sh and "argonia-mapmarkers" in sh
    assert "tools.newart.mapmarkers built" in sh
    assert "mapmarkers" in json.loads((Path(mm.__file__).resolve().parents[2] / "tools/output_versions.json").read_text())


def _skyrims():
    """A stand-in for SkyUI's file: MapMarkerArt with a sprite of one shape on every frame a type or its undiscovered state uses."""
    import struct
    from tools.ui_theme import swf
    from shapely.geometry import box
    tags, places, k = [], b"", 1
    n = max(mm.NUMBER.values()) + mm.UNDISCOVERED_OFFSET + 1
    for f in range(n):
        tags += [mm.shape_tag(k, box(-280, -400, 268, 413), (1, 2, 3)), swf.Tag(39, mm._sprite(k + 1, [k]), True)]
        places += swf.Tag(26, bytes([6 if f == 0 else 7]) + struct.pack("<HH", 1, k + 1) + b"\0").encode() + swf.Tag(1, b"").encode()
        k += 2
    tags.append(swf.Tag(39, struct.pack("<HH", k, n) + places + swf.Tag(0, b"").encode(), True))
    tags.append(swf.Tag(56, struct.pack("<HH", 1, k) + b"MapMarkerArt\0"))
    return swf.Movie(b"FWS", 10, swf.rect(0, 100, 0, 100) + b"\0\x1e\x01\0", [*tags, swf.Tag(1, b""), swf.Tag(0, b"")]).to_bytes()


def test_the_built_file_shows_our_marker_for_every_type_and_state_a_place_can_have(tmp_path, monkeypatch):
    src = tmp_path / "src.swf"; src.write_bytes(_skyrims()); monkeypatch.setenv("MAPMARKERS_SWF", str(src))
    assert len(mm.built_faults(src)) == 42 and "Skyrim's own marker" in mm.built_faults(src)[0]
    f = mm.build(tmp_path / "out")
    assert mm.built_faults(f) == []
    f.write_bytes(f.read_bytes().replace(bytes(mm.FINISHES["bone"][0]), b"\xff\xff\xff", 1))
    assert len(mm.built_faults(f)) == 1
    assert mm.built_faults(tmp_path / "none.swf")


def test_the_rim_is_the_chosen_edge_round_the_glyph():
    glow, rim, glyph = mm.layers(mm.parse(mm.ART / "City.svg"), (-280, 268, -400, 413))
    size = max(glyph.bounds[2] - glyph.bounds[0], glyph.bounds[3] - glyph.bounds[1])
    assert abs((glyph.bounds[0] - rim.bounds[0]) / size - mm.EDGE) < 0.003
    assert abs((rim.bounds[0] - glow.bounds[0]) / size - mm.GLOW) < 0.003
    assert rim.buffer(1).contains(glyph) and max(rim.bounds[3] - rim.bounds[1], rim.bounds[2] - rim.bounds[0]) - 813 < 3


def _skyrims_cursor():
    """A stand-in for the game's cursormenu.swf: one shape in a clip named mc_Cursor."""
    import struct
    from shapely.geometry import box
    from tools.ui_theme import swf
    put = swf.Tag(26, b"\x26" + struct.pack("<HH", 1, 2) + b"\0" + b"mc_Cursor\0")
    return swf.Movie(b"FWS", 10, swf.rect(0, 100, 0, 100) + b"\0\x1e\x01\0",
                     [mm.shape_tag(1, box(0, 0, 839, 839), (1, 2, 3)), swf.Tag(39, mm._sprite(2, [1]), True), put,
                      swf.Tag(1, b""), swf.Tag(0, b"")]).to_bytes()


def test_the_maps_cursor_is_our_pointer_with_its_point_on_the_old_one(tmp_path):
    import re
    from pathlib import Path
    from tools.newart import mapcursor as mc
    src = _skyrims_cursor()
    f = tmp_path / "cursormenu.swf"
    assert mc.faults(f, src)                               # not built
    f.write_bytes(src); assert mc.faults(f, src)           # Skyrim's own
    f.write_bytes(mc.patched(src)); assert mc.faults(f, src) == []
    _, rim, glyph = mc.pointer((0, 839, 0, 839))
    tip = min(rim.exterior.coords, key=lambda p: p[0] + p[1])
    assert max(abs(tip[0]), abs(tip[1])) < 1 and min(rim.bounds[:2]) > -12        # twips: half a pixel
    assert abs(max(rim.bounds[2] - rim.bounds[0], rim.bounds[3] - rim.bounds[1]) - 839) < 3
    h = (Path(mm.__file__).resolve().parents[2] / "skse/ArgoniaLocalMap/core/localmap.h").read_text()
    assert re.search(rf"map_open \? {mc.SHOWN_ON_MAP} : {mc.SHOWN_ELSEWHERE};", h)
