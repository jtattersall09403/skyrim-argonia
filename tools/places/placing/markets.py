"""How Bethesda sets a market, measured in Skyrim.esm (decision 0034): every stall of the five walled cities, with what
stands behind, beside and before it, what lies on it, how near the next one is and how much of it is under a roof.
Real triangles throughout; numbers only are written (decision 0003).

    <kit python> -m tools.places.placing.markets [--out newworld/sources/life/skyrim_markets.json]
    <kit python> -m tools.places.placing.markets --fronts     what stands before each house door of those cities, into
                                                              newworld/sources/life/skyrim_fronts.json
    <kit python> -m tools.places.placing.markets --yards      what stands round the house doors of its villages, into
                                                              newworld/sources/life/skyrim_yards.json
    <kit python> -m tools.places.placing.markets --counters   what lies on the counters of its shops, into
                                                              newworld/sources/life/skyrim_counters.json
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
VESSEL = re.compile(r"basket|bowl|crate|barrel|sack|plate|platter|tray|bucket|pot\d|urn|satchel|rug", re.I)       # what goods stand in or on
STALL = re.compile(r"/(wrmarketstand0\d|rtmarketstall0\d|tg00brynjolfstall|whmarketstall0\d|smarketstall0\d|mrkmarketstall0\d)\.nif$", re.I)
NO_BODY = re.compile(r"marker|^fx|light$|glow|trigger|portal|roombound|sound", re.I)
NOT_LIFE = re.compile(r"^CW\d|Idle|^DB05|critter|attacker|defender|^(Restore|Fortify)|Arrow$|^Sign|Banner|PullChain", re.I)     # the war's and quests' own, and what a house is built with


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


def masters(blob: bytes, own: str) -> list:
    """The files a plugin's form ids count through: its masters in order, then itself."""
    size = struct.unpack_from("<I", blob, 4)[0]
    return [v[:-1].decode() for s, v in _subs(blob[24:24 + size]) if s == b"MAST"] + [own]


def _body(blob: bytes, at: int) -> bytes:
    size, flags = struct.unpack_from("<II", blob, at + 4)
    b = blob[at + 24:at + 24 + size]
    return zlib.decompress(b[4:]) if flags & 0x40000 else b


def switched_off(blob: bytes, asked: dict) -> set:
    """Which of `asked` {form id: (its enable parent's form id, whether it shows when that is off)} are not there when a
    game starts: a barricade of the civil war stands in the city's street with no word of its own that it is off."""
    link, off, want = dict(asked), {}, {p for p, _ in asked.values()}
    while want:
        found, at, end = {}, 24 + struct.unpack_from("<I", blob, 4)[0], len(blob)
        while at < end:
            if blob[at:at + 4] == b"GRUP":
                top = struct.unpack_from("<i", blob, at + 12)[0] == 0
                at += struct.unpack_from("<I", blob, at + 4)[0] if top and blob[at + 8:at + 12] not in (b"CELL", b"WRLD") else 24
                continue
            size, flags, form = struct.unpack_from("<III", blob, at + 4)
            if form in want and blob[at:at + 4] in (b"REFR", b"ACHR"):
                found[form] = at, bool(flags & 0x820)
            at += 24 + size
        for form in want:
            at, was = found.get(form, (None, False))
            off[form] = was
            up = next((struct.unpack_from("<IB", v) for s, v in _subs(_body(blob, at)) if s == b"XESP"), None) if at is not None else None
            if up:
                link[form] = (up[0], bool(up[1] & 1))
        want = {link[f][0] for f in want if f in link} - set(off)

    def hidden(form: int, deep: int = 0) -> bool:
        if off.get(form) or form not in link or deep > 20:
            return bool(off.get(form))
        parent, turned = link[form]
        return hidden(parent, deep + 1) != turned
    return {f for f in asked if hidden(f)}


