"""Per-cell memos of the navmesh check (checks.py, province.py): a cell's part of a check is a pure function of its
own navmesh record and the input rasters round it, so a check after a build that changed a few cells reads every other
cell's part from the last check's memo. Kept under <out>/check-memo/<name>.pkl, holding only the keys the last check
used (a cell whose inputs moved leaves no stale part behind). The key carries the code it was computed with."""
from __future__ import annotations

import hashlib
import pickle
from pathlib import Path

HERE = Path(__file__).parent


def code_key(*names: str) -> bytes:
    h = hashlib.sha256()
    for n in names:
        h.update((HERE / n).read_bytes())
    return h.digest()


class Memo:
    def __init__(self, out: Path, name: str, code: bytes):
        self.path = Path(out) / "check-memo" / f"{name}.pkl"
        self.code = code
        try:
            self.old = pickle.loads(self.path.read_bytes())
        except (OSError, pickle.UnpicklingError, EOFError, ValueError):
            self.old = {}
        self.new: dict = {}
        self.hits = self.misses = 0

    def key(self, *parts) -> bytes:
        h = hashlib.sha256(self.code)
        for p in parts:
            h.update(p if isinstance(p, (bytes, bytearray, memoryview)) else repr(p).encode())
        return h.digest()

    def get(self, key: bytes, fn):
        if key in self.old:
            self.hits += 1
            v = self.old[key]
        else:
            self.misses += 1
            v = fn()
        self.new[key] = v
        return v

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_bytes(pickle.dumps(self.new, protocol=pickle.HIGHEST_PROTOCOL))
        tmp.replace(self.path)
