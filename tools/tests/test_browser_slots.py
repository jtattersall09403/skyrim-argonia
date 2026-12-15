"""The machine-wide browser cap (tools/browser_slots.py): N slots, a caller beyond N waits in the foreground until one
frees, and the look daemon renders inside a slot."""
import os
import threading

import pytest
from pathlib import Path

from tools import browser_slots as S


def test_a_caller_waits_until_the_processors_have_room(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("ARGONIA_BROWSER_SLOT_DIR", str(tmp_path))
    monkeypatch.delenv("ARGONIA_BROWSER_SLOTS", raising=False)
    monkeypatch.setenv("ARGONIA_BUSY_CORES", "0")
    a = S._try("one")                                # a render alone is admitted
    assert a is not None
    monkeypatch.setenv("ARGONIA_BUSY_CORES", str(os.cpu_count()))
    assert S._try("two") is None                     # every core busy: no room beside it
    got = threading.Event()

    def second():
        with S.browser_slot("second"):
            got.set()

    t = threading.Thread(target=second)
    t.start()
    assert not got.wait(1.0)
    monkeypatch.setenv("ARGONIA_BUSY_CORES", "0")    # the processors free up (settle time passes below)
    monkeypatch.setattr(S, "SETTLE", 0.0)
    assert got.wait(5.0)
    t.join(5)
    assert "waiting for a browser slot (no processor room" in capsys.readouterr().out
    os.close(a)


def test_a_render_admitted_a_moment_ago_is_reserved(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_BROWSER_SLOT_DIR", str(tmp_path))
    monkeypatch.delenv("ARGONIA_BROWSER_SLOTS", raising=False)
    monkeypatch.setenv("ARGONIA_BUSY_CORES", str(os.cpu_count() - 2))   # room for one more, not two
    a = S._try("one")
    assert a is not None and S._try("two") is not None   # one reserved + one needed fits
    assert S._try("three") is None                        # two reserved: no room


def test_the_look_daemon_renders_in_a_slot():
    src = (Path(__file__).resolve().parents[1] / "places/look/daemon.py").read_text()
    assert "with browser_slot(" in src


def test_niced_work_is_room_for_an_interactive_render(monkeypatch):
    """A render an agent waits on counts niced batch work as free: the scheduler gives it the processors first."""
    from tools import cpu_room
    lines = iter(["cpu 100 1000 0 0 0 0 0 0\n", "cpu 200 2000 0 0 0 0 0 0\n"] * 2)
    monkeypatch.delenv("ARGONIA_BUSY_CORES", raising=False)
    monkeypatch.setattr("builtins.open", lambda *a, **k: __import__("io").StringIO(next(lines)))
    monkeypatch.setattr(cpu_room.time, "sleep", lambda s: None)
    assert cpu_room.busy_cores() == pytest.approx(os.cpu_count())               # all busy, most of it niced
    assert cpu_room.busy_cores(nice_free=True) == pytest.approx(os.cpu_count() / 11)
