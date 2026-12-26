"""Installed into the machine's venv as argonia_scratch_guard (tooling/heavy_install.sh), loaded at every start of
its python by a .pth line: no script of a lane runs unknown to the machine's admission (tools/places/heavy_lock.py).

- A script of a lane's folders (FOLDERS: ~/.argonia/scratch, ~/.argonia/state, the session scratchpad) is admitted before
  its first line runs, and so is one that lies anywhere else once a run of it has taken over 0.5 GB or a core-minute (a file a test wrote apart). The
  admission lets a light one, or one nothing has measured, start as soon as memory holds it, and measures the run.
- It is admitted in its own process: its pid, its input and what stops it stay its own. What it starts asks for itself.
- A module of ours (`python -m tools.places.stock.rules`, `-m tools.places reach`) and a pytest run come in the same way, once a
  run of that step has taken so much; one whose own code asks the admission (SPEAKS) is left to ask.
- The same script on the same arguments never runs twice at once: the second starts when the first has ended.
- Any other python started from a lane's folder (inline code, a module not measured yet) is watched, and once it holds more than 0.5 GB
  outside the admission it is booked and told so (heavy_lock.catch); every other python of the machine is caught by the
  jobs that run and wait."""
import os
import re
import sys

_HOME = os.path.expanduser("~")
FOLDERS = re.compile(rf"(?:{re.escape(_HOME)}/\.argonia/(?:scratch|state)|/tmp/claude-\d+/.+/scratchpad)/")
# what a landing and a job's start run and wait on, by script and verb: 0.05 to 0.13 GB each, a tidy ends at its own budget.
# A script is judged by every run of its name, so another verb of it (`pages.py owed`, seven minutes of processor) had them
# queued ten minutes a step (2026-12-25)
STEPS = {("pages.py", "owe"), ("tidy.py", "tidy"), ("tidy.py", "remove"), ("tidy.py", "landed"),
         ("projection.py", "--gap")}
ASKS = ("draft", "rest", "layout", "build", "built", "verify", "search")      # the verbs tools/places/__main__.py admits, or whose steps ask one by one
SPEAKS = re.compile(rb"""heavy_lock|heavy_main|ARGONIA_HEAVY|bin"? ?/ ?"?heavy["']""")      # code that asks, or sends its steps through `heavy`
PYTEST_GB = 0.7                  # three in four of the 128 pytest runs measured by 26 December 2026 held no more; charged so until its own set is measured
ADMISSION = "heavy_lock.py"      # the admission's own program: it asks for the command it runs, never for itself
_OVER = 0.5 * 2**30
_EVERY = float(os.environ.get("ARGONIA_GUARD_EVERY", "3"))


def _lib():
    """The installed admission as a module (never the checkout's), or None."""
    import importlib.util
    f = os.path.join(os.environ.get("ARGONIA_HEAVY_LIB") or _HOME + "/.argonia/lib/heavy_lock", "heavy_lock.py")
    if not os.path.isfile(f):
        return None
    spec = importlib.util.spec_from_file_location("argonia_guard_heavy_lock", f)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m if hasattr(m, "catch") else None


def _command() -> list:
    return list(getattr(sys, "orig_argv", None) or [sys.executable, *sys.argv])


def _script(argv: list) -> str:
    """The script a command runs, whole path, or '' (inline code, a module, a tool of the venv's own)."""
    value = False
    for x in argv[1:]:
        if value:                       # the value of -X or -W
            value = False
        elif x in ("-c", "-m", "-"):
            return ""
        elif x in ("-X", "-W"):
            value = True
        elif not x.startswith("-"):
            p = os.path.abspath(x)
            return p if p.endswith(".py") and not p.startswith(sys.prefix + "/") else ""
    return ""


def _module(argv: list) -> list:
    """The module a command runs and its words, where it is a module of ours that does not ask the admission itself, or
    pytest; else []. A place verb (`-m tools.places reach`) is judged by the verb's own file."""
    at = next((i for i, x in enumerate(argv) if x == "-m"), None)
    if at is None or at + 1 >= len(argv) or any(not x.startswith("-") for x in argv[1:at]):
        return []
    name, rest = argv[at + 1], argv[at + 2:]
    if name == "pytest":
        return [name, *rest]
    if not name.startswith("tools."):
        return []
    if name == "tools.places":
        if not rest or rest[0].replace("-", "_") in ASKS:
            return []
        name += "." + rest[0].replace("-", "_")
    f = os.path.join(os.getcwd(), *name.split("."))
    files = [x for x in (f + ".py", f + "/__main__.py", f + "/__init__.py") if os.path.isfile(x)]
    for x in files:
        with open(x, "rb") as h:
            if SPEAKS.search(h.read()):
                return []
    return argv[at + 1:] if files else []


