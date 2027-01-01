"""Refuse at once, before any work, when the interpreter lacks the packages our tools import part-way through
(numpy, scipy): the system python started a newworld refresh that died half-way through writing the db tables
(2026-12-20, Giovesse). Imported by each tool package's __init__."""
import importlib.util
import sys

NEEDED = ("numpy", "scipy")
# the checks of a written record import neither, so a session with a bare clone runs them (prose_lint wants PyYAML)
LIGHT = tuple(f"tools.newworld.{m}" for m in ("place_record", "prose_lint", "place_names", "discovery", "region_rewrite",
                                                   "which_kit"))


def missing(names=NEEDED) -> list[str]:
    return [n for n in names if importlib.util.find_spec(n) is None]


def require(names=NEEDED) -> None:
    ran = sys.orig_argv
    if any(a == "-m" and b in LIGHT for a, b in zip(ran, ran[1:])):
        return
    gone = missing(names)
    if gone:
        sys.exit(f"{sys.executable} lacks {', '.join(gone)}: run with ~/.argonia/venv/bin/python")
