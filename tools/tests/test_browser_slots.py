"""The machine-wide browser cap (tools/browser_slots.py): N slots, a caller beyond N waits in the foreground until one
frees, and the look daemon renders inside a slot."""
import os
import threading
from pathlib import Path

from tools import browser_slots as S


def test_a_caller_beyond_the_cap_waits_until_a_slot_frees(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("ARGONIA_BROWSER_SLOT_DIR", str(tmp_path))
    monkeypatch.setenv("ARGONIA_BROWSER_SLOTS", "2")
    a, b = S._try(2, "one"), S._try(2, "two")        # two other holders
    assert a is not None and b is not None and S._try(2, "three") is None
    got = threading.Event()

    def third():
        with S.browser_slot("third"):
            got.set()

    t = threading.Thread(target=third)
    t.start()
    assert not got.wait(1.0)                         # all slots taken: it waits
    os.close(a)                                      # a holder ends
    assert got.wait(5.0)
    t.join(5)
    assert "waiting for a browser slot (2 in use" in capsys.readouterr().out
    os.close(b)


def test_the_default_is_three_and_the_look_daemon_renders_in_a_slot(monkeypatch):
    monkeypatch.delenv("ARGONIA_BROWSER_SLOTS", raising=False)
    assert S.slots() == 3
    src = (Path(__file__).resolve().parents[1] / "places/look/daemon.py").read_text()
    assert "with browser_slot(" in src
