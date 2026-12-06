"""A place's design (newworld/places/<place>/design.md) as the section of its Atlas page (tools/newworld/map_page.py)."""
import pytest

pytest.importorskip("numpy")
from tools.newworld import map_page  # noqa: E402

MD = """# Tp: the town's design

A town of **two** halls, by [the lore](../lore.md) & its <river>.

## The halls

| No. | Name | Open |
|---|---|---|
| 1 | The Hall | 8 to 20 |

- **The gate.** A banner
  on a pole.
- The landing.
"""


def test_a_design_becomes_its_section_with_its_title_left_to_the_panel():
    h = map_page.design_html(MD)
    assert "Tp: the town" not in h                        # the panel already names the place
    assert "<p>A town of <b>two</b> halls, by the lore &amp; its &lt;river&gt;.</p>" in h
    assert "<h4>The halls</h4>" in h
    assert "<th>No.</th><th>Name</th><th>Open</th>" in h and "<td>The Hall</td><td>8 to 20</td>" in h
    assert "---" not in h
    assert "<li><b>The gate.</b> A banner on a pole.</li><li>The landing.</li>" in h


def test_every_place_with_a_design_has_its_section(tmp_path, monkeypatch):
    for pid, md in {"a": MD, "b": None, "c@v2": MD}.items():
        d = tmp_path / "newworld" / "places" / pid
        d.mkdir(parents=True)
        if md:
            (d / "design.md").write_text(md)
    monkeypatch.setattr(map_page.f, "REPO", tmp_path)
    assert list(map_page.place_designs()) == ["a"]
