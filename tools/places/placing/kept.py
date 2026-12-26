"""What is measured of a held piece, kept on disk from one run to the next: its shape, its boards, its row of the shape
table. A kept answer goes by what it was made from: the model's own source and converter, the piece's catalogue row, and
the code that measures. A thing made from anything else is measured anew, and one whose source cannot be told is not kept."""
from __future__ import annotations

import ast
import contextlib
import functools
import hashlib
import json
import os
import pickle
import time
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent


@functools.lru_cache(maxsize=None)
def _code(names: tuple) -> str:
    """`lay.py`: the whole file. `lay.py:boards`: that one definition, with what of the file it uses."""
    h = hashlib.sha1()
    for n in names:
        f, _, one = n.partition(":")
        h.update(_used(f, one).encode() if one else (HERE / f).read_bytes())
    return h.hexdigest()


def _used(name: str, one: str) -> str:
    """The syntax of a definition of one of our files and of every other of that file it uses, in turn."""
    top: dict = {}
    for node in ast.parse((HERE / name).read_text()).body:
        for t in [node] if hasattr(node, "name") else node.targets if isinstance(node, ast.Assign) else ():
            top.setdefault(getattr(t, "name", None) or getattr(t, "id", ""), []).append(node)
    taken, todo = {}, [one]
    if one not in top:
        raise KeyError(f"{name} has no {one}")
    while todo:
        n = todo.pop()
        if n in top and n not in taken:
            taken[n] = "".join(ast.dump(q) for q in top[n])
            todo += [q.id for t in top[n] for q in ast.walk(t) if isinstance(q, ast.Name)]
    return "".join(taken[n] for n in sorted(taken))


def _file(kind: str, base: str, asked, code: tuple) -> Path | None:
    from tools.places import shape
    from tools.places.draft_bundle import catalogue
    row = catalogue().get(base)
    made = shape._made_from(str(row.get("model") or "").lower()) if row and row.get("model") else None
    if not made:
        return None
    key = hashlib.sha1(repr((kind, base, asked, sorted((k, repr(v)) for k, v in row.items()), made, _code(code))).encode()).hexdigest()
    return shape.cache_dir() / "placing" / key[:2] / f"{key}.{kind}"


def kept(kind: str, base: str, asked, code: tuple, make):
    """`make()`, or what it gave the last time it was asked the same of the same model."""
    f = _file(kind, base, asked, code)
    if f is None:
        return make()
    try:
        return pickle.loads(f.read_bytes())
    except (OSError, EOFError, pickle.UnpicklingError, AttributeError):
        pass
    got = make()
    _write(f, pickle.dumps(got, protocol=5))
    return got


def _write(f: Path, said: bytes) -> None:
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f"{f.name}.{os.getpid()}.tmp")
    tmp.write_bytes(said)
    os.replace(tmp, f)


_SWEPT: set = set()
OLD = 14 * 86400        # s: what is read of a room's shell is let go this long after it was last asked for


def of_shell(kind: str, asked: tuple, code: tuple, make):
    """`make()`, or what it gave the last time it was asked of the same triangles and points: a room placed ten times while it is
    furnished has one shell. `asked`: arrays, or what json says of itself."""
    h = hashlib.sha1(_code(code).encode())
    for a in asked:
        if isinstance(a, np.ndarray):
            h.update(repr((a.shape, a.dtype.str)).encode())
            h.update(np.ascontiguousarray(a).data)
        else:
            h.update(json.dumps(a, sort_keys=True, default=float).encode())
    d = Path(os.environ.get("PLACING_CACHE") or Path.home() / ".argonia/cache/placing") / "shell"
    f = d / f"{h.hexdigest()}.{kind}"
    try:
        got = pickle.loads(zlib.decompress(f.read_bytes()))
        os.utime(f)
        return got
    except (OSError, EOFError, pickle.UnpicklingError, AttributeError, zlib.error):
        pass
    got = make()
    _write(f, zlib.compress(pickle.dumps(got, protocol=5), 1))
    if d not in _SWEPT:         # once a process: the folder has thousands, and a new room writes some hundred
        _SWEPT.add(d)
        for q in d.iterdir():
            with contextlib.suppress(OSError):
                if time.time() - q.stat().st_mtime > OLD:
                    q.unlink()
    return got
