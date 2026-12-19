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
    assert (mm.EDGE, mm.GLOW) == (0.045, 0.010)
    assert json.loads(mm.SKY.read_text())["skyrim_max_rim_share"] == 0.605
