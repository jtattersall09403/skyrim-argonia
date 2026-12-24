"""What is measured of a held piece, kept on disk from one run to the next: its shape, its boards, its row of the shape
table. A kept answer goes by what it was made from: the model's own source and converter, the piece's catalogue row, and
the code that measures. A thing made from anything else is measured anew, and one whose source cannot be told is not kept."""
from __future__ import annotations

import functools
import hashlib
import os
import pickle
from pathlib import Path

HERE = Path(__file__).parent


@functools.lru_cache(maxsize=None)
def _code(names: tuple) -> str:
    h = hashlib.sha1()
    for n in names:
        h.update((HERE / n).read_bytes())
    return h.hexdigest()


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
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_name(f"{f.name}.{os.getpid()}.tmp")
    tmp.write_bytes(pickle.dumps(got, protocol=5))
    os.replace(tmp, f)
    return got
