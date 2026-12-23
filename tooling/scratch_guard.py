"""Installed into the machine's venv as argonia_scratch_guard (tooling/heavy_install.sh), loaded at every start of
its python by a .pth line: no script of a lane's scratch
holds more than 0.5 GB unknown to the machine's admission.

- A script of a lane's scratch folder (~/.argonia/scratch/<lane>/) whose kind has been measured over 0.5 GB before
  starts again as `~/.argonia/bin/heavy <the same command>`: it waits its turn like any heavy job.
- Any other python started from there is watched, and once it holds more than 0.5 GB outside the admission it is booked
  and told so by the admission itself (heavy_lock.catch), whether or not a job of the admission is there to look; every
  other python of the machine is caught by the jobs that run and wait."""
import os
import sys

_HOME = os.path.expanduser("~")
_SCRATCH = _HOME + "/.argonia/scratch/"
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
    """The scratch script a command runs, or ''."""
    for x in argv[1:]:
        if x == "-c" or x == "-m" or x == "-":
            return ""
        if not x.startswith("-"):
            p = os.path.abspath(x)
            return p if p.startswith(_SCRATCH) else ""
    return ""


def _start() -> None:
    if os.environ.get("ARGONIA_HEAVY_HELD") == "1" or os.environ.get("ARGONIA_WORLD_GRANT"):
        return
    here = os.getcwd() + "/"
    argv = _command()
    script = _script(argv)
    if not (script or here.startswith(_SCRATCH)):
        return
    front = _HOME + "/.argonia/bin/heavy"
    if script and os.path.isfile(front) and (lib := _lib()) is not None:
        full = [argv[0], *[os.path.abspath(x) if os.path.abspath(x) == script else x for x in argv[1:]]]
        d = lib.lock_dir()
        inside = {e["pid"] for _, e in lib._entries(d, "running")} & set(lib.ancestors(os.getpid()))
        if not inside and (lib.estimate(d, lib.command_kind(full)) or 0) > _OVER:
            print(f"scratch guard: {os.path.basename(script)} has held over 0.5 GB before: run inside the admission",
                  file=sys.stderr, flush=True)
            exe = sys.executable
            os.execv(exe, [exe, front, exe, *full[1:]])     # the front's own start is not a scratch script: no loop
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
