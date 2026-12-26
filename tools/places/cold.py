"""A long table read a few rows at a time: kept on disk, mapped into memory and looked up there, so that a run holds the
rows it asked for, and runs side by side share the pages of the one file.

A furnishing batch asks some hundreds of rows of the asset catalogue (56,604), of the list of the mods' loose files and
of the archives' lists, and held them whole, half of what it held between two rooms. `using()` says a program wants them
from disk; every other program reads them whole, as it goes over most of them.

A table's file goes by a key of what the table was made from (`opened`): made once, by the first run that
asks after a change. A row comes back as it was put in (pickle), the same object each time it is asked for."""
from __future__ import annotations

import hashlib
import mmap
import os
import pickle
import struct
import time
from bisect import bisect_left
from collections.abc import Callable, Mapping
from pathlib import Path

ROOT = Path(os.environ.get("PLACES_COLD") or Path.home() / ".argonia/cache/cold")
HEAD = struct.Struct("<8sQQ")       # magic, rows, where the rows' own bytes begin
MAGIC = b"coldmap1"
OLD = 2 * 3600                      # s: a table made anew takes away its earlier files no run opened for this long. Every lane's own
                                    # bases make a catalogue of its own, 34 MB: 62 in a day (25 December 2026)
_on = False


def using(on: bool = True) -> None:
    global _on
    _on = on


def used() -> bool:
    return _on


def _hash(key: str) -> int:
    return int.from_bytes(hashlib.blake2b(key.encode("utf-8", "surrogatepass"), digest_size=8).digest(), "little")


def write(f: Path, rows: dict) -> None:
    """The file: the keys' hashes in order; where each one's row lies; the rows' places in the order they were given; the rows."""
    items = sorted((_hash(k), n, k) for n, k in enumerate(rows))
    place = [0] * len(items)
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f"{f.name}.{os.getpid()}.tmp")
    n = len(items)
    data = HEAD.size + 8 * (3 * n + 1)
    with tmp.open("wb") as out:
        out.seek(data)
        at = [0]
        for i, (_, was, k) in enumerate(items):
            place[was] = i
            name = k.encode("utf-8", "surrogatepass")
            row = struct.pack("<I", len(name)) + name + pickle.dumps(rows[k], protocol=5)
            out.write(row)
            at.append(at[-1] + len(row))
        out.seek(0)
        out.write(HEAD.pack(MAGIC, n, data) + struct.pack(f"<{n}Q", *(h for h, _, _ in items)) + struct.pack(f"<{n + 1}Q", *at) + struct.pack(f"<{n}Q", *place))
    os.replace(tmp, f)


class Cold(Mapping):
    """The table of a file `write` made: read like the dict it was, in the same order."""

    def __init__(self, f: Path):
        with f.open("rb") as h:
            self._map = mmap.mmap(h.fileno(), 0, access=mmap.ACCESS_READ)
        magic, self._n, self._data = HEAD.unpack_from(self._map)
        if magic != MAGIC:
            raise ValueError(f"{f} is no table of ours")
        words = memoryview(self._map)[HEAD.size:self._data].cast("Q")
        self._hashes, self._at, self._order = words[:self._n], words[self._n:2 * self._n + 1], words[2 * self._n + 1:]
        self._asked: dict = {}

    def _row(self, i: int) -> tuple:
        """(the key's bytes, where its value begins, where it ends)."""
        a, b = self._data + self._at[i], self._data + self._at[i + 1]
        n = int.from_bytes(self._map[a:a + 4], "little")
        return self._map[a + 4:a + 4 + n], a + 4 + n, b

    def _find(self, key) -> tuple | None:
        if not isinstance(key, str):
            return None
        h, name = _hash(key), key.encode("utf-8", "surrogatepass")
        i = bisect_left(self._hashes, h)
        while i < self._n and self._hashes[i] == h:
            got, a, b = self._row(i)
            if got == name:
                return a, b
            i += 1
        return None

    def __getitem__(self, key):
        if key in self._asked:
            return self._asked[key]
        if (at := self._find(key)) is None:
            raise KeyError(key)
        got = self._asked[key] = pickle.loads(self._map[at[0]:at[1]])
        return got

    def __contains__(self, key) -> bool:
        return key in self._asked or self._find(key) is not None

    def __len__(self) -> int:
        return self._n

    def __iter__(self):
        for i in self._order:
            yield self._row(i)[0].decode("utf-8", "surrogatepass")

    def items(self):
        """Every row in order; what is only gone past is not held."""
        for i in self._order:
            name, a, b = self._row(i)
            key = name.decode("utf-8", "surrogatepass")
            yield key, self._asked[key] if key in self._asked else pickle.loads(self._map[a:b])

    def values(self):
        return (v for _, v in self.items())


def stat_of(*files: Path) -> list:
    """What a file is known by without reading it: its name, size and time. A worktree's link to the main tree's file is that file:
    each lane made a table of its own of the one catalogue."""
    out = []
    for f in map(Path, map(os.path.realpath, files)):
        try:
            st = f.stat()
            out.append((str(f), st.st_size, st.st_mtime_ns))
        except OSError:
            out.append((str(f), None, None))
    return out


def opened(name: str, made_from, make: Callable[[], dict]):
    """The table `make()` gives: whole, or from disk in a program that said `using()`. `made_from`: all that `make` reads,
    in words that change with it."""
    if not _on:
        return make()
    f = ROOT / f"{name}.{hashlib.sha1(repr(made_from).encode()).hexdigest()[:20]}.table"
    try:
        got = Cold(f)
        os.utime(f)                    # its last use
        return got
    except (OSError, ValueError):
        pass
    rows = make()
    try:
        write(f, rows)
        for old in ROOT.glob(f"{name}.*"):
            if old != f and time.time() - old.stat().st_mtime > OLD:
                old.unlink(missing_ok=True)
        return Cold(f)
    except (OSError, ValueError):       # no room on the disk, or another run took an old file away first
        return rows