def _step(script: str, argv: list) -> bool:
    """Whether the command is one of STEPS, of any checkout's tooling folder."""
    at = next((i for i, x in enumerate(argv) if i and os.path.abspath(x) == script), None)
    folder, name = os.path.split(script)
    return at is not None and os.path.basename(folder) == "tooling" and (name, (argv[at + 1:] or [""])[0]) in STEPS


def _named(script: str) -> bool:
    """Whether the admission's record speaks of a script of this name at all: read as bytes, for every start asks."""
    d = os.environ.get("ARGONIA_PLACES_LOCK_FILE")
    d = os.path.splitext(d)[0] + ".pool" if d else _HOME + "/.argonia/locks/heavy"
    try:
        with open(d + "/estimates.json", "rb") as f:
            return os.path.basename(script).encode() in f.read()
    except OSError:
        return False


class _OnlyWaits:
    """Stands for a stream while a script is admitted: a line that says it waits goes to its own errors, no other."""

    def __init__(self, to):
        self.to = to

    def write(self, s):
        if "waiting:" in s or "never" in s:
            self.to.write(s.rstrip("\n") + "\n")
        return len(s)

    def flush(self):
        self.to.flush()


def _admit(lib, kind: str, call: str, world: str, declared=None) -> None:
    """This process admitted for its whole life; its run is measured when it ends."""
    import atexit
    import contextlib
    job = lib.heavy_lock(kind, world=world, call=call, stray=True, declared_gb=declared)
    quiet = _OnlyWaits(sys.stderr)
    with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        job.__enter__()
    me = os.getpid()

    def end():
        if os.getpid() == me:           # never a forked child's end
            with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
                job.__exit__(None, None, None)
    atexit.register(end)


def _start() -> None:
    if os.environ.get("ARGONIA_HEAVY_HELD") == "1" or os.environ.get("ARGONIA_WORLD_GRANT"):
        return
    here = os.getcwd() + "/"
    argv = _command()
    script = _script(argv)
    if script and (_step(script, argv) or os.path.basename(script) == ADMISSION):
        return
    ours = bool(FOLDERS.match(script))
    if not ours and "/pytest-of-" in script and not script.startswith(_HOME + "/"):
        return                          # a file a test wrote is the test run's own: its name (`build.py`) says nothing of it
    if script and (ours or _named(script)) and (lib := _lib()) is not None and hasattr(lib, "for_admission"):
        full = [argv[0], *[script if os.path.abspath(x) == script else x for x in argv[1:]]]
        d, kind = lib.lock_dir(), lib.command_kind(full)
        up = set(lib.ancestors(os.getpid()))
        inside = any(e["pid"] in up and not e.get("booked") for _, e in lib._entries(d, "running"))
        if not inside and (ours or lib.for_admission(d, kind)):
            # one that has held over half a gigabyte is a job that may read the world, as `heavy` runs it
            _admit(lib, kind, lib.call_of(full, here), "read" if (lib.estimate(d, kind) or 0) > _OVER else "none")
            return
    if (words := _module(argv)) and (words[0] == "pytest" or _named(words[0].rsplit(".", 1)[-1])) and (lib := _lib()) is not None \
            and hasattr(lib, "leaving"):
        tests = words[0] == "pytest"
        d, kind = lib.lock_dir(), lib.command_kind(argv)
        up = set(lib.ancestors(os.getpid()))
        if not any(e["pid"] in up and not e.get("booked") for _, e in lib._entries(d, "running")) and (tests or lib.for_admission(d, kind)):
            _admit(lib, kind, lib.call_of(argv, here), "none" if tests else "read", PYTEST_GB if tests else None)
            return
    if not (ours or FOLDERS.match(here)):
        return
    import threading
    import time

    def watch() -> None:
        page = os.sysconf("SC_PAGE_SIZE")
        while True:
            time.sleep(_EVERY)
            try:
                with open("/proc/self/statm") as f:
                    rss = int(f.read().split()[1]) * page
            except (OSError, ValueError):
                return
            if rss > _OVER:
                break
        lib = _lib()
        if lib is None:
            return
        lib.catch(lib.lock_dir(), [{"pid": os.getpid(), "argv": argv, "cwd": here.rstrip("/"), "rss": rss}])

    threading.Thread(target=watch, daemon=True, name="argonia-scratch-guard").start()


try:
    _start()
except Exception:   # noqa: BLE001 - a guard never stops the script it watches
    pass
