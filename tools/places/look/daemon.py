"""The look daemon: one studio server of its own and one headless browser on the agent view, kept warm and serving
the look verbs over a unix socket (LOOK_OUT/daemon.sock), one request at a time. Started by the first `look` call,
gone after IDLE seconds with no call (browser and server with it), after RELEASE_IDLE_S when a waiting job asks for its
memory (heavy_lock.ask_release), after SHORT_IDLE when the machine is short of memory, when the agent session that
started it ends, or before loading a place larger than it was admitted for (the caller starts it again for that place). It takes no arguments: `python -m tools.places.look.daemon --help` starts
nothing; `python -m tools.places look stop` ends it. A restart picks up where it was: the session's
edits live in LOOK_OUT/<place>/session.json and are pushed into the page when it loads."""
from __future__ import annotations

import contextlib
import functools
import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from tools.places.look import draw
from tools.places.look.scene import LOOK_OUT, LOOK_PORT, ROOT, Scene, data_out, state

PORT = int(os.environ.get("LOOK_PORT", LOOK_PORT))
IDLE = float(os.environ.get("LOOK_IDLE", "300"))   # seconds with no request: the daemon leaves
# seconds with no request after which it leaves when the machine is short: another job waits for memory, or less than
# SHORT_GB is available (2026-12-14: a source's daemon held 13 GB with swap full for 20 minutes until IDLE ran out)
SHORT_IDLE = float(os.environ.get("LOOK_SHORT_IDLE", "120"))
SHORT_GB = 2.0
RELEASE_WINDOW_S = 300.0   # an ask for memory older than this is spent
# an ask for memory is honoured only after this long with no request: a lane calls again within it nine times in ten (301
# gaps of 25 December 2026: 86% within 30 s, 88% within 60, 92% within 300), and of 249 daemons in six hours 200 had left
# on an ask between two calls, 177 of them opened again within a quarter of an hour after 126 s in the queue
RELEASE_IDLE_S = float(os.environ.get("LOOK_RELEASE_IDLE", "60"))
# a daemon whose agent works inside a room stays this long after its last call, a release ask included: the Helstrom
# agent's gaps between look calls (timelogs 0007-0008, 1,115 gaps) are p90 17 s, p95 102 s, and 23 over 900 s (the
# ends of passes); a start costs a re-admission (279 to 618 s measured) and a page load
WORKING_IDLE_S = float(os.environ.get("LOOK_WORKING_IDLE", "900"))
STARTS = LOOK_OUT / "starts.jsonl"


def note_start(secs: float) -> None:
    """The seconds a start took from the call that asked for it to the daemon's answer ready (admission wait included)."""
    try:
        STARTS.parent.mkdir(parents=True, exist_ok=True)
        with STARTS.open("a") as f:
            f.write(json.dumps({"at": time.time(), "s": round(secs, 1)}) + "\n")
    except OSError:
        pass


def expected_start_s() -> float | None:
    """The median of this checkout's last five starts, or None before the first."""
    try:
        xs = [json.loads(ln)["s"] for ln in STARTS.read_text().splitlines()[-5:] if ln.strip()]
    except (OSError, ValueError, KeyError):
        return None
    return sorted(xs)[len(xs) // 2] if xs else None


def held_gb(pid: int | None = None) -> float:
    """What the daemon and every process under it (studio server, browser) hold now, in GB."""
    pid = pid or os.getpid()
    kids: dict[int, list[int]] = {}
    for st in Path("/proc").glob("[0-9]*/stat"):
        try:
            f = st.read_text().rsplit(")", 1)[1].split()
            kids.setdefault(int(f[1]), []).append(int(st.parent.name))
        except (OSError, IndexError, ValueError):
            continue
    total, todo = 0, [pid]
    while todo:
        p = todo.pop()
        todo += kids.get(p, [])
        try:
            for ln in Path(f"/proc/{p}/status").read_text().splitlines():
                if ln.startswith("VmRSS:"):
                    total += int(ln.split()[1])
        except OSError:
            pass
    return total / 1024 / 1024


# verbs that read numbers or move pieces and draw nothing: they never wait for processor room to render
NO_DRAW = {"probe", "move", "turn", "tilt", "roll", "sink", "scale", "delete", "duplicate", "swap", "place", "commit",
           "undo", "status", "op", "restoredoor", "doors", "land", "settle", "surfaces", "fit"}
SOCK = LOOK_OUT / "daemon.sock"
PIDF = LOOK_OUT / "daemon.pid"
BUSY = LOOK_OUT / "daemon.busy"   # the call in hand: {pid, verb, place, since, deadline}; a caller judges a hang by it
LOG = LOOK_OUT / "session.log"
W, H = 768, 576
CHROME_ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]


# ---------- this checkout's own data folder ----------
SKIP_OUT = {"bundles", "look", "autosave", "saves", "snapshots", "work"}


