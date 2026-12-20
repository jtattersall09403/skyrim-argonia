"""The db's save writes every table beside its file first and moves them in only once all are written: a death
part-way leaves the old tables whole (2026-12-20: a refresh under the system python died half-way through them).
Each tool package refuses at import under an interpreter without numpy and scipy."""
import shutil
import subprocess
import sys

import pytest

from tools.argonia_world import db


def test_a_death_part_way_leaves_every_old_table(tmp_path, monkeypatch):
    (tmp_path / db.SCHEMA).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(db.WORLD_ROOT / db.SCHEMA, tmp_path / db.SCHEMA)
    w = db.load(tmp_path)
    w.signature = None
    names = sorted(w.tables)[:3]
    d = tmp_path / db.DB_DIR
    d.mkdir(parents=True, exist_ok=True)
    for n in names:
        (d / f"{n}.jsonl").write_text("OLD\n")
    real, calls = db.write_table, []

    def dies(w_, name, path, move=True):
        calls.append(name)
        if len(calls) == 3:
            raise KeyboardInterrupt("killed")
        return real(w_, name, path, move=move)
    monkeypatch.setattr(db, "write_table", dies)
    with pytest.raises(KeyboardInterrupt):
        w.save(names)
    assert all((d / f"{n}.jsonl").read_text() == "OLD\n" for n in names)
    monkeypatch.setattr(db, "write_table", real)
    w.save(names)
    assert all((d / f"{n}.jsonl").read_text() != "OLD\n" for n in names)


def test_a_package_refuses_an_interpreter_without_scipy():
    code = ("import importlib.util as u\n"
            "real = u.find_spec\n"
            "u.find_spec = lambda n, *a: None if n == 'scipy' else real(n, *a)\n"
            "import tools.argonia_world\n")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=db.REPO)
    assert r.returncode != 0 and "run with ~/.argonia/venv/bin/python" in r.stderr
