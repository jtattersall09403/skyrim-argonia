"""The studio front end's pure JavaScript (edits mirror, xform) against the shared fixtures, under node."""
import shutil
import subprocess
from pathlib import Path

import pytest

WEB = Path(__file__).resolve().parents[1] / "places" / "studio" / "web"


@pytest.mark.skipif(not shutil.which("node"), reason="node is not installed")
def test_web_unit():
    tests = sorted(str(p) for p in (WEB / "test").glob("*.test.mjs"))
    r = subprocess.run(["node", "--test", *tests], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]


def test_a_piece_is_culled_by_where_its_model_is_never_by_its_origin():
    """Teel-Fen's root room, 2026-12-25: eight models with one origin at the room's door, their walls up to 27 m from
    it: every still from inside showed no wall, for the view's test was a sphere round the origin."""
    from pathlib import Path
    js = (Path(__file__).resolve().parents[1] / "places/studio/web/js/objects.js").read_text()
    assert "sphere.center.set(...this.middle).applyMatrix4(m); sphere.radius = this.radius" in js
    assert "this.middle = this.bmin.map((v, i) => v + this.bsize[i] / 2)" in js
