"""The decks a road lays (its boardwalks and bridges, tools/newworld/roadpieces.py), walked on, never cut round:
their up-facing collision faces as world triangles for ArgoniaNav's walkable spans, which keeps the mesh's vertices on
them, as Skyrim's navmesh lies on its decks and joins the land by shared edges (docs/research/world/nw-02-walk5-navmesh.md,
Decks). placed.read_shard leaves a `floor` reference out of the blocked columns.

    floors(refs_dir, data, box=None, resolver=None) -> (n, 3, 3) world triangles
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from tools.navmesh.placed import CELL, Models

FLOOR_UP = 0.7   # a deck face is walked on where its normal is within 45 degrees of up
FLOOR_BAND = 120.0   # units under the highest up-facing face over the same plan spot that still count as its deck
FLOOR_BIN = 64.0     # units: the plan spot the band is judged over (an arched deck's ends stand far under its crown)


def _top_band(t: np.ndarray, up: np.ndarray) -> np.ndarray:
    """The faces within FLOOR_BAND of the highest up-facing face over their own plan spot (FLOOR_BIN): an arched
    deck keeps its low ends, and a pile's foot under the deck is left out."""
    c = t.mean(axis=1)
    key = [tuple(k) for k in np.floor(c[:, :2] / FLOOR_BIN).astype(int)]
    top: dict = {}
    for k, z, u in zip(key, t[:, :, 2].max(axis=1), up):
        if u:
            top[k] = max(top.get(k, -np.inf), z)
    lo = t[:, :, 2].min(axis=1)
    return np.array([lo[i] >= top.get(k, -np.inf) - FLOOR_BAND for i, k in enumerate(key)], bool)


def floors(refs_dir: Path, data: Path, box=None, resolver=None) -> np.ndarray:
    """The walked faces of every deck the shards mark `floor` (a road's boardwalk or bridge,
    tools/newworld/roadpieces.py), world triangles (n, 3, 3) counter-clockwise from above: ArgoniaNav rasterises them
    as walkable spans and keeps the mesh's vertices on them, as Skyrim's navmesh lies on its decks and joins the
    land by shared edges (docs/research/world/nw-02-walk5-navmesh.md, Decks). Rails and posts (steeper faces) are
    left out. `box` (x0, y0, x1, y1 in cells) keeps the decks whose cell lies in it."""
    from tools.navmesh.pose import world_tris
    rows = []
    for f in sorted(Path(refs_dir).glob("*/cy*.jsonl")):
        for ln in f.read_text(encoding="utf-8").splitlines():
            if '"floor"' in ln:      # 700,000 rows a province, a few thousand of them decks
                x = json.loads(ln)
                if x.get("floor") and not x.get("disabled"):
                    c = (math.floor(x["x"] / CELL), math.floor(x["y"] / CELL))
                    if box is None or (box[0] <= c[0] <= box[2] and box[1] <= c[1] <= box[3]):
                        rows.append(x)
    if not rows:
        return np.zeros((0, 3, 3))
    M = Models(data, resolver)
    refs = [{"base": None, "edid": x["base"], "model": x.get("model"), "pos": [x["x"], x["y"], x["z"]],
             "rot": [x["rx"], x["ry"], x["rz"]], "scale": x.get("scale")} for x in rows]
    M.learn(refs)
    out = []
    for r in sorted(refs, key=lambda r: (r["pos"], r["edid"])):
        t = M.collision(r)
        if t is None or not len(t):
            continue
        t = np.asarray(t, float)
        nl = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        upl = nl[:, 2] / np.maximum(np.linalg.norm(nl, axis=1), 1e-9)
        if not (np.abs(upl) >= FLOOR_UP).any():
            continue
        t = t[_top_band(t, np.abs(upl) >= FLOOR_UP)]   # the deck over each spot, never a pile's foot under it
        w = world_tris(t, r)
        n = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])
        ln_ = np.linalg.norm(n, axis=1)
        ok = ln_ > 1e-9
        up = np.zeros(len(w))
        up[ok] = n[ok, 2] / ln_[ok]
        top = np.abs(up) >= FLOOR_UP
        flip = top & (up < 0)
        w[flip] = w[flip][:, ::-1]
        out.append(w[top])
    return np.concatenate(out) if out else np.zeros((0, 3, 3))