def worlds(blob: bytes, names: dict = WORLDS, keep=None, own: str = "Skyrim.esm", ids: bool = False) -> dict:
    """`keep`: which bases to read, all without it. `own`: the plugin's file. `ids`: each row carries its own form id last,
    and one deleted or disabled is given with no base, so a mod's rows can be laid over the game's. {city: [(base form id, pos, rot, scale, leads inside)]} of every reference placed in the walled cities' own worldspaces."""
    out: dict = {}
    tied: dict = {}
    files = masters(blob, own)

    def key(form: int) -> str:
        return f"{files[min(form >> 24, len(files) - 1)]}:{form & 0xFFFFFF:06X}"

    def body(at: int):
        return _body(blob, at)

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
                city = names.get(name)
            elif sig == b"REFR" and city and struct.unpack_from("<I", blob, a + 8)[0] & 0x820:     # deleted, or disabled at the start
                if ids:
                    out.setdefault(city, []).append((None, None, None, 1.0, False, key(struct.unpack_from("<I", blob, a + 12)[0])))
            elif sig == b"REFR" and city:
                base = pose = up = None
                leads = False
                scale = 1.0
                me = struct.unpack_from("<I", blob, a + 12)[0]
                for s, v in _subs(body(a)):
                    if s == b"NAME":
                        base = struct.unpack("<I", v)[0]
                    elif s == b"XSCL":
                        scale = struct.unpack("<f", v)[0]
                    elif s == b"XTEL":
                        leads = True
                    elif s == b"XESP":
                        up = struct.unpack_from("<IB", v)
                    elif s == b"DATA":
                        pose = struct.unpack("<6f", v)
                if base and pose and (keep is None or leads or base & 0xFFFFFF in keep):
                    row = (key(base), pose[:3], pose[3:], scale, leads)
                    out.setdefault(city, []).append((*row, me))
                    if up:
                        tied[me] = (up[0], bool(up[1] & 1))
            a += 24 + size
    walk(0, len(blob), None)
    off = switched_off(blob, tied)

    def last(r):       # its own form id last, where it is asked for
        if not isinstance(r[5], int):
            return r
        return (None, None, None, 1.0, False, key(r[5])) if r[5] in off else (*r[:5], key(r[5]))
    if ids:
        return {c: [last(r) for r in rows] for c, rows in out.items()}
    return {c: [r[:5] for r in rows if r[5] not in off] for c, rows in out.items()}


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
        for base, pos, rot, scale, _leads in refs:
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
            on, by, lying = Counter(), Counter(), []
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
                    if foot_z <= 1.45:
                        lying.append(q["t"])
                        on["vessels"] += bool(VESSEL.search(q["edid"]))
                    names[re.sub(r"\d+$", "", q["edid"])] += 1
                elif max(du, dv) < 2.0 and -0.5 < foot_z < 0.35 and q["hi"][2] - q["lo"][2] > 0.1:
                    side = ("+x" if pu > 0 else "-x") if du > dv else ("+y" if pv > 0 else "-y")
                    by[side if max(du, dv) > 0 else "under"] += 1
            covered = cover(s["t"], lying, z0)
            roofs = [q["t"] for q in things if (q["lo"][:2] < s["hi"][:2]).all() and (q["hi"][:2] > s["lo"][:2]).all() and q["hi"][2] > z0 + 1.9]
            r = Rays(np.concatenate(roofs).astype("f")).cast(np.column_stack((foot, np.full(len(foot), z0 + 1.7))), (0.0, 0.0, 1.0), 4.0)[0]
            rows.append(dict(city=city, stall=s["edid"], long=round(2 * max(half.values()), 2), deep=round(2 * min(half.values()), 2),
                             long_side="x" if half["x"] >= half["y"] else "y", clear=sides, next_stall=None if gap is None else round(gap, 2),
                             roofed=round(float(np.isfinite(r).mean()), 2), goods={k: v for k, v in on.items() if k != "vessels"}, vessels=on["vessels"], covered=covered, beside=dict(by),
                             kinds=dict(names.most_common(8))))
    return dict(source="Skyrim.esm", unit="metres", stalls=rows)


def cover(stall: np.ndarray, goods: list, z0: float) -> float | None:
    """The part of a stall's own tops, 0.5 to 1.4 m up, that has goods over it: by rays let down on both."""
    from .geom import Rays
    lo, hi = stall.reshape(-1, 3).min(0), stall.reshape(-1, 3).max(0)
    x, y = np.meshgrid(np.arange(lo[0], hi[0], 0.03), np.arange(lo[1], hi[1], 0.03), indexing="ij")
    o = np.column_stack((x.ravel(), y.ravel(), np.full(x.size, z0 + 1.45)))
    t, _, n = Rays(stall.astype("f")).cast(o, (0.0, 0.0, -1.0), 0.95)
    top = np.isfinite(t) & (np.abs(n[:, 2]) > 0.8)
    if top.sum() < 50:
        return None
    if not goods:
        return 0.0
    g = Rays(np.concatenate(goods).astype("f")).cast(o[top] + [0, 0, 0.3], (0.0, 0.0, -1.0), 1.25)[0]
    return round(float((g - 0.3 < t[top] - 0.005).mean()), 2)


