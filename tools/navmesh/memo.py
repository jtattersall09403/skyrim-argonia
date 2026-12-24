"""Per-cell memos of the navmesh check (checks.py, province.py): a cell's part of a check is a pure function of its
own navmesh record and the input rasters round it, so a check after a build that changed a few cells reads every other
cell's part from the last check's memo. Kept under <out>/check-memo/<name>.pkl, holding only the keys the last check
used (a cell whose inputs moved leaves no stale part behind). The key carries the code it was computed with: the
definitions the part runs and all they reach (`defs_key`, codekey.defs_code), never whole files, so an edit elsewhere
in the same files keeps every part. A memo kept under the older whole-file key (`code_key` of the same files, so of
this very code) is read under it once and written back under the new key (the rekey path)."""
from __future__ import annotations

import hashlib
import pickle
from pathlib import Path

HERE = Path(__file__).parent
# The last code keyed by whole files' bytes (stitch salt, placed rows, these memos). Its defs that make the cached
# bytes are the same as today's (proven by building cells with both and comparing bytes: staleness.md, navmesh), so a
# part kept under its whole-file key is taken and rekeyed. Never moved: a later cache is keyed by defs alone.
LEGACY_REV = "a6857d40e696ca467c71adffbb1ab0ab0a8edddf"


def legacy_bytes(name: str) -> bytes | None:
    """tools/navmesh/<name> as it stood at LEGACY_REV, or None where git or the revision is not at hand."""
    import subprocess
    try:
        return subprocess.run(["git", "show", f"{LEGACY_REV}:tools/navmesh/{name}"], cwd=HERE, capture_output=True,
                              check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


def same_code(cache: str, code: str) -> list[str]:
    """The older code digests of `cache` proven to make the same bytes as `code` (same-code.json: cache -> today's
    digest -> [older digests]). A row answers for one digest alone, so the next edit of that code voids it."""
    import json
    return json.loads((HERE / "same-code.json").read_text()).get(cache, {}).get(code, [])


def code_key(*names: str) -> bytes | None:
    """The older whole-file key of the named files as they stood at LEGACY_REV (None without them)."""
    h = hashlib.sha256()
    for n in names:
        b = legacy_bytes(n)
        if b is None:
            return None
        h.update(b)
    return h.digest()


def defs_key(*defs: tuple[str, str]) -> bytes:
    """The digest of the named definitions ((module, name), ...) and of everything they reach (codekey.defs_code)."""
    from tools.newworld import codekey
    h = hashlib.sha256(b"defs1")
    for mod, name in defs:
        h.update(f"{mod}:{name}={codekey.defs_code(mod, (name,))}".encode())
    return h.digest()


class Memo:
    def __init__(self, out: Path, name: str, code: bytes, legacy: bytes | None = None):
        self.path = Path(out) / "check-memo" / f"{name}.pkl"
        self.code = code
        try:
            self.old = pickle.loads(self.path.read_bytes())
        except (OSError, pickle.UnpicklingError, EOFError, ValueError):
            self.old = {}
        self.legacy = legacy        # the older whole-file key of the same code: its parts are taken (rekey)
        self.alt: dict = {}
        self.new: dict = {}
        self.hits = self.misses = 0

    def key(self, *parts, legacy_parts: tuple | None = None) -> bytes:
        h = hashlib.sha256(self.code)
        for p in parts:
            h.update(p if isinstance(p, (bytes, bytearray, memoryview)) else repr(p).encode())
        k = h.digest()
        if self.legacy is not None:
            g = hashlib.sha256(self.legacy)
            for p in (parts if legacy_parts is None else legacy_parts):
                g.update(p if isinstance(p, (bytes, bytearray, memoryview)) else repr(p).encode())
            self.alt[k] = g.digest()
        return k

    def get(self, key: bytes, fn):
        if key in self.old or self.alt.get(key) in self.old:
            self.hits += 1
            v = self.old[key] if key in self.old else self.old[self.alt[key]]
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