def own_out(shared: Path, mine: Path) -> Path:
    """The daemon's PLACES_OUT: the shared out/places seen through links (bundles, converted assets, catalogue), with
    its own draft bundles, so two checkouts never draw each other's working tree. Links to bundles made since are
    added at each page load."""
    (mine / "bundles").mkdir(parents=True, exist_ok=True)
    for src, dst in ((shared, mine), (shared / "bundles", mine / "bundles")):
        if not src.is_dir():
            continue
        for e in src.iterdir():
            n = e.name
            if (dst == mine and n in SKIP_OUT) or n.startswith((".", "draft.")) or (dst / n).exists() or (dst / n).is_symlink():
                continue
            try:
                (dst / n).symlink_to(e.resolve())
            except OSError:
                pass
    return mine


# ---------- the session: edits as strokes, snapshots ----------
def session_path(place: str) -> Path:
    return LOOK_OUT / place / "session.json"


def load_session(place: str) -> dict:
    p = session_path(place)
    if p.exists():
        return json.loads(p.read_text())
    return {"strokes": [], "snapshots": {}, "n": 0}


def save_session(place: str, s: dict) -> None:
    p = session_path(place)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(s, indent=1))
    os.replace(tmp, p)


def flat(strokes: list[list[dict]]) -> list[dict]:
    return [op for s in strokes for op in s]



def _procs() -> list[tuple[int, list[str], str]]:
    """(pid, argv, cwd) of this user's processes, from /proc."""
    out = []
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            argv = (d / "cmdline").read_bytes().decode(errors="replace").split("\0")
            out.append((int(d.name), [a for a in argv if a], os.readlink(d / "cwd")))
        except OSError:
            continue
    return out


def own_stale_servers(procs, root: str, port: int) -> list[int]:
    """The studio servers of this checkout (`tools.places studio --port <port>` run in `root`) among procs."""
    want = ["tools.places", "studio", "--port", str(port)]
    return [pid for pid, argv, cwd in procs if cwd == root and pid != os.getpid()
            and any(argv[i:i + len(want)] == want for i in range(len(argv)))]

def _rss_mb() -> int:
    """This daemon's resident memory now, in MB (its log's line after each call shows any growth)."""
    try:
        for ln in Path("/proc/self/status").read_text().splitlines():
            if ln.startswith("VmRSS:"):
                return int(ln.split()[1]) // 1024
    except OSError:
        pass
    return -1


def wait_until_up(answer, alive, limit_s: float = 1800.0, step_s: float = 0.2, clock=time.monotonic, nap=time.sleep) -> bool:
    """True once `answer()` stops raising; False as soon as `alive()` is false or `limit_s` has passed."""
    end = clock() + limit_s
    while clock() < end:
        try:
            answer()
            return True
        except Exception:
            if not alive():
                return False
            nap(step_s)
    return False


def step(name: str):
    """A part of a call by its own time: what a still costs is told by its steps (the log's `steps`, seconds), a part inside
    another taken off it."""
    def of(f):
        @functools.wraps(f)
        def timed(self, *a, **k):
            with stepped(self, name):
                return f(self, *a, **k)
        return timed
    return of


@contextlib.contextmanager
def stepped(d, name: str):
    took, inner = d.__dict__.setdefault("steps", {}), d.__dict__.setdefault("inner", [])
    t0 = time.time()
    inner.append(0.0)
    try:
        yield
    finally:
        s = time.time() - t0
        took[name] = took.get(name, 0.0) + s - inner.pop()
        if inner:
            inner[-1] += s


@contextlib.contextmanager
def let_in(d, *turns):
    """The turns a render waits for, held while it is made; the waiting is a step of its own."""
    with contextlib.ExitStack() as held:
        with stepped(d, "waiting"):
            for t in turns:
                held.enter_context(t)
        yield


