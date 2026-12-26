"""A far-landscape run pinned to the world file the play machine holds (LOD_PINNED_WORLD in infra/gpu-box/lod.sh).

The preflight's "settled" check exists so the world file cannot change under the run. When main has moved on and the
LOD is made over the copy the machine holds, that is proven directly instead: the local world file's sha256 and the
machine's both begin with the pinned value (16 hex or more).

python -m tools.newworld.world.lodpin --want <sha> --local <esm> --machine <sha256 the machine printed>
-> one line, exit 0 when pinned, 1 with the reason otherwise.
python -m tools.newworld.world.lodpin --same --local <esm> --machine <sha>
-> exit 0 when the local file (the one a make or an edit is ordered over) is the machine's (the one its tools read).
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path


def pinned(want: str, local_sha: str, machine_sha: str) -> str | None:
    """None when both copies are the pinned file, else why not."""
    want = want.strip().lower()
    if len(want) < 16 or any(c not in "0123456789abcdef" for c in want):
        return f"LOD_PINNED_WORLD={want!r} is not a sha256 of 16 hex or more"
    for what, sha in (("the local world file", local_sha), ("the machine's world file", machine_sha)):
        if not sha.strip().lower().startswith(want):
            return f"{what} is {sha.strip().lower()[:16] or 'absent'}, not the pinned {want[:16]}"
    return None


def same(local_sha: str, machine_sha: str) -> str | None:
    """None when the game file here is the file the machine's tools read, else why not."""
    l, m = local_sha.strip().lower(), machine_sha.strip().lower()
    if m and l == m:
        return None
    return f"the edit or make here is over {l[:16]}, the machine's tools read {m[:16] or 'nothing'} (send it, or LOD_PLUGIN=<the machine's copy's plugin folder>)"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--want", default="")
    ap.add_argument("--same", action="store_true")
    ap.add_argument("--local", required=True)
    ap.add_argument("--machine", default="")
    a = ap.parse_args(argv)
    h = hashlib.sha256()
    with open(Path(a.local), "rb") as f:
        while chunk := f.read(1 << 22):
            h.update(chunk)
    if a.same:
        why = same(h.hexdigest(), a.machine)
        print("same: the world file here is the machine's" if why is None else f"not the same: {why}")
        return 0 if why is None else 1
    why = pinned(a.want, h.hexdigest(), a.machine)
    print(f"settled: pinned to the world file {a.want[:16]} (local and machine)" if why is None else f"not pinned: {why}")
    return 0 if why is None else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
