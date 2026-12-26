"""A dear held piece that only dresses the ground outdoors, given its light kin (newworld/sources/life/light_kin.json).

A street is seen from metres away and holds the same jug forty times over. Skyrim's own streets are dressed with pieces of 100 to 500 faces;
a piece made to be looked at in the hand costs three to ten of those and draws of its own. The kin stands exactly where the piece stood: its real
foot on the same spot, turned the same way, as tall as it was and never wider. What is for sale (said so, or laid out as goods and on a trader's list), what holds or bears another thing, what a hand
moved and what leans stays."""
from __future__ import annotations

import json
import re
import zlib
from functools import lru_cache
from pathlib import Path

import numpy as np

KIN = Path(__file__).resolve().parents[3] / "newworld/sources/life/light_kin.json"
SOLD, SHOWN = re.compile(r"for sale|stock"), re.compile(r"-goods$|-tier\d")          # said to be for sale; laid out as goods
WIDER = 1.1         # of the piece's own ground, the most its kin takes


def limits() -> tuple[float, float]:
    d = json.loads(KIN.read_text())
    return d["least"], d["most"]


@lru_cache(1)
def table() -> dict:
    return json.loads(KIN.read_text())["kin"]


def kin_of(r: dict) -> str | None:
    """The base a row's piece gives way to, always the same one for the same row."""
    to = (table().get(r.get("base")) or {}).get("to") or [None]
    return to[zlib.crc32(r["id"].encode()) % len(to)]


def sized(place: str, r: dict, boxes) -> dict | None:
    """The row with its kin, at a size its kin is ever seen at; None where it stays as it is."""
    new = stands(place, kin_of(r), r, boxes)
    if not grows(r) or table()[r["base"]].get("wide"):
        return new
    least, most, small = *limits(), table()[r["base"]].get("small")
    if new["scale"] < least and small:
        new = stands(place, small[zlib.crc32(r["id"].encode()) % len(small)], {**r, "kind": "plant"}, boxes)
    return new if least <= new["scale"] <= most else None


def grows(r: dict) -> bool:
    return r["kind"] in ("tree", "plant") or bool(re.match(r"(canopy tree|understorey|palm|fern|herb|mushroom) of the country", str(r.get("why"))))


def stands(place: str, kin: str, was: dict, boxes) -> dict:
    """The row with its kin in the piece's place. `boxes(base)`: (lowest corner, highest corner) of its real mesh."""
    from tools.kits.economy.blocks import turn
    (a, b), (c, d) = boxes(was["base"]), boxes(kin)
    s = was.get("scale") or 1.0
    tall, wide = (b - a)[2] / (d - c)[2], (b - a)[:2].max() / (d - c)[:2].max()
    low = (table().get(was["base"]) or {}).get("wide")
    k = round(float(wide * low if low else min(tall, wide * WIDER)) * s, 3)
    foot = lambda lo, hi: np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
    R = turn(*was["rot"])
    pos = np.array(was["pos"]) + R @ foot(a, b) * s - R @ foot(c, d) * k
    if low:
        return {**was, "base": kin, "pos": [*was["pos"][:2], round(was["pos"][2] + float(a[2]) * s - float(c[2]) * k, 2)], "scale": k}
    if grows(was):                                # what grows stands on its own root, whatever way its crown leans, upright, and is drawn with its street
        return {**was, "base": kin, "rot": [0.0, 0.0, was["rot"][2]], "scale": k, "kind": "plant" if was["kind"] == "plant" else "tree", "still": True}
    return {**was, "base": kin, "pos": [round(float(v), 2) for v in pos], "scale": k, "kind": "static"}


LARGER = 1.35        # times what it was planted at, the most, and never over the size it was modelled at
CLEAR = 14.0         # units between a grown plant's leaves and a thing set down beside it


