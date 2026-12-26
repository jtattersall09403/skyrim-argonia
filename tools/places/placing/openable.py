"""How many of an outdoor space's casks, sacks and store jars a player can open: as many as Skyrim's.

A set's cask is a static, which costs a street nothing (tools/places/joined.py). Its twin is the same model as a container.
When a space is filled, those nearest its doors are given as their twins until the ground has Skyrim's rate:
only the record changes, so nothing is placed again. What lies in each is written by the stock source (`python -m
tools.places.stock.fill <place> --placed`)."""
from __future__ import annotations

import math

RATE = {"street": 1.39, "space": 1.74}      # containers to 100 m2 of ground by doors, in the streets and the yards of Skyrim's five walled cities
TWINS = {k: k + "Store" for k in ("OakBarrel", "TiedSack", "StoreJar", "StoreJarDark")}


def twins() -> dict:
    """{the static's base: its container's}."""
    from tools.places.ware import key_of
    return {key_of(a): key_of(b) for a, b in TWINS.items()}


def choose(stood: list, doors: list, had: int, area: float, kind: str, twin: dict) -> tuple[list, int]:
    """(the ids given as containers, how many more the ground still wants). `stood`: (id, base, (x, y) in metres) of
    this run's things; `had`: the containers that stand on the ground already."""
    want = max(0, math.ceil(RATE[kind] * area / 100 - 0.1) - had)      # up, not to the nearest: a place of small yards came to two thirds of the rate

    def far(at):
        return min(((at[0] - d[0]) ** 2 + (at[1] - d[1]) ** 2 for d in doors), default=0.0)
    can = sorted((q for q in stood if q[1] in twin), key=lambda q: (far(q[2]), q[0]))
    # one of a group first: a cask that opens stands among casks that do not
    first, rest = [], []
    for q in can:
        near = any((q[2][0] - p[2][0]) ** 2 + (q[2][1] - p[2][1]) ** 2 < 1.5 ** 2 for p in first)
        (rest if near else first).append(q)
    got = [q[0] for q in (first + rest)[:want]]
    return got, want - len(got)


def of(sc, refs: dict, lay: dict, owner: str) -> tuple[dict, int]:
    """({id: the container it is given as}, how many the ground still wants) for a space just filled."""
    import shapely as sh

    from tools.places.layout import UNITS
    twin = twins()

    def at(r):
        return (r["pos"][0] - sc.origin[0]) / UNITS, (r["pos"][1] - sc.origin[1]) / UNITS
    had = sum(1 for r in sc.refs.values() if r.get("kind") == "container" and r.get("layout") != owner and sh.contains_xy(sc.area, *at(r)))
    doors = [p[:2] for _r, p in sc.homes] or [p[:2] for p in sc.features.get("door", [])]
    got, short = choose([(k, r["base"], at(r)) for k, r in refs.items()], doors, had, sc.area.area,
                        "street" if lay.get("street") else "space", twin)
    return {k: twin[refs[k]["base"]] for k in got}, short
