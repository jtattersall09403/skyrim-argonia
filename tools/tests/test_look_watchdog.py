"""A look render past twice the longest its verb has taken fails with what it was doing (tools/places/look/watchdog.py)."""
import json
import subprocess
import sys
import threading
import time

from tools.places.look import watchdog as W


def test_the_deadline_is_twice_the_verbs_longest(tmp_path):
    log = tmp_path / "session.log"
    rows = [{"verb": "at", "args": [], "ms": 1000 * s} for s in range(1, 31)]
    rows += [{"verb": "in", "args": ["Gaol", "at"], "ms": 500_000}] * 25
    log.write_text("\n".join(json.dumps(r) for r in rows))
    h = W.history(log)
    assert W.deadline("at", h) == W.FLOOR_S                  # 2 x 30 s is under the floor
    assert W.deadline("in at", h) == 1000.0                  # 2 x 500 s
    assert W.deadline("overview", h) == W.DEFAULT_S          # no history yet


def test_a_hung_render_is_failed_with_its_state_and_its_renderer_killed():
    fake = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", "--type=renderer"])
    said = []
    t0 = time.time()
    with W.Watch("at", 0.5, threading.get_ident(), ["console: studio: mesh x"], log=said.append) as w:
        fake.wait(30)                                        # the page call blocked on its renderer
    assert time.time() - t0 < 10
    assert w.report and "past its deadline" in w.report and "studio: mesh x" in w.report and "fake.wait" in w.report
    assert said and said[0].startswith("look daemon: ")


def test_a_hung_call_of_hands_is_interrupted_with_its_report():
    import time as _t
    said = []
    t0 = _t.time()
    try:
        with W.Watch("move", 0.3, threading.get_ident(), log=said.append, kill=False, interrupt=True) as w:
            while _t.time() - t0 < 30:   # a loop that never finishes by itself
                pass
        raise AssertionError("not interrupted")
    except TimeoutError:
        pass
    assert _t.time() - t0 < 5 and w.report and "`move`" in w.report and said


def test_a_render_still_blocked_after_its_renderer_is_killed_is_wedged():
    """2026-12-20: a page call on a killed renderer never returned and the daemon answered no ping for two hours;
    past the grace the daemon's `wedged` hook runs (it ends the daemon), and a call that returns in time never does."""
    ended = threading.Event()
    t0 = time.time()
    with W.Watch("at", 0.2, threading.get_ident(), root=-1, log=lambda m: None, wedged=ended.set, grace_s=0.3):
        ended.wait(10)                                       # blocked past the deadline and the grace
    assert ended.is_set() and time.time() - t0 < 5
    quick = threading.Event()
    with W.Watch("at", 0.2, threading.get_ident(), root=-1, log=lambda m: None, wedged=quick.set, grace_s=0.3):
        time.sleep(0.3)                                      # past the deadline, back within the grace
    time.sleep(0.5)
    assert not quick.is_set()
