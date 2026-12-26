"""The plants a run grew in a place's streets that have nothing to root in (growth.rootless): a tree over water, any plant on
boards or a ship's deck. Part of `placing rooted` (rooted.py), which tells and cures them."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

UNITS = 70.0


def of(sc, rows: list, plants: dict, trees: set) -> list:
    """The ids of these rows' plants, inside the space, that root in nothing. `plants`: base -> its sizes; `trees`: the bases that are trees."""
    import shapely as sh

    from .geom import Rays
    from .growth import rootless
    none, out = rootless(sc, Rays(np.asarray(sc.fabric, "f"))), []
    for r in rows:
        if r["base"] not in plants or not r.get("layout"):
            continue
        p = (np.asarray(r["pos"], float) - sc.origin) / UNITS
        p[2] += plants[r["base"]].get("low", 0) * float(r.get("scale") or 1)
        if sh.contains_xy(sc.area.buffer(1.0), p[0], p[1]) and none(p, r["base"] in trees):
            out.append(r["id"])
    return out


def found(place: str, words=()) -> list:
    """[row] of every plant of the place's streets that roots in nothing (`words`: those spaces alone)."""
    from . import outdoors, streets
    from .growth import pieces_of, sizes
    f = Path(__file__).resolve().parents[3] / "newworld/places" / place / "spaces/exterior/refs.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    grown = {r["id"] for r in rows if r["base"] in sizes() and r.get("layout")}          # a plant is never what another stands on, nor itself
    bad: set = set()
    for row in streets.asked(streets.spaces(place), list(words)):
        trees = {t[0] for t in pieces_of(row["palette"]).get("trees") or []}
        bad |= set(of(outdoors.gather(place, row, without=grown), rows, sizes(), trees))
    return [r for r in rows if r["id"] in bad]
