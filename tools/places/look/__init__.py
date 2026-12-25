"""`python -m tools.places look <place> <verb> [args]`: eyes and hands for an agent in the place studio
(docs/design/agent-view.md). Each call talks to one warm headless browser on the studio's agent view (daemon.py),
started on first use and gone when idle; prints JSON (a PNG path and/or numbers) on stdout.

Views: at <thing> [--from n|ne|e|se|s|sw|w|nw] [--eye|--high|--top]; orbit <thing>; walk <from> <to>;
section <x1,y1> <x2,y2> | section <thing> [--axis] [--slab u]; overview (in a room: --walls adds each wall, the room's sheet). Every view: [--plain] [--size WxH] [--grid] [--mesh]
[--no-canopy | --canopy] [--stage R (a clean stage: nothing placed past R units of the subject drawn)] [--lit] [--ceiling u] [--noon | --clear (a clear midday for stills shown to people)]. Every verb: [--people] draws people as named stand-ins; [--state <quest state>] sees the place as the player
does in that state of the place's states.jsonl (`python -m tools.places states <place>` lists them; none: the game's start).
Inside a room: look <place> in <room id or the name its door shows> <verb> ... (every verb; `door` is its way out).
Survey: survey [<structure or unit> ...] [--changed | --all]: a scored contact sheet per thing (--all: every unit, in
one call on one warm scene), each sheet within its time budget.
Playwalk: playwalk [<from> <to>] [--plan] [--changed] [--stride u] [--again] [--rooms]: the place walked as a player,
on its built walkable mesh: strips of every station's looks, faults of the capture and of the place told apart.
Every view says what it shows (subject seen, frame filled, occluders, capture good|failed and why) and retries a
failed capture by itself; [--helpers] shows what the game never draws, labelled; [--once] no retries; `at` [--distance k] stands k times as far; `at` [--stand x,y[,z]] stands at that point (the eye over the deck or ground under it) [--face deg] looking level along a compass heading (as the game's setangle z); a stand x,y inside a mesh or over nothing moves to the nearest stand with the thing in view, said in the caption and as moved_stand ([--stand-report]: refused, the free stand named). stand --for <ref|unit|x,y[,z]> [--from x,y[,z]]: where a person stands to see it whole (walkable, stood off to fit the frame, door side, most in view), as position, heading, pitch and share in view. Every view grows the grass the game grows [--no-grass], drawn at half size over the picture (about 20 to 30 s a still); its known fault: dark specks of blades over rock and trunk faces near their feet, where the game shows clean rock.
Sources: look --source <source id> <view verb> [--ring <metres>] [--centre x,y] | units: a candidate source seen
as a place in its own ground, before a draft (srcview.py).
Audit: truth [<place> --sample N]: the golden scene's known answers (or a real draft sampled) held against the pictures.
Materials: materials [<place> ...]: every placed piece's shapes as the scene draws them; a shape that would draw black
or plain (unread model, texture not held, no texture, a near-black opaque diffuse, an alternate texture not held) is
listed with its cause, exit 1 (tools/places/look/materials.py).
Stills: stills <Room[:View,...] | at:<thing>[@x,y,z] | image | job log> ... [--sheet out.jpg]: rooms and stands shot by
name, and one contact sheet of them (stills.py).
Tiles: tiles <image> [...]: each still (studio or in-game) cut into six enlarged tiles (nine more past 1600 px wide), read one by one (tiles.py).
Compare: versus <other place>: two places on one source from above and at eye level from four sides, one sheet.\nNumbers: probe <thing> | probe --all | probe --mesh [<a> <b>]; measure; pick <png> <px> <py> (what is drawn
there, then behind).
Hands (a scratch session, never the place files): move <thing> dx dy dz; turn <thing> deg; tilt|roll <piece> deg (about its own X: front end down | own Y); scale <piece> s (refused for what a player picks up, a
standard container, furniture under 0.9, a basket outside 0.9 to 1.1, a sack under 0.75); sink <thing> [units |
--until-feet-buried [--depth 8] [--force]]; delete <thing>; duplicate <thing> [dx dy] --why "<why>"; steps <deck|door> <point|thing>;
flush <base> <target ref> <heading deg | x,y[,z]> [--height h | --roof [--along d]] [--scale s] [--sink d] [--roll deg]
[--face +y|-y|+x|-x] --why "<why>" (a piece set into the target's surface by its real triangles; refused on no hit or
when another ref is struck first); each takes --view <view verb...> for a before/after.
Paint (a stroke of the session like the hands): paint textures | paint <texture> (--circle x,y,r | --polygon
x,y;x,y;... | --stroke x,y[,pressure];...) [--brush soft|hard|scatter] [--size u] [--softness f] [--strength f]
[--seed n] --why "<why>" | paint --erase (--circle|--polygon|--stroke) ... --why "<why>" (tools/places/look/paintverb.py).
undo; snapshot <name>; restore <name>; compare <a|now> <b|now> <view verb...>; reset; status; stop.
commit -m "<why>": the session into the place files as the agent's draft edits (never over an owner's row).
release <row id> [--space <space>] -m "<why>": give a row an agent's hand placed back to the draft stages.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time

from tools.places.look.scene import LOOK_OUT

SOCK = LOOK_OUT / "daemon.sock"
PIDF = LOOK_OUT / "daemon.pid"
BUSY = LOOK_OUT / "daemon.busy"   # the daemon's call in hand (daemon.note_busy)


RESET = (ConnectionResetError, BrokenPipeError)


def kill_daemon(grace: float = 5.0) -> str:
    """The daemon of PIDF killed with its process group (its browser and studio server share it: it starts in a
    session of its own), SIGTERM then SIGKILL after `grace` seconds; the pid and socket files removed. The way
    `look stop` ends a daemon busy on a verb that never returns."""
    import signal
    try:
        pid = int(PIDF.read_text())
    except (OSError, ValueError):
        pid = None
    what = "no daemon"
    if pid:
        try:
            pg = os.getpgid(pid)
        except OSError:
            pg = None
        if pg is not None and pg == pid:   # never another group (a reused pid in this shell's group)
            for sig, wait in ((signal.SIGTERM, grace), (signal.SIGKILL, 2.0)):
                try:
                    os.killpg(pg, sig)
                except OSError:
                    break
                t = time.time()
                while time.time() - t < wait:
                    try:
                        os.kill(pid, 0)
                    except OSError:
                        break
                    try:
                        os.waitpid(pid, os.WNOHANG)
                    except ChildProcessError:
                        pass
                    time.sleep(0.1)
                else:
                    continue
                break
            what = f"look daemon {pid} and its group"
    for f in (SOCK, PIDF):
        try:
            f.unlink()
        except OSError:
            pass
    return what


def _call_once(req: dict, timeout: float) -> dict:
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect(str(SOCK))
        s.sendall((json.dumps(req) + "\n").encode())
        buf = b""
        while not buf.endswith(b"\n"):
            chunk = s.recv(1 << 20)
            if not chunk:
                break
            buf += chunk
    finally:
        s.close()
    if not buf:
        raise ConnectionResetError("the look daemon closed the connection without an answer")
    return json.loads(buf)


def call(req: dict, timeout: float = 900.0) -> dict:
    """One request to the daemon; a connection reset (the daemon restarting under the call) is retried once."""
    try:
        out = _call_once(req, timeout)
    except RESET:
        if req.get("verb") in ("_ping", "_stop"):
            raise
        ensure()
        out = _call_once(req, timeout)
    if out.get("readmit"):   # a place larger than the daemon was admitted for: it left; started again for this place
        print(f"look: the daemon starts again for {req.get('place')}: {out.get('error')}", file=sys.stderr)
        FIRST_PLACE["place"] = req.get("place") or ""
        from tools.places.look.daemon import kind_of
        FIRST_PLACE["kind"] = kind_of(req.get("place") or "", req.get("verb") or "", req.get("args"))
        ensure()
        out = _call_once(req, timeout)
    return out


def busy_verdict(busy: dict | None, now: float) -> tuple[float, str | None]:
    """(seconds still worth waiting for a busy daemon, why it is hung or None). A daemon answers one request at a
    time: its call in hand has a deadline (its verb's watchdog limit and grace); past it, the daemon is hung."""
    if not busy:   # a daemon of code before the busy file: as long as any render's deadline
        from tools.places.look import watchdog
        return watchdog.DEFAULT_S + watchdog.GRACE_S, None
    left = float(busy.get("deadline", 0)) - now
    if left <= 0:
        return 0.0, (f"its call `{busy.get('verb')}` on {busy.get('place') or 'no place'} has run "
                     f"{now - float(busy.get('since', now)):.0f} s, past its deadline")
    return left, None


def _busy() -> dict | None:
    try:
        return json.loads(BUSY.read_text())
    except (OSError, ValueError):
        return None


def _replace(why: str) -> None:
    print(f"look: the daemon {PIDF.read_text().strip() if PIDF.exists() else ''} is hung ({why}); "
          f"replaced: {kill_daemon()} (its sessions are files: nothing is lost)", file=sys.stderr, flush=True)


def _alive() -> bool:
    try:
        os.kill(int(PIDF.read_text()), 0)
        return True
    except (OSError, ValueError):
        return False


FIRST_PLACE: dict = {}   # the place of the call that starts the daemon (call sets it)


def own_scope(systemd_up=None) -> list[str]:
    """The words that start the daemon in a systemd scope of its own: a call made inside a job_guard job (a transient
    unit) would otherwise put the daemon in the job's cgroup, and systemd ends the whole cgroup when the job's command
    returns, so every next call loaded the place again (2026-12-15). The scope runs the command in this process's
    environment and working folder; the daemon still leaves by itself when idle, and its admission is its own lock
    entry, held for its life. No systemd for this user: nothing (setsid alone, as before)."""
    import shutil
    if systemd_up is None:
        try:
            st = subprocess.run(["systemctl", "--user", "is-system-running"], capture_output=True, text=True,
                                timeout=5).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            st = ""
        systemd_up = st in ("running", "degraded", "starting", "initializing") and bool(shutil.which("systemd-run"))
    if os.environ.get("LOOK_NO_SCOPE") or not systemd_up:
        return []
    return ["systemd-run", "--user", "--scope", "--collect", "--quiet",
            f"--unit=look-daemon-{LOOK_OUT.name}-{os.getpid()}"]


def daemon_env(environ, first: dict, t0: float) -> dict:
    """The daemon's environment: the caller's, charged as the first place it opens, with no admission of the caller's.
    The daemon outlives its caller in a session of its own, so an admitted caller's ARGONIA_HEAVY_HELD (or world grant)
    would leave it and its studio and browser unbooked for their whole life (2026-12-20: a 1.6 GB daemon started from a
    `heavy` job read as outside the admission at every tick); it books its own entry instead."""
    env = {k: v for k, v in environ.items() if k not in ("ARGONIA_HEAVY_HELD", "ARGONIA_WORLD_GRANT")}
    return {**env, "ARGONIA_LOOK_PLACE": first.get("place", ""), "ARGONIA_LOOK_KIND": first.get("kind", ""),
            "ARGONIA_LOOK_ASKED_AT": str(t0)}


def ensure() -> float:
    """The daemon up; returns the seconds it took to start (0 when it was warm)."""
    try:
        call({"verb": "_ping", "place": "", "args": []}, 5)
        return 0.0
    except (OSError, ValueError):
        pass
    if SOCK.exists() and _alive():   # busy on a call: waited for until that call's deadline, then replaced
        left, why = busy_verdict(_busy(), time.time())
        if why is None:
            try:
                call({"verb": "_ping", "place": "", "args": []}, left)
                return 0.0
            except (OSError, ValueError):
                why = busy_verdict(_busy(), time.time())[1] or f"it did not answer a ping in {left:.0f} s"
        if why and _alive():
            _replace(why)
    for _ in range(200):   # a daemon on its way out finishes first
        if not PIDF.exists():
            break
        time.sleep(0.1)
    t0 = time.time()
    from tools.places.look import daemon as _daemon
    exp = _daemon.expected_start_s()
    print(f"look: the viewer starts ({FIRST_PLACE.get('kind') or FIRST_PLACE.get('place') or 'no place'}): "
          f"{'expect about %d s (median of the last starts)' % exp if exp else 'its first start here'}", file=sys.stderr, flush=True)
    _daemon.reap()   # what a deleted checkout left running (a studio on this checkout's port) goes first
    LOOK_OUT.mkdir(parents=True, exist_ok=True)
    log = open(LOOK_OUT / "daemon.log", "a")
    proc = subprocess.Popen(own_scope() + [sys.executable, "-m", "tools.places.look.daemon"], stdout=log, stderr=subprocess.STDOUT,
                            start_new_session=True, cwd=os.getcwd(),
                            env=daemon_env(os.environ, FIRST_PLACE, t0))
    # a daemon waiting its turn for memory (tools/places/heavy_lock.py) is waited for in the foreground as long as it
    # lives; only one that has died, or that never opens its socket in START_S once admitted, is a failure
    # the caller stopped while the daemon still waits for memory (a job_guard stop): the daemon, in a scope of its own,
    # would wait on with nobody to serve, so it goes with its caller until its socket is open
    import signal
    prev = signal.signal(signal.SIGTERM, lambda *_: (_kill_group(proc.pid), sys.exit(143)))
    try:
        return _wait_open(proc, t0)
    finally:
        signal.signal(signal.SIGTERM, prev)


def _kill_group(pid: int) -> None:
    import signal
    try:
        os.killpg(pid, signal.SIGTERM)
    except OSError:
        pass


def _wait_open(proc, t0: float) -> float:
    told = False
    while proc.poll() is None or (_alive() and not SOCK.exists()):
        if SOCK.exists():
            try:
                call({"verb": "_ping", "place": "", "args": []}, 5)
                return time.time() - t0
            except (OSError, ValueError):
                pass
        if not told and time.time() - t0 > 10:
            print("look: the daemon waits its turn for memory (python3 -m tools.places.heavy_lock status)",
                  file=sys.stderr)
            told = True
        time.sleep(0.5)
    if SOCK.exists():
        try:
            call({"verb": "_ping", "place": "", "args": []}, 5)
            return time.time() - t0
        except (OSError, ValueError):
            pass
    raise SystemExit(f"the look daemon did not start: see {LOOK_OUT / 'daemon.log'}")


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--world":   # any spot of the world with the stages' rows not yet in the world file
        from tools.places.look import worldview
        return worldview.main(argv[1:])
    if argv and argv[0] == "--source":   # a source place by itself, read-only (srcview.py)
        from tools.places.look import srcview
        return srcview.main(argv[1:])
    if argv and argv[0] == "truth":   # the audit of the tool itself: look truth [<place> --sample N]
        from tools.places.look import truth
        return truth.main(argv[1:])
    if argv and argv[0] == "tiles":   # every still cut into enlarged tiles to be read one by one (tiles.py)
        from tools.places.look import tiles
        return tiles.main(argv[1:])
    if argv and argv[0] == "materials":   # every placed piece's materials: what would draw black or plain, and why
        from tools.places.look import materials
        return materials.main(argv[1:])
    if len(argv) > 1 and argv[1] == "stills":   # many stills and one sheet of them (stills.py); each still is its own call
        from tools.places.look import stills
        return stills.main(argv[0], argv[2:])
    if argv and argv[0] == "undrawn":   # pieces the game draws and the studio draws as nothing (undrawn.py)
        from tools.places.look import undrawn
        got = undrawn.run(argv[1:] or undrawn.drafted())
        print(json.dumps(got, indent=1))
        return 1 if got["bases"] else 0
    if not argv or argv[0] in ("-h", "--help") or (len(argv) < 2 and argv[0] != "stop"):
        print(__doc__)
        return 0 if argv else 2
    if argv[0] == "stop":
        from tools.places.look import daemon
        for line in daemon.reap():   # daemons of checkouts that are gone
            print(f"stopped {line}")
        try:
            call({"verb": "_stop", "place": "", "args": []}, 10)
        except OSError:
            pass
        for _ in range(50):   # gone, browser and server with it
            if not PIDF.exists():
                break
            time.sleep(0.1)
        if PIDF.exists():   # busy on a long verb (it reads the next request only after it): its whole group goes
            print(f"stopped {kill_daemon()}")
        return 0
    place, verb, args = argv[0], argv[1], argv[2:]
    FIRST_PLACE["place"] = place
    from tools.places.look.daemon import kind_of
    FIRST_PLACE["kind"] = kind_of(place, verb, args)
    started = ensure()
    if verb == "versus":   # two places on one source, the same views on one sheet (look/versus.py)
        from tools.places.look import versus
        if not args:
            raise SystemExit("look <place> versus <other place>")
        out = versus.run(place, args[0], lambda p, v, a: call({"place": p, "verb": v, "args": a}, 900.0))
        print(json.dumps(out, indent=1))
        return 0
    t0 = time.time()
    long = 6 * 3600.0 if "--all" in args else 7200.0   # a survey of every unit: about a minute a sheet
    out = call({"place": place, "verb": verb, "args": args}, long if {"playwalk", "survey"} & {verb, *args[:2]} else 900.0)
    out["wall_s"] = round(time.time() - t0, 2)
    if "playwalk" in (verb, *args[:2]) and out.get("ok") and (out.get("lines") or out.get("plan")):   # the plan and each route, one line each
        print("\n".join(out.get("plan") or out["lines"]))
        print(json.dumps({k: v for k, v in out.items() if k not in ("lines", "plan", "trace")}, indent=1))
        return 0
    if verb == "measure" and out.get("ok"):   # the table as text
        print(out["text"], end="")
        return 0
    if verb == "survey" and out.get("ok"):   # one line per structure: its sheet and its failed tiles
        print("\n".join(out["lines"]) + f"\n({out['total_s']} s)")
        return 0
    if started:
        out["daemon_start_s"] = round(started, 1)
    print(json.dumps(out, indent=1))
    return 0 if out.get("ok") else 1
