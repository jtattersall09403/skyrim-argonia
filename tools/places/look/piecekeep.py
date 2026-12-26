"""A piece's grounding, kept on disk and keyed by exactly what it read, so a draft check re-tests only what a change touched.

A piece's grounding (look/geom.grounding: its clearance over the ground, what it rests on, what its feet are held by,
what it hangs from, the wall it is set in) reads the piece itself (its row and its model's mesh), the pieces the box
queries return for it (each one's row and mesh), and the ground under it. The kept result's key is all of these, by
content:
  - the code of geom.py and shape.py;
  - the piece's row and its model's converted mesh key;
  - the query boxes (its posed box and lowest point, its feet, its hang point: a piece that grows or turns asks again);
  - every candidate the queries return, by id, row and mesh key;
  - the ground heights and water of every landscape cell under the piece's box (a land patch under an unchanged piece
    re-tests it).
The chain of resting (grounded through what holds it) is never kept: it is worked out whole on every run from the kept
parts. A pose's box, feet and hang point are kept too, by mesh key and pose, so a kept piece is never posed at all.

Under ~/.argonia/state/draft-pieces/<code>/ (ARGONIA_DRAFT_PIECES overrides); on only inside `kept()` (the draft
check and the built footing check); ARGONIA_DRAFT_NOCACHE=1 turns it off.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np

ON = [False]
_CODE: list = []
_MK: dict = {}


def root() -> Path:
    return Path(os.environ.get("ARGONIA_DRAFT_PIECES") or Path.home() / ".argonia" / "state" / "draft-pieces")


@contextmanager
def kept():
    """Grounding kept per piece while inside (unless ARGONIA_DRAFT_NOCACHE=1)."""
    was = ON[0]
    ON[0] = os.environ.get("ARGONIA_DRAFT_NOCACHE") != "1"
    try:
        yield
    finally:
        ON[0] = was


def code() -> str:
    if not _CODE:
        from tools.places import shape
        from tools.places.look import geom
        _CODE.append(hashlib.sha256(Path(geom.__file__).read_bytes() + Path(shape.__file__).read_bytes()
                                    + Path(__file__).read_bytes()).hexdigest()[:12])
        for d in root().iterdir() if root().is_dir() else []:   # other code's parts, a day unused, go
            if d.name != _CODE[0] and time.time() - d.stat().st_mtime > 86400:
                shutil.rmtree(d, ignore_errors=True)
    return _CODE[0]


def mesh_key(p: dict) -> str | None:
    """The model's content: its converted mesh's key (a box stand-in is its row's bounds, in the row already). None
    when it cannot be known: then the piece is never kept."""
    from tools.places import shape
    name = str(p.get("model") or "").lower()
    if name in _MK:
        return _MK[name]
    part = shape.WOOD if name.endswith(shape.WOOD) else ""
    mk = name[: -len(part)] if part else name
    if not mk:
        k = "none"
    elif mk in shape._REG:
        k = "reg:" + hashlib.sha256(np.asarray(shape._REG[mk]).tobytes()).hexdigest()[:16]
    elif not shape.REAL:
        k = "unreal"
    else:
        k = shape._index_key(mk)
        k = f"{k}{part}" if k else None
    _MK[name] = k
    return k


def answer(name: str, fn, *said, models=(), code: str | None = None):
    """`fn()`'s answer kept (draft/rowcache.py) by the content of all it is given: `said`, the rows and values, and each of the
    `models`' converted mesh. A rule over a place's rooms asks it a room at a time, so a change of one room judges that room
    alone. Where a mesh cannot be known, or outside a check that keeps, it is worked out."""
    from tools.places.draft import rowcache
    keys = [mesh_key({"model": m}) for m in sorted({str(m).lower() for m in models if m})]
    return fn() if None in keys else rowcache.cached(name, fn, args=[row(x) for x in said] + keys, code=code)


def _plain(o):
    a = np.asarray(o, float)
    return np.round(a, 4).tolist()


def row(p: dict) -> str:
    """A piece's row as the grounding reads it, by content."""
    return hashlib.sha256(json.dumps(p, sort_keys=True, default=_plain).encode()).hexdigest()[:20]


def _path(kind: str, k: str) -> Path:
    return root() / code() / kind / k[:2] / f"{k}.json"


def _read(kind: str, k: str):
    try:
        return json.loads(_path(kind, k).read_text())
    except (OSError, ValueError):
        return None


def _write(kind: str, k: str, v) -> None:
    f = _path(kind, k)
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(v))
        os.replace(tmp, f)
    except OSError:
        pass