class Daemon:
    def __init__(self):
        self.server = None
        self.pw = self.browser = self.page = None
        self.place = None
        self.page_strokes: list = []
        self.scenes: dict = {}
        self.timing: dict = {}
        self.shared_out: Path | None = None
        self.drew: dict | None = None

    # ---------- start and stop ----------
    def start_server(self):
        # a studio of this checkout left on our port by a daemon that died (its child outlives it) answers in place of
        # ours, and ours cannot bind: it goes first
        for pid in own_stale_servers(_procs(), str(ROOT), PORT):
            try:
                os.kill(pid, 15)
            except OSError:
                pass
        for _ in range(50):
            if not own_stale_servers(_procs(), str(ROOT), PORT):
                break
            time.sleep(0.1)
        # the working tree as it stands (the numbers read it too), never the last commit
        env = dict(os.environ, PLACES_OUT=str(data_out()), STUDIO_COMMIT="0", STUDIO_BUCKET_SYNC="0", STUDIO_AWAKE="0", STUDIO_WARM_SEARCH="0", STUDIO_COMPRESS="0",
                   MALLOC_ARENA_MAX="2",   # its many short threads otherwise each hold freed memory of their own
                   # the studio sees no request while the daemon probes, moves or settles: it leaves with the daemon,
                   # never on its own idle clock first (2026-12-15: it left after 320 s mid-room and took the daemon)
                   STUDIO_IDLE_S=str(WORKING_IDLE_S + 300),
                   PLACES_DRAFT_FROM="worktree",
                   # the daemon's own admission entry holds its studio and browser as one holder, measured over its
                   # whole tree: the studio never books (or queues for) a second entry of its own
                   ARGONIA_HEAVY_HELD="1")
        log = open(LOOK_OUT / "studio.log", "a")
        self.server = subprocess.Popen([sys.executable, "-m", "tools.places", "studio", "--port", str(PORT)], cwd=ROOT,
                                       env=env, stdout=log, stderr=subprocess.STDOUT)
        # it is waited for while its process lives, and only its exit (or the far limit) is a failure
        if not wait_until_up(lambda: urllib.request.urlopen(f"http://127.0.0.1:{PORT}/", timeout=1).read(1),
                             lambda: self.server.poll() is None):
            raise RuntimeError("the look studio server did not start (out/places/look/studio.log)")

    def up(self):
        """The studio server and the browser, started by the first call that draws (a view, the openings): a call of
        numbers or hands alone (probe, move, commit) never starts either, so a room's daemon holds its scene and no
        more (2026-12-15: server and browser were 2 GB of a room's 2.8)."""
        if self.server is not None and self.server.poll() is not None:
            # its studio left on its own clock (STUDIO_IDLE_S) while calls of numbers kept the daemon: a render on its
            # dead page never returns (2026-12-20), so the server and page start again first
            print(f"look daemon: its studio server ended (exit {self.server.poll()}): started again", flush=True)
            self.server, self.page, self.place, self.scenes = None, None, None, {}
            for f in (lambda: self.browser and self.browser.close(), lambda: self.pw and self.pw.stop()):
                try:
                    f()
                except Exception:
                    pass
            self.pw = self.browser = None
        if self.server is None:
            t0 = time.time()
            self.start_server()
            self.start_browser()
            self.timing["start_s"] = round(time.time() - t0, 1)

    def start_browser(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(headless=True, args=CHROME_ARGS)

    def stop(self, *_):
        for f in (lambda: self.browser and self.browser.close(), lambda: self.pw and self.pw.stop()):
            try:
                f()
            except Exception:
                pass
        if self.server and self.server.poll() is None:
            self.server.terminate()
            try:
                self.server.wait(5)
            except Exception:
                self.server.kill()
        for p in (SOCK, PIDF, BUSY):
            try:
                p.unlink()
            except OSError:
                pass

    # ---------- the page ----------
    @step("page")
    def open(self, place: str, space: str = "exterior"):
        """The page on the place as its files stand now: reloaded whenever the place files, the commit or a bundle
        changed since it was loaded (a redraft, a stage rerun, a commit, an edit by another hand). A call inside a room
        loads that room alone (`&room=`: no town, land or source drawn), unless the page holds the whole place already;
        a call outside on a page of one room loads the whole place. LOOK_WHOLE=1 (set for the daemon's start) draws
        every room on the page of the whole place, as before."""
        self.up()
        st = state(place)
        room = None if space == "exterior" or os.environ.get("LOOK_WHOLE") else space
        if self.place == place and self.page is not None and st == self.drew and getattr(self, "room", None) in (None, room):
            return
        if self.shared_out is not None:
            own_out(self.shared_out, data_out())
        self.scenes.clear()
        t0 = time.time()
        if self.page is not None:
            self.page.close()
        self.page = self.browser.new_page(viewport={"width": W, "height": H})
        self.page_errors = []   # the page's own errors and failed requests: reported with the next answer
        self.page.on("pageerror", lambda e: self.page_errors.append(f"page: {e}"[:300]))
        self.page.on("console", lambda m: (m.type == "error" or m.text.startswith("studio: mesh") or "Failed to parse" in m.text or (m.type == "info" and m.text.startswith("studio: ") and "texture" not in m.text)) and "Failed to load resource" not in m.text
                     and self.page_errors.append(f"console: {m.text}"[:300]))
        self.page.on("response", lambda r: r.status >= 400 and self.page_errors.append(f"{r.status}: {r.url}"[:300]))
        self.draw_ready(place)
        from urllib.parse import quote
        self.page.goto(f"http://127.0.0.1:{PORT}/?place={place}&agent=1" + (f"&room={quote(room)}" if room else ""))
        try:
            self.page.wait_for_function("window.agent !== undefined", timeout=60000)
        except Exception as e:     # say why the page never came up: its own errors, not only the timeout
            raise RuntimeError(f"the studio page did not come up on {place} ({type(e).__name__}); its errors: "
                               f"{self.page_errors[:10] or 'none reported'}") from None
        try:
            info = self.page.evaluate("agent.ready()")
        except Exception as e:     # the page's own words for why it did not load (its loading line), not only the timeout
            try:
                said = self.page.evaluate("document.body.innerText.slice(0, 300)")
            except Exception:
                said = "unreadable"
            raise RuntimeError(f"the studio page did not load {place} ({type(e).__name__}); it says: {said!r}; its errors: "
                               f"{self.page_errors[:10] or 'none reported'}") from None
        self.place, self.page_strokes, self.space, self.drew, self.room = place, [], "exterior", st, room
        self.timing["load_s"] = round(time.time() - t0, 1)
        self.timing["load_page_ms"] = info.get("ms")

    @step("bundle")
    def draw_ready(self, place: str):
        """The place's draft bundle made here before the page asks its studio for it: this process holds the catalogue for
        its own scene, and the studio, which then finds the bundle as it should be, never loads a second."""
        from tools.places import draft_bundle
        if not (draft_bundle.PLACES / place / "spaces").exists():
            return
        os.environ["PLACES_DRAFT_FROM"] = "worktree"      # as its studio reads it (start_server)
        try:
            draft_bundle.build(place, bundles=data_out() / "bundles")
        except Exception as e:  # noqa: BLE001 - the studio makes it again and the page says why it could not
            print(f"look daemon: the draft bundle of {place}: {e!r}", flush=True)

    @step("strokes")
    def sync(self, strokes: list[list[dict]]):
        """Bring the page's edit log to these strokes: undo what differs, push what is new."""
        k = 0
        while k < min(len(strokes), len(self.page_strokes)) and strokes[k] == self.page_strokes[k]:
            k += 1
        while len(self.page_strokes) > k:
            self.page.evaluate("agent.undo()")
            self.page_strokes.pop()
        for s in strokes[k:]:
            self.page.evaluate("([ops, bases]) => agent.push(ops, bases)", [s, self.added_bases(s)])
            self.page_strokes.append(s)

    def added_bases(self, ops: list[dict]) -> list[dict]:
        """The base rows of the pieces these ops add or swap to (a ref.move that changes a base) that only the asset
        catalogue holds (scene.py `fill_from_catalogue`), so the page draws them as their models."""
        keys = {(op.get("ref") or {}).get("base") for op in ops if op.get("op") == "ref.add"}
        keys |= {(op.get("after") or {}).get("base") for op in ops if op.get("op") == "ref.move"}
        keys -= {None}
        if not keys:
            return []
        from tools.places import draft_bundle
        cat = draft_bundle.catalogue()
        return [cat[k] for k in keys if k in cat]

    @step("into")
    def go(self, space: str) -> dict:
        """The page into a space (the exterior or a room), lit as the studio lights it."""
        if getattr(self, "space", None) != space:
            self.space_info = self.page.evaluate("(s) => agent.space(s)", space)
            self.space = space
        return getattr(self, "space_info", {})

    def page_state(self) -> str | None:
        """The page shows the place in the call's quest state (`--state`), else in the game's start."""
        want = getattr(self, "qstate", None)
        return self.page.evaluate("(s) => agent.questState(s)", want)

    @step("scene")
    def scene(self, place: str, strokes, space: str = "exterior") -> Scene:
        qs = getattr(self, "qstate", None)
        key = (place, space, json.dumps(flat(strokes), sort_keys=True), json.dumps(self.drew, sort_keys=True), qs)
        if key not in self.scenes:   # a room worked stroke by stroke is brought on, never loaded again
            now = flat(strokes)
            for k, sc in list(self.scenes.items()):
                was = json.loads(k[2])
                if k[0] == place and k[1] == space and k[3:] == key[3:] and space != "exterior" \
                        and len(was) < len(now) and now[:len(was)] == was and sc.advance(now[len(was):]):
                    del self.scenes[k]
                    self.scenes[key] = sc
                    return sc
            if len(self.scenes) > 1:   # the scene in use and one other: each holds its place's files and ground
                self.scenes.clear()
                from tools.places import shape
                shape._POSED.clear()     # the poses of those scenes' pieces go with them
            self.scenes[key] = Scene(place, flat(strokes), space=space, state=qs)
            if space == "exterior":   # a unit's name (house.SeekhatEldersHut, dock.03) names the whole unit
                from tools.places.look import verbs
                verbs.units_aware(self.scenes[key], place)
        return self.scenes[key]

    @step("draw")
    def shot(self, cam: dict):
        # people (the place's and the quests') are drawn as named stand-in figures in a quest state or when asked:
        # a state that only switches people is judged by them
        people = bool(getattr(self, "qstate", None) or getattr(self, "people", False))
        r = self.page.evaluate("(c) => agent.shot(c)", cam | {"helpers": getattr(self, "helpers", False),
                                                               "fill": bool(cam.get("fill") or getattr(self, "fill", False)), "people": people,
                                                               "noon": bool(cam.get("noon") or getattr(self, "noon", False)),
                                                               "clear": bool(cam.get("clear") or getattr(self, "clear", False)),
                                                               "hour": getattr(self, "hour", None)})
        return (draw.from_data_url(r["png"]) if r.get("png") else None), r

    # ---------- requests ----------
    def handle(self, req: dict) -> dict:
        place, verb, args = req["place"], req["verb"], list(req.get("args") or [])
        if place:   # charged and measured as the place it opens (Helstrom's scene is not an outpost's), one room as a room
            from tools.places import heavy_lock
            heavy_lock.relabel(kind_of(place, verb, args))
        if verb == "in":   # working a room: kept through pauses until a call looks at the place outside
            self.in_room = True
        elif verb in ("at", "orbit", "walk", "section", "overview", "along", "strip", "survey"):
            self.in_room = False
        sess = load_session(place)
        t0 = time.time()
        self.steps, self.inner = {}, []
        stamp = files_stamp(place)
        if getattr(self, "stamps", {}).get(place) != stamp:   # the place files changed under a warm daemon: reload
            self.scenes = {k: v for k, v in self.scenes.items() if k[0] != place}
            if self.place == place:
                self.place = None
            self.stamps = {**getattr(self, "stamps", {}), place: stamp}
        from tools.browser_slots import browser_slot
        from tools.places.look import verbs
        inner = args[1] if verb == "in" and len(args) > 1 else verb
        if inner in NO_DRAW:   # a call of numbers or hands: past its deadline it fails with its report, the daemon serves on
            import threading
            from tools.places.look import watchdog
            key = watchdog.key_of(verb, args)
            limit = watchdog.deadline(key, watchdog.history(LOG))
            note_busy(verb, place, limit + watchdog.GRACE_S)
            with watchdog.Watch(key, limit, threading.get_ident(),
                                log=lambda m: print(m, flush=True), kill=False, interrupt=True) as w:
                try:
                    out = verbs.run(self, place, sess, verb, args)
                except TimeoutError:
                    if w.report is None:
                        raise
                    raise RuntimeError(w.report) from None
        else:   # a render: admitted by the machine's processor room, niced batch work counted as room
            import threading
            from tools.places.look import watchdog
            key = watchdog.key_of(verb, args)
            limit = watchdog.deadline(key, watchdog.history(LOG))
            note_busy(verb, place, limit + watchdog.GRACE_S)
            from tools.places import heavy_lock
            with let_in(self, browser_slot(f"look {place} {verb}", interactive=True), heavy_lock.drawing()), watchdog.Watch(key, limit, threading.get_ident(), getattr(self, "page_errors", None),
                                   log=lambda m: print(m, flush=True), wedged=lambda: end_wedged(self)) as w:
                try:
                    out = verbs.run(self, place, sess, verb, args)
                except Exception:
                    if w.report is None:
                        raise
                    out = None
                if w.report is not None:   # past its deadline: the page is gone, a fresh one opens on the next call
                    self.page, self.place, self.scenes = None, None, {}
                    raise RuntimeError(w.report)
        out["ms"] = round((time.time() - t0) * 1000)
        steps = {k: round(v, 1) for k, v in self.steps.items()}
        steps["the verb"] = round(out["ms"] / 1000 - sum(self.steps.values()), 1)      # its own aiming, scoring and marking
        out["drew"] = drew_of(self, place)
        out["drew_from"] = drew_from(out["drew"], uncommitted(place))
        if getattr(self, "clean", False):
            mark(out.get("png"), CLEAN)
        else:
            caption(out.get("png"), out["drew_from"])
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as f:
            f.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "place": place, "verb": verb, "args": args,
                                "png": out.get("png"), "ms": out["ms"], "steps": steps, "rss_mb": _rss_mb(),
                                "posed": len(__import__("tools.places.shape", fromlist=["_POSED"])._POSED)}) + "\n")
        return out


