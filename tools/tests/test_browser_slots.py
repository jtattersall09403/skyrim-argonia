"""The browser admission (tools/browser_slots.py): measured processor room, waiters served in arrival order, and the
look daemon renders inside a slot."""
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


def _queue(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGONIA_BROWSER_SLOT_DIR", str(tmp_path))
    monkeypatch.delenv("ARGONIA_BROWSER_SLOTS", raising=False)
    monkeypatch.setattr(S, "SETTLE", 0.0)


def test_the_older_waiter_is_admitted_first(tmp_path, monkeypatch):
    """Arrival order: with room for one, the older ticket goes and a newcomer polling at the same moment does not."""
    _queue(tmp_path, monkeypatch)
    monkeypatch.setenv("ARGONIA_BUSY_CORES", "0")
    old_fd, old = S._ticket(False)
    new_fd, new = S._ticket(False)
    assert S._try("newer", ticket=new) is None       # an older waiter is ahead
    assert S._try("no ticket") is None               # a newcomer never jumps the queue
    a = S._try("older", ticket=old)
    assert a is not None
    os.close(old_fd)                                 # the older waiter leaves the queue once admitted
    b = S._try("newer", ticket=new)
    assert b is not None
    for fd in (a, b, new_fd):
        os.close(fd)


def test_a_dead_waiter_does_not_block_the_queue(tmp_path, monkeypatch):
    _queue(tmp_path, monkeypatch)
    monkeypatch.setenv("ARGONIA_BUSY_CORES", "0")
    dead_fd, dead = S._ticket(False)
    os.close(dead_fd)                                # its holder is gone: the flock test clears it
    a = S._try("alive")
    assert a is not None and not (tmp_path / dead).exists()
    os.close(a)


def test_an_interactive_waiter_is_admitted_under_batch_load(tmp_path, monkeypatch):
    """An older batch waiter that needs whole cores does not hold up a look render an agent waits on."""
    _queue(tmp_path, monkeypatch)
    monkeypatch.setenv("ARGONIA_BUSY_CORES", "0")
    run = S._try("a running render")
    assert run is not None
    batch_fd, batch = S._ticket(False)               # a batch job now waits
    from tools import cpu_room
    monkeypatch.delenv("ARGONIA_BUSY_CORES", raising=False)
    monkeypatch.setattr(cpu_room, "busy_cores", lambda sample_s=0.3, nice_free=False: 0.0 if nice_free else os.cpu_count())
    assert S._try("batch", ticket=batch) is None     # every core busy with niced batch work
    i = S._try("look", interactive=True)
    assert i is not None                             # niced work is room for it, and no older interactive waiter
    for fd in (run, i, batch_fd):
        os.close(fd)
