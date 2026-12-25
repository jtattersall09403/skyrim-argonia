"""The look daemon leaves by itself: idle, its checkout gone, its browser or server dead; and daemons of deleted
checkouts are reaped (look stop, the tidy)."""
import pytest
import os
import subprocess
import sys
import time
from pathlib import Path

from tools.places.look import daemon


class Browser:
    def __init__(self, up):
        self.up = up

    def is_connected(self):
        return self.up


class Server:
    def __init__(self, rc):
        self.rc = rc

    def poll(self):
        return self.rc


class D:
    def __init__(self, browser=True, server=None):
        self.browser, self.server = Browser(browser), Server(server)


ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def _own_lock_dir(tmp_path, monkeypatch):
    """Never the machine's lock folder: a real ask for memory there would make every test daemon leave."""
    from tools.places import heavy_lock
    monkeypatch.setattr(heavy_lock, "lock_dir", lambda: tmp_path / "lock")


def test_why_leave():
    now = time.time()
    assert daemon.why_leave(D(), now, now, ROOT) is None
    assert "idle" in daemon.why_leave(D(), now - daemon.IDLE - 1, now, ROOT)
    assert "gone" in daemon.why_leave(D(), now, now, Path("/nonexistent/tree"))
    assert "browser" in daemon.why_leave(D(browser=False), now, now, ROOT)
    assert "server" in daemon.why_leave(D(server=1), now, now, ROOT)


def test_reap_finds_a_daemon_whose_checkout_is_gone(tmp_path):
    """A process named like a look daemon, running in a folder then deleted, is found (and stopped)."""
    d = tmp_path / "gone"
    d.mkdir()
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", "tools.places.look.daemon"], cwd=d,
                         start_new_session=True)
    try:
        d.rmdir()
        assert any(str(p.pid) in line for line in daemon.reap(dry=True))
        daemon.reap()
        assert p.wait(10) is not None
    finally:
        if p.poll() is None:
            os.killpg(p.pid, 9)


def test_reap_finds_a_studio_server_left_in_a_checkout_that_is_gone(tmp_path):
    """A look daemon's studio server that outlived it in a deleted checkout holds the port the checkout's next daemon
    needs: it is found and stopped too; a studio in a live checkout is left alone."""
    gone, live = tmp_path / "gone", tmp_path / "live"
    gone.mkdir()
    (live / "tools" / "places").mkdir(parents=True)
    args = [sys.executable, "-c", "import time; time.sleep(60)", "tools.places", "studio"]
    p = subprocess.Popen(args, cwd=gone, start_new_session=True)
    q = subprocess.Popen(args, cwd=live, start_new_session=True)
    try:
        gone.rmdir()
        found = daemon.reap(dry=True)
        assert any(str(p.pid) in line and "studio server" in line for line in found)
        assert not any(str(q.pid) in line for line in found)
    finally:
        for r in (p, q):
            if r.poll() is None:
                os.killpg(r.pid, 9)


def test_every_answer_says_which_state_it_drew(monkeypatch):
    monkeypatch.setattr(daemon, "state", lambda place: {"files": "f", "commit": "c", "working_tree": False})

    class P:
        drew, place = {"files": "page"}, "a"
    assert daemon.drew_of(P(), "a") == {"files": "page"}
    assert daemon.drew_of(P(), "b") == {"files": "f", "commit": "c", "working_tree": False, "page": False}
    P.drew = None
    assert daemon.drew_of(P(), "a")["page"] is False


def test_a_studio_left_on_the_port_by_a_dead_daemon_of_this_checkout_is_found():
    """Only this checkout's studio on this port is taken for stale; another tree's or another port's is left."""
    from tools.places.look import daemon
    procs = [(11, ["python", "-m", "tools.places", "studio", "--port", "8967"], "/w/a"),
             (12, ["python", "-m", "tools.places", "studio", "--port", "8967"], "/w/b"),
             (13, ["python", "-m", "tools.places", "studio", "--port", "8765"], "/w/a"),
             (14, ["python", "-m", "tools.places", "look", "p", "probe"], "/w/a")]
    assert daemon.own_stale_servers(procs, "/w/a", 8967) == [11]