def note_busy(verb: str, place: str, within_s: float) -> None:
    """The call in hand, for a caller that cannot get through (`look` ensure, busy_verdict): past `deadline` it is hung."""
    now = time.time()
    try:
        BUSY.write_text(json.dumps({"pid": os.getpid(), "verb": verb, "place": place, "since": now, "deadline": now + within_s}))
    except OSError:
        pass


def end_wedged(d) -> None:
    """A render that never returns ends the daemon (watchdog `wedged`): its socket and pid files go first, so the next
    call starts a fresh daemon at once; then its studio and browser with it (its process group), the sessions kept."""
    for p in (SOCK, PIDF, BUSY):
        try:
            p.unlink()
        except OSError:
            pass
    try:
        os.killpg(os.getpgid(0), signal.SIGKILL) if os.getpgid(0) == os.getpid() else None
    finally:
        if d.server is not None:
            try:
                d.server.kill()
            except OSError:
                pass
        os._exit(3)


def drew_of(d, place: str) -> dict:
    """Which state an answer drew and measured: the page's state when the page stands on this place, else the place
    files' state now (an answer that drew no picture, such as `status`, still says what it read), page False."""
    if d.drew and d.place == place:
        return d.drew
    return {**state(place), "page": False}


def files_stamp(place: str, places=None) -> str:
    """What the daemon's scene and page were drawn from: the place files' sizes and times in the working tree and the
    committed tree the studio page draws (draft_bundle.committed), so a change made outside the session (a `units
    apply`, a commit, a draft stage) is never judged from a stale picture."""
    import subprocess
    from tools.places.seat import PLACES
    pdir = (places or PLACES) / place
    parts = [f"{p.relative_to(pdir)}:{p.stat().st_size}:{p.stat().st_mtime_ns}"
             for p in sorted(pdir.rglob("*.json*")) if p.is_file()] if pdir.is_dir() else []
    t = subprocess.run(["git", "-C", str(pdir), "rev-parse", "HEAD:./"], capture_output=True, text=True)
    return "|".join(parts) + "|" + (t.stdout.strip() if t.returncode == 0 else "")


