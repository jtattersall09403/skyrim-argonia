"""lod.sh stage with NW_LOD=1 never writes the rebuild's map or esm outputs (the map, lodplan.json, the world file)."""
import re
from pathlib import Path

LOD = Path(__file__).resolve().parents[2] / "infra/gpu-box/lod.sh"


def test_stage_with_nw_lod_does_not_run_do_map():
    s = LOD.read_text()
    stage = re.search(r"\n  stage\)\n(.*?);;", s, re.S).group(1)
    branch = re.search(r'if \[ "\$\{NW_LOD:-0\}" = 1 \]; then (.*?); else', stage).group(1)
    assert "do_map" not in branch and "lodplan" not in branch
