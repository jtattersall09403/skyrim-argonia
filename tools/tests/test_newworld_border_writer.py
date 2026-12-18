"""The world file's worldspaces step lists the borders while it holds the world; the border stage loads it whole only
when something is due (2026-12-18: the border stage's second load of the world peaked 7.2 GB)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_the_worldspaces_writer_is_given_the_border_boxes_in_both_rebuilds():
    sh = (ROOT / "tools/newworld/world/world.sh").read_text()
    small = (ROOT / "tools/newworld/small/__init__.py").read_text()
    assert '"--boxes=$boxes"' in sh and "write_boxes" in sh
    assert 'f"--boxes={write_boxes(plug)}"' in small


def test_the_border_stage_reads_through_the_overlay_before_any_whole_load():
    cs = (ROOT / "tools/ArgoniaPlugin/NewWorldBorders.cs").read_text()
    apply = cs[cs.index("static int Apply("):cs.index("public static (int Added")]
    assert apply.index("CreateFromBinaryOverlay") < apply.index("CreateFromBinary(") and "Due(ro, boxes) == 0" in apply
    ws = (ROOT / "tools/ArgoniaPlugin/NewWorldWorldspaces.cs").read_text()
    assert "NewWorldBorders.ApplyTo(mod" in ws