def test_a_stroke_that_adds_a_piece_from_another_plugin_sends_its_base_to_the_page(monkeypatch):
    """The page draws a hand-placed piece as its model: the stroke carries the catalogue's base row for what it adds."""
    from tools.places import draft_bundle
    tent = {"key": "Other.esp:000001", "model": "argonia/clutter/scaletent02.nif"}
    monkeypatch.setattr(draft_bundle, "catalogue", lambda path=None: {tent["key"]: tent})
    ops = [{"op": "ref.add", "ref": {"base": "Other.esp:000001"}}, {"op": "ref.move", "id": "x"},
           {"op": "ref.add", "ref": {"base": "Gone.esp:000002"}}]
    assert daemon.Daemon.added_bases(None, ops) == [tent]
    assert daemon.Daemon.added_bases(None, [{"op": "ref.remove", "id": "y"}]) == []
    swap = [{"op": "ref.move", "id": "z", "before": {"base": "Old.esp:1"}, "after": {"base": "Other.esp:000001"}}]
    assert daemon.Daemon.added_bases(None, swap) == [tent], "a swap's new base is drawn as its model too"


def test_a_still_says_whether_it_drew_working_files_or_a_commit(tmp_path):
    from PIL import Image
    assert daemon.drew_from({"commit": "abc123"}, False) == "commit abc123"
    assert daemon.drew_from({"commit": "abc123"}, True) == "working files (uncommitted changes) on abc123"
    f = tmp_path / "a.png"
    Image.new("RGB", (400, 300), (40, 90, 40)).save(f)
    daemon.caption(str(f), "working files (uncommitted changes) on abc123")
    img = Image.open(f).convert("RGB")
    assert img.getpixel((200, 150)) == (40, 90, 40)                       # the picture itself is untouched
    assert any(img.getpixel((x, 290)) != (40, 90, 40) for x in range(4, 120))   # the caption is in its corner


def test_the_looks_studio_draws_the_working_tree_not_the_last_commit(tmp_path, monkeypatch):
    """The look's own studio (PLACES_DRAFT_FROM=worktree) builds its draft bundle from the place files as they
    stand, so a still drawn before a commit shows the edit; the owner's studio, without it, draws the commit."""
    import subprocess
    from tools.places import draft_bundle
    places = tmp_path / "places"
    (places / "p").mkdir(parents=True)
    (places / "p" / "place.json").write_text('{"v": 1}')
    for c in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
        subprocess.run(["git", "-C", str(tmp_path), *c], check=True)
    (places / "p" / "place.json").write_text('{"v": 2}')
    monkeypatch.setenv("PLACES_DRAFT_FROM", "worktree")
    root, _ = draft_bundle.committed("p", places, tmp_path / "out" / "bundles")
    assert (root / "p" / "place.json").read_text() == '{"v": 2}'
    monkeypatch.delenv("PLACES_DRAFT_FROM")
    root, _ = draft_bundle.committed("p", places, tmp_path / "out" / "bundles")
    assert (root / "p" / "place.json").read_text() == '{"v": 1}'
    assert "PLACES_DRAFT_FROM" in open(daemon.__file__).read()           # the look's studio is started so


def test_a_daemon_leaves_when_its_code_changes_so_no_old_warning_outlives_a_landing(tmp_path):
    """A daemon started before a landing kept answering with the old code (its 'pictures draw what is committed'
    warning after the warning was gone): it leaves when the look's code on disk changes, and the next call starts it
    afresh."""
    (tmp_path / "tools" / "places" / "look").mkdir(parents=True)
    f = tmp_path / "tools" / "places" / "look" / "daemon.py"
    f.write_text("a")
    d = D()
    d.code = daemon.code_stamp(tmp_path)
    now = time.time()
    assert daemon.why_leave(d, now, now, tmp_path) is None
    f.write_text("changed")
    assert "code changed" in daemon.why_leave(d, now, now, tmp_path)