LOOK_KEY, STAMPED, CLEAN = "argonia-look", "stamped", "clean"   # as tooling/gallery.py reads them


def drew_from(drew: dict, dirty: bool) -> str:
    """The still's caption of what it drew: the place's working files (the look's studio draws the working tree,
    PLACES_DRAFT_FROM=worktree, as its numbers read it), named by the commit they sit on and whether they differ."""
    sha = (drew or {}).get("commit") or "no commit"
    return f"working files (uncommitted changes) on {sha}" if dirty else f"commit {sha}"


def caption(png, text: str) -> None:
    """Write `text` on each still in its bottom left corner, so a still read later says which files it drew."""
    from PIL import Image, ImageDraw
    from tools.places.look import draw
    for f in [png] if isinstance(png, str) else [x for x in (png or []) if isinstance(x, str)]:
        try:
            img = Image.open(f).convert("RGBA")
        except OSError:
            continue
        d = ImageDraw.Draw(img)
        draw.tag(d, (0, img.size[1]), text, size=11)   # clamped into the bottom left corner
        img.convert("RGB").save(f, optimize=False, compress_level=3, pnginfo=_info(STAMPED))


def _info(value: str):
    from PIL.PngImagePlugin import PngInfo
    info = PngInfo()
    info.add_text(LOOK_KEY, value)
    return info


