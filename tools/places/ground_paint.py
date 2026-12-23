"""python -m tools.places ground-paint [place_id ...] [--esp <plugin>]     (seconds; no place: every drafted place)

Every place's paint is in the ground of the plugin that was written, read from the plugin's own LAND records and never
from a plan. The plugin holds one LAND a cell, so a cell two places write keeps the last one's alone; a plan that
holds the paint proves nothing about the plugin (2026-12-23: Gideon's plan was right while Giovesse's, written after
it, had put the marsh and its reeds back under Gideon's streets).

A finding is a cell quadrant where:
- the place's paint covers land wholly (FULL) and the built ground there shows its textures at less than HALF on
  average, or the plugin writes no LAND for the cell: the paint is missing;
- the place's paint is a grassless texture there and a grass-bearing one is still above nothing at a vertex: the
  engine grows its grass at full density through whatever lies on the ground;
- a kit city's street or yard tile lies over the vertex (its real triangles: walkclear.paving) and a grass-bearing
  texture is above nothing there.

`faults` is the build check `land`'s part (check.py), so the draft check, the built check and the shared test run it.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np

FULL, HALF = 0.9, 0.5
NOISE = 1 / 256            # an opacity under this is the rounding of the written alphas
FEW = 3                    # vertices of full paint in a quadrant from which it is judged
CORNERS = ((0, 0), (0, 16), (16, 0), (16, 16))   # quadrants BL, BR, TL, TR: first row (from the south), first column


def built_ground(esp: Path) -> dict[int, dict]:
    """{LAND form id (its low 24 bits): {quadrant: {texture key: weight [17, 17]}}} as the engine lays the layers."""
    from tools.newworld.world import groundtex
    out: dict[int, dict] = {}

    def on(fid, quads, _own):
        got = {}
        for q, Q in quads.items():
            alphas = []
            for k, a in Q["layers"]:
                o = np.zeros(289)
                for i, v in a.items():
                    if i < 289:
                        o[i] = v
                alphas.append((k, o))
            w = {Q["base"]: np.clip(1 - sum((o for _, o in alphas), np.zeros(289)), 0, 1)} if Q.get("base") else {}
            for k, o in alphas:
                w[k] = w.get(k, 0) + o
            got[q] = {_key(k): v.reshape(17, 17) for k, v in w.items()}
        out[fid & 0xFFFFFF] = got
    groundtex.scan(Path(esp), on)
    return out


def _key(k: str) -> str:
    """groundtex's `000965:Plugin.esm` as the place files write it: `Plugin.esm:000965`."""
    fid, name = k.split(":", 1)
    return f"{name}:{fid}"


def faults(place_id: str, places: Path, plan: dict, ground: dict[int, dict]) -> list[str]:
    """The findings on one place: `plan` for the land records' ids and the textures' grass (`ltex`)."""
    from tools.places import neighbour_land, paint
    from tools.places.draft import walkclear
    rows = neighbour_land.good_paint(places / place_id)
    paved: dict[tuple[int, int], np.ndarray] = {}
    for x, y in {tuple(v) for r in walkclear.paving(places / place_id) for v in r["verts"]}:
        for c in {(i // 32, j // 32) for i in (x, x - 1) for j in (y, y - 1)}:   # an edge vertex is in each cell it touches
            paved.setdefault(c, np.zeros((33, 33), bool))[y - c[1] * 32, x - c[0] * 32] = True
    if not rows and not paved:
        return []
    members = sorted([(place_id, rows), *((m["place"], m["paint"]) for m in neighbour_land.ground_rows(place_id, places))])
    total = paint.over([r for _, r in members])
    mine = paint.plan(rows)
    ltex = plan.get("ltex") or {}
    edid = {k: str(v.get("edid") or "") for k, v in ltex.items()}
    by_edid = {e: k for k, e in edid.items()}
    grass = {k for k, v in ltex.items() if v.get("grass")}
    land = {(r["x"], r["y"]): int(re.split(r"[:]", r["land"])[-1], 16) for r in plan.get("land") or []}
    bad = []
    for c, (P, _) in sorted(mine.items()):
        W = total[c][1]
        for q, (r0, c0) in enumerate(CORNERS):
            sl = (slice(r0, r0 + 17), slice(c0, c0 + 17))
            full = P[sl] >= FULL
            if full.sum() < FEW:
                continue
            names = {k for k, v in W.items() if v[sl].max() > 0.05}
            twins = {by_edid[t] for k in names if (t := edid.get(k, "-").split("~")[0] + "~nograss") in by_edid}
            got = ground.get(land.get(c, -1), {}).get(q)
            where = f"cell {c[0]},{c[1]} quadrant {q}"
            if got is None:
                bad.append(f"paint {where}: the plugin writes no ground there, and the place paints {int(full.sum())} vertices of it")
                continue
            share = sum((got[k] for k in names | twins if k in got), np.zeros((17, 17)))[full].mean()
            if share < HALF:
                has = ", ".join(edid.get(k) or k for k in sorted(got, key=lambda k: -got[k][full].mean())[:3])
                bad.append(f"paint {where}: the built ground shows the place's paint at {share:.2f} where it is painted whole ({has} instead)")
            clean = full & (sum((v[sl] for k, v in W.items() if k in grass), np.zeros((17, 17))) < 1e-4)
            grows = {k: v for k, v in got.items() if k in grass and (v[clean] > NOISE).any()} if clean.any() else {}
            if grows:
                k = max(grows, key=lambda k: grows[k][clean].max())
                n = int((sum(v for v in grows.values())[clean] > NOISE).sum())
                bad.append(f"paint {where}: {n} vertices painted grassless grow grass ({edid.get(k) or k} up to {grows[k][clean].max():.2f})")
    for c, on in sorted(paved.items()):
        for q, got in ground.get(land.get(c, -1), {}).items():
            r0, c0 = CORNERS[q]
            under = on[r0:r0 + 17, c0:c0 + 17]
            g = sum((v for k, v in got.items() if k in grass), np.zeros((17, 17)))
            if (n := int((under & (g > NOISE)).sum())):
                bad.append(f"paving cell {c[0]},{c[1]} quadrant {q}: {n} vertices under the kit's streets and yards grow grass (up to {g[under].max():.2f})")
    return bad


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places ground-paint")
    ap.add_argument("places", nargs="*")
    ap.add_argument("--esp", type=Path)
    a = ap.parse_args(argv)
    from tools.places import build as B, variant
    esp = a.esp or B.OUT / "plugin" / B.PLUGIN
    ground, n = built_ground(esp), 0
    for pid in a.places or variant.game_places(B.PLACES):
        f = B.OUT / "shards" / pid / "plan.json"
        if not f.exists():
            print(f"{pid}: no plan here: `python -m tools.places build {pid}`")
            n += 1
            continue
        bad = faults(pid, B.PLACES, json.loads(f.read_text()), ground)
        print(f"{pid}: {'ok' if not bad else str(len(bad)) + ' findings'}")
        for b in bad:
            print("  " + b)
        n += len(bad)
    return 1 if n else 0
