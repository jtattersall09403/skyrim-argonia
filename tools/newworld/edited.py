"""The edit in hand, as a layer's tool reads it: the cells and roads it works on (tools/newworld/edit.py writes the file
that NW_EDIT names). None outside an edit: the small test world, a tool tried by hand on a copy."""
from __future__ import annotations

import functools
import json
import os

LAID_CREATURES = "built/ecology_rows.jsonl"  # the rows of ecology_patches.jsonl the world holds


@functools.lru_cache(maxsize=4)
def _read(path: str) -> dict:
    d = json.loads(open(path, encoding="utf-8").read())
    return {"id": d["id"], "lines": d.get("lines") or {}, "cells": frozenset(tuple(c) for c in d["cells"]), "roads": frozenset(d["roads"])}


def edit() -> dict | None:
    p = os.environ.get("NW_EDIT")
    return _read(p) if p else None


def cells(ring: int = 0) -> frozenset | None:
    """The edit's cells and `ring` cells round them, or None outside an edit."""
    e = edit()
    if e is None:
        return None
    return frozenset((x + i, y + j) for x, y in e["cells"] for i in range(-ring, ring + 1) for j in range(-ring, ring + 1))


def rows(ring: int = 0) -> frozenset | None:
    """The rows of cells (cy) those cells lie in, or None outside an edit."""
    c = cells(ring)
    return None if c is None else frozenset(y for _, y in c)


def roads() -> frozenset | None:
    e = edit()
    return None if e is None else e["roads"]


def kept_code(name: str, today: str) -> str:
    """The code digest a cache of the built world is read under. In an edit it is the one the standing cache was made
    under (`out/newworld/built/code.json`), so code that has changed since makes no cell again that nothing else
    changed; outside an edit it is today's."""
    if edit() is None:
        return today
    from pathlib import Path
    p = Path(os.environ["NW_EDIT"]).parent / "code.json"
    d = json.loads(p.read_text()) if p.exists() else {}
    return d.get(name, today)
