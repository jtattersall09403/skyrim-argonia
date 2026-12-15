"""python -m tools.places runs inside the project's venv: a system python3 lacks scipy and aiohttp."""
from pathlib import Path

from tools.places.__main__ import venv_to_run


def _venv(tmp_path: Path) -> Path:
    venv = tmp_path / "venv"
    (venv / "bin").mkdir(parents=True)
    (venv / "bin/python").write_text("")
    return venv


def test_outside_the_venv_runs_it(tmp_path):
    venv = _venv(tmp_path)
    assert venv_to_run(prefix="/usr", venv=venv) == venv / "bin/python"


def test_inside_the_venv_runs_on(tmp_path):
    venv = _venv(tmp_path)
    assert venv_to_run(prefix=str(venv), venv=venv) is None


def test_no_venv_runs_on(tmp_path):
    assert venv_to_run(prefix="/usr", venv=tmp_path / "none") is None
