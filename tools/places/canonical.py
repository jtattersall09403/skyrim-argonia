"""Write a place's files in the contract's canonical order and text (the studio's load then write), in place.

    python -m tools.places.canonical <place_id> ...      rewrites what differs; prints each file it changed

The draft check's round trip (tools/places/draft/check.py round_trip) refuses a place whose files are not so;
the lane check (tooling/land_gate.py) runs this on every place a lane changes and asks for the reordered files to be
committed, so a landing never fails on order alone.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from tools.places import edits
from tools.places.draft import io


def canonicalise(place_id: str, places: Path = io.PLACES) -> list[str]:
    pdir = places / place_id
    if not (pdir / "place.json").is_file():   # never a place made from a mistyped name or a flag (`--help`)
        raise SystemExit(f"canonical: no place {place_id!r} (no {pdir / 'place.json'})")
    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp) / "places" / place_id
        edits.write_place(td, edits.load_place(pdir))
        changed = []
        for f in sorted(td.rglob("*")):
            if not f.is_file():
                continue
            dst = pdir / f.relative_to(td)
            if not dst.exists() or dst.read_bytes() != f.read_bytes():
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(f.read_bytes())
                changed.append(str(dst.relative_to(places.parent.parent)) if dst.is_relative_to(places.parent.parent) else str(dst))
    return changed


def main(argv: list[str]) -> int:
    for pid in argv:
        for f in canonicalise(pid):
            print(f)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