def mark(png, value: str) -> None:
    """Say in each still's PNG text whether it is stamped or clean; `tooling/gallery.py add` takes only a clean one."""
    from PIL import Image
    for f in [png] if isinstance(png, str) else [x for x in (png or []) if isinstance(x, str)]:
        try:
            img = Image.open(f).convert("RGB")
        except OSError:
            continue
        img.save(f, optimize=False, compress_level=3, pnginfo=_info(value))


def uncommitted(place: str, places=None) -> bool:
    """Whether the place files in the working tree differ from their last commit (the look draws and measures the
    working tree either way; this only names it in the caption): its agent edits and its time log
    (`timelog.jsonl`, written by every verb while a pass is open) are left out."""
    import subprocess
    from tools.places.seat import PLACES
    pdir = (places or PLACES) / place
    t = subprocess.run(["git", "--no-optional-locks", "-C", str(pdir), "status", "--porcelain", "--", "."], capture_output=True, text=True)
    return t.returncode == 0 and any(ln and "agent-edits" not in ln and "timelog" not in ln.rsplit("/", 1)[-1]
                                     for ln in t.stdout.splitlines())


def why_leave(d, last: float, now: float, root: Path = ROOT) -> str | None:
    """Why the daemon should leave now, or None: no request for IDLE seconds, its checkout gone, its browser or its
    studio server dead."""
    room = bool(getattr(d, "in_room", False))   # an agent working inside a room: kept through its pauses
    if now - last >= (WORKING_IDLE_S if room else IDLE):
        return f"idle {now - last:.0f} s"
    owner = getattr(d, "owner", None)   # the agent session that started it (CLAUDE_PID): gone, nobody will call again
    if owner and not _pid_alive(owner):
        return f"its caller's session {owner} ended"
    if not room and now - last >= SHORT_IDLE and (short := machine_short()):
        return f"idle {now - last:.0f} s while {short}"
    # a job is short of memory (tools/places/heavy_lock.py): the daemon gives its own back once its lane has stopped
    # calling (its session is on disk), never between two calls of one sitting: a start costs 39 processor seconds before
    # any picture. A daemon started after the ask is left alone
    from tools.places import heavy_lock
    asked = heavy_lock.release_asked()
    if asked and asked > getattr(d, "t_start", 0.0) and now - asked < RELEASE_WINDOW_S and \
            now - last >= (WORKING_IDLE_S if room else RELEASE_IDLE_S):
        return f"memory asked for by {heavy_lock.release_by()}"
    if not (root / "tools" / "places").is_dir():
        return f"its checkout {root} is gone"
    if d.browser is not None and not d.browser.is_connected():
        return "its browser died"
    if d.server is not None and d.server.poll() is not None:
        return "its studio server died"
    code = getattr(d, "code", None)
    if code is not None and code_stamp(root) != code:
        return "its code changed (a landing or a pull): the next call starts it afresh on the new code"
    return None


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, ValueError):
        return False


def machine_short() -> str | None:
    """Why the machine is short of memory now (another job waits in the memory queue, or little is available), or None."""
    from tools.places import heavy_lock
    try:
        waiting = [e["kind"] for _, e in heavy_lock._entries(heavy_lock.lock_dir(), "queue")]
    except OSError:
        waiting = []
    if waiting:
        return f"{waiting[0]} waits for memory"
    avail = heavy_lock.mem_available()
    if avail < SHORT_GB * heavy_lock.GB:
        return f"only {avail / heavy_lock.GB:.1f} GB available"
    return None