def pose(p: dict, S=None) -> dict | None:
    """The posed piece's box, lowest point, feet (geom.legs), the median of its underside and its hang point, kept
    by mesh key and pose. None when its mesh cannot be known."""
    from tools.places import shape
    from tools.places.look import geom
    mk = mesh_key(p)
    if mk is None:
        return None
    k = hashlib.sha256(json.dumps([mk, _plain(p["m"]), _plain(p.get("lo") or []), _plain(p.get("hi") or [])]).encode()).hexdigest()
    got = _read("pose", k)
    if got is not None:
        return got
    S = S or shape.posed(p)
    U = S.under[~np.isnan(S.under)] if S.under.size else np.zeros(0)
    got = {"lo": [float(v) for v in S.lo], "hi": [float(v) for v in S.hi], "low": float(S.low()),
           "body": float(np.median(U)) if U.size else None,
           "legs": [{"at": [float(f["at"][0]), float(f["at"][1])], "z": float(f["z"])} for f in geom.legs(S)],
           "hang": [float(v) for v in S.hang_point()] if (S.top.size and np.isfinite(S.top).any()) else None}
    _write("pose", k, got)
    return got


def ground_key(G, lo, hi) -> str:
    """The heights and water of every landscape cell under the box (a vertex's change moves the heights up to a
    grid step beyond it: the box is widened by one)."""
    from tools.places.seat import CELL, STEP
    h = hashlib.sha256()
    cells = getattr(G, "cells", None)
    if cells is None:   # a ground of another kind: its whole identity
        h.update(repr(getattr(G, "sha", id(G))).encode())
        return h.hexdigest()[:20]
    for cx in range(math.floor((lo[0] - STEP) / CELL), math.floor((hi[0] + STEP) / CELL) + 1):
        for cy in range(math.floor((lo[1] - STEP) / CELL), math.floor((hi[1] + STEP) / CELL) + 1):
            c = cells.get((cx, cy))
            h.update(f"{cx},{cy}:".encode())
            h.update(np.asarray(c if c is not None else [], np.float64).tobytes())
            h.update(repr(G.water_by_cell.get((cx, cy), G.default_water)).encode())
    return h.hexdigest()[:20]


def ground_about(G, rows: list[dict]) -> str | None:
    """The ground's key under all those rows and a cell about them."""
    at = [r["pos"] for r in rows if r.get("pos")]
    if G is None or not at:
        return None
    lo, hi = ([f(p[k] for p in at) for k in (0, 1)] for f in (min, max))
    return ground_key(G, [v - 4096 for v in lo], [v + 4096 for v in hi])


def key(p: dict, ps: dict, cands: list[str], by: dict, G, extra) -> str | None:
    """The key of p's grounding: everything it reads, by content; None when any of it cannot be known."""
    mk = mesh_key(p)
    if mk is None:
        return None
    parts = [code(), row(p), mk, json.dumps(ps, sort_keys=True), ground_key(G, ps["lo"], ps["hi"]), repr(extra)]
    for i in cands:
        q = by.get(i)
        if q is None:
            parts.append(f"{i}:gone")
            continue
        qk = mesh_key(q)
        if qk is None:
            return None
        parts.append(f"{i}:{row(q)}:{qk}")
    return hashlib.sha256("|".join(parts).encode()).hexdigest()


def get(k: str):
    return _read("ground", k)


def put(k: str, v: dict) -> None:
    _write("ground", k, v)
