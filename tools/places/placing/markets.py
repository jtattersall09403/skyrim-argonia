"""How Bethesda sets a market, measured in Skyrim.esm (decision 0034): every stall of the five walled cities, with what
stands behind, beside and before it, what lies on it, how near the next one is and how much of it is under a roof.
Real triangles throughout; numbers only are written (decision 0003).

    <kit python> -m tools.places.placing.markets [--out newworld/sources/life/skyrim_markets.json]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import struct
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

UNITS = 70.0
ESM = Path(os.environ.get("ARGONIA_GAME_ROOT", str(Path.home() / "games/skyrimse"))) / "Data" / "Skyrim.esm"
OUT = Path(__file__).resolve().parents[3] / "newworld/sources/life/skyrim_markets.json"
WORLDS = {"WhiterunWorld": "Whiterun", "RiftenWorld": "Riften", "WindhelmWorld": "Windhelm", "SolitudeWorld": "Solitude",
          "MarkarthWorld": "Markarth"}
STALL = re.compile(r"/(wrmarketstand0\d|rtmarketstall0\d|tg00brynjolfstall|whmarketstall0\d|smarketstall0\d|mrkmarketstall0\d)\.nif$", re.I)
NO_BODY = re.compile(r"marker|^fx|light$|glow|trigger|portal|roombound|sound", re.I)


def _subs(b: bytes):
    i, big = 0, None
    while i + 6 <= len(b):
        sig, size = b[i:i + 4], struct.unpack_from("<H", b, i + 4)[0]
        i += 6
        if sig == b"XXXX":
            big = struct.unpack_from("<I", b, i)[0]
            i += size
            continue
        if big is not None:
            size, big = big, None
        yield sig, b[i:i + size]
        i += size


def worlds(blob: bytes) -> dict:
    """{city: [(base form id, pos, rot, scale)]} of every reference placed in the walled cities' own worldspaces."""
    out: dict = {}

    def body(at: int):
        size, flags = struct.unpack_from("<II", blob, at + 4)
        b = blob[at + 24:at + 24 + size]
        return zlib.decompress(b[4:]) if flags & 0x40000 else b

    def walk(a: int, end: int, city):
        while a < end:
            sig, size = blob[a:a + 4], struct.unpack_from("<I", blob, a + 4)[0]
            if sig == b"GRUP":
                kind = struct.unpack_from("<i", blob, a + 12)[0]
                if kind != 0 or blob[a + 8:a + 12] == b"WRLD":
                    walk(a + 24, a + size, city)
                a += size
                continue
            if sig == b"WRLD":
                name = next((v[:-1].decode() for s, v in _subs(body(a)) if s == b"EDID"), "")
                city = WORLDS.get(name)
            elif sig == b"REFR" and city and not struct.unpack_from("<I", blob, a + 8)[0] & 0x820:     # deleted, or disabled at the start
                base = pose = None
                scale = 1.0
                for s, v in _subs(body(a)):
                    if s == b"NAME":
                        base = struct.unpack("<I", v)[0]
                    elif s == b"XSCL":
                        scale = struct.unpack("<f", v)[0]
                    elif s == b"DATA":
                        pose = struct.unpack("<6f", v)
                if base and pose:
                    out.setdefault(city, []).append((f"Skyrim.esm:{base & 0xFFFFFF:06X}", pose[:3], pose[3:], scale))
            a += 24 + size
    walk(0, len(blob), None)
    return out


