"""With ARGONIA_IMPORT_LOG set, every Python process started with this folder on PYTHONPATH appends, at exit, the
repository's .py files it imported (one path a line, relative to ARGONIA_IMPORT_ROOT or the working directory).

A build step is then keyed by the code it really ran (infra/gpu-box/deploy_keys.sh `traced`), never by every file of
a folder: the scenes were made again on a change to the look daemon or the admission, which they never import."""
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