def kind_of(place: str, verb: str = "", args=None) -> str:
    """The admission kind a call charges: `look daemon <place> room <space>` for a call inside a room (each room its
    own measured peak, a small room a small charge), else `look daemon <place>`."""
    args = list(args or [])
    if place and verb == "in" and args and not str(args[0]).startswith("-"):
        return f"look daemon {place} room {args[0]}"
    return f"look daemon {place}" if place else "look daemon"


ROOM_GROWTH_GB = 1.0   # a room call in a daemon admitted for another room of the place grows its charge by relabel up
                       # to this much past what it was admitted for; past it, the daemon starts again for that room


def needs_readmit(place: str, room: str | None = None) -> str | None:
    """Why a call for `place` must not load into this daemon, or None: its kind (`look daemon <place>`) was never
    measured, or measured larger than this daemon was admitted for. The daemon leaves and the caller starts it again
    for that place, so admission charges it that peak (or admits it alone as a measuring run) before it loads
    (2026-12-14: a source opened in a daemon admitted at 2.5 GB took 13 GB without waiting)."""
    from tools.places import heavy_lock
    held = getattr(sys.modules.get(heavy_lock.__name__), "_held", None)
    if not place or held is None:
        return None
    try:
        e = json.loads(held.read_text())
    except (OSError, ValueError):
        return None
    kind = f"look daemon {place} room {room}" if room else f"look daemon {place}"
    if e.get("kind") == kind:
        return None
    est = heavy_lock.estimate(heavy_lock.lock_dir(), kind)
    margin = 0.0
    if room:
        margin = ROOM_GROWTH_GB * heavy_lock.GB
        if est is None:   # a room never measured: its place's own peak bounds it
            est = heavy_lock.estimate(heavy_lock.lock_dir(), f"look daemon {place}")
    if est is None:
        return f"{kind} was never measured"
    if est > float(e.get("est") or 0.0) + margin:
        return f"{kind} peaks at {est / heavy_lock.GB:.1f} GB, more than the {float(e.get('est') or 0) / heavy_lock.GB:.1f} GB it was admitted for"
    return None


def code_stamp(root: Path = ROOT) -> str:
    """The look's code as it stands on disk (tools/places, its look, the studio's server and the page's scripts; the
    times and sizes of their files) and our own bases' rows: a daemon started before a change answers with old code (an old warning, an old
    rule, a page drawn by the old script) until it restarts."""
    parts = []
    pl = root / "tools" / "places"
    for d, kind in ((pl, "*.py"), (pl / "look", "*.py"), (pl / "studio", "*.py"), (pl / "studio" / "web" / "js", "*.js")):
        for f in sorted(d.glob(kind)) if d.is_dir() else []:
            st = f.stat()
            parts.append(f"{f.name}:{st.st_size}:{st.st_mtime_ns}")
    own = root / "newworld" / "sources" / "own"          # read once at its start: a kit taken in since has other models at its keys
    parts += [f"{f.name}:{f.stat().st_size}:{f.stat().st_mtime_ns}" for f in sorted(own.rglob("*.json"))]
    return "|".join(parts)


def reap(dry: bool = False) -> list[str]:
    """Every look daemon on this machine whose checkout is gone or whose working directory is deleted, killed with its
    process group (its browser and server), and every studio server left running in such a checkout (it holds the
    port the checkout's next daemon starts its own on). Run by `look stop` and the tidy."""
    out = []
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        try:
            cmd = (proc / "cmdline").read_bytes().split(b"\0")
            what = "look daemon" if b"tools.places.look.daemon" in cmd else \
                "studio server" if b"tools.places" in cmd and b"studio" in cmd else None
            if what is None:
                continue
            cwd = os.readlink(proc / "cwd")
        except OSError:
            continue
        if cwd.endswith(" (deleted)") or not Path(cwd, "tools", "places").is_dir():
            out.append(f"{what} {proc.name} in {cwd}")
            if not dry:
                try:
                    os.killpg(os.getpgid(int(proc.name)), signal.SIGTERM)
                except OSError:
                    pass
    return out


def _plain(o):
    """numpy numbers and flags as plain JSON."""
    return o.item() if hasattr(o, "item") else o.tolist() if hasattr(o, "tolist") else str(o)


def _send(conn, data: bytes) -> bool:
    """Send an answer; a caller that went away first (its timeout ran out, a ping given up while a long call ran) is
    logged and skipped, never an error that takes the daemon down and resets every call queued behind it."""
    try:
        conn.sendall(data)
        return True
    except OSError as e:
        print(f"look daemon: the caller left before its answer ({type(e).__name__})", flush=True)
        return False


def release_freed() -> None:
    """Give the memory a call freed back to the machine: parsing a place's bundles leaves freed blocks the allocator
    keeps (a Helstrom scene held 1.10 GB, 0.74 GB once trimmed, 2026-12-08)."""
    import ctypes
    import gc
    gc.collect()
    try:
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except (OSError, AttributeError):
        pass


