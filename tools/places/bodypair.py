"""The weight-pair check: every armour or clothing piece a person of a place wears has both weight meshes.

An NPC's weight runs 0 to 100, and the game draws a worn piece from the pair `<name>_0.nif` (thin) and `<name>_1.nif`
(heavy); a piece with one of them breaks at the other end of the slider. For each person of a stocked place the pieces
are what the stock table marks worn plus the outfit of the base they copy (tools.places.wornmesh.outfit_items), and
for each piece the ArmorAddons that dress the person's race (the race's own addon first, a DefaultRace addon that adds
the race otherwise), the sex's world model (female MOD3, male MOD2). Files are read as the game finds them: loose, or
in a mod's archive (tools.places.assets.resolve.Resolver).

    from tools.places import bodypair
    bodypair.faults("helstrom")        # [str]: one line per piece that lacks a pair
    bodypair.lacking(["helstrom"])     # {(piece key, race, female): {"edid", "missing", "who"}}

A machine without the player's files finds nothing to judge."""
from __future__ import annotations

import re
import struct

PLACES = ("helstrom", "jal-veesa", "outpost-m11-m63", "outpost-m13-m65", "outpost-m6-m66", "tribal-camp-m2-m68")
JEWELLERY = ("armor\\amuletsandrings\\",)   # rings and amulets are rigid: vanilla ships their one _1 mesh for every weight
_PAIR = re.compile(r"_[01](\.nif)$", re.I)


def _norm(path: str) -> str:
    p = path.replace("/", "\\").lstrip("\\").lower()
    return p if p.startswith("meshes\\") else "meshes\\" + p


def addon_meshes(gear, key: str, race: str, female: bool) -> list[str]:
    """The world models of the addons that dress this race for an ARMO: the race's own addons if any, else the
    default ones that add it."""
    r = gear.raw.get(key)
    rk = gear.race_key.get(race)
    if r is None or r.sig != "ARMO" or rk is None:
        return []
    own, added = [], []
    for a in gear._refs(r, "MODL"):
        arma = gear.raw.get(a)
        if arma is None or arma.sig != "ARMA":
            continue
        rn = arma.sub("RNAM")
        main = gear._pk(arma.plugin.form_key(struct.unpack_from("<I", rn)[0])) if rn and len(rn) >= 4 else None
        m = arma.zstr("MOD3" if female else "MOD2") or arma.zstr("MOD2")
        if not m:
            continue
        if main == rk:
            own.append(m)
        elif rk in set(gear._refs(arma, "MODL")):
            added.append(m)
    return own or added


def pair_of(path: str) -> list[str]:
    """The _0 and _1 meshes of an addon's model path; the path alone when it names neither."""
    p = _norm(path)
    if not _PAIR.search(p):
        return [p]
    return [_PAIR.sub(r"_0\1", p), _PAIR.sub(r"_1\1", p)]


def missing(resolver, path: str) -> list[str]:
    if any(w in _norm(path) for w in JEWELLERY):
        return []
    return [q for q in pair_of(path) if resolver.where(q) is None]


def lacking(pids=PLACES, resolver=None) -> dict:
    """{(piece key, race, female): {"edid", "missing": [paths], "who": [place:person]}} for each worn piece with a
    mesh whose pair is not whole."""
    from tools.places import wornmesh as W
    if resolver is None:
        from tools.places.assets.resolve import Resolver
        resolver = Resolver(derived=None)
    gear, gears = W.load_gear(list(pids))
    out: dict = {}
    for pid in pids:
        for person, p in sorted(gears[pid].items()):
            worn = [k for k, w in p["items"] if w]
            for k in dict.fromkeys(worn + W.outfit_items(gear, p["base"], worn)):
                if gear.sig(k) != "ARMO":
                    continue
                paths = addon_meshes(gear, k, p["race"], p["female"])
                gone = sorted({m for path in paths for m in missing(resolver, path)})
                if gone:
                    e = out.setdefault((k, p["race"], p["female"]), {"edid": gear.rec.edid(k), "missing": gone, "who": []})
                    e["who"].append(f"{pid}:{person}")
    return out


def faults(pid: str) -> list[str]:
    """One line per piece a person of the place wears that lacks a weight mesh."""
    try:
        found = lacking([pid])
    except FileNotFoundError:
        return []
    return [f"weight pair: {pid}: {v['who'][0].split(':', 1)[1]} wears {v['edid']} {k[0]}, "
            f"{'female' if k[2] else 'male'} {k[1]}, lacking {', '.join(v['missing'])}"
            for k, v in sorted(found.items())]
