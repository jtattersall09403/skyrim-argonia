"""How big each hostile kind's body is, measured from its own files: the longest side of the body mesh, times
the race's and the record's height, in metres (70 units a metre), beside Skyrim's own animals.

    python3 -m tools.newworld.ecology.bodies          a table, the biggest first
    python3 -m tools.newworld.ecology.bodies --write  newworld/sources/ecology/bodies.json, which the check reads

A region's roster gives a kind one size class, though its records may differ in length by ten times; so where a foe may stand
in the low bands goes by its own record's body (LONGEST), in the placer, the ways' encounters and the check.
"""
from __future__ import annotations

import argparse
import functools
import json
import math
import struct
from pathlib import Path

from tools.newworld import bands

REPO = Path(__file__).resolve().parents[3]
SRC = REPO / "newworld/sources/ecology"
OUT = SRC / "bodies.json"
METRE = 70.0
# The longest foe a band may hold: in D1 the giant frostbite spider of Bleak Falls Barrow, Skyrim's first dungeon
# (4.6 m, and up to a tenth over); in D2 its mammoth (8.3 m), the longest thing that walks its open ground.
LONGEST = bands.per("creatures", "longest_m")   # newworld/sources/danger/bands.json
YARDSTICK = ("EncWolf", "EncMudcrabSmall", "EncMudcrabMedium", "EncMudcrabLarge", "EncSkeever", "EncBear", "EncSabreCat",
             "EncFrostbiteSpider", "EncFrostbiteSpiderGiant", "EncTroll", "EncGiant01", "EncMammothWild", "EncHorker", "EncChaurus",
             "EncSlaughterfish", "EncDragon01Fire")


@functools.cache
def _measured() -> dict[str, float]:
    return {s: m for v in json.loads(OUT.read_text(encoding="utf-8"))["kinds"].values() for s, m in v.items()} if OUT.exists() else {}


def metres(actor: str) -> float:
    """The measured length of an actor's record (`plugin:edid`, a band tag off); 0 for one with no measured body."""
    return _measured().get(actor.rsplit("@", 1)[0].split("~")[0].split("+")[0], 0.0)


def fits(actor: str, band: str) -> bool:
    return metres(actor) <= LONGEST.get(band, math.inf)


def length(data: bytes) -> float:
    """The longest side of the box round a skinned mesh's vertices as modelled, in units: its skin partitions' own
    vertices (Skyrim SE), else its shapes' data (a mesh in the older form)."""
    import numpy as np

    from tools.navmesh.nif import Nif
    n, lo, hi = Nif(data), [], []

    def box(v):
        if len(v):
            lo.append(v.min(0))
            hi.append(v.max(0))

    for i, t in enumerate(n.types):
        o = n.offsets[i]
        if t == "NiSkinPartition" and n.bsver >= 100:
            size, each = struct.unpack_from("<II", n.b, o + 4)
            if size and each:
                box(np.frombuffer(n.b, np.uint8, size, o + 20).reshape(-1, each)[:, :12].copy().view("<f4"))
        elif t in ("NiTriShapeData", "NiTriStripsData"):
            nv = struct.unpack_from("<H", n.b, o + 4)[0]
            if n.b[o + 8]:
                box(np.frombuffer(n.b, "<f4", 3 * nv, o + 9).reshape(-1, 3))
    return float((np.max(hi, 0) - np.min(lo, 0)).max()) if lo else 0.0


def measure(audit, src: str) -> dict | None:
    name, edid = src.split(":", 1)
    rec = audit.npc(name, edid)
    if rec is None:
        return None
    eff = audit.effective(rec)
    race = audit.find(eff.ref("RNAM"))
    if race is None:
        return None
    female = bool((eff.sub("ACBS") or b"\0\0\0\0")[0] & 1)
    tall = struct.unpack_from("<f", race.sub("DATA"), 20 if female else 16)[0]
    own = eff.sub("NAM6")
    own = struct.unpack("<f", own)[0] if own else 1.0
    r = 0.0
    for m in audit.skins(eff, race, female):
        from tools.newworld.ecology.anim_audit import norm
        b = audit.R.read(norm(m))
        r = max(r, length(b) if b else 0.0)
    return {"race": race.edid, "metres": round(r * tall * own / METRE, 1)}


def auditor():
    from tools.argonia_world.esm import Plugin
    from tools.newworld.ecology.anim_audit import SIGS, Audit
    from tools.newworld.ecology.census import plugin_path
    from tools.places.assets.resolve import Resolver
    return Audit(Resolver(), lambda n: Plugin.read(plugin_path(n), SIGS))


def table() -> dict:
    a = auditor()
    kinds = json.loads((SRC / "bindings.json").read_text())["kinds"]
    out = {"skyrim": {e: m["metres"] for e in YARDSTICK if (m := measure(a, "Skyrim.esm:" + e))}, "kinds": {}}
    for k, v in sorted(kinds.items()):
        got = {s: m["metres"] for s in dict.fromkeys(v.get("records", [])) if (m := measure(a, s)) and m["metres"]}
        if got:
            out["kinds"][k] = got
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    t = table()
    if args.write:
        OUT.write_text(json.dumps(t, indent=1, ensure_ascii=False) + "\n")
    for k, m in sorted([("SKYRIM " + e, m) for e, m in t["skyrim"].items()] + [(k, max(v.values())) for k, v in t["kinds"].items()],
                       key=lambda x: -x[1]):
        print(f"{m:7.1f} m  {k}")
