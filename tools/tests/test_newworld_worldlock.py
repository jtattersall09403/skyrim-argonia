"""The world lock: a writer waits for the readers reading, then no reader joins until it lets go; nested readers pass."""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _start(lock, code):
    env = {**os.environ, "ARGONIA_WORLD_LOCK_DIR": str(lock)}
    env.pop("ARGONIA_WORLD_READ", None)
    return subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, env=env, stdout=subprocess.PIPE, text=True)


READER = ("import time,sys\nfrom tools.newworld import worldlock as W\nwith W.read():\n print('r in', time.time(), flush=True)\n"
          " time.sleep({s})\n print('r out', time.time(), flush=True)\n")
WRITER = ("import time\nfrom tools.newworld import worldlock as W\nwith W.write():\n print('w in', time.time(), flush=True)\n"
          " time.sleep({s})\n print('w out', time.time(), flush=True)\n")


def _times(p):
    out = p.communicate(timeout=30)[0]
    return {ln.rsplit(" ", 1)[0]: float(ln.rsplit(" ", 1)[1]) for ln in out.splitlines() if ln[:1] in "rw"}


def test_a_writer_waits_for_a_reader_then_holds_the_world_alone(tmp_path):
    r1 = _start(tmp_path, READER.format(s=1.0))
    time.sleep(0.3)
    w = _start(tmp_path, WRITER.format(s=1.0))
    time.sleep(0.3)
    r2 = _start(tmp_path, READER.format(s=0.1))
    a, b, c = _times(r1), _times(w), _times(r2)
    assert b["w in"] >= a["r out"]            # the writer waited for the reader reading
    assert c["r in"] >= b["w out"]            # a reader that came after the writer asked waited for it


def test_a_reader_inside_a_reader_is_the_same_reader(tmp_path, monkeypatch):
    from tools.newworld import worldlock as W
    monkeypatch.setenv("ARGONIA_WORLD_LOCK_DIR", str(tmp_path))
    monkeypatch.delenv(W.MARK, raising=False)
    with W.read():
        with W.read():
            assert os.environ[W.MARK] == "1"
    assert W.MARK not in os.environ
