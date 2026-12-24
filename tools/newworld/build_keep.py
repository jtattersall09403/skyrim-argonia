"""The slow measured parts of the database build, each kept under the content of only what it reads.

    kept(name, reads, make)     -> make()'s value (plain JSON), or the value kept when these very reads made it
    code("tools.x.y", "fn"...)  -> the digest of the code those functions run, a part of `reads`

`reads` is everything the value is worked out from: a file's bytes (`Path`), any plain value, the code. A kept value is
one file a key under ~/.argonia/cache/build-db/<name>/, shared by every worktree, written whole beside and moved in; the
least lately used past KEEP go. Only a part that takes longer to work out than to read back is kept: the rest of the
build is worked out every time (docs/design/staleness.md).
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Callable

KEEP = 600     # values a name: a route's is about 40 bytes, the cells' shares 0.2 MB


def folder() -> Path:
    return Path(os.environ.get("ARGONIA_BUILD_KEEP") or Path.home() / ".argonia/cache/build-db")


@functools.lru_cache(maxsize=None)
def code(module: str, *names: str) -> str:
    from tools.newworld import codekey
    return codekey.defs_code(module, names)


@functools.lru_cache(maxsize=None)
def version(package: str) -> str:
    """An installed library's version: a part of what a value measured with it is worked out from."""
    from importlib.metadata import version as v
    return f"{package} {v(package)}"


def key(reads: list) -> str:
    h = hashlib.sha256()
    for r in reads:
        b = r.read_bytes() if isinstance(r, Path) else json.dumps(r, sort_keys=True).encode()
        h.update(f"{type(r).__name__} {len(b)}\0".encode() + b)
    return h.hexdigest()[:32]


def kept(name: str, reads: list, make: Callable[[], Any], keep: int = KEEP) -> Any:
    p = folder() / name / f"{key(reads)}.json"
    try:
        got = json.loads(p.read_text())
        os.utime(p)
        return got
    except (OSError, ValueError):
        pass
    got = make()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f"{p.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(got))
    os.replace(tmp, p)
    for old in sorted(p.parent.glob("*.json"), key=lambda q: q.stat().st_mtime, reverse=True)[keep:]:
        old.unlink(missing_ok=True)
    return json.loads(json.dumps(got))      # the same value whether made now or read back