def test_the_daemon_asks_the_machines_memory_admission_for_its_life(monkeypatch, tmp_path):
    from tools.places import heavy_lock
    kinds = []

    class Held:
        def __enter__(self):
            kinds.append("in")

        def __exit__(self, *a):
            kinds.append("out")

    monkeypatch.setattr(heavy_lock, "heavy_lock", lambda kind="x": (kinds.append(kind), Held())[1])
    monkeypatch.setattr(daemon, "LOOK_OUT", tmp_path)
    monkeypatch.setattr(daemon, "PIDF", tmp_path / "pid")

    def stop(*a, **k):
        raise RuntimeError("stop before the socket opens (the server and browser start with the first view)")

    monkeypatch.setattr(daemon.socket, "socket", stop)
    monkeypatch.setattr(daemon.Daemon, "stop", lambda self: None)
    monkeypatch.setattr(daemon, "code_stamp", lambda: "c")
    monkeypatch.setattr(daemon, "data_out", lambda: tmp_path)
    monkeypatch.setattr(daemon, "own_out", lambda a, b: tmp_path)
    try:
        daemon.serve()
    except RuntimeError:
        pass
    assert kinds == ["look daemon", "in", "out"]


def test_a_daemon_waiting_its_turn_for_memory_is_waited_for(tmp_path, monkeypatch):
    """`look` waits in the foreground for a daemon queued by the heavy lock, however long, and fails only on one that
    died without opening its socket."""
    import tools.places.look as L
    from tools.places.look import daemon as D
    monkeypatch.setattr(L, "LOOK_OUT", tmp_path)
    monkeypatch.setattr(L, "SOCK", tmp_path / "daemon.sock")
    monkeypatch.setattr(L, "PIDF", tmp_path / "daemon.pid")
    monkeypatch.setattr(D, "reap", lambda: None)
    monkeypatch.setattr(L, "own_scope", lambda: [])
    ticks = {"n": 0}

    class Proc:
        def __init__(self, dies_at=None):
            self.dies_at = dies_at

        def poll(self):
            return 1 if self.dies_at is not None and ticks["n"] >= self.dies_at else None

    def sleep(s):
        ticks["n"] += 1
        if ticks["n"] == 5000 and opens:      # admitted long after the old two-minute cap
            L.SOCK.write_text("")

    def call(req, timeout=900.0):
        if not L.SOCK.exists():
            raise OSError("no socket")
        return {"ok": True}
    monkeypatch.setattr(L.time, "sleep", sleep)
    monkeypatch.setattr(L, "call", call)
    opens = True
    monkeypatch.setattr(L.subprocess, "Popen", lambda *a, **k: Proc())
    L.ensure()
    assert ticks["n"] >= 5000
    L.SOCK.unlink()
    ticks["n"], opens = 0, False
    monkeypatch.setattr(L.subprocess, "Popen", lambda *a, **k: Proc(dies_at=3))
    with pytest.raises(SystemExit):
        L.ensure()


def test_a_daemon_gives_its_memory_back_after_its_call_when_a_first_class_job_asks(tmp_path, monkeypatch):
    """2026-12-07: a lane's look daemon in use held memory the shared test's seed-forms waited 16 minutes for."""
    from tools.places import heavy_lock
    monkeypatch.setattr(heavy_lock, "lock_dir", lambda: tmp_path)
    now = time.time()
    d = D(); d.t_start = now - 100
    assert daemon.why_leave(d, now - 5, now, ROOT) is None              # nothing asked
    heavy_lock.ask_release("seed-forms ArgoniaQuests")
    d.in_room = False    # a whole place's page: given back once its lane is not between two calls
    assert daemon.why_leave(d, now - 1, now, ROOT) is None
    assert daemon.why_leave(d, now - daemon.RELEASE_IDLE_S + 1, now, ROOT) is None
    assert "memory asked for by seed-forms ArgoniaQuests" in daemon.why_leave(d, now - daemon.RELEASE_IDLE_S - 1, now, ROOT)
    d.in_room = True     # an agent working in a room: given back once it has stopped calling
    assert daemon.why_leave(d, now - 1, now, ROOT) is None
    assert daemon.why_leave(d, now - daemon.RELEASE_IDLE_S - 1, now, ROOT) is None   # an agent's pause, not its end
    assert daemon.why_leave(d, now - daemon.WORKING_IDLE_S + 30, now, ROOT) is None
    fresh = D(); fresh.t_start = time.time() + 1
    assert daemon.why_leave(fresh, time.time(), time.time() + 2, ROOT) is None   # started after the ask: kept


