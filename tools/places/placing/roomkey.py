"""What a room's run left, against the place files as they stand:

    laid(place, room)            -> the rows of ours that stand in it now, each by what it is and where
    rows(place, room)            -> all that stands in it now, as one name
    stands(place, room, out)     -> whether what the last run left in `out` is still true of the place files

The run's measure is processor seconds a room, in each room's `taken.json` (`parts`): one far over the others is asked why.
"""
from __future__ import annotations

import functools
import hashlib
import json
from pathlib import Path


def _sha(*said) -> str:
    h = hashlib.sha1()
    for s in said:
        h.update(s if isinstance(s, bytes) else json.dumps(s, sort_keys=True, default=str).encode())
        h.update(b"\0")
    return h.hexdigest()


@functools.lru_cache(maxsize=None)
def _file(f: Path, _size: int, _at: int) -> str:
    return _sha(f.read_bytes())


def _of(f: Path) -> str:
    return _file(f, f.stat().st_size, f.stat().st_mtime_ns) if f.exists() else "-"


def _refs(place: str, room: str) -> list:
    from .household import ROOT
    f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []


def _row(r: dict) -> str:
    return _sha([r.get(k) for k in ("id", "base", "pos", "rot", "scale")])[:12]


def laid(place: str, room: str) -> list:
    return sorted(_row(r) for r in _refs(place, room) if r.get("layout") == room)


def rows(place: str, room: str) -> str:
    """All that stands in it now, by its file: a figure taken of the room is true while this is the same."""
    from .household import ROOT
    f = ROOT / "newworld/places" / place / "spaces" / room / "refs.jsonl"
    return hashlib.sha1(f.read_bytes()).hexdigest()[:16] if f.exists() else "-"


def stands(place: str, room: str, last: dict, out: Path) -> bool:
    """A room not written yet is written by its strokes only onto the rows they were made against; one written has most of its
    rows standing (a hand may have moved some since: they are left as it put them)."""
    f = out / "laid.json"
    if not (out / "taken.json").exists():
        return False
    if not f.exists():
        return True         # placed before this was told
    was, now = json.loads(f.read_text()), laid(place, room)
    return 2 * len(set(was) & set(now)) >= len(was) if last.get("written") else was == now
