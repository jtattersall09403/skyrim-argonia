"""With ARGONIA_IMPORT_LOG set, every Python process started with this folder on PYTHONPATH appends, at exit, the
repository's .py files it imported (one path a line, relative to ARGONIA_IMPORT_ROOT or the working directory).

A build step is then keyed by the code it really ran (infra/gpu-box/deploy_keys.sh `traced`), never by every file of
a folder: the scenes were made again on a change to the look daemon or the admission, which they never import.

With ARGONIA_READ_LOG set, every such process appends, as it goes, each file it opened for reading and each folder it
listed (real paths, one a line; a file it looked for and did not find among them): what a step really read, by
which tooling/steps.py keys its next run."""
import atexit
import os
import sys

_LOG = os.environ.get("ARGONIA_IMPORT_LOG")
if _LOG:
    def _write() -> None:
        root = os.path.abspath(os.environ.get("ARGONIA_IMPORT_ROOT") or os.getcwd())
        got = set()
        for m in list(sys.modules.values()):
            f = getattr(m, "__file__", None)
            if f and f.endswith(".py"):
                a = os.path.abspath(f)
                if a.startswith(root + os.sep):
                    got.add(os.path.relpath(a, root))
        try:
            with open(_LOG, "a") as h:
                h.write("".join(f"{p}\n" for p in sorted(got)))
        except OSError:
            pass
    atexit.register(_write)

_READS = os.environ.get("ARGONIA_READ_LOG")
if _READS:
    _seen: set = set()
    _fd: list = []

    def _hook(event: str, args: tuple) -> None:
        if event == "open":
            path, mode = args[0], args[1]
            if isinstance(path, int) or (isinstance(mode, str) and mode[:1] in "wax"):
                return
        elif event in ("os.listdir", "os.scandir", "glob.glob", "sqlite3.connect"):
            path = args[0] if args and args[0] is not None else "."
        else:
            return
        try:
            a = os.path.realpath(os.fsdecode(path))   # the file itself, whatever link it was opened through
        except (TypeError, ValueError):
            return
        if a in _seen or a == _READS:
            return
        _seen.add(a)
        # written as it is read, one whole line a write: a worker that ends without running its exit hooks (a pool's)
        # loses nothing, and lines of several processes never mix
        try:
            if not _fd or _fd[0][0] != os.getpid():
                _fd[:] = [(os.getpid(), os.open(_READS, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644))]
            os.write(_fd[0][1], (a + "\n").encode())
        except OSError:
            pass
    sys.addaudithook(_hook)