def answer(d, conn) -> str | None:
    """Read one request from `conn`, run it (the page reloaded first when the place files changed) and send the
    answer. Returns "stop" for `_stop`."""
    conn.settimeout(None)
    buf = b""
    try:
        while not buf.endswith(b"\n"):
            chunk = conn.recv(65536)
            if not chunk:
                break
            buf += chunk
    except OSError:
        return None
    if not buf.strip():
        return None
    try:
        req = json.loads(buf)
        if req.get("verb") == "_ping":
            _send(conn, b'{"ok": true}\n')
            return None
        if req.get("verb") == "_stop":
            _send(conn, b'{"ok": true}\n')
            return "stop"
        rq = list(req.get("args") or [])
        why = needs_readmit(req.get("place") or "", rq[0] if req.get("verb") == "in" and rq else None)
        if why:
            _send(conn, (json.dumps({"ok": False, "readmit": True, "error": why}) + "\n").encode())
            return "stop"
        try:
            out = {"ok": True, **d.handle(req)}
        finally:
            BUSY.unlink(missing_ok=True)
        if req.get("place"):   # its scene loaded: charged what it holds from now on, never its load-time estimate
            release_freed()
            from tools.places import heavy_lock
            heavy_lock.settle()
    except Exception as e:   # one bad call never takes the daemon down
        import traceback
        out = {"ok": False, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-1500:]}
    try:
        text = json.dumps(out, default=_plain)
    except (TypeError, ValueError) as e:
        text = json.dumps({"ok": False, "error": f"the answer would not encode: {e}"})
    _send(conn, (text + "\n").encode())
    return None


def ended(d) -> None:
    """Told to end, perhaps in the middle of a look: the browser is killed with whatever else this daemon started, never asked to close, for its
    answer would be waited for inside the very call it broke into, for ever and at a whole processor (2026-12-26: half an hour)."""
    d.pw = d.browser = None
    for d_ in Path("/proc").iterdir():
        if d_.name.isdigit() and int(d_.name) != os.getpid():
            try:
                if os.getpgid(int(d_.name)) == os.getpid():
                    os.kill(int(d_.name), signal.SIGKILL)
            except OSError:
                continue
    d.stop()
    sys.stdout.flush()
    os._exit(0)


def serve() -> int:
    """Admitted by the machine's measured memory (heavy_lock, kind "look daemon": its server and browser, held for its
    life and its peak recorded at exit), so scene-opening place work in several worktrees never runs the machine out
    of memory."""
    LOOK_OUT.mkdir(parents=True, exist_ok=True)
    if PIDF.exists():
        try:
            os.kill(int(PIDF.read_text()), 0)
            print("a look daemon runs already", file=sys.stderr)
            return 1
        except (OSError, ValueError):
            pass
    PIDF.write_text(str(os.getpid()))
    from tools.places import heavy_lock
    # charged from the start as the place it is opened for (ARGONIA_LOOK_PLACE, set by the first call): Helstrom's
    # scene is not the proving ground's; a daemon with no place yet is the plain kind until its first call relabels it
    first = os.environ.get("ARGONIA_LOOK_KIND", "").strip() or \
        (f"look daemon {os.environ['ARGONIA_LOOK_PLACE'].strip()}" if os.environ.get("ARGONIA_LOOK_PLACE", "").strip() else "look daemon")
    with heavy_lock.heavy_lock(first):
        d = Daemon()
        d.code = code_stamp()
        d.owner = int(os.environ["CLAUDE_PID"]) if os.environ.get("CLAUDE_PID", "").isdigit() else None
        d.shared_out = data_out()
        os.environ["PLACES_OUT"] = str(own_out(d.shared_out, LOOK_OUT / "data"))
        signal.signal(signal.SIGTERM, lambda *_: ended(d))
        t0 = time.time()
        try:
            note_start(time.time() - float(os.environ.get("ARGONIA_LOOK_ASKED_AT") or t0))
            try:
                SOCK.unlink()
            except OSError:
                pass
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.bind(str(SOCK))
            s.listen(16)   # callers wait their turn behind a long call
            s.settimeout(30)   # a blocking wait for a request, waking every 30 s to ask whether to leave: never a busy loop
            last = time.time()
            d.t_start = last
            while True:
                why = why_leave(d, last, time.time())
                if why:
                    print(f"look daemon leaves: {why}", flush=True)
                    break
                try:
                    conn, _ = s.accept()
                except socket.timeout:
                    continue
                last = time.time()
                with conn:
                    if answer(d, conn) == "stop":
                        break
                last = time.time()
        finally:
            d.stop()
        return 0


if __name__ == "__main__":
    if sys.argv[1:]:   # it takes no arguments: `--help` or any other prints this and starts nothing
        print(__doc__)
        sys.exit(0 if sys.argv[1] in ("-h", "--help") else 2)
    sys.exit(serve())
