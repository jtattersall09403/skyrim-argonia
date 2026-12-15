#!/usr/bin/env python3
"""Whether a set of checked game files still holds every file it checked: each copied file's hash, and each file
hashed in place (the world file) still the one the checks read. The one test of it, used by the copy itself
(infra/gpu-box/deploy_keys.sh seal_verify), by the shared test before it calls a commit ready again without a pass,
and by the play machine's update before it sends the world file.

    python3 tooling/seal_whole.py <checked game files folder>    0 whole; 1, each file that moved said on stderr

SEAL_SKIP=<prefix> leaves out the files a machine step of this update remade (the bake's faces).
SEAL_QUICK=<cache file>: a file whose size, time and inode are as when it was last read takes the sum kept then
(tooling/sums.py), so asking again whether main's mark still stands reads nothing (the shared test at every
landing; 0.9 GB read each time before). The update itself never sets it: what is sent is read whole.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path


_KEPT = None


def _h(p: Path) -> str:
    if not p.is_file():
        return "missing"
    if _KEPT is not None:
        return _KEPT.sum(str(p))
    d = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def moved(seal: Path, skip: str = "\0") -> list[str]:
    """Each file of the checked game files that is no longer the file checked; empty when whole."""
    try:
        m = json.loads((seal / "manifest.json").read_text())
    except (OSError, ValueError):
        return [f"{seal}: no manifest (not a whole set of checked game files)"]
    bad = [r for r, s in m.get("files", {}).items() if not r.startswith(skip) and _h(seal / r) != s]
    bad += [f"{n} ({o['path']})" for n, o in m.get("outside", {}).items() if _h(Path(o["path"])) != o["sha256"]]
    return [f"checked game files {m.get('key', seal.name)}: {b} is not the file checked" for b in bad]


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    global _KEPT
    if os.environ.get("SEAL_QUICK"):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import sums
        _KEPT = sums.Kept(Path(os.environ["SEAL_QUICK"]))
    bad = moved(Path(argv[0]), os.environ.get("SEAL_SKIP") or "\0")
    if _KEPT is not None:
        _KEPT.save()
    for b in bad:
        print(b, file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