def test_a_daemon_gives_freed_memory_back_and_keeps_two_scenes_at_most():
    """2026-12-08: a Helstrom daemon's Python held 1.39 GB; a scene built held 1.10 GB, 0.74 once freed blocks were
    given back. After each call with a place the daemon gives them back; it keeps the scene in use and one other."""
    import ctypes
    from pathlib import Path
    from tools.places.look import daemon
    daemon.release_freed()   # runs where libc has malloc_trim, and is harmless where it has not
    assert hasattr(ctypes.CDLL("libc.so.6"), "malloc_trim")
    src = Path(daemon.__file__).read_text()
    assert "release_freed()" in src.split("def answer", 1)[1] and "len(self.scenes) > 1" in src


def test_a_daemon_leaves_soon_when_the_machine_is_short_and_when_its_session_ends(monkeypatch):
    """2026-12-14: a finished agent's daemon held 13 GB with swap full until its 1200 s idle ran out."""
    from tools.places import heavy_lock
    monkeypatch.setenv("ARGONIA_HEAVY_MEM_GB", "64")
    now = time.time()
    last = now - daemon.SHORT_IDLE - 1
    assert daemon.why_leave(D(), last, now, ROOT) is None              # plenty free, nobody waits
    monkeypatch.setenv("ARGONIA_HEAVY_MEM_GB", "1")
    assert "GB available" in daemon.why_leave(D(), last, now, ROOT)
    assert daemon.why_leave(D(), now - 5, now, ROOT) is None            # short, but called a moment ago
    monkeypatch.setenv("ARGONIA_HEAVY_MEM_GB", "64")
    q = heavy_lock.lock_dir() / "queue"
    q.mkdir(parents=True)
    (q / "1-0-1").write_text('{"kind": "place build helstrom", "pid": %d}' % os.getpid())
    assert "waits for memory" in daemon.why_leave(D(), last, now, ROOT)
    (q / "1-0-1").unlink()
    d = D()
    d.owner = 2 ** 22 + 7                                               # no such process
    assert "session" in daemon.why_leave(d, now, now, ROOT)


def test_a_place_larger_than_the_daemon_was_admitted_for_makes_it_start_again(tmp_path, monkeypatch):
    import json
    from tools.places import heavy_lock
    held = tmp_path / "held"
    held.write_text(json.dumps({"kind": "look daemon", "est": 2.5 * heavy_lock.GB}))
    monkeypatch.setattr(heavy_lock, "_held", held)
    peaks = {"look daemon jal-veesa": 3.15 * heavy_lock.GB, "look daemon small": 1.0 * heavy_lock.GB}
    monkeypatch.setattr(heavy_lock, "estimate", lambda d, kind: peaks.get(kind))
    assert "never measured" in daemon.needs_readmit("source.skyrim.mistwatchlocation")
    assert "3.1 GB" in daemon.needs_readmit("jal-veesa")
    assert daemon.needs_readmit("small") is None
    held.write_text(json.dumps({"kind": "look daemon jal-veesa", "est": 1.0}))
    assert daemon.needs_readmit("jal-veesa") is None                    # its own place
    assert daemon.needs_readmit("") is None


def test_help_starts_no_daemon():
    r = subprocess.run([sys.executable, "-m", "tools.places.look.daemon", "--help"], cwd=ROOT, capture_output=True,
                       text=True, timeout=60)
    assert r.returncode == 0 and "look daemon" in r.stdout


def test_an_ask_for_memory_waits_for_the_agent_to_pause(monkeypatch):
    """A daemon an agent is calling every few seconds finishes its room: the ask is honoured only once it is idle."""
    from tools.places import heavy_lock
    now = time.time()
    monkeypatch.setattr(heavy_lock, "release_asked", lambda: now - 1)
    monkeypatch.setattr(heavy_lock, "release_by", lambda: "a big job")
    monkeypatch.setattr(daemon, "machine_short", lambda: None)
    d = D()
    d.in_room = True
    d.t_start = now - 100
    assert daemon.why_leave(d, now - 5, now, ROOT) is None
    assert daemon.why_leave(d, now - daemon.RELEASE_IDLE_S - 1, now, ROOT) is None   # an agent's pause, not its end
    assert daemon.why_leave(d, now - daemon.WORKING_IDLE_S + 30, now, ROOT) is None


def test_numbers_and_hands_never_wait_for_render_room():
    for v in ("probe", "move", "sink", "delete", "commit", "settle"):
        assert v in daemon.NO_DRAW
    for v in ("at", "overview", "section", "orbit", "walk", "sheet"):
        assert v not in daemon.NO_DRAW


