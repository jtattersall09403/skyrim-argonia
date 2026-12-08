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
check); ARGONIA_DRAFT_NOCACHE=1 turns it off, and the place check and the shared test never use it.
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


# ---------- a door's reading (tools/places/draft/doors.py) ----------
_TOOLS: list = []
_BUNDLES: dict = {}


def tools_code() -> str:
    """The code of every place tool: a door's reading calls into many of them (its measure, outline, sources, scales),
    so any change to any of them throws every kept door reading out."""
    if not _TOOLS:
        base = Path(__file__).resolve().parents[1]
        h = hashlib.sha256()
        for f in sorted(base.rglob("*.py")):
            h.update(str(f.relative_to(base)).encode())
            h.update(f.read_bytes())
        _TOOLS.append(h.hexdigest()[:16])
    return _TOOLS[0]


def bundles_stamp(bundles) -> str:
    """The source bundles a door's reading reads (its leaf's source, the pairs, the scales), by each file's size and
    time."""
    from tools.places.draft import io
    root_ = Path(bundles or io.BUNDLES)
    if str(root_) not in _BUNDLES:
        h = hashlib.sha256()
        for d in sorted(root_.glob("src.*")):
            for f in sorted(d.rglob("*.json*")):
                try:
                    st = f.stat()
                except OSError:
                    continue
                h.update(f"{f.relative_to(root_)}:{st.st_size}:{st.st_mtime_ns};".encode())
        _BUNDLES[str(root_)] = h.hexdigest()[:20]
    return _BUNDLES[str(root_)]


def door_key(d: dict, refs: list[dict], bases: dict, ground, bundles, space: str) -> str | None:
    """The key of one door's reading: the door and its base, every ref any of the reading's loops can consider (each
    loop's own distance test, widened to a superset: measure's NEAR from the frame's origin, the outline's reach of
    each piece plus the door's own, the pairs' and the frame's PAIR_NEAR), each with its base, the ground round it,
    the source bundles and the tools' code. None when a mesh cannot be known."""
    from tools.places.draft import doors as D
    if mesh_key({"model": (bases.get(d.get("base")) or {}).get("model")}) is None:
        return None
    db = bases.get(d.get("base")) or {}
    rd = D._reach(d, db)                       # the door's own surface reach: its frame origin and outline lie in it
    out_reach = 1.415 * (rd + D.PAD)           # the outline's grid reach, at most
    far = max(D.NEAR, D.PAIR_NEAR + 200.0) + rd
    x, y = float(d["pos"][0]), float(d["pos"][1])
    parts = [tools_code(), bundles_stamp(bundles), space, row(d), json.dumps(db, sort_keys=True, default=_plain)]
    for r in refs:
        if r is d or not r.get("pos"):
            continue
        dist = math.hypot(float(r["pos"][0]) - x, float(r["pos"][1]) - y)
        b = bases.get(r.get("base")) or {}
        if dist > far and dist > D._reach(r, b) + out_reach + rd:
            continue
        mk = mesh_key({"model": b.get("model")})
        if b.get("model") and mk is None:
            return None
        parts.append(f"{row(r)}:{hashlib.sha256(json.dumps(b, sort_keys=True, default=_plain).encode()).hexdigest()[:16]}:{mk}")
    if ground is not None:
        R = far + out_reach
        parts.append(ground_key(ground, [x - R, y - R], [x + R, y + R]))
    return hashlib.sha256("|".join(parts).encode()).hexdigest()


def door_get(k: str):
    return _read("door", k)


def door_put(k: str, v) -> None:
    _write("door", k, v)
