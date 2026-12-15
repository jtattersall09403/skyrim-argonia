"""Installed into the machine's venv as argonia_scratch_guard (tooling/heavy_install.sh), loaded at every start of
its python by a .pth line. A script run from a lane's scratch folder (~/.argonia/scratch/<lane>/) outside the
admission is watched: once it holds more than 0.5 GB it says so once, loudly, on stderr, with the command to use
(`~/.argonia/bin/heavy <command>`), and writes a line to ~/.argonia/state/heavy-bypass.log, which the tick reads
beside its bypass reading (tooling/machine_memory.py). Anything else, and anything run through heavy, is untouched."""
import os
import sys

_SCRATCH = os.path.expanduser("~/.argonia/scratch") + "/"


def _start() -> None:
    if os.environ.get("ARGONIA_HEAVY_HELD") == "1" or os.environ.get("ARGONIA_WORLD_GRANT"):
        return
    here = os.getcwd() + "/"
    prog = os.path.abspath(sys.argv[0]) if sys.argv and sys.argv[0] else ""
    if not (here.startswith(_SCRATCH) or prog.startswith(_SCRATCH)):
        return
    import threading
    import time

    def watch() -> None:
        page = os.sysconf("SC_PAGE_SIZE")
        while True:
            time.sleep(5)
            try:
                with open("/proc/self/statm") as f:
                    rss = int(f.read().split()[1]) * page
            except (OSError, ValueError):
                return
            if rss > 0.5 * 2**30:
                line = (f"{time.strftime('%Y-%m-%dT%H:%M:%S')} pid {os.getpid()} {rss / 2**30:.1f} GB outside the "
                        f"admission in {here.rstrip('/')}: {' '.join(sys.argv)[:160]}")
                print(f"\nscratch guard: this script holds {rss / 2**30:.1f} GB outside the machine's admission; run "
                      f"it as `~/.argonia/bin/heavy {os.path.basename(sys.executable)} {' '.join(sys.argv)}`\n",
                      file=sys.stderr, flush=True)
                try:
                    with open(os.path.expanduser("~/.argonia/state/heavy-bypass.log"), "a") as h:
                        h.write(line + "\n")
                except OSError:
                    pass
                return

    threading.Thread(target=watch, daemon=True, name="argonia-scratch-guard").start()


try:
    _start()
except Exception:   # noqa: BLE001 - a guard never stops the script it watches
    pass
