"""The files an earlier step of the map's extraction made, found under out/newworld or, in a clone that has none, in their
small committed copies (tools/cloud_inputs.py map)."""
from __future__ import annotations

import sys
from pathlib import Path

from tools.newworld import frame as f

SMALL = f.REPO / "tools" / "cloud_data" / "map"
_SAID: set[Path] = set()


def made(name: str) -> Path:
    """The file `name` (its path under out/newworld) that an earlier step made: this machine's own under OUT wherever
    it is there, else the small committed copy, with one line on stderr that says so. With neither, the command stops
    and says which file is missing."""
    own, small = f.OUT / name, SMALL / name
    if own.exists():
        return own
    if not small.exists():
        raise SystemExit(f"{own} is missing, and there is no small copy of it at {small}: the step that makes it has "
                         "not run here (`python -m tools.cloud_inputs map` writes the small copies on the build machine)")
    if small not in _SAID:
        _SAID.add(small)
        print(f"{own} is not here: read the small copy {small}", file=sys.stderr)
    return small
