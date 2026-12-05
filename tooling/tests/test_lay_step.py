"""deploy_keys.sh lay_step: a rerun after a forced failure at the faces step redoes only that step and those after it."""
import subprocess
from pathlib import Path

LIB = Path(__file__).resolve().parents[2] / "infra/gpu-box/deploy_keys.sh"
SCRIPT = f""". {LIB}
lay_step plugins K echo ran-plugins
lay_step faces K echo ran-faces
lay_step stack K echo ran-stack
"""


def run(tmp, fail=""):
    env = {"PATH": "/usr/bin:/bin", "ARGONIA_STATE": str(tmp), "DEPLOY_FAIL_AT": fail}
    return subprocess.run(["bash", "-c", SCRIPT], env=env, capture_output=True, text=True)


def test_rerun_starts_at_the_failed_step(tmp_path):
    first = run(tmp_path, fail="faces")
    assert first.returncode == 99
    assert "ran-plugins" in first.stdout and "step faces: rc=99" in first.stdout and "ran-stack" not in first.stdout
    assert "stopped at step faces" in first.stderr
    second = run(tmp_path)
    assert second.returncode == 0
    assert "step plugins: done for this build, skipped" in second.stdout and "ran-plugins" not in second.stdout
    assert "ran-faces" in second.stdout and "ran-stack" in second.stdout
    third = run(tmp_path)
    assert "ran-" not in third.stdout