def test_held_gb_counts_this_process():
    assert 0.0 < daemon.held_gb() < 64


def test_a_room_daemon_stays_through_its_agents_pauses(monkeypatch):
    """A room's daemon stays WORKING_IDLE_S (the agent's measured gaps) after its last call; a whole place's leaves
    after IDLE."""
    monkeypatch.setattr(daemon, "machine_short", lambda: "short")
    now = time.time()
    d = D()
    d.in_room = True
    assert daemon.why_leave(d, now - 600, now, ROOT) is None
    assert "idle" in daemon.why_leave(D(), now - 600, now, ROOT)


def test_each_room_is_its_own_kind_and_a_room_grows_within_its_margin(tmp_path, monkeypatch):
    import json
    from tools.places import heavy_lock
    assert daemon.kind_of("helstrom", "in", ["01Ship", "at", "x"]) == "look daemon helstrom room 01Ship"
    assert daemon.kind_of("helstrom", "probe", ["--all"]) == "look daemon helstrom"
    held = tmp_path / "held"
    held.write_text(json.dumps({"kind": "look daemon helstrom room A", "est": 0.5 * heavy_lock.GB}))
    monkeypatch.setattr(heavy_lock, "_held", held)
    peaks = {"look daemon helstrom room B": 1.2 * heavy_lock.GB, "look daemon helstrom room C": 2.0 * heavy_lock.GB,
             "look daemon helstrom": 1.4 * heavy_lock.GB}
    monkeypatch.setattr(heavy_lock, "estimate", lambda d, kind: peaks.get(kind))
    assert daemon.needs_readmit("helstrom", "B") is None                 # within the margin: relabelled, grows
    assert "2.0 GB" in daemon.needs_readmit("helstrom", "C")             # past it: started again for that room
    assert daemon.needs_readmit("helstrom", "D") is None                 # never measured: the place's peak bounds it


def test_a_start_says_its_expected_seconds(tmp_path, monkeypatch):
    monkeypatch.setattr(daemon, "STARTS", tmp_path / "starts.jsonl")
    assert daemon.expected_start_s() is None
    for s_ in (40, 300, 60):
        daemon.note_start(s_)
    assert daemon.expected_start_s() == 60


def test_the_daemons_studio_outlives_the_daemons_own_idle():
    src = open(daemon.__file__).read()
    assert "STUDIO_IDLE_S=str(WORKING_IDLE_S + 300)" in src


def test_undo_and_status_keep_a_room_daemon_a_room_daemon():
    src = open(daemon.__file__).read()
    assert 'if verb == "in":' in src and 'elif verb in ("at", "orbit"' in src
def test_the_daemon_starts_in_a_scope_of_its_own_so_it_outlives_a_job(monkeypatch):
    """A call inside a job_guard job (a systemd unit) starts the daemon in its own scope: the job's end no longer ends
    it; without systemd, or with LOOK_NO_SCOPE, it starts as before."""
    import tools.places.look as L
    monkeypatch.delenv("LOOK_NO_SCOPE", raising=False)
    words = L.own_scope(systemd_up=True)
    assert words[:3] == ["systemd-run", "--user", "--scope"] and any(w.startswith("--unit=look-daemon-") for w in words)
    assert L.own_scope(systemd_up=False) == []
    monkeypatch.setenv("LOOK_NO_SCOPE", "1")
    assert L.own_scope(systemd_up=True) == []


def test_the_server_and_browser_start_with_the_first_call_that_draws(monkeypatch):
    """A daemon holds no studio server or browser until a call opens the page: probe, move and commit run on the
    scene alone; the first view starts both, once."""
    from tools.places.look import daemon as D
    n = {"server": 0, "browser": 0}
    monkeypatch.setattr(D.Daemon, "start_server", lambda self: (n.__setitem__("server", n["server"] + 1),
                                                                setattr(self, "server", type("Up", (), {"poll": lambda _: None})())))
    monkeypatch.setattr(D.Daemon, "start_browser", lambda self: n.__setitem__("browser", n["browser"] + 1))
    d = D.Daemon()
    assert d.server is None and d.browser is None
    d.up()
    d.up()
    assert n == {"server": 1, "browser": 1}


