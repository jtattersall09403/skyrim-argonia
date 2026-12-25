"""How a loose thing lies when it is put down, measured in the game's own cells and in those of the mods we depend on (decision 0034):
a hammer lies on its side and a jug stands, whichever way its model was made.

    <kit python> -m tools.places.placing.resting [--out tools/places/placing/resting.json]

Every placement of each loose base is read with its turn, the way its model has down is taken, and the way most of its placements share is
its rest, made true to the flat of its own hull nearest that way. A base with fewer than LEAST placements takes its model's others, and
one nobody placed lies on the hull's steadiest side if it is long and would stand on its end. Numbers only are written (decision 0003).
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np

OUT = Path(__file__).with_name("resting.json")
PLUGINS = ("Skyrim.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm", "ccBGSSSE001-Fish.esm", "_ResourcePack.esl", "King of the Murkmire.esp",
           "Here There Be Monsters - Curse of Cipactli.esp", "Here There Be Monsters.esp", "Valenwood.esp", "Journey to Baan Malur.esp",
           "Black Marsh North.esp", "Black Marsh.esm", "ArgonianLakeHouse.esl", "Wyrmstooth.esp")
LOOSE = {"MISC", "WEAP", "ALCH", "INGR", "BOOK", "ARMO", "AMMO", "SCRL", "SLGM", "KEYM"}
LEAST = 4           # placements that say how a thing lies
ALIKE = 25.0        # degrees: two placements lie the same way
LONG = 2.5          # times its next longest side: such a thing does not stand on its end by itself
STEADY = 12.0       # degrees it can be tipped and come back

_TABLE: dict = {}


def placed(blob: bytes) -> list:
    """[(form id's plugin, its number, the model's own way that is down)] of every reference of a plugin."""
    from .markets import _subs
    masters, out = [], []

    def body(at: int):
        size, flags = struct.unpack_from("<II", blob, at + 4)
        b = blob[at + 24:at + 24 + size]
        return zlib.decompress(b[4:]) if flags & 0x40000 else b
    masters += [v[:-1].decode("cp1252") for s, v in _subs(body(0)) if s == b"MAST"]
    at, end = 24 + struct.unpack_from("<I", blob, 4)[0], len(blob)
    while at < end:              # groups are walked into, their heads passed over
        if blob[at:at + 4] == b"GRUP":
            kind = struct.unpack_from("<i", blob, at + 12)[0]
            at += struct.unpack_from("<I", blob, at + 4)[0] if kind == 0 and blob[at + 8:at + 12] not in (b"CELL", b"WRLD") else 24
            continue
        size, flags = struct.unpack_from("<II", blob, at + 4)
        if blob[at:at + 4] == b"REFR" and not flags & 0x20:
            base = turn = None
            for s, v in _subs(body(at)):
                if s == b"NAME":
                    base = struct.unpack("<I", v)[0]
                elif s == b"DATA":
                    turn = struct.unpack("<6f", v)[3:5]
            if base and turn:
                n = base >> 24
                out.append((masters[n] if n < len(masters) else None, base & 0xFFFFFF, turn))
        at += 24 + size
    return out


def down_of(turn) -> np.ndarray:
    from tools.places import xform
    return -np.asarray(xform.rotation([turn[0], turn[1], 0.0]), float)[2]


def common(ways: np.ndarray) -> tuple[np.ndarray, float]:
    """(the way most of them share, how many of them do)."""
    near = ways @ ways.T > math.cos(math.radians(ALIKE))
    k = int(near.sum(1).argmax())
    v = ways[near[k]].mean(0)
    return v / np.linalg.norm(v), float(near[k].mean())


def sides(tris) -> list:
    """The flats of its hull it can lie on: [(the way that is down, degrees it can be tipped, area)], steadiest first."""
    from scipy.spatial import ConvexHull
    P = np.unique(np.round(np.asarray(tris, float).reshape(-1, 3), 3), axis=0)
    try:
        h = ConvexHull(P)
    except Exception:  # noqa: BLE001 - a sheet with no body lies as it is modelled
        return []
    T, n = P[h.simplices], h.equations[:, :3]
    c0 = P[h.vertices].mean(0)
    vol = np.abs(np.einsum("ij,ij->i", T[:, 0] - c0, np.cross(T[:, 1] - c0, T[:, 2] - c0)))
    com = ((T.sum(1) + c0) / 4 * vol[:, None]).sum(0) / vol.sum()
    out, done = [], np.zeros(len(n), bool)
    for i in np.argsort(-vol):
        if done[i]:
            continue
        same = n @ n[i] > 0.9999
        done |= same
        off = -h.equations[i, 3]
        Q = P[np.abs(P @ n[i] - off) < max(0.002, 0.01 * np.ptp(P, axis=0).max())]        # what touches the ground that way
        u = np.cross(n[i], [1, 0, 0] if abs(n[i][0]) < 0.9 else [0, 1, 0])
        u /= np.linalg.norm(u)
        v = np.cross(n[i], u)
        d = np.linspace(0, 2 * math.pi, 48, endpoint=False)
        D = np.cos(d)[:, None] * u + np.sin(d)[:, None] * v
        margin = float((((Q - com) @ D.T).max(0)).min())
        if margin > 0:
            out.append((n[i], math.degrees(math.atan2(margin, max(off - com @ n[i], 1e-6)))))
    return sorted(out, key=lambda q: -q[1])


def tip_of(down) -> list | None:
    """The turn (degrees about x, then y) that puts a way of the model straight down; None for one that is."""
    a, b, c = np.asarray(down, float) / np.linalg.norm(down)
    if c < -0.9999:
        return None
    h = math.hypot(b, c)
    return [round(math.degrees(math.atan2(-b, -c)) if h > 1e-9 else 0.0, 2), round(math.degrees(math.atan2(a, h)), 2), 0.0]


def rest_of(tris, ways=None) -> list | None:
    """How it lies: the flat nearest the way its makers most often have down; with no maker to ask, the steadiest one where it
    is a long thing standing on its end, and as it is modelled where it is not."""
    flats = sides(tris)
    if ways is not None and len(ways):
        v, _ = common(np.asarray(ways, float))
        near = max(flats, key=lambda q: q[0] @ v, default=None)
        got = None if v[2] < -0.985 else tip_of(near[0] if near is not None and near[0] @ v > math.cos(math.radians(ALIKE)) else v)
        return got if not flats or not on_end(tris, got) else tip_of(flats[0][0])        # there it leans in a basket or a rack: put down, it lies
    e = np.ptp(np.asarray(tris, float).reshape(-1, 3), axis=0)
    if not flats or e[2] < LONG * np.sort(e[:2])[1] or next((t for d, t in flats if d[2] < -0.98), 0.0) >= STEADY:
        return None
    return tip_of(flats[0][0])


def flat_down(tris, got: list | None, edid: str) -> list | None:
    """`got`, or the steadiest side of a flat thing a household lays on its side (rest.LIES: a feather, a cut of meat, a bow)
    that `got` would stand on its edge: its makers lean it in a basket or hang it on a rack, put down it lies."""
    from tools.places import rest

    from .body import rot

    def stood(t):
        P = np.asarray(tris, float).reshape(-1, 3) @ (rot(tuple(t)) if t else np.eye(3)).T
        return rest.judge(P.reshape(-1, 3, 3) * 70.0, edid)
    if "on its edge" not in (stood(got) or "") or not (flats := sides(tris)):
        return got
    down = tip_of(flats[0][0])
    return got if stood(down) else down


def tip(base: str) -> tuple | None:
    """How this base lies, as the `tip` of a layout row; None for one that stands as it is modelled."""
    if not _TABLE:
        _TABLE.update(json.loads(OUT.read_text())["tips"])
    if base not in _TABLE:
        from tools.places.draft_bundle import catalogue

        from .body import Body
        from .kept import kept
        b = (catalogue().get(base) or {})
        _TABLE[base] = kept("tip", base, None, ("resting.py:rest_of", "body.py:rot"), lambda: rest_of(Body.of(base)[1].tris)) if b.get("type") in LOOSE else None
    return tuple(_TABLE[base]) if _TABLE[base] else None


def on_end(tris, turned: list | None = None) -> bool:
    """Whether a long thin thing stands on its end in this turn: what nothing but a rack may hold up."""
    from .body import rot
    P = np.asarray(tris, float).reshape(-1, 3) @ (rot(turned) if turned else np.eye(3)).T
    e = np.ptp(P, axis=0)
    return bool(e[2] > LONG * np.sort(e[:2])[1] and next((t for d, t in sides(P) if d[2] < -0.98), 0.0) < STEADY)


def stood_up(things: list) -> list:
    """The loose things of a layout that stand on their end with nothing holding them: each told, for none may."""
    from tools.places.draft_bundle import catalogue

    from .body import Body
    cat, seen, out = catalogue(), {}, []
    for t in things:
        b, lean = t.get("base"), t.get("tip")
        if not b or t.get("cord") or (t.get("put_at") or {}).get("air") or t.get("hung") or (cat.get(b) or {}).get("type") not in LOOSE:
            continue
        k = (b, tuple(lean or ()))
        if k not in seen:
            seen[k] = on_end(Body.of(b)[1].tris, lean)
        if seen[k]:
            out.append(f"{t['id']}: {cat[b].get('name') or b} stands on its end with nothing to hold it")
    return out


def measure(data: Path) -> dict:
    from tools.places import layout
    from tools.places.draft_bundle import catalogue
    cat = {k: v for k, v in catalogue().items() if v.get("type") in LOOSE and v.get("model")}
    low = {k.lower(): k for k in cat}
    ways, by_model = defaultdict(list), defaultdict(list)
    for plugin in PLUGINS:
        if not (data / plugin).exists():
            continue
        for owner, number, turn in placed((data / plugin).read_bytes()):
            b = low.get(f"{owner or plugin}:{number:06X}".lower())
            if b:
                d = down_of(turn)
                ways[b].append(d)
                by_model[cat[b]["model"].lower()].append(d)
    tips, seen = {}, {}
    for b in sorted(cat):
        w = ways[b] if len(ways[b]) >= LEAST else by_model.get(cat[b]["model"].lower(), [])
        if len(w) < LEAST:
            continue
        w = np.array(w[:2000])
        try:
            tris = layout.shape_of(layout.measure(b))
            tips[b] = flat_down(tris, rest_of(tris, w), cat[b].get("edid") or "")
        except (SystemExit, Exception):  # noqa: BLE001 - a model no file holds is laid by nobody
            continue
        if tips[b]:
            seen[b] = [len(w), round(common(w)[1], 2)]
    return dict(about="How loose things lie when put down: the turn (degrees about x, then y) before a thing is placed, null for one that stands as "
                      "it is modelled. `seen`: placements read and the share lying that way. Written by tools/places/placing/resting.py.",
                tips=tips, seen=seen)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    from .markets import ESM
    got = measure(ESM.parent)
    head = json.dumps(got["about"])
    rows = lambda d: "{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in d.items()) + "\n }"  # noqa: E731
    a.out.write_text(f'{{"about": {head},\n "tips": {rows(got["tips"])},\n "seen": {rows(got["seen"])}}}\n')
    print(f"{len(got['tips'])} bases, {len(got['seen'])} of them laid another way than modelled; {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
