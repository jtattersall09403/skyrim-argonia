"""The border stage hands the map's pan boxes to `nwborders` as `--boxes=<file>`, the only way NewWorldBorders.Run
reads them: given bare, the file was read as a plugin to check and the small world's border stage died."""
import subprocess
from pathlib import Path

from tools.newworld import border

CS = (Path(__file__).resolve().parents[2] / "tools/ArgoniaPlugin/NewWorldBorders.cs").read_text()


def test_the_boxes_go_by_their_flag(tmp_path, monkeypatch):
    assert 'StartsWith("--boxes=")' in CS
    calls = []
    monkeypatch.setattr(border, "write_boxes", lambda d: str(d / "map-boxes.json"))
    monkeypatch.setattr(border, "cloud_laid", lambda *a, **k: "mod")

    def run(cmd, **kw):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "", "")
    monkeypatch.setattr(border.subprocess, "run", run)
    assert border.main(["apply", "--plugin", str(tmp_path)]) == 0
    assert border.main(["check", "--plugin", str(tmp_path)]) == 0
    boxed = [c for c in calls if c[3] in ("apply", "check")]
    assert len(boxed) == 2
    for c in boxed:
        assert not any(x.endswith("map-boxes.json") and not x.startswith("--boxes=") for x in c), c
        assert any(x.startswith("--boxes=") for x in c), c