def test_studio_start_waits_while_queued_and_fails_when_it_exits():
    """A studio queued at the build machine's admission is waited for while it lives (a 43 s queue once failed it)."""
    t = [0.0]
    calls = [0]

    def nap(s):
        t[0] += s

    def answer_after(n):
        def answer():
            calls[0] += 1
            if calls[0] < n:
                raise ConnectionRefusedError
        return answer

    # up after 600 s of queueing: still waited for
    assert daemon.wait_until_up(answer_after(3001), lambda: True, clock=lambda: t[0], nap=nap)
    # its process exits: failed at once, not at the limit
    calls[0] = 0
    t[0] = 0.0
    assert not daemon.wait_until_up(answer_after(10**9), lambda: t[0] < 1.0, clock=lambda: t[0], nap=nap)
    assert t[0] < 2.0


def test_a_daemon_started_inside_an_admitted_job_books_its_own_entry():
    from tools.places import look
    env = look.daemon_env({"ARGONIA_HEAVY_HELD": "1", "ARGONIA_WORLD_GRANT": "read", "PATH": "/bin"},
                          {"place": "giovesse", "kind": "look daemon giovesse"}, 5.0)
    assert "ARGONIA_HEAVY_HELD" not in env and "ARGONIA_WORLD_GRANT" not in env
    assert env["PATH"] == "/bin" and env["ARGONIA_LOOK_KIND"] == "look daemon giovesse"


def test_the_daemons_studio_is_held_by_the_daemons_entry(monkeypatch, tmp_path):
    from tools.places.look import daemon as D
    seen = {}

    class P:
        def __init__(self, argv, **kw):
            seen.update(kw["env"])

        def poll(self):
            return None
    monkeypatch.setattr(D.subprocess, "Popen", P)
    monkeypatch.setattr(D, "wait_until_up", lambda *a, **k: True)
    monkeypatch.setattr(D, "own_stale_servers", lambda *a: [])
    monkeypatch.setattr(D, "LOOK_OUT", tmp_path)
    D.Daemon.start_server(object.__new__(D.Daemon))
    assert seen["ARGONIA_HEAVY_HELD"] == "1"


def test_a_busy_daemon_is_waited_for_until_its_calls_deadline_then_replaced():
    from tools.places import look
    assert look.busy_verdict({"verb": "at", "place": "p", "since": 100.0, "deadline": 400.0}, 150.0) == (250.0, None)
    left, why = look.busy_verdict({"verb": "at", "place": "world.1_2", "since": 100.0, "deadline": 400.0}, 7300.0)
    assert left == 0.0 and "`at` on world.1_2 has run 7200 s, past its deadline" in why
    from tools.places.look import watchdog
    assert look.busy_verdict(None, 0.0) == (watchdog.DEFAULT_S + watchdog.GRACE_S, None)   # a daemon of older code


def test_a_studio_server_that_ended_is_started_again_before_a_render(monkeypatch):
    d = daemon.Daemon()

    class Gone:
        def poll(self):
            return 0
    d.server, d.page, d.place = Gone(), object(), "p"
    started = []
    monkeypatch.setattr(d, "start_server", lambda: started.append("server"))
    monkeypatch.setattr(d, "start_browser", lambda: started.append("browser"))
    d.up()
    assert started == ["server", "browser"] and d.page is None and d.place is None


def test_a_change_of_the_pages_own_script_is_a_change_of_code(tmp_path):
    """The page is loaded once: a daemon that did not see its script change went on drawing by the old one."""
    js = tmp_path / "tools/places/studio/web/js"
    js.mkdir(parents=True)
    (js / "agent.js").write_text("a")
    was = daemon.code_stamp(tmp_path)
    (js / "agent.js").write_text("ab")
    assert daemon.code_stamp(tmp_path) != was


def test_a_call_says_its_steps_each_by_its_own_time(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(daemon.time, "time", lambda: clock[0])

    class D:
        @daemon.step("scene")
        def scene(self):
            clock[0] += 3

        @daemon.step("draw")
        def shot(self):
            clock[0] += 1
            self.scene()
            self.scene()
    d = D()
    d.shot()
    assert d.steps == {"scene": 6.0, "draw": 1.0}
    out = []

    @daemon.contextlib.contextmanager
    def turn():
        clock[0] += 5
        out.append("in")
        yield
        out.append("out")
    with daemon.let_in(d, turn(), turn()):
        assert out == ["in", "in"]
    assert out[2:] == ["out", "out"] and d.steps["waiting"] == 10.0