def grown_full(rows: dict, boxes, may, sink) -> dict[str, dict]:
    """{id: the row as it is to stand} of the small plants (`may(row)`) that have room to stand nearer their modelled size: one half as large again shows twice as much
    for the same triangles, so fewer dress the same wall. Each is grown once (`kit.full`), and not where its leaves would reach a thing set down. `sink(base)`: units a plant of size one is set under the ground."""
    flat = {t for q in table().values() if q.get("wide") for t in q["to"]}
    from scipy.spatial import cKDTree
    pick = [r for r in rows.values() if may(r) and r["kind"] == "plant" and (r.get("kit") or {}).get("plant") and not r["kit"].get("full")
            and (r.get("scale") or 1) < 1 and r["base"] not in flat]
    goods = np.array([r["pos"][:2] for r in rows.values() if r.get("layout") and not grows(r)] or [[1e9, 1e9]], float)
    near, out = cKDTree(goods), {}
    for r in pick:
        lo, hi = boxes(r["base"])
        k = round(min(1.0, r["scale"] * LARGER), 3)
        if near.query(r["pos"][:2])[0] > float((hi - lo)[:2].max()) / 2 * k + CLEAR:
            out[r["id"]] = {**r, "scale": k, "pos": [*r["pos"][:2], round(r["pos"][2] - sink(r["base"]) * (k - r["scale"]), 2)], "kit": {**r["kit"], "full": True}}
    return out


def listed(place: str) -> set[str]:
    """What the place's traders sell."""
    f = KIN.parents[1] / "stock/places" / f"{place}.json"
    return {i["item"] for t in json.loads(f.read_text()).get("traders") or [] for i in t.get("items") or []} if f.is_file() else set()


def lighter(place: str, rows: dict, boxes) -> dict[str, dict]:
    """{id: the row as it is to stand} of a place's outdoor rows ({id: row}) that give way."""
    from scipy.spatial import cKDTree

    from .thrift import plant
    stock = listed(place)
    sold = lambda r: SOLD.search(str(r.get("why"))) or SHOWN.search(str(r.get("why"))) and r["base"] in stock
    pick = [r for r in rows.values() if (r.get("layout") and r.get("tier") == "AGENT_INVENTED" or plant(r)) and not r.get("locked") and not sold(r)
            and (grows(r) or abs(r["rot"][0]) < 0.02 and abs(r["rot"][1]) < 0.02) and kin_of(r)]
    if not pick:
        return {}
    every = list(rows.values())
    at = np.array([r["pos"] for r in every], float)
    near, borne = cKDTree(at[:, :2]), {(r.get("seat") or {}).get("on") for r in every}
    out = {}
    for r in pick:
        if r["id"] in borne:
            continue
        if not grows(r):
            lo, hi = (v * (r.get("scale") or 1) for v in boxes(r["base"]))
            wide, p = float((hi - lo)[:2].max()) / 2, np.array(r["pos"])
            if any(every[i]["id"] != r["id"] and p[2] + lo[2] + 3 < at[i][2] < p[2] + hi[2] + 6 for i in near.query_ball_point(p[:2], wide)):
                continue                     # something lies in it or on it
        if new := sized(place, r, boxes):
            out[r["id"]] = new
    return out


def meshes(bases: set[str]):
    """`boxes` for these bases, from their models as the game loads them."""
    from tools.kits.view_cost import Meshes
    M = Meshes(bases)

    def boxes(base: str):
        c = M.cost(base)
        if c is None:
            raise SystemExit(f"{base}: no model read for it")
        return np.asarray(c["lo"], float), np.asarray(c["hi"], float)
    return boxes


def change(place: str, rows: dict, needed=None) -> dict[str, dict]:
    """`needed(ids)`: which of these plants and trees stand where the ground has no share to spare: those stay as they are (thrift.py)."""
    bases = {r["base"] for r in rows.values() if r.get("base") in table()}
    out = lighter(place, rows, meshes(bases | {t for b in bases for t in (*table()[b]["to"], *table()[b].get("small", ())) if t})) if bases else {}
    low = {i for i in out if grows(rows[i])}
    stay = needed(low) if needed and low else set()
    from .growth import sizes
    from .thrift import plant
    small = {i: r for i, r in rows.items() if plant(r) and r["base"] not in table()}
    more = grown_full(rows, meshes({r["base"] for r in small.values()}), lambda r: r["id"] in small, lambda b: sizes().get(b, {}).get("low", 0) * 70.0) if small else {}
    return more | {i: r for i, r in out.items() if i not in low or i not in stay}