FRONT = 5.0            # metres either way of a door: ten metres of its house's front
STANDS = {"clutter", "container", "furniture", "activator", "plant", "static", "misc"}


def fronts() -> dict:
    """What stands within FRONT of every door that leads inside: on the ground, or hung or fixed on the wall, each by its
    own real triangles' lowest point against the door's foot. A tree, a wall or a piece longer than 3 m is no thing."""
    from tools.places import xform
    from tools.places.draft_bundle import catalogue
    from tools.places.look import outline
    cat = catalogue()
    rows = []
    for city, refs in worlds(ESM.read_bytes()).items():
        doors = [r for r in refs if r[4]]
        spots = np.array([r[1] for r in doors])
        things = []
        for base, pos, rot, scale, _leads in refs:
            b = cat.get(base) or {}
            if b.get("kind") not in STANDS or NO_BODY.search(str(b.get("edid"))) or NOT_LIFE.search(str(b.get("edid"))) or np.linalg.norm(spots - pos, axis=1).min() > 8 * UNITS:
                continue
            t = outline.model_tris(b.get("model"))
            if t is None or not len(t):
                continue
            M = np.asarray(xform.matrix(list(pos), list(rot), scale), float)
            w = (np.asarray(t, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / UNITS
            size = np.ptp(w, axis=0)
            if 0.1 < size.max() < 3.0:
                things.append((re.sub(r"\d+$", "", str(b.get("edid"))), b["kind"], (w.min(0) + w.max(0)) / 2, float(w[:, 2].min()), float(size.max())))
        for d in doors:
            at = np.array(d[1]) / UNITS
            on, up = Counter(), Counter()
            for name, kind, c, low, _size in things:
                if np.linalg.norm(c[:2] - at[:2]) > FRONT or abs(low - at[2]) > 3.0:
                    continue
                (on if low - at[2] < 0.45 else up)[name] += 1
            rows.append(dict(city=city, door=str((cat.get(d[0]) or {}).get("edid")), at=[round(float(v), 1) for v in at], ground=sum(on.values()), wall=sum(up.values()),
                             what=dict(on.most_common(12)), high=dict(up.most_common(8))))
    return dict(source="Skyrim.esm", unit="things within 5 m of a door that leads inside", doors=rows)


FABRIC = re.compile(r"^ImpExt|^ImpRubble|^ImpWell|Snow(Drift|Mound)|^Road|LightSpell|^Stockade|Ice(Block|Floor)|Lava|Bridge|Dock", re.I)   # built or fallen, not set down
YARD = 10.0           # metres round a village house's door: its yard


def yards() -> dict:
    """What stands on the ground round the house doors of Skyrim's villages (doors that lead inside with four others or more within
    60 m, in the open world): how many things within YARD of each, and of what."""
    from tools.places.draft_bundle import catalogue
    cat = {k: b for k, b in catalogue().items() if k.startswith("Skyrim.esm:")}
    ok = {int(k[11:], 16) for k, b in cat.items() if b.get("kind") in STANDS - {"plant"} and b.get("model") and not NO_BODY.search(str(b.get("edid"))) and not NOT_LIFE.search(str(b.get("edid"))) and not FABRIC.search(str(b.get("edid")))}
    refs = worlds(ESM.read_bytes(), {"Tamriel": "villages"}, ok)["villages"]
    doors = np.array([r[1] for r in refs if r[4] and (cat.get(r[0]) or {}).get("kind") == "door"]) / UNITS
    doors = doors[[int((np.linalg.norm(doors[:, :2] - d[:2], axis=1) < 60).sum()) > 4 for d in doors]]
    loose = [r for r in refs if not r[4]]
    at, name = np.array([r[1] for r in loose]) / UNITS, [(str(cat[r[0]]["edid"]), cat[r[0]]["kind"]) for r in loose if r[0] in cat]
    rows = []
    for d in doors:
        near = np.flatnonzero((np.linalg.norm(at[:, :2] - d[:2], axis=1) < YARD) & (np.abs(at[:, 2] - d[2]) < 2.5))
        what = Counter(re.sub(r"\d+$", "", name[i][0]) for i in near)
        rows.append(dict(at=[round(float(v), 1) for v in d], things=len(near), kinds=len(what), hold=sum(name[i][1] == "container" for i in near),
                         sit=sum(name[i][1] == "furniture" for i in near), what=dict(what.most_common(12))))

    def of(k):
        return dict(zip(("low", "middle", "high"), (round(float(np.percentile([r[k] for r in rows], q)), 1) for q in (25, 50, 75))))
    return dict(source="Skyrim.esm", unit=f"things within {YARD:.0f} m of a village house's door", yards=rows, said=dict(doors=len(rows), **{k: of(k) for k in ("things", "kinds", "hold", "sit")}))


SHOP = re.compile(r"Trader|Goods|Trading|Pawned|Cauldron|Apothecary|WhitePhial|HagsCure|Mortar|Elgrim|Fletcher|Huntsman|Bits|Jeweler|Radiant|Sadri|Store|Market|Scarlet|Shop|Stall|Mixture|Haelga|Grelka", re.I)
COUNTER = re.compile(r"/(counter(straight|left|right|cornerin|cornerout)|commoncounter)\w*\.nif$", re.I)


def insides(blob: bytes) -> dict:
    """{room's editor id: [(base, pos, rot, scale)]} of every reference placed indoors."""
    out: dict = {}
    tied: dict = {}

    at, end, cell = 24 + struct.unpack_from("<I", blob, 4)[0], len(blob), None
    while at < end:
        if blob[at:at + 4] == b"GRUP":
            at += struct.unpack_from("<I", blob, at + 4)[0] if struct.unpack_from("<i", blob, at + 12)[0] == 0 and blob[at + 8:at + 12] != b"CELL" else 24
            continue
        size, flags = struct.unpack_from("<II", blob, at + 4)
        if blob[at:at + 4] == b"CELL":
            cell = next((v[:-1].decode("cp1252") for s, v in _subs(_body(blob, at)) if s == b"EDID"), None)
        elif blob[at:at + 4] == b"REFR" and cell and not flags & 0x820:
            q = dict((s, v) for s, v in _subs(_body(blob, at)) if s in (b"NAME", b"XSCL", b"DATA", b"XESP"))
            if b"NAME" in q and b"DATA" in q:
                pose = struct.unpack("<6f", q[b"DATA"])
                out.setdefault(cell, []).append((f"Skyrim.esm:{struct.unpack('<I', q[b'NAME'])[0] & 0xFFFFFF:06X}", pose[:3], pose[3:],
                                                 struct.unpack("<f", q[b"XSCL"])[0] if b"XSCL" in q else 1.0, (me := struct.unpack_from("<I", blob, at + 12)[0])))
                if b"XESP" in q:
                    p, turned = struct.unpack_from("<IB", q[b"XESP"])
                    tied[me] = (p, bool(turned & 1))
        at += 24 + size
    off = switched_off(blob, tied)
    return {c: [r[:4] for r in rows if r[4] not in off] for c, rows in out.items()}


def counters() -> dict:
    """What lies on the counters of Skyrim's shops: every loose thing whose lowest point is on a counter's top, by room."""
    from tools.places import xform
    from tools.places.draft_bundle import catalogue
    from tools.places.look import outline
    cat, rows = catalogue(), []
    for cell, refs in insides(ESM.read_bytes()).items():
        if not SHOP.search(cell) or not any(COUNTER.search("/" + str((cat.get(r[0]) or {}).get("model") or "")) for r in refs):
            continue
        tops, loose = [], []
        for base, pos, rot, scale in refs:
            b = cat.get(base) or {}
            own = bool(b.get("model")) and bool(COUNTER.search("/" + str(b["model"])))
            if not b.get("model") or NO_BODY.search(str(b.get("edid"))) or (not own and b.get("kind") in ("actor", "door", "tree", "rock", "building", "water", "static", "furniture")):
                continue
            if (t := outline.model_tris(b["model"])) is None or not len(t):
                continue
            M = np.asarray(xform.matrix(list(pos), list(rot), scale), float)
            w = (np.asarray(t, float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / UNITS
            if own:
                loc = np.asarray(t, float).reshape(-1, 3)
                tops.append((np.linalg.inv(M[:3, :3]), M[:3, 3], loc.min(0), loc.max(0), w[:, 2].max(), scale))
            else:
                loose.append((str(b.get("edid")), (w.min(0) + w.max(0)) / 2, w[:, 2].min(), float(np.ptp(w, axis=0).max())))
        on = Counter()
        for name, mid, low, big in loose:
            for inv, at, lo, hi, top, _ in tops:
                p = inv @ (mid * UNITS - at)
                if abs(low - top) < 0.25 and big < 1.0 and (p[:2] > lo[:2] - 3).all() and (p[:2] < hi[:2] + 3).all():
                    on[re.sub(r"\d+$", "", name)] += 1
                    break
        long = sum(float(max((hi - lo)[:2])) * s for _, _, lo, hi, _, s in tops) / UNITS
        rows.append(dict(room=cell, long=round(long, 2), goods=sum(on.values()), kinds=len(on), a_metre=round(sum(on.values()) / long, 2), what=dict(on.most_common(12))))

    def of(k):
        v = [r[k] for r in rows if r["goods"]]
        return dict(zip(("low", "middle", "high"), (round(float(np.percentile(v, q)), 2) for q in (10, 50, 90))))
    return dict(source="Skyrim.esm", unit="things on a shop's counters, by the counters' metres", rooms=rows, said=dict(rooms=sum(r["goods"] > 0 for r in rows), a_metre=of("a_metre"), kinds=of("kinds")))


def fronts_said(d: dict) -> dict:
    out = {}
    for city in sorted({r["city"] for r in d["doors"]}):
        v = [r for r in d["doors"] if r["city"] == city]
        out[city] = dict(doors=len(v), **{k: dict(zip(("low", "middle", "high"), (round(float(np.percentile([r[k] for r in v], q)), 1) for q in (25, 50, 75)))) for k in ("ground", "wall")})
    return out


def said(d: dict) -> dict:
    """The figures a rule can be made of: the middle of every stall's, and the tenth and ninetieth part."""
    rows = d["stalls"]

    def of(v):
        v = [x for x in v if x is not None]
        return dict(n=len(v), low=round(float(np.percentile(v, 10)), 2), middle=round(float(np.median(v)), 2), high=round(float(np.percentile(v, 90)), 2)) if v else None
    full = [r for r in rows if sum(r["goods"].values()) >= 8]
    return dict(stocked_goods_a_metre=of([sum(r["goods"].values()) / r["long"] for r in full]),
                stocked_covered=of([r["covered"] for r in full]), stocked_vessels_a_metre=of([r["vessels"] / r["long"] for r in full]),
                stocked_hung=of([r["goods"].get("hung", 0) for r in full]), stocked_on_the_ground=of([sum(r["beside"].values()) for r in full]),
                along_the_front=of([max(r["clear"]["+y"], r["clear"]["-y"]) for r in rows]),
                behind=of([min(r["clear"]["+y"], r["clear"]["-y"]) for r in rows]), tightest_side=of([min(r["clear"].values()) for r in rows]), widest_side=of([max(r["clear"].values()) for r in rows]),
                next_stall=of([r["next_stall"] for r in rows]), goods_a_metre=of([sum(r["goods"].values()) / r["long"] for r in rows]),
                hung=of([r["goods"].get("hung", 0) for r in rows]), on_the_ground_within_2m=of([sum(r["beside"].values()) for r in rows]),
                roofed=of([r["roofed"] for r in rows]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--fronts", action="store_true")
    ap.add_argument("--counters", action="store_true")
    ap.add_argument("--yards", action="store_true")
    a = ap.parse_args()
    if a.yards:
        got = yards()
        OUT.with_name("skyrim_yards.json").write_text(json.dumps(got, indent=1) + "\n")
        print(json.dumps(got["said"]))
        raise SystemExit
    if a.counters:
        got = counters()
        OUT.with_name("skyrim_counters.json").write_text(json.dumps(got, indent=1) + "\n")
        for r in got["rooms"]:
            print(json.dumps(r))
        print(json.dumps(got["said"]))
        raise SystemExit
    if a.fronts:
        got = fronts()
        got["said"] = fronts_said(got)
        OUT.with_name("skyrim_fronts.json").write_text(json.dumps(got, indent=1) + "\n")
        print(json.dumps(got["said"], indent=1))
        raise SystemExit
    got = measure()
    got["said"] = said(got)
    Path(a.out).write_text(json.dumps(got, indent=1) + "\n")
    for r in got["stalls"]:
        print(json.dumps(r))
    print(json.dumps(got["said"], indent=1))