def measure() -> dict:
    from tools.places import xform
    from tools.places.draft_bundle import catalogue
    from tools.places.look import outline

    from .geom import Rays, in_parts
    cat = catalogue()
    rows = []
    for city, refs in worlds(ESM.read_bytes()).items():
        near = [r for r in refs if STALL.search("/" + str((cat.get(r[0]) or {}).get("model") or ""))]
        spots = np.array([r[1] for r in near]) if near else np.zeros((0, 3))
        things = []
        for base, pos, rot, scale in refs:
            b = cat.get(base) or {}
            if not b.get("model") or NO_BODY.search(str(b.get("edid"))) or not len(spots) \
                    or np.linalg.norm(spots - pos, axis=1).min() > 40 * UNITS:
                continue
            t = outline.model_tris(b["model"])
            if t is None or not len(t):
                continue
            M = np.asarray(xform.matrix(list(pos), list(rot), scale), float)
            w = ((np.asarray(t, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / UNITS).reshape(-1, 3, 3)
            things.append(dict(base=base, edid=str(b.get("edid")), kind=b.get("kind"), model=str(b["model"]), t=w, m=M, at=np.array(pos) / UNITS,
                               lo=w.reshape(-1, 3).min(0), hi=w.reshape(-1, 3).max(0), stall=bool(STALL.search("/" + b["model"]))))
        stalls = [x for x in things if x["stall"]]

        def plan(x, lo, hi):
            p = np.concatenate([q.reshape(-1, 3) for _, q in in_parts(x["t"].astype("f"), step=0.08)])
            p = p[(p[:, 2] > lo) & (p[:, 2] < hi)]
            return np.unique(np.round(p[:, :2] / 0.08), axis=0) * 0.08
        for s in stalls:
            z0 = s["lo"][2]
            foot = plan(s, z0 + 0.3, z0 + 1.6)
            a = math.atan2(s["m"][1, 0], s["m"][0, 0])
            X, Y = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            if not len(foot):
                continue
            u, v = foot @ X, foot @ Y
            c = X * (u.min() + u.max()) / 2 + Y * (v.min() + v.max()) / 2
            half = {"x": np.ptp(u) / 2, "y": np.ptp(v) / 2}
            big = [q["t"] for q in things if q is not s and q["kind"] not in ("clutter", "container", "furniture", "light", "tree", "plant", "actor", "door")
                   and np.ptp([q["lo"], q["hi"]], axis=0).max() > 2.0 and (q["lo"] < s["hi"] + 12).all() and (q["hi"] > s["lo"] - 12).all()]
            R = Rays(np.concatenate(big).astype("f")) if big else None
            sides = {}
            for k, d, w, h in (("+x", X, Y, "x"), ("-x", -X, Y, "x"), ("+y", Y, X, "y"), ("-y", -Y, X, "y")):
                o = np.array([[*(c + d * half[h] + w * f * half["y" if h == "x" else "x"]), z0 + z] for f in np.linspace(-0.8, 0.8, 9) for z in (0.7, 1.2, 1.8)])
                t = R.cast(o, (*d, 0.0), 12.0)[0] if R else np.full(len(o), np.inf)
                sides[k] = round(float(np.median(np.where(np.isfinite(t), t, 12.0))), 2)
            gap = min((float(np.sqrt(((foot[:, None] - plan(q, q["lo"][2] + 0.3, q["lo"][2] + 1.6)[None]) ** 2).sum(2)).min())
                       for q in stalls if q is not s and np.linalg.norm(q["at"][:2] - s["at"][:2]) < 16), default=None)
            on, by = Counter(), Counter()
            names = Counter()
            for q in things:
                if q is s or q["stall"] or q["kind"] in ("actor", "door", "tree", "rock", "building", "water"):
                    continue
                p = (q["lo"] + q["hi"])[:2] / 2 - c
                pu, pv = float(p @ X), float(p @ Y)
                du, dv = abs(pu) - half["x"], abs(pv) - half["y"]
                foot_z = q["lo"][2] - z0
                if max(du, dv) < 0.15 and 0.3 < foot_z < 3.0:
                    on["hung" if foot_z > 1.45 else "counter"] += 1
                    names[re.sub(r"\d+$", "", q["edid"])] += 1
                elif max(du, dv) < 2.0 and -0.5 < foot_z < 0.35 and q["hi"][2] - q["lo"][2] > 0.1:
                    side = ("+x" if pu > 0 else "-x") if du > dv else ("+y" if pv > 0 else "-y")
                    by[side if max(du, dv) > 0 else "under"] += 1
            roofs = [q["t"] for q in things if (q["lo"][:2] < s["hi"][:2]).all() and (q["hi"][:2] > s["lo"][:2]).all() and q["hi"][2] > z0 + 1.9]
            r = Rays(np.concatenate(roofs).astype("f")).cast(np.column_stack((foot, np.full(len(foot), z0 + 1.7))), (0.0, 0.0, 1.0), 4.0)[0]
            rows.append(dict(city=city, stall=s["edid"], long=round(2 * max(half.values()), 2), deep=round(2 * min(half.values()), 2),
                             long_side="x" if half["x"] >= half["y"] else "y", clear=sides, next_stall=None if gap is None else round(gap, 2),
                             roofed=round(float(np.isfinite(r).mean()), 2), goods=dict(on), beside=dict(by),
                             kinds=dict(names.most_common(8))))
    return dict(source="Skyrim.esm", unit="metres", stalls=rows)


def said(d: dict) -> dict:
    """The figures a rule can be made of: the middle of every stall's, and the tenth and ninetieth part."""
    rows = d["stalls"]

    def of(v):
        v = [x for x in v if x is not None]
        return dict(n=len(v), low=round(float(np.percentile(v, 10)), 2), middle=round(float(np.median(v)), 2), high=round(float(np.percentile(v, 90)), 2)) if v else None
    full = [r for r in rows if sum(r["goods"].values()) >= 8]
    return dict(stocked_goods_a_metre=of([sum(r["goods"].values()) / r["long"] for r in full]),
                along_the_front=of([max(r["clear"]["+y"], r["clear"]["-y"]) for r in rows]),
                behind=of([min(r["clear"]["+y"], r["clear"]["-y"]) for r in rows]), tightest_side=of([min(r["clear"].values()) for r in rows]), widest_side=of([max(r["clear"].values()) for r in rows]),
                next_stall=of([r["next_stall"] for r in rows]), goods_a_metre=of([sum(r["goods"].values()) / r["long"] for r in rows]),
                hung=of([r["goods"].get("hung", 0) for r in rows]), on_the_ground_within_2m=of([sum(r["beside"].values()) for r in rows]),
                roofed=of([r["roofed"] for r in rows]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    got = measure()
    got["said"] = said(got)
    Path(a.out).write_text(json.dumps(got, indent=1) + "\n")
    for r in got["stalls"]:
        print(json.dumps(r))
    print(json.dumps(got["said"], indent=1))
