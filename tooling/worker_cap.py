"""Installed into every venv whose jobs the machine's admission runs, as argonia_worker_cap (tooling/heavy_install.sh),
loaded at each start of its python by a .pth line: a job's process pool opens as many workers as the machine had cores
free when the job was admitted (ARGONIA_WORKERS, tools/places/heavy_lock.py), whatever number its code asks for, and one
when none was. A pool's results come back in the order they were asked for, so its output is the same."""
import os


def workers(asked):
    """The workers a pool opens: what it asks for (None: one a core), never more than ARGONIA_WORKERS."""
    try:
        free = int(os.environ["ARGONIA_WORKERS"])
    except (KeyError, ValueError):
        return asked
    return max(1, min(asked or os.cpu_count() or 1, free))


def cap() -> None:
    """Every process pool this python opens from now on asks workers() first."""
    from concurrent.futures import process
    from multiprocessing import pool
    for cls, name in ((process.ProcessPoolExecutor, "max_workers"), (pool.Pool, "processes")):
        made = cls.__init__
        if getattr(made, "capped", False):
            continue

        def init(self, asked=None, *a, _made=made, _name=name, **k):
            _made(self, workers(k.pop(_name, asked)), *a, **k)
        init.capped = True
        cls.__init__ = init


if os.environ.get("ARGONIA_WORKERS"):
    try:
        cap()
    except Exception:   # noqa: BLE001 - a cap never stops the job it caps
        pass
